#!/usr/bin/env python3
"""
Reusable Google Flow Bulk Image Prep Script for GRE-Vocab-Shorts.

What it does for every PNG in the target folder(s):
  1. CLEAN FILENAMES: Strips trailing numbers, copy suffixes, spaces, or random
     hashes added by Google Flow so files match `<word>_scene<XX>.png`.
  2. ERASE WATERMARK: Makes the bottom-right semi-transparent sparkle watermark
     100% transparent using Pillow + NumPy, WITHOUT clipping opaque illustration
     pixels that may overlap the corner.

Usage:
  python scripts/clean_and_prep_images.py src/scenes/accessible/asset
  python scripts/clean_and_prep_images.py src/scenes/accessible/asset src/scenes/acclaim/asset
  python scripts/clean_and_prep_images.py src/scenes/*/asset --dry-run
"""

from __future__ import annotations

import argparse
import glob
import re
from pathlib import Path
from typing import Tuple

import numpy as np
from PIL import Image


# Matches filenames like:
#   "accessible scene01.png"
#   "accessible_scene01 (1).png"
#   "accessible_scene01_12345.png"
#   "accessible-scene-01-abc123.png"
CANONICAL_RE = re.compile(
    r"^(?P<word>[a-zA-Z]+)[_\-\s]+scene[_\-\s]*(?P<num>\d{1,2})\b.*$",
    re.IGNORECASE,
)


def canonical_name(filename: str) -> str:
    """Normalize a Google Flow PNG filename to `<word>_scene<XX>.png`."""
    p = Path(filename)
    stem = p.stem.strip()
    m = CANONICAL_RE.match(stem)
    if not m:
        return p.name
    word = m.group("word").lower()
    num = int(m.group("num"))
    return f"{word}_scene{num:02d}.png"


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

    Returns (cleaned_rgba_image, erased_pixel_count).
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

    # Target only visible semi-transparent neutral (white/gray) watermark pixels
    mask = (a > 0) & (a <= max_alpha) & (sat <= max_saturation)
    erased = int(mask.sum())

    if erased > 0:
        sub[mask] = [0, 0, 0, 0]
        arr[y0:y1, x0:x1] = sub

    return Image.fromarray(arr, mode="RGBA"), erased


def process_folder(
    folder: Path,
    dry_run: bool = False,
    max_alpha: int = 120,
    max_saturation: int = 28,
) -> Tuple[int, int, int]:
    """Process all PNGs in a folder. Returns (files_count, renamed_count, erased_total)."""
    if not folder.is_dir():
        print(f"[SKIP] Not a directory: {folder}")
        return 0, 0, 0

    pngs = sorted(p for p in folder.iterdir() if p.is_file() and p.suffix.lower() == ".png")
    if not pngs:
        print(f"[SKIP] No PNG files in: {folder}")
        return 0, 0, 0

    renamed_count = 0
    erased_total = 0

    for src in pngs:
        target_name = canonical_name(src.name)
        dst = src.with_name(target_name)
        will_rename = dst != src

        with Image.open(src) as im:
            w, h = im.size
            cleaned, erased = erase_sparkle_watermark(
                im,
                max_alpha=max_alpha,
                max_saturation=max_saturation,
            )

        erased_total += erased
        if will_rename:
            renamed_count += 1

        action = "DRY-RUN" if dry_run else "CLEANED"
        rename_note = f" -> {target_name}" if will_rename else ""
        print(f"[{action}] {src.name}{rename_note} ({w}x{h}) | erased={erased} px")

        if not dry_run:
            # Handle rename safely without overwriting a different file accidentally
            if will_rename and dst.exists():
                print(f"  [WARN] Target already exists, saving in place: {src.name}")
                cleaned.save(src, format="PNG", optimize=True)
            else:
                cleaned.save(dst, format="PNG", optimize=True)
                if will_rename and src.exists():
                    src.unlink()

    return len(pngs), renamed_count, erased_total


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Clean Google Flow PNG filenames and erase bottom-right sparkle watermark."
    )
    parser.add_argument(
        "folders",
        nargs="+",
        help="One or more asset folder paths (glob patterns allowed, e.g. src/scenes/*/asset).",
    )
    parser.add_argument(
        "--dry-run",
        action="store_true",
        help="Preview filename renames and erased pixel counts without modifying files.",
    )
    parser.add_argument(
        "--max-alpha",
        type=int,
        default=120,
        help="Maximum alpha (0-255) for semi-transparent watermark pixels (default: 120).",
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

    total_files = 0
    total_renamed = 0
    total_erased = 0

    for folder in resolved:
        files_c, ren_c, era_c = process_folder(
            folder,
            dry_run=args.dry_run,
            max_alpha=args.max_alpha,
            max_saturation=args.max_saturation,
        )
        total_files += files_c
        total_renamed += ren_c
        total_erased += era_c

    print(
        f"\nDone: {total_files} PNG(s) processed | {total_renamed} renamed | {total_erased} watermark px erased."
    )


if __name__ == "__main__":
    main()
