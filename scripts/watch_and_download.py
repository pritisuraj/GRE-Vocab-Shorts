#!/usr/bin/env python3
"""
Reusable GitHub Actions Artifact Watcher & Auto-Extractor for GRE-Vocab-Shorts.

Polls the latest/active GitHub Actions runs for `render.yml` via GitHub CLI (`gh`)
and downloads + extracts completed `.mp4` and `-thumbnail.png` artifacts directly
into a flat local folder (default: `D:\\Vocab Word Md file\\A\\`) — even while
other matrix jobs in the same run are still executing!

Requirements:
  - GitHub CLI (`gh`) installed and authenticated (`gh auth login`).

Usage:
  python scripts/watch_and_download.py
  python scripts/watch_and_download.py --interval 30
  python scripts/watch_and_download.py --once
  python scripts/watch_and_download.py --dest "D:\\Vocab Word Md file\\A" --workflow render.yml
"""

from __future__ import annotations

import argparse
import json
import os
import shutil
import subprocess
import sys
import tempfile
import time
import zipfile
from datetime import datetime
from pathlib import Path
from typing import Dict, List, Set


DEFAULT_REPO = "pritisuraj/GRE-Vocab-Shorts"
DEFAULT_WORKFLOW = "render.yml"
DEFAULT_DEST = r"D:\Vocab Word Md file\A"
DEFAULT_INTERVAL = 30
STATE_FILENAME = ".downloaded_artifacts.json"


def ts() -> str:
    return datetime.now().strftime("%H:%M:%S")


def log(msg: str) -> None:
    print(f"[{ts()}] {msg}", flush=True)


def check_gh() -> bool:
    if shutil.which("gh") is None:
        log("ERROR: GitHub CLI ('gh') is not installed or not on PATH.")
        log("Install it with:  winget install --id GitHub.cli")
        log("Then sign in:     gh auth login")
        return False
    res = subprocess.run(["gh", "auth", "status"], capture_output=True, text=True)
    if res.returncode != 0:
        log("ERROR: GitHub CLI is not authenticated.")
        log("Run: gh auth login")
        return False
    return True


def load_state(state_path: Path) -> Set[int]:
    if not state_path.exists():
        return set()
    try:
        data = json.loads(state_path.read_text(encoding="utf-8"))
        return {int(x) for x in data.get("downloaded_artifact_ids", [])}
    except Exception:
        return set()


def save_state(state_path: Path, downloaded: Set[int]) -> None:
    payload = {
        "downloaded_artifact_ids": sorted(downloaded),
        "updated_at": datetime.now().isoformat(timespec="seconds"),
    }
    state_path.write_text(json.dumps(payload, indent=2) + "\n", encoding="utf-8")


def list_recent_runs(repo: str, workflow: str, limit: int = 5) -> List[Dict]:
    cmd = [
        "gh", "api",
        f"repos/{repo}/actions/workflows/{workflow}/runs?per_page={limit}",
        "--jq", ".workflow_runs",
    ]
    res = subprocess.run(cmd, capture_output=True, text=True)
    if res.returncode != 0:
        log(f"WARN: Could not fetch workflow runs ({res.stderr.strip()})")
        return []
    try:
        runs = json.loads(res.stdout or "[]")
        return runs if isinstance(runs, list) else []
    except json.JSONDecodeError:
        return []


def list_run_artifacts(repo: str, run_id: int) -> List[Dict]:
    cmd = [
        "gh", "api", "--paginate",
        f"repos/{repo}/actions/runs/{run_id}/artifacts?per_page=100",
        "--jq", ".artifacts[]",
    ]
    res = subprocess.run(cmd, capture_output=True, text=True)
    if res.returncode != 0:
        log(f"WARN: Could not list artifacts for run {run_id}: {res.stderr.strip()}")
        return []

    artifacts: List[Dict] = []
    # --paginate emits one JSON object per line when filtered with .artifacts[]
    for line in (res.stdout or "").splitlines():
        line = line.strip()
        if not line:
            continue
        try:
            artifacts.append(json.loads(line))
        except json.JSONDecodeError:
            pass
    return artifacts


def download_and_extract_artifact(
    repo: str,
    artifact: Dict,
    dest_dir: Path,
) -> List[str]:
    art_id = int(artifact["id"])
    art_name = artifact.get("name", f"artifact-{art_id}")
    dest_dir.mkdir(parents=True, exist_ok=True)
    extracted_names: List[str] = []

    with tempfile.TemporaryDirectory(prefix="gre_dl_") as tmp:
        zip_path = Path(tmp) / f"{art_name}.zip"
        # Stream binary artifact archive directly to temp zip
        cmd = ["gh", "api", f"repos/{repo}/actions/artifacts/{art_id}/zip"]
        with open(zip_path, "wb") as f:
            res = subprocess.run(cmd, stdout=f, stderr=subprocess.PIPE)
        if res.returncode != 0:
            raise RuntimeError(res.stderr.decode("utf-8", errors="replace").strip() or "gh api zip failed")

        with zipfile.ZipFile(zip_path, "r") as zf:
            for member in zf.infolist():
                if member.is_dir():
                    continue
                base = os.path.basename(member.filename)
                if not base:
                    continue
                lower = base.lower()
                if not (lower.endswith(".mp4") or lower.endswith("-thumbnail.png") or lower.endswith(".png")):
                    continue
                target = dest_dir / base
                with zf.open(member, "r") as src, open(target, "wb") as dst:
                    shutil.copyfileobj(src, dst)
                extracted_names.append(base)

    return extracted_names


