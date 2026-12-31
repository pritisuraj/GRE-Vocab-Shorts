#!/usr/bin/env python3
"""
Reusable Google Flow Bulk Image Prep Script for GRE-Vocab-Shorts (v3 Hybrid Standard).

In ONE shot, for every PNG in the target folder(s):
  1. CLEAN FILENAMES: Strips trailing numbers, copy suffixes, spaces, or random
     hashes added by Google Flow so files match `<word>_scene<XX>.png`.
  2. REMOVE SOLID BACKGROUND: If a PNG has an opaque solid background (white, dark,
     or any uniform color), uses a border-connected BFS flood-fill with soft edge
     feathering to convert it into a TRUE RGBA transparent cutout — preserving
     interior white/light highlights, shirts, eyes, and glass reflections!
     (Already-transparent RGBA cutouts are safely left untouched.)
  3. ERASE WATERMARK: Makes the bottom-right Google Flow sparkle watermark
     100% transparent without clipping opaque illustration artwork.
  4. OPTIONAL --auto-sort: Automatically moves each cleaned PNG directly into
     `src/scenes/<word>/asset/<word>_scene<XX>.png`.

Usage:
  python scripts/clean_and_prep_images.py src/scenes/accessible/asset
  python scripts/clean_and_prep_images.py bulk_images --auto-sort
  python scripts/clean_and_prep_images.py src/scenes/*/asset --dry-run
"""

from __future__ import annotations

import argparse
import glob
import re
from collections import deque
from pathlib import Path
from typing import Tuple

import numpy as np
from PIL import Image


CANONICAL_RE = re.compile(
    r"^(?P<word>[a-zA-Z]+)[_\-\s]+scene[_\-\s]*(?P<num>\d{1,2})(?:$|[_\-\s.(].*)$",
    re.IGNORECASE,
)


def canonical_parts(filename: str) -> Tuple[str, int, str] | None:
    """Return (word, scene_num, canonical_filename) if filename matches `<word>_scene<XX>`."""
    stem = Path(filename).stem.strip()
    m = CANONICAL_RE.match(stem)
    if not m:
        return None
    word = m.group("word").lower()
    num = int(m.group("num"))
    return word, num, f"{word}_scene{num:02d}.png"


def canonical_name(filename: str) -> str:
    parts = canonical_parts(filename)
    return parts[2] if parts else Path(filename).name


