# Chrome Christmas Theme Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Build a 4K-ready Manifest V3 Google Chrome Christmas theme (`chrome-xmas-theme`) combining a snowy twilight-blue tab strip, pine-green toolbar with crimson bottom ribbon, and cozy crimson-and-gold New Tab Page.

**Architecture:** Static Chrome theme files (`manifest.json`, `icons/icon128.png`, `images/*.png`) live at the repository root so Chrome can load the folder directly via "Load unpacked". A deterministic Python/Pillow generator (`scripts/build_assets.py`) produces the seamless snowy frames, ribboned toolbar, 4K edge-blended NTP background from `assets_src/ntp_crimson_cozy.jpg`, and 128×128 icon; `scripts/package.py` bundles distributable assets into `dist/chrome-xmas-theme.zip`; `tests/` validates manifest schema, PNG format, dimensions, and colors.

**Tech Stack:** Google Chrome Manifest V3 Theme API, Python 3.14, Pillow, pytest, `zipfile`

**Spec:** `docs/superpowers/specs/2026-11-19-chrome-xmas-theme-design.md`

## Global Constraints

- `manifest_version` MUST be `3`, with `"theme"` key only and zero `"permissions"` or `"background"` keys.
- All theme images MUST be valid PNG (`.png`) files.
- `theme_frame.png` and `theme_frame_inactive.png` MUST be `1920x120` and horizontally seamless across `1920px` for 4K (`3840px`) tiling.
- `theme_toolbar.png` MUST be `256x120` with pine green `(20, 83, 45)` upper body and a `3px` crimson ribbon `(185, 28, 28)` along the bottom edge.
- `theme_ntp_background.png` MUST be `3840x2160` (4K) with outer edges blending smoothly into `ntp_background` RGB `(69, 10, 10)`.
- `icons/icon128.png` MUST be `128x128` PNG.
- Code comments and git commit messages MUST be written in English.

---

### Task 1: Environment Setup, Source Artwork & `manifest.json`

**Files:**
- Create: `assets_src/ntp_crimson_cozy.jpg` (copied from `C:\Users\yoichiro\.gemini\antigravity-cli\brain\afc10c7d-4137-4499-930f-d0942a255d50\ntp_crimson_cozy_1795047320068.jpg`)
- Create: `manifest.json`
- Test: `tests/test_manifest.py`

**Interfaces:**
- Produces: `manifest.json` at repo root defining `theme.colors`, `theme.tints`, `theme.properties`, `theme.images`, and `icons.128`.
- Produces: `.venv/` Python environment with `pillow` and `pytest`.

- [ ] **Step 1: Set up `.venv` with `pillow` and `pytest`, and copy source artwork**

Run:
```powershell
python -m venv .venv
.\.venv\Scripts\pip install pillow pytest
New-Item -ItemType Directory -Force -Path assets_src | Out-Null
Copy-Item "C:\Users\yoichiro\.gemini\antigravity-cli\brain\afc10c7d-4137-4499-930f-d0942a255d50\ntp_crimson_cozy_1795047320068.jpg" "assets_src/ntp_crimson_cozy.jpg" -Force
```
Expected: `pillow` and `pytest` install cleanly and `assets_src/ntp_crimson_cozy.jpg` exists.

- [ ] **Step 2: Write the failing manifest test**

Create `tests/test_manifest.py`:
```python
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


def test_manifest_structure_and_colors():
    manifest_path = ROOT / "manifest.json"
    assert manifest_path.exists(), "manifest.json must exist at repository root"
    data = json.loads(manifest_path.read_text(encoding="utf-8"))

    assert data["manifest_version"] == 3
    assert "permissions" not in data
    assert "background" not in data
    assert data["icons"]["128"] == "icons/icon128.png"

    theme = data["theme"]
    assert theme["images"] == {
        "theme_frame": "images/theme_frame.png",
        "theme_frame_inactive": "images/theme_frame_inactive.png",
        "theme_toolbar": "images/theme_toolbar.png",
        "theme_ntp_background": "images/theme_ntp_background.png",
    }

    expected_colors = {
        "frame": [12, 74, 110],
        "frame_inactive": [8, 47, 73],
        "toolbar": [20, 83, 45],
        "tab_text": [254, 243, 199],
        "tab_background_text": [186, 230, 253],
        "bookmark_text": [254, 243, 199],
        "omnibox_background": [5, 46, 22],
        "omnibox_text": [220, 252, 231],
        "ntp_background": [69, 10, 10],
        "ntp_text": [254, 243, 199],
        "ntp_link": [252, 211, 77],
        "button_background": [20, 83, 45],
    }
    assert theme["colors"] == expected_colors
    for name, rgb in theme["colors"].items():
        assert isinstance(rgb, list) and len(rgb) == 3, f"{name} must be RGB"
        assert all(isinstance(v, int) and 0 <= v <= 255 for v in rgb)

    assert theme["properties"] == {
        "ntp_background_alignment": "center",
        "ntp_background_repeat": "no-repeat",
    }
```

