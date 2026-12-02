import json
from pathlib import Path
from PIL import Image, ImageChops, ImageOps

ROOT = Path(__file__).resolve().parent.parent


def test_frame_images_are_valid_seamless_pngs():
    for filename in ("theme_frame.png", "theme_frame_inactive.png"):
        path = ROOT / "images" / filename
        assert path.exists(), f"{filename} must exist"
        with Image.open(path) as img:
            assert img.format == "PNG"
            assert img.size == (1920, 120)
            rgb = img.convert("RGB")
            # Leftmost and rightmost columns must match for seamless 4K tiling.
            left_col = [rgb.getpixel((0, y)) for y in range(120)]
            right_col = [rgb.getpixel((1919, y)) for y in range(120)]
            for y, (lc, rc) in enumerate(zip(left_col, right_col)):
                assert all(abs(a - b) <= 2 for a, b in zip(lc, rc)), (
                    f"{filename} seam mismatch at y={y}: {lc} vs {rc}"
                )


def test_toolbar_image_has_pine_body_and_holly_accents():
    path = ROOT / "images" / "theme_toolbar.png"
    assert path.exists(), "theme_toolbar.png must exist"
    with Image.open(path) as img:
        assert img.format == "PNG"
        assert img.size == (256, 120)
        rgb = img.convert("RGB")
        # Seamless horizontally and vertically across tile boundaries.
        for y in range(120):
            assert rgb.getpixel((0, y)) == rgb.getpixel((255, y)) or all(
                abs(a - b) <= 2 for a, b in zip(rgb.getpixel((0, y)), rgb.getpixel((255, y)))
            )
        pixels = list(rgb.get_flattened_data())
        assert any(r > 120 and g < 80 for r, g, _ in pixels), "Expected crimson holly berry accents"
        assert (20, 83, 45) in pixels, "Expected pine-green toolbar background"


NTP_CANVAS = (2880, 1320)
NTP_DESIGN_CANVAS = (3440, 1440)  # the builder paints this, then crops its bottom-right part
NTP_ART = (1664, 936)
NTP_ART_ORIGIN = (NTP_CANVAS[0] - NTP_ART[0], NTP_CANVAS[1] - NTP_ART[1])
NTP_SOURCE = ROOT / "assets_src" / "ntp_crimson_cozy.jpg"


