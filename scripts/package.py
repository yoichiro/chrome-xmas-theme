"""Package runtime Chrome theme files into a distributable ZIP archive."""

from __future__ import annotations

import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
RUNTIME_FILES = (
    "manifest.json",
    "_locales/en/messages.json",
    "_locales/ja/messages.json",
    "icons/icon128.png",
    "images/theme_frame.png",
    "images/theme_frame_inactive.png",
    "images/theme_toolbar.png",
    "images/theme_ntp_background.png",
)


def build_zip(output_zip: Path = ROOT / "dist" / "chrome-xmas-theme.zip") -> Path:
    """Create a ZIP containing only the files required by Chrome / Web Store."""
    output_zip.parent.mkdir(parents=True, exist_ok=True)
    with zipfile.ZipFile(output_zip, "w", compression=zipfile.ZIP_DEFLATED) as zf:
        for rel_path in RUNTIME_FILES:
            src = ROOT / rel_path
            if not src.exists():
                raise FileNotFoundError(f"Missing runtime theme file: {src}")
            zf.write(src, arcname=rel_path)
    return output_zip


if __name__ == "__main__":
    archive = build_zip()
    print(f"Created {archive}")
