from pathlib import Path
from PIL import Image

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


def test_toolbar_image_has_pine_body_and_crimson_ribbon():
    path = ROOT / "images" / "theme_toolbar.png"
    assert path.exists(), "theme_toolbar.png must exist"
    with Image.open(path) as img:
        assert img.format == "PNG"
        assert img.size == (256, 120)
        rgb = img.convert("RGB")
        assert rgb.getpixel((128, 20)) == (20, 83, 45)
        assert rgb.getpixel((128, 118)) == (185, 28, 28)


def test_ntp_background_is_4k_png_with_blended_edges():
    path = ROOT / "images" / "theme_ntp_background.png"
    assert path.exists(), "theme_ntp_background.png must exist"
    with Image.open(path) as img:
        assert img.format == "PNG"
        assert img.size == (3840, 2160)
        rgb = img.convert("RGB")
        # Outer corner pixels must blend into ntp_background (69, 10, 10).
        for corner in ((0, 0), (3839, 0), (0, 2159), (3839, 2159)):
            px = rgb.getpixel(corner)
            assert all(abs(a - b) <= 3 for a, b in zip(px, (69, 10, 10))), (
                f"Corner {corner} expected near (69, 10, 10), got {px}"
            )


def test_icon128_is_valid_128x128_png():
    path = ROOT / "icons" / "icon128.png"
    assert path.exists(), "icon128.png must exist"
    with Image.open(path) as img:
        assert img.format == "PNG"
        assert img.size == (128, 128)

