#!/usr/bin/env python3
"""Zero-dependency macOS sips image finalizer for 「下班后的AI」.

Ensures cover images are exact 2.35:1 JPEG (`cover.jpg`), centered for WeChat 1:1 share crops,
and validates body images under `images/`.
"""

import argparse
import json
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

TARGET_RATIO = 2.35


def get_dimensions(img_path: Path) -> tuple[int, int]:
    proc = subprocess.run(
        ["sips", "-g", "pixelWidth", "-g", "pixelHeight", str(img_path)],
        capture_output=True,
        text=True,
        check=True,
    )
    w_match = re.search(r"pixelWidth:\s*(\d+)", proc.stdout)
    h_match = re.search(r"pixelHeight:\s*(\d+)", proc.stdout)
    if not w_match or not h_match:
        raise RuntimeError(f"Unable to read dimensions for {img_path}: {proc.stdout}")
    return int(w_match.group(1)), int(h_match.group(1))


def process_cover(input_path: Path, output_path: Path, max_width: int = 2350, quality: int = 90) -> dict:
    if not input_path.exists():
        raise FileNotFoundError(f"Input image not found: {input_path}")

    orig_w, orig_h = get_dimensions(input_path)
    orig_ratio = orig_w / orig_h

    # Compute centered 2.35:1 crop box
    if abs(orig_ratio - TARGET_RATIO) <= 0.02:
        crop_w, crop_h = orig_w, orig_h
    elif orig_ratio > TARGET_RATIO:
        crop_h = orig_h
        crop_w = int(round(orig_h * TARGET_RATIO))
    else:
        crop_w = orig_w
        crop_h = int(round(orig_w / TARGET_RATIO))

    output_path.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(prefix="wechat-cover-") as td:
        work = Path(td) / f"work{input_path.suffix.lower() or '.png'}"
        shutil.copy2(input_path, work)

        if (crop_w, crop_h) != (orig_w, orig_h):
            subprocess.run(
                ["sips", "-c", str(crop_h), str(crop_w), str(work)],
                capture_output=True,
                text=True,
                check=True,
            )

        if crop_w > max_width:
            target_h = int(round(max_width / TARGET_RATIO))
            subprocess.run(
                ["sips", "-z", str(target_h), str(max_width), str(work)],
                capture_output=True,
                text=True,
                check=True,
            )

        subprocess.run(
            [
                "sips",
                "-s",
                "format",
                "jpeg",
                "-s",
                "formatOptions",
                str(quality),
                str(work),
                "--out",
                str(output_path),
            ],
            capture_output=True,
            text=True,
            check=True,
        )

    final_w, final_h = get_dimensions(output_path)
    return {
        "status": "ok",
        "input": str(input_path),
        "output": str(output_path),
        "original": f"{orig_w}x{orig_h}",
        "final": f"{final_w}x{final_h}",
        "aspectRatio": round(final_w / final_h, 3),
        "bytes": output_path.stat().st_size,
    }


def main() -> int:
    parser = argparse.ArgumentParser(description="Finalize WeChat cover and inspect images.")
    sub = parser.add_subparsers(dest="cmd", required=True)

    p_cover = sub.add_parser("cover", help="Center-crop and convert image to 2.35:1 cover.jpg")
    p_cover.add_argument("--input", required=True, help="Source image path (PNG/JPG/WebP)")
    p_cover.add_argument("--output", required=True, help="Destination cover.jpg path")
    p_cover.add_argument("--max-width", type=int, default=2350, help="Maximum output width in px")
    p_cover.add_argument("--quality", type=int, default=90, help="JPEG quality 1-100")

    p_inspect = sub.add_parser("inspect", help="Inspect dimensions of one or more images")
    p_inspect.add_argument("paths", nargs="+", help="Image paths to inspect")

    args = parser.parse_args()
    if args.cmd == "cover":
        res = process_cover(Path(args.input).resolve(), Path(args.output).resolve(), args.max_width, args.quality)
        print(json.dumps(res, ensure_ascii=False, indent=2))
        return 0

    report = []
    for raw in args.paths:
        p = Path(raw).resolve()
        if not p.exists():
            report.append({"path": str(p), "exists": False})
        else:
            w, h = get_dimensions(p)
            report.append(
                {
                    "path": str(p),
                    "exists": True,
                    "dimensions": f"{w}x{h}",
                    "aspectRatio": round(w / h, 3),
                    "bytes": p.stat().st_size,
                }
            )
    print(json.dumps(report, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    sys.exit(main())
