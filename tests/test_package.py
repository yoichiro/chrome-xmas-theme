import zipfile
from pathlib import Path
from scripts.package import build_zip

ROOT = Path(__file__).resolve().parent.parent


def test_build_zip_includes_only_theme_runtime_files(tmp_path):
    out_zip = tmp_path / "chrome-xmas-theme.zip"
    result = build_zip(out_zip)
    assert result == out_zip
    assert out_zip.exists()

    with zipfile.ZipFile(out_zip, "r") as zf:
        names = set(zf.namelist())

    expected = {
        "manifest.json",
        "_locales/en/messages.json",
        "_locales/ja/messages.json",
        "icons/icon128.png",
        "images/theme_frame.png",
        "images/theme_frame_inactive.png",
        "images/theme_toolbar.png",
        "images/theme_ntp_background.png",
    }
    assert names == expected
