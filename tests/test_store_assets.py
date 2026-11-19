from pathlib import Path
from PIL import Image

ROOT = Path(__file__).resolve().parent.parent


def test_store_assets_exist_with_exact_cws_specs():
    expected = {
        "screenshot_1280x800.png": (1280, 800),
        "promo_small_440x280.png": (440, 280),
        "promo_marquee_1400x560.png": (1400, 560),
    }
    for filename, size in expected.items():
        path = ROOT / "store_assets" / filename
        assert path.exists(), f"{filename} must exist in store_assets/"
        with Image.open(path) as img:
            assert img.format == "PNG"
            assert img.mode == "RGB", f"{filename} must be 24-bit RGB without alpha"
            assert img.size == size
