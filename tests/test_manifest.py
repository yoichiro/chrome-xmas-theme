import json
from pathlib import Path
import pytest

MANIFEST_PATH = Path(__file__).resolve().parent.parent / "manifest.json"


def test_manifest_exists_and_valid():
    assert MANIFEST_PATH.exists(), "manifest.json must exist"
    with open(MANIFEST_PATH, "r", encoding="utf-8") as f:
        data = json.load(f)

    # MV3, i18n, and no permissions or background
    assert data.get("manifest_version") == 3
    assert data.get("version") == "1.0.2"
    assert data.get("default_locale") == "en"
    assert data.get("name") == "__MSG_appName__"
    assert data.get("description") == "__MSG_appDesc__"
    assert "permissions" not in data
    assert "background" not in data

    for locale in ("en", "ja"):
        loc_path = MANIFEST_PATH.parent / "_locales" / locale / "messages.json"
        assert loc_path.exists(), f"{locale} messages.json must exist"
        loc_data = json.loads(loc_path.read_text(encoding="utf-8"))
        assert len(loc_data["appName"]["message"]) <= 75
        assert len(loc_data["appDesc"]["message"]) <= 132

    # Icons
    assert "icons" in data
    assert data["icons"].get("128") == "icons/icon128.png"

    # Theme structure
    assert "theme" in data
    theme = data["theme"]

    # Theme images
    expected_images = {
        "theme_frame": "images/theme_frame.png",
        "theme_frame_inactive": "images/theme_frame_inactive.png",
        "theme_toolbar": "images/theme_toolbar.png",
        "theme_ntp_background": "images/theme_ntp_background.png",
    }
    assert "images" in theme
    assert theme["images"] == expected_images

    # Theme colors
    expected_colors = {
        "frame": [12, 74, 110],
        "frame_inactive": [8, 47, 73],
        "toolbar": [20, 83, 45],
        "tab_text": [254, 243, 199],
        "tab_background_text": [186, 230, 253],
        "bookmark_text": [254, 243, 199],
        "omnibox_background": [127, 29, 29],
        "omnibox_text": [254, 243, 199],
        "ntp_background": [69, 10, 10],
        "ntp_text": [254, 243, 199],
        "ntp_link": [252, 211, 77],
        "button_background": [20, 83, 45],
    }
    assert "colors" in theme
    assert theme["colors"] == expected_colors

    # Theme tints
    assert "tints" in theme
    assert theme["tints"].get("buttons") == [0.12, 0.75, 0.85]

    # Theme properties
    expected_properties = {
        "ntp_background_alignment": "right bottom",
        "ntp_background_repeat": "no-repeat",
    }
    assert "properties" in theme
    assert theme["properties"] == expected_properties
