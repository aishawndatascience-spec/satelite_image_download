from __future__ import annotations

from pathlib import Path

import matplotlib.pyplot as plt
from PIL import Image


def show_images(output_dir: Path) -> None:
    """Open a matplotlib window with all downloaded RGB composites."""
    scene_dirs = sorted(
        d for d in output_dir.iterdir() if d.is_dir()
    )
    rgb_paths = [d / "rgb.png" for d in scene_dirs if (d / "rgb.png").exists()]

    if not rgb_paths:
        print("No RGB images found to display.")
        return

    n = len(rgb_paths)
    fig, axes = plt.subplots(1, n, figsize=(5 * n, 5))
    if n == 1:
        axes = [axes]

    for ax, p in zip(axes, rgb_paths):
        img = Image.open(p)
        ax.imshow(img)
        ax.set_title(p.parent.name, fontsize=9)
        ax.axis("off")

    fig.suptitle(
        f"Sentinel-2 L2A — {n} scene(s) — {output_dir.resolve()}",
        fontsize=11,
    )
    plt.tight_layout()
    plt.show()
