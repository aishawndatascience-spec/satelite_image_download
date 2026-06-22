from __future__ import annotations

import argparse
import sys
from datetime import date
from pathlib import Path

from src.satellite import bbox_from_center, search_scenes
from src.download import download_scenes
from src.display import show_images


def parse_args(argv: list[str] | None = None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Download Sentinel-2 RGB imagery for a location and time range."
    )
    parser.add_argument("lat", type=float, help="Centre latitude")
    parser.add_argument("lon", type=float, help="Centre longitude")
    parser.add_argument("radius", type=float, help="Search radius in kilometres")
    parser.add_argument("start", type=str, help="Start date (YYYY-MM-DD)")
    parser.add_argument("end", type=str, help="End date (YYYY-MM-DD)")
    parser.add_argument(
        "--max-cloud",
        type=float,
        default=20.0,
        help="Maximum cloud-cover percentage (default: 20)",
    )
    parser.add_argument(
        "--max-results",
        type=int,
        default=5,
        help="Maximum scenes to download (default: 5)",
    )
    parser.add_argument(
        "--output",
        type=str,
        default="output",
        help="Output directory (default: ./output)",
    )
    return parser.parse_args(argv)


def main() -> None:
    args = parse_args()

    print("⟐ Computing bounding box …")
    bbox = bbox_from_center(args.lat, args.lon, args.radius)

    print("⟐ Searching STAC catalogue …")
    scenes = search_scenes(
        bbox,
        date.fromisoformat(args.start),
        date.fromisoformat(args.end),
        max_cloud=args.max_cloud,
        max_results=args.max_results,
    )

    if not scenes:
        print("✗ No scenes found matching the criteria.")
        sys.exit(1)

    print(f"✓ {len(scenes)} scene(s) found.")

    out = Path(args.output)
    saved = download_scenes(scenes, out)

    if saved:
        print(f"\n✓ {len(saved)} RGB composite(s) saved to {out.resolve()}")
        show_images(out)
    else:
        print("✗ No images were successfully downloaded.")
        sys.exit(1)


if __name__ == "__main__":
    main()
