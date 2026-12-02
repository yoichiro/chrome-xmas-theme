"""Deterministic generator for Chrome Christmas theme PNG assets."""

from __future__ import annotations

import math
import random
from pathlib import Path
from PIL import Image, ImageChops, ImageDraw, ImageFilter, ImageOps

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


# New Tab Page background layout. Chrome draws the image at natural size (never scaled), anchored
# bottom right, so the artwork keeps a size that fits a 1920x1080 screen and the background is
# painted on around it for larger windows.
# Chrome's installer refuses theme images whose decoded 32-bit bitmap exceeds 4096 * 4096 bytes
# (about 4.19 million pixels), so the picture is composed on a larger design canvas and its
# bottom-right NTP_CANVAS part is shipped. 2880x1320 covers a 2560x1440 screen's viewport and stays about 9% under the limit.
NTP_DESIGN_CANVAS = (3440, 1440)
NTP_CANVAS = (2880, 1320)
# Left/top strips of the shipped image that finish the blend into the fallback colour. The left strip
# is exactly the part a 2560-wide window never shows, so only wider screens see this gentler fade.
NTP_OUTER_FADE = (320, 48)
NTP_ART = (1664, 936)
NTP_FALLBACK = (69, 10, 10)
NTP_SEED = 20261225
# Details of assets_src/ntp_crimson_cozy.jpg that its own edges cut off (artwork coordinates).
NTP_CUT_DISCS = ((240.5, 14.9, 53.6), (910.5, 14.8, 66.2))  # (cx, cy, radius) of bokeh discs cut by the top edge
NTP_CUT_SNOWFLAKE_BOX = (0, 100, 112, 280)  # snowflake cut by the left edge
NTP_CUT_SNOWFLAKE = (22, 190, 70)  # (cx, cy, radius) of its whole replacement
NTP_DUST_CENTER_Y = 400  # gold-dust cluster cut by the left edge
NTP_SNOWFLAKE_RGB = (150, 84, 78)
# Soft bright-crimson areas on the extension side: (offset from artwork origin, size, added RGB).
NTP_GLOWS = (((-720, 400), (1700, 1150), (60, 9, 17)), ((-1560, 300), (1300, 950), (34, 5, 10)))
NTP_SEAM_FEATHER = 8
NTP_CUT_DOT_STRIP = 14  # width of the left strip checked for gold dots cut by the edge
NTP_DECOR_SCALE = 2  # decorations are drawn supersampled, then scaled down for smooth edges