def find_gh() -> str | None:
    found = shutil.which("gh")
    if found:
        return found
    for candidate in (r"C:\Program Files\GitHub CLI\gh.exe", r"C:\Program Files (x86)\GitHub CLI\gh.exe"):
        if os.path.exists(candidate):
            return candidate
    return None


def delete_remote_artifact(repo: str, art_id: int) -> bool:
    gh = find_gh() or "gh"
    cmd = [gh, "api", "-X", "DELETE", f"repos/{repo}/actions/artifacts/{art_id}"]
    res = subprocess.run(cmd, capture_output=True, text=True)
    if res.returncode != 0:
        log(f"WARN: Could not delete remote artifact #{art_id}: {res.stderr.strip()}")
        return False
    return True


def poll_once(
    repo: str,
    workflow: str,
    dest_dir: Path,
    state_path: Path,
    downloaded: Set[int],
    limit: int = 5,
    auto_delete: bool = True,
) -> int:
    runs = list_recent_runs(repo, workflow, limit=limit)
    if not runs:
        log("No workflow runs found.")
        return 0

    new_count = 0
    for run in runs:
        run_id = int(run["id"])
        status = run.get("status", "?")
        conclusion = run.get("conclusion") or "running"
        artifacts = list_run_artifacts(repo, run_id)

        pending = [
            a for a in artifacts
            if not a.get("expired", False) and int(a["id"]) not in downloaded
        ]
        if not pending:
            continue

        log(f"Run #{run_id} ({status}/{conclusion}) -> {len(pending)} new artifact(s) ready")
        for art in pending:
            art_id = int(art["id"])
            art_name = art.get("name", f"artifact-{art_id}")
            try:
                files = download_and_extract_artifact(repo, art, dest_dir)
                downloaded.add(art_id)
                save_state(state_path, downloaded)
                new_count += 1
                summary = " + ".join(files) if files else "(no .mp4/.png inside)"
                log(f"Downloaded & extracted: {summary}  [{art_name}]")
                if auto_delete and files:
                    if delete_remote_artifact(repo, art_id):
                        log(f"Deleted remote artifact #{art_id} ({art_name}) to free GitHub storage")
            except Exception as exc:
                log(f"ERROR downloading {art_name} (#{art_id}): {exc}")

    if new_count == 0:
        active = [r for r in runs if r.get("status") != "completed"]
        if active:
            log(f"Watching {len(active)} active run(s) — no new artifacts ready yet.")
        else:
            log("Up to date — no new artifacts to download.")

    return new_count


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Watch GitHub Actions render.yml runs and auto-download finished video artifacts."
    )
    parser.add_argument("--repo", default=DEFAULT_REPO, help=f"GitHub repo (default: {DEFAULT_REPO})")
    parser.add_argument("--workflow", default=DEFAULT_WORKFLOW, help=f"Workflow file (default: {DEFAULT_WORKFLOW})")
    parser.add_argument("--dest", default=DEFAULT_DEST, help=f"Destination folder (default: {DEFAULT_DEST})")
    parser.add_argument("--interval", type=int, default=DEFAULT_INTERVAL, help=f"Poll interval seconds (default: {DEFAULT_INTERVAL})")
    parser.add_argument("--runs", type=int, default=5, help="How many recent workflow runs to check (default: 5)")
    parser.add_argument("--once", action="store_true", help="Run a single check and exit.")
    parser.add_argument("--keep-remote", action="store_true", help="Do not delete artifacts from GitHub after download.")
    args = parser.parse_args()

    repo_root = Path(__file__).resolve().parent.parent
    state_path = repo_root / STATE_FILENAME
    dest_dir = Path(args.dest)
    auto_delete = not args.keep_remote

    if not check_gh():
        sys.exit(1)

    downloaded = load_state(state_path)
    log(f"Watcher started | repo={args.repo} | workflow={args.workflow}")
    log(f"Output folder   | {dest_dir}")
    log(f"Auto-delete     | {'ON (frees GitHub 500 MB quota)' if auto_delete else 'OFF (--keep-remote)'}")
    log(f"Tracked IDs     | {len(downloaded)} already downloaded ({state_path.name})")

    try:
        while True:
            poll_once(
                repo=args.repo,
                workflow=args.workflow,
                dest_dir=dest_dir,
                state_path=state_path,
                downloaded=downloaded,
                limit=args.runs,
                auto_delete=auto_delete,
            )
            if args.once:
                break
            time.sleep(max(5, args.interval))
    except KeyboardInterrupt:
        log("Stopped cleanly (Ctrl+C). State saved.")


if __name__ == "__main__":
    main()
