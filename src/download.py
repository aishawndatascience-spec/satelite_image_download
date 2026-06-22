from __future__ import annotations

from pathlib import Path
from typing import Any

import numpy as np
import rasterio
from PIL import Image

BANDS = ("B04", "B03", "B02")  # Red, Green, Blue


def _read_band(href: str) -> tuple[np.ndarray, dict[str, Any]]:
    """Read a single band COG and return (data, profile)."""
    with rasterio.open(href) as src:
        profile = src.profile
        return src.read(1).astype(np.float32), profile


def _save_band_geotiff(data: np.ndarray, profile: dict[str, Any], path: Path) -> None:
    """Save a single band as GeoTIFF."""
    profile.update(driver="GTiff", dtype=data.dtype, count=1)
    with rasterio.open(path, "w", **profile) as dst:
        dst.write(data, 1)


def _composite_rgb(bands: dict[str, np.ndarray]) -> np.ndarray:
    """Stack B04, B03, B02 into an 8-bit PNG-ready RGB array."""
    rgb = np.stack([bands["B04"], bands["B03"], bands["B02"]], axis=-1)
    rgb = np.clip(rgb / 3000.0, 0, 1)
    return (rgb * 255).astype(np.uint8)


def download_scene(
    scene: Any, output_dir: Path, save_bands: bool = False
) -> Path | None:
    """Download RGB bands for one scene and save the composite PNG.

    Returns the path to the saved PNG, or None on failure.
    """
    scene_dir = output_dir / scene.id
    scene_dir.mkdir(parents=True, exist_ok=True)

    bands_data: dict[str, np.ndarray] = {}
    profile = None

    for band_name in BANDS:
        asset = scene.assets.get(band_name)
        if asset is None:
            print(f"  [skip] Band {band_name} not found in {scene.id}")
            continue

        href = asset.href
        data, prof = _read_band(href)
        bands_data[band_name] = data
        if profile is None:
            profile = prof

        if save_bands:
            tiff_path = scene_dir / f"{band_name}.tif"
            _save_band_geotiff(data, prof, tiff_path)

    if len(bands_data) < 3:
        print(f"  [skip] {scene.id} — only {len(bands_data)}/3 bands available")
        return None

    rgb = _composite_rgb(bands_data)
    png_path = scene_dir / "rgb.png"
    Image.fromarray(rgb).save(png_path)
    print(f"  [ok]   {scene.id} → {png_path}")
    return png_path


def download_scenes(scenes: list[Any], output_dir: Path) -> list[Path]:
    """Download RGB composites for all matched scenes."""
    output_dir.mkdir(parents=True, exist_ok=True)
    saved: list[Path] = []
    for i, scene in enumerate(scenes, 1):
        print(f"[{i}/{len(scenes)}] Processing {scene.id} "
              f"(cloud {scene.properties.get('eo:cloud_cover', '?'):>4}%, "
              f"{scene.datetime or 'unknown date'})")
        result = download_scene(scene, output_dir)
        if result:
            saved.append(result)
    return saved