def remove_solid_background(
    img: Image.Image,
    tolerance: int = 34,
    feather: bool = True,
) -> Tuple[Image.Image, bool, int]:
    """
    Convert an opaque solid-background PNG into a true transparent RGBA cutout
    using a border-connected flood-fill so interior white/light highlights stay intact.

    Returns (rgba_image, did_remove_bg, bg_pixels_removed).
    """
    rgba = img.convert("RGBA")
    arr = np.array(rgba, dtype=np.uint8)
    h, w, _ = arr.shape

    # Sample the 4 corners (5x5 patches) to check if already transparent
    patches = [
        arr[0:min(5, h), 0:min(5, w)],
        arr[0:min(5, h), max(0, w - 5):w],
        arr[max(0, h - 5):h, 0:min(5, w)],
        arr[max(0, h - 5):h, max(0, w - 5):w],
    ]
    corner_alphas = np.concatenate([p[:, :, 3].ravel() for p in patches])
    if float(np.median(corner_alphas)) < 25.0:
        # Already has a real transparent background — don't touch it
        return rgba, False, 0

    # Estimate uniform background RGB from corner pixels
    corner_rgb = np.concatenate([p[:, :, :3].reshape(-1, 3) for p in patches], axis=0)
    bg_rgb = np.median(corner_rgb, axis=0).astype(np.float32)

    # Precompute Euclidean color distance to background for every pixel
    rgb_f = arr[:, :, :3].astype(np.float32)
    diff = rgb_f - bg_rgb
    dist = np.sqrt(np.sum(diff * diff, axis=2))

    # Border-connected flood-fill (4-neighbor BFS)
    # Only pixels reachable from the outer image border within `tolerance` are removed.
    visited = np.zeros((h, w), dtype=bool)
    bg_mask = np.zeros((h, w), dtype=bool)
    q: deque[Tuple[int, int]] = deque()

    def try_seed(y: int, x: int) -> None:
        if not visited[y, x] and dist[y, x] <= tolerance:
            visited[y, x] = True
            bg_mask[y, x] = True
            q.append((y, x))

    for x in range(w):
        try_seed(0, x)
        try_seed(h - 1, x)
    for y in range(h):
        try_seed(y, 0)
        try_seed(y, w - 1)

    while q:
        cy, cx = q.popleft()
        if cy > 0 and not visited[cy - 1, cx] and dist[cy - 1, cx] <= tolerance:
            visited[cy - 1, cx] = True
            bg_mask[cy - 1, cx] = True
            q.append((cy - 1, cx))
        if cy + 1 < h and not visited[cy + 1, cx] and dist[cy + 1, cx] <= tolerance:
            visited[cy + 1, cx] = True
            bg_mask[cy + 1, cx] = True
            q.append((cy + 1, cx))
        if cx > 0 and not visited[cy, cx - 1] and dist[cy, cx - 1] <= tolerance:
            visited[cy, cx - 1] = True
            bg_mask[cy, cx - 1] = True
            q.append((cy, cx - 1))
        if cx + 1 < w and not visited[cy, cx + 1] and dist[cy, cx + 1] <= tolerance:
            visited[cy, cx + 1] = True
            bg_mask[cy, cx + 1] = True
            q.append((cy, cx + 1))

    removed_count = int(bg_mask.sum())
    if removed_count == 0:
        return rgba, False, 0

    arr[bg_mask] = [0, 0, 0, 0]

    # Soft 1-pixel anti-aliasing halo reduction along newly exposed boundary
    if feather:
        # Find non-bg pixels directly adjacent to bg_mask whose color is still close to bg_rgb
        near_bg = np.zeros((h, w), dtype=bool)
        near_bg[1:, :] |= bg_mask[:-1, :]
        near_bg[:-1, :] |= bg_mask[1:, :]
        near_bg[:, 1:] |= bg_mask[:, :-1]
        near_bg[:, :-1] |= bg_mask[:, 1:]
        edge_zone = near_bg & (~bg_mask) & (dist <= tolerance * 2.0)
        if np.any(edge_zone):
            # Scale alpha smoothly from 0 at tolerance to 255 at 2*tolerance
            t = np.clip((dist[edge_zone] - tolerance) / max(1.0, float(tolerance)), 0.0, 1.0)
            arr[edge_zone, 3] = (arr[edge_zone, 3].astype(np.float32) * t).astype(np.uint8)

    return Image.fromarray(arr, mode="RGBA"), True, removed_count


def erase_sparkle_watermark(
    img: Image.Image,
    x_range: Tuple[float, float] = (0.78, 0.90),
    y_range: Tuple[float, float] = (0.86, 0.96),
    max_alpha: int = 120,
    max_saturation: int = 28,
) -> Tuple[Image.Image, int]:
    """
    Remove Google Flow's semi-transparent neutral sparkle watermark in the
    bottom-right region without clipping opaque illustration artwork.
    """
    rgba = img.convert("RGBA")
    arr = np.array(rgba, dtype=np.uint8)
    h, w, _ = arr.shape

    x0 = max(0, int(w * x_range[0]))
    x1 = min(w, int(w * x_range[1]))
    y0 = max(0, int(h * y_range[0]))
    y1 = min(h, int(h * y_range[1]))

    sub = arr[y0:y1, x0:x1]
    r = sub[:, :, 0].astype(np.int16)
    g = sub[:, :, 1].astype(np.int16)
    b = sub[:, :, 2].astype(np.int16)
    a = sub[:, :, 3]

    rgb_max = np.maximum(np.maximum(r, g), b)
    rgb_min = np.minimum(np.minimum(r, g), b)
    sat = rgb_max - rgb_min

    mask = (a > 0) & (a <= max_alpha) & (sat <= max_saturation)
    erased = int(mask.sum())

    if erased > 0:
        sub[mask] = [0, 0, 0, 0]
        arr[y0:y1, x0:x1] = sub

    return Image.fromarray(arr, mode="RGBA"), erased


