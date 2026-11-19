# Chrome Christmas Theme Design Spec

**Date:** 2026-11-19
**Status:** Approved for Spec Review
**Project:** `chrome-xmas-theme`

## 1. Overview & Goals

Create a pure Google Chrome browser theme (`manifest_version: 3`, `"theme"` key only, zero permissions required) that blends:
- **Silent Night & Snow** for the upper browser chrome (starry, snowy twilight-blue tab strip / window frame)
- **Classic & Warm Christmas** for the active toolbar and New Tab Page (pine-green toolbar with a crimson ribbon bottom trim, deep forest-green omnibox, and a cozy crimson-and-gold Christmas tree & gift scene on the New Tab Page)

The theme package must work out-of-the-box via Chrome's unpacked extension/theme loader (`chrome://extensions` -> "Load unpacked") and conform to Chrome Web Store packaging standards so it can optionally be published later.

## 2. Visual & Color Specification

### 2.1 Color Palette (`theme.colors`)

| Key | RGB | Hex Reference | Role |
|-----|-----|---------------|------|
| `frame` | `[12, 74, 110]` | `#0c4a6e` | Active window frame / tab strip fallback |
| `frame_inactive` | `[8, 47, 73]` | `#082f49` | Inactive window frame fallback |
| `toolbar` | `[20, 83, 45]` | `#14532d` | Active tab, toolbar, bookmarks bar |
| `tab_text` | `[254, 243, 199]` | `#fef3c7` | Active tab title text (warm cream-gold) |
| `tab_background_text` | `[186, 230, 253]` | `#bae6fd` | Inactive tab title text (frost ice blue) |
| `bookmark_text` | `[254, 243, 199]` | `#fef3c7` | Bookmarks bar text & icons |
| `omnibox_background` | `[5, 46, 22]` | `#052e16` | Address bar background (deep forest) |
| `omnibox_text` | `[220, 252, 231]` | `#dcfce7` | Address bar text (soft mint cream) |
| `ntp_background` | `[69, 10, 10]` | `#450a0a` | New Tab Page fallback background |
| `ntp_text` | `[254, 243, 199]` | `#fef3c7` | New Tab Page text |
| `ntp_link` | `[252, 211, 77]` | `#fcd34d` | New Tab Page links (warm gold) |
| `button_background` | `[20, 83, 45]` | `#14532d` | Toolbar action buttons |

### 2.2 Tints & Properties (`theme.tints`, `theme.properties`)

- `theme.tints.buttons`: `[0.12, 0.75, 0.85]` (warm golden tint on toolbar icons)
- `theme.properties.ntp_background_alignment`: `"center"`
- `theme.properties.ntp_background_repeat`: `"no-repeat"`

### 2.3 Image Assets (`theme.images` & `icons`)

All theme images MUST be saved as **PNG** (`.png`) for full Chrome compatibility and sized for **4K (3840×2160)** displays:

1. `images/theme_frame.png` (`1920x120`, horizontally seamless):
   - Vertical twilight-blue gradient (`#082f49` -> `#0c4a6e`).
   - Crisp falling snow dots and delicate 6-pointed snowflakes (`#e0f2fe` / `#ffffff`) with subtle twinkling stars wrapped modulo width (`1920px`) so tiling across a 4K (`3840px`) display has zero visible seams.
2. `images/theme_frame_inactive.png` (`1920x120`, horizontally seamless):
   - Slightly darker, muted twilight-blue (`#062336` -> `#082f49`) with softer snow particles to visually distinguish unfocused windows.
3. `images/theme_toolbar.png` (`256x120`, horizontally tileable):
   - Solid pine-green (`#14532d`) upper body with a crisp **3px crimson-red ribbon line (`#b91c1c`)** along the bottom edge (and subtle 1px `#991b1b` highlight) to deliver the classic "Red + Green" Christmas feel on every webpage.
4. `images/theme_ntp_background.png` (`3840x2160`, 4K PNG):
   - Derived from the approved **Motif 5 (`ntp_crimson_cozy`)** illustration: rich deep crimson and golden-bokeh center (uncluttered for search bar & shortcuts legibility), warmly lit Christmas tree & wrapped gifts on the right, glowing candle lantern on the bottom left, and slim outer edge framing.
   - Upscaled cleanly to **3840×2160 (4K)** with a smooth outer-edge vignette blending into `#450a0a` (`ntp_background`) so large 4K / ultrawide windows have no harsh borders.
5. `icons/icon128.png` (`128x128`, PNG):
   - Festive 128x128 theme icon (deep winter blue/crimson badge with stylized Christmas tree & golden star) for `manifest.json` `"icons": { "128": "icons/icon128.png" }`.

## 3. Architecture & Repository Structure

```text
chrome-xmas-theme/
├── manifest.json                 # Chrome Manifest V3 theme definition
├── icons/
│   └── icon128.png               # 128x128 theme icon
├── images/
│   ├── theme_frame.png           # Snowy twilight-blue active frame
│   ├── theme_frame_inactive.png  # Muted snowy inactive frame
│   ├── theme_toolbar.png         # Pine-green toolbar + crimson bottom ribbon
│   └── theme_ntp_background.png  # 3840x2160 (4K) Cozy Crimson Christmas NTP
├── assets_src/
│   └── ntp_crimson_cozy.jpg      # Source illustration for NTP conversion
├── scripts/
│   ├── build_assets.py           # Deterministic Pillow script to generate/convert PNGs
│   └── package.py                # Builds dist/chrome-xmas-theme.zip for distribution
├── tests/
│   └── test_theme.py             # Validates manifest.json, colors, PNG format & sizes
├── docs/
│   └── superpowers/specs/
│       └── 2026-11-19-chrome-xmas-theme-design.md
├── .gitignore
└── README.md                     # Installation & build instructions
```

## 4. Verification Strategy

1. **Automated Tests (`tests/test_theme.py` via `pytest` / `unittest`)**:
   - Verify `manifest.json` is valid JSON, `manifest_version == 3`, has `"theme"` and no `"permissions"` / `"background"`.
   - Verify every image path referenced in `manifest.json` (`theme.images.*` and `icons.128`) exists on disk, is a valid PNG (not JPEG), and matches expected dimensions (`1920x120`, `256x120`, `3840x2160`, `128x128`).
   - Verify all RGB arrays in `theme.colors` are 3-element integer lists in `0..255`.
   - Verify `theme_toolbar.png` bottom rows contain the crimson ribbon (`#b91c1c`) and upper rows are pine green (`#14532d`).
2. **Packaging Verification**:
   - Run `scripts/package.py` and verify `dist/chrome-xmas-theme.zip` contains `manifest.json`, `icons/`, and `images/` without dev scripts or tests.
3. **Manual Browser Verification**:
   - Load the project directory in Chrome (`chrome://extensions` -> Developer mode -> Load unpacked) and verify both a regular webpage and the New Tab Page.
