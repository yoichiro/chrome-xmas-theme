"""Deterministic generator for Chrome Christmas theme PNG assets."""

from __future__ import annotations

import math
import random
from pathlib import Path
from PIL import Image, ImageDraw

ROOT = Path(__file__).resolve().parent.parent


def _lerp_color(
    c1: tuple[int, int, int], c2: tuple[int, int, int], t: float
) -> tuple[int, int, int]:
    return tuple(int(round(a + (b - a) * t)) for a, b in zip(c1, c2))


def _draw_wrapped_circle(
    draw: ImageDraw.ImageDraw,
    cx: float,
    cy: float,
    radius: float,
    color: tuple[int, int, int, int],
    width: int,
) -> None:
    for offset in (-width, 0, width):
        x = cx + offset
        if -radius <= x <= width + radius:
            draw.ellipse((x - radius, cy - radius, x + radius, cy + radius), fill=color)


def _draw_wrapped_snowflake(
    draw: ImageDraw.ImageDraw,
    cx: float,
    cy: float,
    radius: float,
    color: tuple[int, int, int, int],
    width: int,
) -> None:
    for offset in (-width, 0, width):
        x = cx + offset
        if -radius <= x <= width + radius:
            for angle_deg in (0, 60, 120):
                rad = math.radians(angle_deg)
                dx = math.cos(rad) * radius
                dy = math.sin(rad) * radius
                draw.line((x - dx, cy - dy, x + dx, cy + dy), fill=color, width=1)


def build_frame_image(output_path: Path, active: bool = True) -> None:
    """Generate a horizontally seamless 1920x120 snowy twilight-blue frame PNG."""
    width, height = 1920, 120
    top_color = (8, 47, 73) if active else (6, 35, 54)
    bottom_color = (12, 74, 110) if active else (8, 47, 73)

    base = Image.new("RGBA", (width, height))
    draw_bg = ImageDraw.Draw(base)
    for y in range(height):
        t = y / max(1, height - 1)
        rgb = _lerp_color(top_color, bottom_color, t)
        draw_bg.line((0, y, width - 1, y), fill=(*rgb, 255))

    overlay = Image.new("RGBA", (width, height), (0, 0, 0, 0))
    draw = ImageDraw.Draw(overlay)
    rng = random.Random(20261225)
    alpha_scale = 1.0 if active else 0.55

    # Soft falling snow dots wrapped modulo width so 4K tiling is seamless.
    for _ in range(210):
        cx = rng.uniform(0, width)
        cy = rng.uniform(4, height - 4)
        radius = rng.uniform(1.0, 2.6)
        alpha = int(rng.randint(110, 225) * alpha_scale)
        _draw_wrapped_circle(draw, cx, cy, radius, (224, 242, 254, alpha), width)

    # Crisp 6-pointed snowflakes across the tab strip.
    for _ in range(36):
        cx = rng.uniform(0, width)
        cy = rng.uniform(8, height - 10)
        radius = rng.uniform(4.0, 7.5)
        alpha = int(rng.randint(130, 210) * alpha_scale)
        _draw_wrapped_snowflake(draw, cx, cy, radius, (255, 255, 255, alpha), width)

    result = Image.alpha_composite(base, overlay).convert("RGB")
    output_path.parent.mkdir(parents=True, exist_ok=True)
    result.save(output_path, format="PNG")


def build_toolbar_image(output_path: Path) -> None:
    """Generate a 256x120 pine-green toolbar PNG with a 3px crimson bottom ribbon."""
    width, height = 256, 120
    pine_green = (20, 83, 45)
    crimson_highlight = (153, 27, 27)
    crimson_ribbon = (185, 28, 28)

    img = Image.new("RGB", (width, height), pine_green)
    draw = ImageDraw.Draw(img)
    draw.line((0, height - 4, width - 1, height - 4), fill=crimson_highlight)
    for y in range(height - 3, height):
        draw.line((0, y, width - 1, y), fill=crimson_ribbon)

    output_path.parent.mkdir(parents=True, exist_ok=True)
    img.save(output_path, format="PNG")


def main() -> None:
    build_frame_image(ROOT / "images" / "theme_frame.png", active=True)
    build_frame_image(ROOT / "images" / "theme_frame_inactive.png", active=False)
    build_toolbar_image(ROOT / "images" / "theme_toolbar.png")


if __name__ == "__main__":
    main()
