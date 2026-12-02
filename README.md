# Silent Night & Cozy Christmas — Chrome Theme

A 4K-ready Manifest V3 Google Chrome theme combining a snowy twilight-blue tab strip, a pine-green toolbar with a crimson ribbon trim, and a warm crimson-and-gold Christmas New Tab Page.

## Install in Chrome (Local / Unpacked)

1. Open `chrome://extensions/` in Google Chrome.
2. Enable **Developer mode** (top-right toggle).
3. Click **Load unpacked** and select this repository folder (`chrome-xmas-theme`).

## Development & Packaging

```powershell
# One-time setup (the asset tests compare pixels, so keep the pinned Pillow version)
python -m venv .venv
.\.venv\Scripts\pip install -r requirements.txt

# Regenerate PNG assets from source
.\.venv\Scripts\python scripts/build_assets.py

# Run all validation tests
.\.venv\Scripts\pytest -v

# Build Chrome Web Store ready ZIP in dist/chrome-xmas-theme.zip
.\.venv\Scripts\python scripts/package.py
```