- [ ] **Step 3: Run test to verify it fails**

Run: `.\.venv\Scripts\pytest tests/test_manifest.py -v`
Expected: FAIL with `AssertionError: manifest.json must exist at repository root`.

- [ ] **Step 4: Create `manifest.json`**

Create `manifest.json`:
```json
{
  "manifest_version": 3,
  "name": "Silent Night & Cozy Christmas",
  "version": "1.0.0",
  "description": "A 4K-ready Christmas theme pairing a snowy twilight-blue tab strip with a pine-green, crimson-ribbon toolbar and cozy crimson-gold New Tab Page.",
  "icons": {
    "128": "icons/icon128.png"
  },
  "theme": {
    "images": {
      "theme_frame": "images/theme_frame.png",
      "theme_frame_inactive": "images/theme_frame_inactive.png",
      "theme_toolbar": "images/theme_toolbar.png",
      "theme_ntp_background": "images/theme_ntp_background.png"
    },
    "colors": {
      "frame": [12, 74, 110],
      "frame_inactive": [8, 47, 73],
      "toolbar": [20, 83, 45],
      "tab_text": [254, 243, 199],
      "tab_background_text": [186, 230, 253],
      "bookmark_text": [254, 243, 199],
      "omnibox_background": [5, 46, 22],
      "omnibox_text": [220, 252, 231],
      "ntp_background": [69, 10, 10],
      "ntp_text": [254, 243, 199],
      "ntp_link": [252, 211, 77],
      "button_background": [20, 83, 45]
    },
    "tints": {
      "buttons": [0.12, 0.75, 0.85]
    },
    "properties": {
      "ntp_background_alignment": "center",
      "ntp_background_repeat": "no-repeat"
    }
  }
}
```

- [ ] **Step 5: Run test to verify it passes and commit**

Run: `.\.venv\Scripts\pytest tests/test_manifest.py -v`
Expected: PASS (1 passed).

Commit:
```bash
git add manifest.json assets_src/ntp_crimson_cozy.jpg tests/test_manifest.py
git commit -m "feat: add manifest v3 theme definition and source artwork"
```

---

### Task 2: Snowy Frame & Ribbon Toolbar Asset Generators

**Files:**
- Create: `scripts/build_assets.py`
- Create: `images/theme_frame.png`
- Create: `images/theme_frame_inactive.png`
- Create: `images/theme_toolbar.png`
- Test: `tests/test_assets.py`

**Interfaces:**
- Produces in `scripts/build_assets.py`:
  - `build_frame_image(output_path: Path, active: bool = True) -> None`
  - `build_toolbar_image(output_path: Path) -> None`

- [ ] **Step 1: Write failing tests for frame and toolbar PNGs**

Create `tests/test_assets.py`:
```python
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
```

- [ ] **Step 2: Run test to verify it fails**

Run: `.\.venv\Scripts\pytest tests/test_assets.py -v`
Expected: FAIL with `AssertionError: theme_frame.png must exist`.

- [ ] **Step 3: Implement `build_frame_image` and `build_toolbar_image` in `scripts/build_assets.py`**

Create `scripts/build_assets.py`:
```python
"""Deterministic generator for Chrome Christmas theme PNG assets."""

from __future__ import annotations

import math
import random
from pathlib import Path
from PIL import Image, ImageDraw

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
    """Generate a 256x120 pine-green toolbar PNG with a 3px crimson bottom ribbon."""
    width, height = 256, 120
    pine_green = (20, 83, 45)
    crimson_highlight = (153, 27, 27)
    crimson_ribbon = (185, 28, 28)

    img = Image.new("RGB", (width, height), pine_green)
    draw = ImageDraw.Draw(img)
    draw.line((0, height - 4, width - 1, height - 4), fill=crimson_highlight)
    for y in range(height - 3, height):
        draw.line((0, y, width - 1, y), fill=crimson_ribbon)

    output_path.parent.mkdir(parents=True, exist_ok=True)
    img.save(output_path, format="PNG")


def main() -> None:
    build_frame_image(ROOT / "images" / "theme_frame.png", active=True)
    build_frame_image(ROOT / "images" / "theme_frame_inactive.png", active=False)
    build_toolbar_image(ROOT / "images" / "theme_toolbar.png")


if __name__ == "__main__":
    main()
```

- [ ] **Step 4: Run generator and tests to verify they pass**

Run:
```powershell
.\.venv\Scripts\python scripts/build_assets.py
.\.venv\Scripts\pytest tests/test_assets.py -v
```
Expected: PASS (2 passed).

- [ ] **Step 5: Commit**

```bash
git add scripts/build_assets.py images/theme_frame.png images/theme_frame_inactive.png images/theme_toolbar.png tests/test_assets.py
git commit -m "feat: generate seamless snowy frames and ribboned toolbar"
```

---

### Task 3: 4K NTP Background & 128×128 Icon Generators