def _median(values):
    ordered = sorted(values)
    return ordered[len(ordered) // 2]


def _open_ntp():
    return Image.open(ROOT / "images" / "theme_ntp_background.png").convert("RGB")


# Chrome's extension installer (extensions/browser/image_sanitizer.cc) decodes every theme image with a
# 4096 * 4096 BYTE budget for the 32-bit bitmap and refuses the package when an image exceeds it
# ("Could not decode image"). Loading an unpacked theme skips that check, so only this test guards it.
CHROME_MAX_DECODED_IMAGE_BYTES = 4096 * 4096
CHROME_DECODE_OVERHEAD_BYTES = 4096  # generous allowance for the serialized bitmap header


def test_theme_images_fit_chrome_install_decode_budget():
    manifest = json.loads((ROOT / "manifest.json").read_text(encoding="utf-8"))
    paths = list(manifest["theme"]["images"].values()) + list(manifest["icons"].values())
    assert paths
    for rel in paths:
        with Image.open(ROOT / rel) as img:
            width, height = img.size
        decoded = width * height * 4
        assert decoded + CHROME_DECODE_OVERHEAD_BYTES <= CHROME_MAX_DECODED_IMAGE_BYTES, (
            f"{rel} is {width}x{height} = {decoded} bytes decoded; Chrome refuses to install images over "
            f"{CHROME_MAX_DECODED_IMAGE_BYTES} bytes"
        )


def test_ntp_background_is_large_canvas_png():
    path = ROOT / "images" / "theme_ntp_background.png"
    assert path.exists(), "theme_ntp_background.png must exist"
    with Image.open(path) as img:
        assert img.format == "PNG"
        assert img.size == NTP_CANVAS


def test_ntp_artwork_sits_unscaled_in_bottom_right_corner():
    # The tree must keep the 1664x936 scale that fits a 1920x1080 screen's New Tab Page.
    art = ImageOps.fit(Image.open(NTP_SOURCE).convert("RGB"), NTP_ART, method=Image.Resampling.LANCZOS)
    ox, oy = NTP_ART_ORIGIN
    inner = (300, 60, NTP_ART[0] - 90, NTP_ART[1] - 50)
    placed = _open_ntp().crop((ox + inner[0], oy + inner[1], ox + inner[2], oy + inner[3]))
    assert ImageChops.difference(placed, art.crop(inner)).getbbox() is None


def test_ntp_background_has_no_visible_seam_around_artwork():
    rgb = _open_ntp()
    ox, oy = NTP_ART_ORIGIN
    left = [abs(rgb.getpixel((ox - 6, y))[0] - rgb.getpixel((ox + 14, y))[0]) for y in range(oy + 20, NTP_CANVAS[1] - 60, 7)]
    top = [abs(rgb.getpixel((x, oy - 6))[0] - rgb.getpixel((x, oy + 14))[0]) for x in range(ox + 20, NTP_CANVAS[0] - 100, 7)]
    assert _median(left) <= 3, f"Left seam of the artwork is visible (median red step {_median(left)})"
    assert _median(top) <= 3, f"Top seam of the artwork is visible (median red step {_median(top)})"


def test_ntp_extension_has_bright_area_that_fades_out_smoothly():
    rgb = _open_ntp()
    ox, oy = NTP_ART_ORIGIN
    # A bright crimson area left of the lantern echoes the glow between the lantern and the tree.
    glow = _median([rgb.getpixel((x, y))[0] for x in range(ox - 820, ox - 620, 9) for y in range(oy + 300, oy + 500, 9)])
    seam = _median([rgb.getpixel((ox - 8, y))[0] for y in range(oy + 300, oy + 500, 5)])
    assert glow >= seam + 20, f"Expected a bright area in the extension (glow {glow}, seam {seam})"
    # The glow must fade to nothing: no column-wide brightness step anywhere above the lantern.
    art = ImageOps.fit(Image.open(NTP_SOURCE).convert("RGB"), NTP_ART, method=Image.Resampling.LANCZOS)
    rows = range(300, 520, 5)
    added = [_median([rgb.getpixel((ox + x, oy + y))[0] - art.getpixel((x, y))[0] for y in rows]) for x in range(100, 260, 4)]
    steps = [abs(a - b) for a, b in zip(added, added[1:])]
    assert max(steps) <= 2, f"Glow ends with a visible vertical edge (step {max(steps)})"
    assert added[-1] == 0


def test_every_ntp_glow_fades_to_zero_without_a_visible_edge():
    from scripts.build_assets import NTP_GLOWS, _ntp_glow_masks

    masks = _ntp_glow_masks()
    assert len(masks) == len(NTP_GLOWS)
    for index, (mask, box) in enumerate(masks):
        px = mask.load()
        left, top, right, bottom = (max(0, box[0]), max(0, box[1]), min(NTP_DESIGN_CANVAS[0], box[2]), min(NTP_DESIGN_CANVAS[1], box[3]))
        border = [(x, y) for x in range(left, right) for y in (box[1], box[3] - 1) if 0 <= y < NTP_DESIGN_CANVAS[1]]
        border += [(x, y) for y in range(top, bottom) for x in (box[0], box[2] - 1) if 0 <= x < NTP_DESIGN_CANVAS[0]]
        assert border, f"Glow {index} lies entirely outside the canvas"
        assert max(px[pos] for pos in border) == 0, f"Glow {index} is not zero on the edge of its box"
        row_y = (top + bottom) // 2
        col_x = (left + right) // 2
        steps = [abs(px[x, row_y] - px[x - 1, row_y]) for x in range(left + 1, right)]
        steps += [abs(px[col_x, y] - px[col_x, y - 1]) for y in range(top + 1, bottom)]
        assert max(steps) <= 3, f"Glow {index} has a hard edge (mask step {max(steps)})"
        assert max(px[x, row_y] for x in range(left, right)) >= 200, f"Glow {index} never gets bright"


def test_ntp_background_matches_build_script_output(tmp_path):
    from scripts.build_assets import build_ntp_background

    rebuilt = tmp_path / "ntp.png"
    build_ntp_background(NTP_SOURCE, rebuilt)
    with Image.open(rebuilt) as fresh:
        assert ImageChops.difference(fresh.convert("RGB"), _open_ntp()).getbbox() is None, (
            "Committed PNG differs from the build output: regenerate it with scripts/build_assets.py, "
            "or install the Pillow version pinned in requirements.txt"
        )


def test_ntp_background_outer_border_blends_into_fallback_color():
    path = ROOT / "images" / "theme_ntp_background.png"
    with Image.open(path) as img:
        rgb = img.convert("RGB")
        width, height = rgb.size
        # Every outer-edge pixel must match ntp_background so no image border shows on large windows.
        border = [(x, y) for x in range(width) for y in (0, height - 1)]
        border += [(x, y) for y in range(height) for x in (0, width - 1)]
        for pos in border:
            px = rgb.getpixel(pos)
            assert all(abs(a - b) <= 3 for a, b in zip(px, (69, 10, 10))), (
                f"Border pixel {pos} expected near (69, 10, 10), got {px}"
            )


def test_icon128_is_valid_128x128_png():
    path = ROOT / "icons" / "icon128.png"
    assert path.exists(), "icon128.png must exist"
    with Image.open(path) as img:
        assert img.format == "PNG"
        assert img.size == (128, 128)