def process_folder(
    folder: Path,
    dry_run: bool = False,
    auto_sort: bool = False,
    tolerance: int = 34,
    max_alpha: int = 120,
    max_saturation: int = 28,
) -> Tuple[int, int, int, int]:
    if not folder.is_dir():
        print(f"[SKIP] Not a directory: {folder}")
        return 0, 0, 0, 0

    pngs = sorted(p for p in folder.iterdir() if p.is_file() and p.suffix.lower() == ".png")
    if not pngs:
        print(f"[SKIP] No PNG files in: {folder}")
        return 0, 0, 0, 0

    repo_root = Path(__file__).resolve().parent.parent
    renamed_count = 0
    bg_total = 0
    erased_total = 0

    for src in pngs:
        parts = canonical_parts(src.name)
        target_name = parts[2] if parts else src.name
        if auto_sort and parts:
            dst = repo_root / "src" / "scenes" / parts[0] / "asset" / target_name
        else:
            dst = src.with_name(target_name)
        will_move = dst.resolve() != src.resolve()

        with Image.open(src) as im:
            w, h = im.size
            cutout, did_bg, bg_px = remove_solid_background(im, tolerance=tolerance)
            cleaned, wm_px = erase_sparkle_watermark(
                cutout,
                max_alpha=max_alpha,
                max_saturation=max_saturation,
            )

        bg_total += bg_px
        erased_total += wm_px
        if will_move:
            renamed_count += 1

        action = "DRY-RUN" if dry_run else "CLEANED"
        move_note = f" -> {dst.relative_to(repo_root) if auto_sort and dst.is_relative_to(repo_root) else dst.name}" if will_move else ""
        bg_note = f"bg_removed={bg_px} px" if did_bg else "bg=already_transparent"
        print(f"[{action}] {src.name}{move_note} ({w}x{h}) | {bg_note} | wm_erased={wm_px} px")

        if not dry_run:
            dst.parent.mkdir(parents=True, exist_ok=True)
            cleaned.save(dst, format="PNG", optimize=True)
            if will_move and src.exists() and dst.resolve() != src.resolve():
                src.unlink()

    return len(pngs), renamed_count, bg_total, erased_total


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Clean Google Flow PNG filenames, remove solid backgrounds via flood-fill, and erase watermarks."
    )
    parser.add_argument(
        "folders",
        nargs="+",
        help="One or more folders (globs allowed, e.g. bulk_images or src/scenes/*/asset).",
    )
    parser.add_argument("--dry-run", action="store_true", help="Preview without modifying files.")
    parser.add_argument(
        "--auto-sort",
        action="store_true",
        help="Move cleaned PNGs automatically into src/scenes/<word>/asset/<word>_scene<XX>.png.",
    )
    parser.add_argument(
        "--tolerance",
        type=int,
        default=34,
        help="RGB distance tolerance for edge flood-fill background removal (default: 34).",
    )
    parser.add_argument(
        "--max-alpha",
        type=int,
        default=120,
        help="Maximum alpha (0-255) for semi-transparent sparkle watermark pixels (default: 120).",
    )
    parser.add_argument(
        "--max-saturation",
        type=int,
        default=28,
        help="Maximum RGB channel spread for neutral white/gray watermark pixels (default: 28).",
    )
    args = parser.parse_args()

    resolved = []
    for pattern in args.folders:
        matches = glob.glob(pattern)
        if matches:
            resolved.extend(Path(m) for m in sorted(matches))
        else:
            resolved.append(Path(pattern))

    total_files = total_moved = total_bg = total_wm = 0
    for folder in resolved:
        fc, mc, bc, wc = process_folder(
            folder,
            dry_run=args.dry_run,
            auto_sort=args.auto_sort,
            tolerance=args.tolerance,
            max_alpha=args.max_alpha,
            max_saturation=args.max_saturation,
        )
        total_files += fc
        total_moved += mc
        total_bg += bc
        total_wm += wc

    print(
        f"\nDone: {total_files} PNG(s) processed | {total_moved} renamed/moved | "
        f"{total_bg} bg px removed | {total_wm} watermark px erased."
    )


if __name__ == "__main__":
    main()