**Files:**
- Modify: `scripts/build_assets.py`
- Create: `images/theme_ntp_background.png`
- Create: `icons/icon128.png`
- Modify: `tests/test_assets.py`

**Interfaces:**
- Consumes: `assets_src/ntp_crimson_cozy.jpg`
- Produces in `scripts/build_assets.py`:
  - `build_ntp_background(source_path: Path, output_path: Path) -> None`
  - `build_icon(output_path: Path) -> None`

- [ ] **Step 1: Add failing tests for 4K NTP background and 128×128 icon**

Append to `tests/test_assets.py`:
```python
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
```

- [ ] **Step 2: Run test to verify it fails**

Run: `.\.venv\Scripts\pytest tests/test_assets.py -v`
Expected: FAIL on `test_ntp_background_is_4k_png_with_blended_edges` and `test_icon128_is_valid_128x128_png`.

- [ ] **Step 3: Implement `build_ntp_background` and `build_icon` in `scripts/build_assets.py`**

Add `ImageOps` to the PIL import in `scripts/build_assets.py`, add both functions, and call them from `main()`:
```python
from PIL import Image, ImageDraw, ImageOps
```

```python
def build_ntp_background(source_path: Path, output_path: Path) -> None:
    """Upscale source artwork to 3840x2160 PNG and blend outer edges into #450a0a."""
    target_size = (3840, 2160)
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
    from PIL import ImageChops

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
```

Update `main()` in `scripts/build_assets.py`:
```python
def main() -> None:
    build_frame_image(ROOT / "images" / "theme_frame.png", active=True)
    build_frame_image(ROOT / "images" / "theme_frame_inactive.png", active=False)
    build_toolbar_image(ROOT / "images" / "theme_toolbar.png")
    build_ntp_background(
        ROOT / "assets_src" / "ntp_crimson_cozy.jpg",
        ROOT / "images" / "theme_ntp_background.png",
    )
    build_icon(ROOT / "icons" / "icon128.png")
```

- [ ] **Step 4: Run generator and tests to verify they pass**

Run:
```powershell
.\.venv\Scripts\python scripts/build_assets.py
.\.venv\Scripts\pytest tests/test_assets.py -v
```
Expected: PASS (4 passed).

- [ ] **Step 5: Commit**

```bash
git add scripts/build_assets.py images/theme_ntp_background.png icons/icon128.png tests/test_assets.py
git commit -m "feat: add 4K NTP background and 128x128 icon generators"
```

---

### Task 4: Distribution Packager & `README.md`

**Files:**
- Create: `scripts/package.py`
- Create: `README.md`
- Test: `tests/test_package.py`

**Interfaces:**
- Produces in `scripts/package.py`: `build_zip(output_zip: Path) -> Path`

- [ ] **Step 1: Write failing packaging test**

Create `tests/test_package.py`:
```python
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
        "icons/icon128.png",
        "images/theme_frame.png",
        "images/theme_frame_inactive.png",
        "images/theme_toolbar.png",
        "images/theme_ntp_background.png",
    }
    assert names == expected
```

- [ ] **Step 2: Run test to verify it fails**

Run: `.\.venv\Scripts\pytest tests/test_package.py -v`
Expected: FAIL with `ModuleNotFoundError: No module named 'scripts.package'` (or `No module named 'scripts'`).

- [ ] **Step 3: Implement `scripts/package.py` and `README.md`**

Create `scripts/package.py`:
```python
"""Package runtime Chrome theme files into a distributable ZIP archive."""

from __future__ import annotations

import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
RUNTIME_FILES = (
    "manifest.json",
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
```

Create `README.md`:
```markdown
# Silent Night & Cozy Christmas — Chrome Theme

A 4K-ready Manifest V3 Google Chrome theme combining a snowy twilight-blue tab strip, a pine-green toolbar with a crimson ribbon trim, and a warm crimson-and-gold Christmas New Tab Page.

## Install in Chrome (Local / Unpacked)

1. Open `chrome://extensions/` in Google Chrome.
2. Enable **Developer mode** (top-right toggle).
3. Click **Load unpacked** and select this repository folder (`chrome-xmas-theme`).

## Development & Packaging

```powershell
# Regenerate PNG assets from source
.\.venv\Scripts\python scripts/build_assets.py

# Run all validation tests
.\.venv\Scripts\pytest -v

# Build Chrome Web Store ready ZIP in dist/chrome-xmas-theme.zip
.\.venv\Scripts\python scripts/package.py
```
```

- [ ] **Step 4: Run full test suite & package script**

Run:
```powershell
.\.venv\Scripts\pytest -v
.\.venv\Scripts\python scripts/package.py
```
Expected: All tests in `tests/test_manifest.py`, `tests/test_assets.py`, `tests/test_package.py` PASS, and `dist/chrome-xmas-theme.zip` is created.

- [ ] **Step 5: Commit**

```bash
git add scripts/package.py README.md tests/test_package.py
git commit -m "feat: add zip packager and installation README"
```
