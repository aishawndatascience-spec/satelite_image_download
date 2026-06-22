from __future__ import annotations

from pathlib import Path
from typing import Any

import numpy as np
import rasterio
from PIL import Image

BANDS = ("red", "green", "blue")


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


MAX_PX = 2000


def _composite_rgb(bands: dict[str, np.ndarray]) -> np.ndarray:
    """Stack red, green, blue into an 8-bit PNG-ready RGB array."""
    rgb = np.stack([bands["red"], bands["green"], bands["blue"]], axis=-1)
    rgb = np.clip(rgb / 3000.0, 0, 1)
    return (rgb * 255).astype(np.uint8)


def _downsample(img: np.ndarray, max_px: int = MAX_PX) -> np.ndarray:
    h, w = img.shape[:2]
    if max(h, w) <= max_px:
        return img
    scale = max_px / max(h, w)
    new_w = int(w * scale)
    new_h = int(h * scale)
    pil = Image.fromarray(img).resize((new_w, new_h), Image.LANCZOS)
    return np.asarray(pil)


def download_scene(
    scene: Any, output_dir: Path, save_bands: bool = False
) -> Path | None:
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
    rgb = _downsample(rgb)
    png_path = scene_dir / "rgb.png"
    Image.fromarray(rgb).save(png_path)
    print(f"  [ok]   {scene.id} → {png_path} ({rgb.shape[1]}x{rgb.shape[0]})")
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
