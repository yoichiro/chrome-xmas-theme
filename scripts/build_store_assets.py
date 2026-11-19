"""Generate Chrome Web Store listing graphics (24-bit RGB PNGs without alpha)."""

from __future__ import annotations

from pathlib import Path
from PIL import Image, ImageDraw, ImageFont, ImageOps

ROOT = Path(__file__).resolve().parent.parent


def _load_font(size: int, bold: bool = False) -> ImageFont.FreeTypeFont | ImageFont.ImageFont:
    candidates = (
        [
            "C:/Windows/Fonts/segoeuib.ttf",
            "C:/Windows/Fonts/arialbd.ttf",
        ]
        if bold
        else [
            "C:/Windows/Fonts/segoeui.ttf",
            "C:/Windows/Fonts/arial.ttf",
        ]
    )
    for path in candidates:
        if Path(path).exists():
            return ImageFont.truetype(path, size=size)
    return ImageFont.load_default()


def _tile_horizontal(tile: Image.Image, width: int) -> Image.Image:
    out = Image.new("RGB", (width, tile.height))
    for x in range(0, width, tile.width):
        out.paste(tile, (x, 0))
    return out


def build_screenshot(output_path: Path) -> None:
    """Build a 1280x800 full-bleed 24-bit RGB PNG showcasing the theme in Chrome."""
    width, height = 1280, 800
    frame_tile = Image.open(ROOT / "images" / "theme_frame.png").convert("RGB")
    toolbar_tile = Image.open(ROOT / "images" / "theme_toolbar.png").convert("RGB")
    ntp_src = Image.open(ROOT / "assets_src" / "ntp_crimson_cozy.jpg").convert("RGB")

    canvas = Image.new("RGB", (width, height), (69, 10, 10))

    # Top frame (y=0..42)
    frame_strip = _tile_horizontal(frame_tile, width).crop((0, 0, width, 42))
    canvas.paste(frame_strip, (0, 0))

    # Toolbar + bookmarks bar (y=42..118)
    toolbar_strip = _tile_horizontal(toolbar_tile, width).crop((0, 0, width, 76))
    canvas.paste(toolbar_strip, (0, 42))

    # NTP background (y=118..800)
    ntp_h = height - 118
    ntp_fitted = ImageOps.fit(ntp_src, (width, ntp_h), method=Image.Resampling.LANCZOS)
    canvas.paste(ntp_fitted, (0, 118))

    draw = ImageDraw.Draw(canvas)
    font_tab = _load_font(13, bold=True)
    font_ui = _load_font(13, bold=False)
    font_logo = _load_font(62, bold=True)

    # Active tab & inactive tab
    draw.rounded_rectangle((18, 8, 198, 44), radius=10, fill=(20, 83, 45))
    draw.text((38, 17), "New Tab", fill=(254, 243, 199), font=font_tab)
    draw.text((222, 17), "Christmas Wish List", fill=(186, 230, 253), font=font_ui)

    # Crimson omnibox
    draw.rounded_rectangle((110, 49, 1150, 79), radius=15, fill=(127, 29, 29))
    draw.text((134, 56), "Search Google or type a URL", fill=(254, 243, 199), font=font_ui)

    # Bookmarks bar labels
    bx = 24
    for label in ("Bookmarks", "Holiday Recipes", "Gift Ideas", "Winter Music"):
        draw.text((bx, 91), label, fill=(254, 243, 199), font=font_ui)
        bx += 135

    # Centered NTP title & search bar preview
    draw.text((width // 2 - 108, 255), "Google", fill=(255, 255, 255), font=font_logo)
    draw.rounded_rectangle(
        (width // 2 - 260, 345, width // 2 + 260, 390),
        radius=22,
        fill=(255, 251, 235),
    )
    draw.text(
        (width // 2 - 234, 359),
        "Search Google or type a URL",
        fill=(120, 53, 15),
        font=font_ui,
    )

    output_path.parent.mkdir(parents=True, exist_ok=True)
    canvas.save(output_path, format="PNG")


def build_promo_tile(output_path: Path, size: tuple[int, int], title_size: int, sub_size: int) -> None:
    """Build a 24-bit RGB promotional tile with snowy header and crimson-gold artwork."""
    width, height = size
    frame_tile = Image.open(ROOT / "images" / "theme_frame.png").convert("RGB")
    ntp_src = Image.open(ROOT / "assets_src" / "ntp_crimson_cozy.jpg").convert("RGB")

    header_h = max(36, int(height * 0.16))
    canvas = Image.new("RGB", (width, height), (69, 10, 10))
    frame_strip = _tile_horizontal(frame_tile, width).crop((0, 0, width, header_h))
    canvas.paste(frame_strip, (0, 0))

    body_h = height - header_h
    body = ImageOps.fit(ntp_src, (width, body_h), method=Image.Resampling.LANCZOS)
    canvas.paste(body, (0, header_h))

    draw = ImageDraw.Draw(canvas)
    # Thin pine-green divider with gold accent
    draw.rectangle((0, header_h - 6, width, header_h), fill=(20, 83, 45))
    draw.line((0, header_h, width, header_h), fill=(252, 211, 77), width=2)

    font_title = _load_font(title_size, bold=True)
    font_sub = _load_font(sub_size, bold=False)

    text_x = int(width * 0.08)
    text_y = header_h + int(body_h * 0.28)
    draw.text((text_x, text_y), "Christmas Night", fill=(254, 243, 199), font=font_title)
    draw.text(
        (text_x, text_y + title_size + 10),
        "Silent Snow & Cozy Crimson Theme",
        fill=(252, 211, 77),
        font=font_sub,
    )

    output_path.parent.mkdir(parents=True, exist_ok=True)
    canvas.save(output_path, format="PNG")


def main() -> None:
    store_dir = ROOT / "store_assets"
    build_screenshot(store_dir / "screenshot_1280x800.png")
    build_promo_tile(store_dir / "promo_small_440x280.png", (440, 280), title_size=30, sub_size=16)
    build_promo_tile(store_dir / "promo_marquee_1400x560.png", (1400, 560), title_size=64, sub_size=30)


if __name__ == "__main__":
    main()
