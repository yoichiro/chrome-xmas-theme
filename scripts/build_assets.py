"""Deterministic generator for Chrome Christmas theme PNG assets."""

from __future__ import annotations

import math
import random
from pathlib import Path
from PIL import Image, ImageChops, ImageDraw, ImageOps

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
    """Generate a seamless 256x120 pine-green toolbar PNG with holly berries and gold sparkles."""
    width, height = 256, 120
    pine_green = (20, 83, 45, 255)
    berry_red = (220, 38, 38, 210)
    gold_sparkle = (251, 191, 36, 150)

    base = Image.new("RGBA", (width, height), pine_green)
    overlay = Image.new("RGBA", (width, height), (0, 0, 0, 0))
    draw = ImageDraw.Draw(overlay)

    def draw_wrapped(cx: float, cy: float, radius: float, color: tuple[int, int, int, int]) -> None:
        for ox in (-width, 0, width):
            for oy in (-height, 0, height):
                x, y = cx + ox, cy + oy
                if -radius <= x <= width + radius and -radius <= y <= height + radius:
                    draw.ellipse((x - radius, y - radius, x + radius, y + radius), fill=color)

    # Subtle 3-berry holly clusters wrapped in both X and Y for seamless tiling.
    for cx, cy in ((36, 28), (164, 34), (102, 88), (228, 92)):
        for dx, dy in ((0, -3.0), (-3.0, 2.2), (3.0, 2.2)):
            draw_wrapped(cx + dx, cy + dy, 2.2, berry_red)

    # Subtle golden sparkle dots.
    for cx, cy in ((74, 22), (206, 26), (24, 78), (138, 66), (192, 108)):
        draw_wrapped(cx, cy, 1.6, gold_sparkle)

    result = Image.alpha_composite(base, overlay).convert("RGB")
    output_path.parent.mkdir(parents=True, exist_ok=True)
    result.save(output_path, format="PNG")


def build_ntp_background(source_path: Path, output_path: Path) -> None:
    """Scale source artwork to 1664x936 PNG (fits a 1920x1080 screen's NTP viewport when anchored bottom right) and blend outer edges into #450a0a."""
    target_size = (1664, 936)
    fallback_rgb = (69, 10, 10)

    with Image.open(source_path) as src:
        fitted = ImageOps.fit(
            src.convert("RGB"),
            target_size,
            method=Image.Resampling.LANCZOS,
        )

    # Build a smooth rectangular edge-fade mask (100% opaque center, 0% at outer 5%).
    width, height = target_size
    fade_x = int(width * 0.05)
    fade_y = int(height * 0.05)
    mask_x = Image.new("L", (width, 1), 255)
    for x in range(fade_x):
        val = int(round(255 * (x / max(1, fade_x))))
        mask_x.putpixel((x, 0), val)
        mask_x.putpixel((width - 1 - x, 0), val)
    mask_x = mask_x.resize((width, height), resample=Image.Resampling.NEAREST)

    mask_y = Image.new("L", (1, height), 255)
    for y in range(fade_y):
        val = int(round(255 * (y / max(1, fade_y))))
        mask_y.putpixel((0, y), val)
        mask_y.putpixel((0, height - 1 - y), val)
    mask_y = mask_y.resize((width, height), resample=Image.Resampling.NEAREST)

    # Combine horizontal and vertical edge masks via minimum channel values.
    mask = ImageChops.darker(mask_x, mask_y)
    bg = Image.new("RGB", target_size, fallback_rgb)
    blended = Image.composite(fitted, bg, mask)

    output_path.parent.mkdir(parents=True, exist_ok=True)
    blended.save(output_path, format="PNG", optimize=True)


def build_icon(output_path: Path) -> None:
    """Generate a 128x128 festive Christmas theme icon PNG."""
    size = 128
    img = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    # Circular badge: twilight night sky top + crimson bottom accent.
    draw.ellipse((4, 4, size - 5, size - 5), fill=(12, 74, 110, 255), outline=(252, 211, 77, 255), width=4)
    draw.chord((8, 8, size - 9, size - 9), start=20, end=160, fill=(127, 29, 29, 255))

    # Stylized pine tree in the center.
    draw.polygon([(64, 28), (38, 62), (90, 62)], fill=(20, 83, 45, 255))
    draw.polygon([(64, 44), (32, 82), (96, 82)], fill=(22, 101, 52, 255))
    draw.polygon([(64, 62), (28, 98), (100, 98)], fill=(20, 83, 45, 255))
    draw.rectangle((58, 98, 70, 108), fill=(120, 53, 15, 255))

    # Golden star and ornaments.
    draw.ellipse((58, 19, 70, 31), fill=(252, 211, 77, 255))
    for ox, oy, col in (
        (54, 54, (239, 68, 68, 255)),
        (74, 68, (252, 211, 77, 255)),
        (50, 84, (252, 211, 77, 255)),
        (78, 88, (239, 68, 68, 255)),
    ):
        draw.ellipse((ox - 4, oy - 4, ox + 4, oy + 4), fill=col)

    output_path.parent.mkdir(parents=True, exist_ok=True)
    img.save(output_path, format="PNG")


def main() -> None:
    build_frame_image(ROOT / "images" / "theme_frame.png", active=True)
    build_frame_image(ROOT / "images" / "theme_frame_inactive.png", active=False)
    build_toolbar_image(ROOT / "images" / "theme_toolbar.png")
    build_ntp_background(
        ROOT / "assets_src" / "ntp_crimson_cozy.jpg",
        ROOT / "images" / "theme_ntp_background.png",
    )
    build_icon(ROOT / "icons" / "icon128.png")


if __name__ == "__main__":
    main()
