from __future__ import annotations

from pathlib import Path

import matplotlib.pyplot as plt
from PIL import Image


def show_images(output_dir: Path) -> None:
    scene_dirs = sorted(d for d in output_dir.iterdir() if d.is_dir())
    rgb_paths = [d / "rgb.png" for d in scene_dirs if (d / "rgb.png").exists()]

    if not rgb_paths:
        print("No RGB images found to display.")
        return

    n = len(rgb_paths)
    cols = min(n, 4)
    rows = (n + cols - 1) // cols
    fig, axes = plt.subplots(rows, cols, figsize=(5 * cols, 5 * rows))
    axes_flat = axes.flatten() if n > 1 else [axes]

    for ax, p in zip(axes_flat, rgb_paths):
        img = Image.open(p)
        ax.imshow(img)
        ax.set_title(p.parent.name, fontsize=8)
        ax.axis("off")

    for ax in axes_flat[n:]:
        ax.axis("off")

    fig.suptitle(
        f"Sentinel-2 L2A — {n} scene(s) — {output_dir.resolve()}",
        fontsize=11,
    )
    plt.tight_layout()
    summary_path = output_dir / "_summary.png"
    fig.savefig(summary_path, dpi=150, bbox_inches="tight")
    print(f"  Summary saved: {summary_path}")
    plt.show()