def _median_strip(strip: Image.Image, window: int) -> Image.Image:
    """Median-filter a 1-pixel-thick strip along its length (drops sparkles and thin lines)."""
    horizontal = strip.size[0] > 1
    length = strip.size[0] if horizontal else strip.size[1]
    values = [strip.getpixel((i, 0) if horizontal else (0, i)) for i in range(length)]
    result = Image.new("RGB", strip.size)
    half = window // 2
    for i in range(length):
        segment = values[max(0, i - half) : i + half + 1]
        median = tuple(sorted(v[c] for v in segment)[len(segment) // 2] for c in range(3))
        result.putpixel((i, 0) if horizontal else (0, i), median)
    return result


def _ntp_clean_artwork(source_path: Path) -> Image.Image:
    """Fit the source artwork and erase the snowflake its left edge cuts in half."""
    with Image.open(source_path) as src:
        art = ImageOps.fit(src.convert("RGB"), NTP_ART, method=Image.Resampling.LANCZOS)
    box = NTP_CUT_SNOWFLAKE_BOX
    clean = art.crop(box).filter(ImageFilter.MedianFilter(21)).filter(ImageFilter.GaussianBlur(2))
    mask = Image.new("L", clean.size, 0)
    ImageDraw.Draw(mask).rectangle((0, 12, clean.size[0] - 14, clean.size[1] - 12), fill=255)
    art.paste(clean, box[:2], mask.filter(ImageFilter.GaussianBlur(6)))
    return art


def _ntp_extended_background(art: Image.Image) -> Image.Image:
    """Continue the artwork's background colours leftwards and upwards over the whole canvas."""
    width, height = NTP_DESIGN_CANVAS
    art_w, art_h = NTP_ART
    ox, oy = width - art_w, height - art_h

    # Edge profiles without the details that the artwork's edges cut off.
    row = art.crop((0, 0, art_w, 3)).resize((art_w, 1), Image.Resampling.BOX)
    row_px = row.load()
    for cx, _cy, radius in NTP_CUT_DISCS:
        x1, x2 = int(cx - radius - 14), int(cx + radius + 14)
        c1, c2 = row_px[x1, 0], row_px[x2, 0]
        for x in range(x1, x2 + 1):
            row_px[x, 0] = _lerp_color(c1, c2, (x - x1) / (x2 - x1))
    row = _median_strip(row, 41).filter(ImageFilter.BoxBlur(6))
    column = art.crop((0, 0, 3, art_h)).resize((1, art_h), Image.Resampling.BOX)
    column = _median_strip(column, 61).filter(ImageFilter.BoxBlur(6))

    # Erase gold dots that the artwork's left edge cuts in half (they would smear across the seam).
    strip_box = (0, 0, NTP_CUT_DOT_STRIP, art_h)
    plain = column.resize((NTP_CUT_DOT_STRIP, art_h))
    cut_dots = ImageChops.difference(art.crop(strip_box), plain).convert("L").point(lambda v: 255 if v > 14 else 0)
    cut_dots = cut_dots.filter(ImageFilter.MaxFilter(5)).filter(ImageFilter.GaussianBlur(1.2))
    art = art.copy()
    art.paste(plain, (0, 0), cut_dots)

    extended = Image.new("RGB", NTP_DESIGN_CANVAS, row.getpixel((0, 0)))
    extended.paste(column.resize((ox, art_h)), (0, oy))
    extended.paste(row.resize((art_w, oy)), (ox, 0))
    extended.paste(art, (ox, oy))
    extended = extended.filter(ImageFilter.GaussianBlur(3))

    # Complete the bokeh discs cut by the artwork's top edge, reusing the colours of its first row.
    caps = Image.new("RGB", NTP_DESIGN_CANVAS)
    caps.paste(art.crop((0, 0, art_w, 1)).resize((art_w, oy)), (ox, 0))
    caps.paste(art, (ox, oy))
    cap_mask = Image.new("L", NTP_DESIGN_CANVAS, 0)
    cap_draw = ImageDraw.Draw(cap_mask)
    for cx, cy, radius in NTP_CUT_DISCS:
        cap_draw.ellipse((ox + cx - radius, oy + cy - radius, ox + cx + radius, oy + cy + radius), fill=255)
    extended.paste(caps, (0, 0), cap_mask.filter(ImageFilter.GaussianBlur(1.5)))

    # Artwork on top, with a short feather on its left and top edges.
    feather = Image.new("L", NTP_ART, 255)
    feather_px = feather.load()
    for i in range(NTP_SEAM_FEATHER):
        value = int(round(255 * (i + 0.5) / NTP_SEAM_FEATHER))
        for y in range(art_h):
            feather_px[i, y] = min(feather_px[i, y], value)
        for x in range(art_w):
            feather_px[x, i] = min(feather_px[x, i], value)
    extended.paste(art, (ox, oy), feather)
    return extended


def _ntp_glow_masks() -> list[tuple[Image.Image, tuple[int, int, int, int]]]:
    """Canvas-sized mask and bounding box for each glow; every mask is exactly 0 on its box edge."""
    ox, oy = NTP_DESIGN_CANVAS[0] - NTP_ART[0], NTP_DESIGN_CANVAS[1] - NTP_ART[1]
    # Pillow's radial gradient only reaches white in the corners; rescale so the box edge is 0.
    radial = ImageOps.invert(Image.radial_gradient("L")).point(
        lambda v: int(round(255 * (max(0, v - 78) / 177) ** 1.7))
    )
    masks = []
    for (dx, dy), (glow_w, glow_h), _colour in NTP_GLOWS:
        left, top = ox + dx - glow_w // 2, oy + dy - glow_h // 2
        mask = Image.new("L", NTP_DESIGN_CANVAS, 0)
        mask.paste(radial.resize((glow_w, glow_h), Image.Resampling.BICUBIC), (left, top))
        masks.append((mask, (left, top, left + glow_w, top + glow_h)))
    return masks


def _ntp_add_glows(canvas: Image.Image) -> Image.Image:
    """Add soft bright areas on the extension side that fade out without a visible edge."""
    black = Image.new("RGB", NTP_DESIGN_CANVAS, (0, 0, 0))
    for (mask, _box), (_offset, _size, colour) in zip(_ntp_glow_masks(), NTP_GLOWS):
        canvas = ImageChops.add(canvas, Image.composite(Image.new("RGB", NTP_DESIGN_CANVAS, colour), black, mask))
    return canvas


def _draw_ntp_snowflake(
    draw: ImageDraw.ImageDraw, x: float, y: float, radius: float, colour: tuple[int, int, int, int], width: int
) -> None:
    """Draw a snowflake in the artwork's style: six arms, two pairs of twigs each."""
    for k in range(6):
        angle = math.radians(60 * k + 90)
        ux, uy = math.cos(angle), math.sin(angle)
        draw.line((x, y, x + ux * radius, y + uy * radius), fill=colour, width=width)
        for fraction, length in ((0.45, 0.36), (0.72, 0.26)):
            bx, by = x + ux * radius * fraction, y + uy * radius * fraction
            for side in (-1, 1):
                twig = angle + side * math.radians(50)
                end = (bx + math.cos(twig) * radius * length, by + math.sin(twig) * radius * length)
                draw.line((bx, by, *end), fill=colour, width=width)


def _ntp_decorations() -> Image.Image:
    """Bokeh discs, gold dust and snowflakes for the extension area, as a transparent overlay."""
    width, height = NTP_DESIGN_CANVAS
    ox, oy = width - NTP_ART[0], height - NTP_ART[1]
    k = NTP_DECOR_SCALE
    rng = random.Random(NTP_SEED)

    def in_artwork(x: float, y: float, margin: float) -> bool:
        return x > ox - margin and y > oy - margin

    def dot(draw: ImageDraw.ImageDraw, x: float, y: float, r: float, colour: tuple[int, int, int, int]) -> None:
        draw.ellipse(((x - r) * k, (y - r) * k, (x + r) * k, (y + r) * k), fill=colour)

    overlay = Image.new("RGBA", (width * k, height * k), (0, 0, 0, 0))
    draw = ImageDraw.Draw(overlay)
    for _ in range(40):
        x, y, r = rng.uniform(0, width), rng.uniform(0, height), rng.uniform(40, 68)
        if in_artwork(x, y, r + 30):
            continue
        dot(draw, x, y, r, (214, 140, 84, rng.randint(40, 95)))
    overlay = overlay.filter(ImageFilter.GaussianBlur(2.5 * k))
    draw = ImageDraw.Draw(overlay)
    for _ in range(300):
        x, y, r = rng.uniform(0, width), rng.uniform(0, height), rng.uniform(1.0, 2.8)
        if in_artwork(x, y, 0):
            continue
        dot(draw, x, y, r, (238, 176, 96, rng.randint(110, 220)))
    for _ in range(18):
        x, y, r = rng.uniform(0, width), rng.uniform(0, height), rng.uniform(34, 70)
        if in_artwork(x, y, r + 40):
            continue
        _draw_ntp_snowflake(draw, x * k, y * k, r * k, NTP_SNOWFLAKE_RGB + (rng.randint(150, 215),), 3 * k)
    # Continue the gold-dust cluster cut by the artwork's left edge, thinning out with distance.
    for _ in range(70):
        x = ox + 6 - abs(rng.gauss(0, 75))
        y = oy + rng.gauss(NTP_DUST_CENTER_Y, 95)
        r = rng.choice((0.9, 1.1, 1.3, 1.6, 2.0, 2.6))
        dot(draw, x, y, r, (240, 186, 110, rng.randint(140, 235)))
    # The snowflake the artwork's left edge used to cut in half, redrawn whole across the seam.
    cx, cy, radius = NTP_CUT_SNOWFLAKE
    _draw_ntp_snowflake(draw, (ox + cx) * k, (oy + cy) * k, radius * k, NTP_SNOWFLAKE_RGB + (215,), 3 * k)
    return overlay.resize(NTP_DESIGN_CANVAS, Image.Resampling.LANCZOS)


def _ntp_edge_fade() -> Image.Image:
    """Mask that blends the canvas into the fallback colour at every outer edge."""
    width, height = NTP_DESIGN_CANVAS
    art_w, art_h = NTP_ART
    ox, oy = width - art_w, height - art_h

    def ramp(length: int) -> Image.Image:
        strip = Image.new("L", (length, 1))
        for i in range(length):
            t = 1 - i / max(1, length - 1)
            strip.putpixel((i, 0), int(round(255 * t * t * (3 - 2 * t))))
        return strip

    # Left and top: fade with distance from the artwork, reaching the fallback colour at the canvas edge.
    fade_x = Image.new("L", (width, 1), 0)
    fade_x.paste(ramp(ox), (0, 0))
    fade_y = Image.new("L", (1, height), 0)
    fade_y.paste(ramp(oy).rotate(-90, expand=True), (0, 0))
    # Right and bottom: the outer 5% of the artwork.
    edge_x = Image.new("L", (width, 1), 0)
    edge_y = Image.new("L", (1, height), 0)
    fade_w, fade_h = int(art_w * 0.05), int(art_h * 0.05)
    for i in range(fade_w):
        edge_x.putpixel((width - 1 - i, 0), int(round(255 * (1 - i / fade_w))))
    for i in range(fade_h):
        edge_y.putpixel((0, height - 1 - i), int(round(255 * (1 - i / fade_h))))
    return ImageChops.lighter(
        ImageChops.screen(fade_x.resize(NTP_DESIGN_CANVAS), fade_y.resize(NTP_DESIGN_CANVAS)),
        ImageChops.lighter(edge_x.resize(NTP_DESIGN_CANVAS), edge_y.resize(NTP_DESIGN_CANVAS)),
    )


def build_ntp_background(source_path: Path, output_path: Path) -> None:
    """Paint the artwork and its extended background, then ship the bottom-right 2880x1320 part."""
    art = _ntp_clean_artwork(source_path)
    canvas = _ntp_add_glows(_ntp_extended_background(art))
    canvas = Image.alpha_composite(canvas.convert("RGBA"), _ntp_decorations()).convert("RGB")
    canvas = Image.composite(Image.new("RGB", NTP_DESIGN_CANVAS, NTP_FALLBACK), canvas, _ntp_edge_fade())

    # Ship the bottom-right part and finish the fade on its new left and top edges.
    design_w, design_h = NTP_DESIGN_CANVAS
    width, height = NTP_CANVAS
    canvas = canvas.crop((design_w - width, design_h - height, design_w, design_h))
    fade_x = Image.new("L", (width, 1), 0)
    fade_y = Image.new("L", (1, height), 0)
    for strip, length, horizontal in ((fade_x, NTP_OUTER_FADE[0], True), (fade_y, NTP_OUTER_FADE[1], False)):
        for i in range(length):
            t = 1 - i / length
            strip.putpixel((i, 0) if horizontal else (0, i), int(round(255 * t * t * (3 - 2 * t))))
    outer = ImageChops.lighter(fade_x.resize(NTP_CANVAS), fade_y.resize(NTP_CANVAS))
    canvas = Image.composite(Image.new("RGB", NTP_CANVAS, NTP_FALLBACK), canvas, outer)

    output_path.parent.mkdir(parents=True, exist_ok=True)
    canvas.save(output_path, format="PNG", optimize=True)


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
