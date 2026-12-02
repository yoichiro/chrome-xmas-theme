# NTP Background Fit Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Make the whole Christmas tree and gifts visible on the New Tab Page of a 1920x1080 screen and on narrower screens.

**Architecture:** Chrome draws the NTP background at natural size without scaling. Shrink the generated image from 2304x1296 to 1664x936 and anchor it to the bottom-right corner instead of the center. No artwork changes.

**Tech Stack:** Python 3 + Pillow (`scripts/build_assets.py`), pytest, Chrome theme `manifest.json` (MV3).

**Spec:** `docs/superpowers/specs/2026-12-02-ntp-background-fit-design.md`

## Global Constraints

- Source artwork stays `assets_src/ntp_crimson_cozy.jpg`, unmodified.
- Edge fade stays: outer 5% blends into `(69, 10, 10)`.
- Only the NTP image, `ntp_background_alignment` and `version` change in the shipped theme.
- Code comments, commit messages (one line) in English.
- Work on branch `fix/ntp-background-fit`; never commit to `main`.
- Run Python via `.venv/Scripts/python.exe`, tests via `.venv/Scripts/pytest.exe`.

## Review Focus

- NTP viewport on a 1920x1080 screen at 100% scale (about 1920x900): star tip and gift bottoms both visible. Checked by hand in Task 2; no automated test can see Chrome's viewport.
- Window narrower than 1664 (1536x864, 1366x768): tree and gifts fully visible horizontally; only the left (lantern) side is cropped. Task 2.
- Window wider/taller than the image (2560x1440, 3440x1440): no hard image border on the left or top. Pinned by the corner-blend assertions in Task 1, confirmed by eye in Task 2.
- Short viewport (1536x864, about 690 high): top of tree cropped, gifts intact, search box and shortcuts not covered. Task 2.
- Customize Chrome button in the bottom-right corner stays readable over the gifts. Task 2.

---

### Task 1: Shrink the NTP image and anchor it bottom right

**Files:**
- Modify: `tests/test_assets.py` (`test_ntp_background_is_scaled_png_with_blended_edges`)
- Modify: `tests/test_manifest.py` (`test_manifest_exists_and_valid`)
- Modify: `scripts/build_assets.py` (`build_ntp_background`)
- Modify: `manifest.json`
- Regenerate: `images/theme_ntp_background.png`

**Interfaces:**
- Consumes: nothing.
- Produces: `images/theme_ntp_background.png` at `1664x936`; `manifest.json` with `ntp_background_alignment: "right bottom"` and `version: "1.0.1"`.

- [ ] **Step 1: Update the failing tests**

In `tests/test_assets.py`:

```python
assert img.size == (1664, 936)
...
for corner in ((0, 0), (1663, 0), (0, 935), (1663, 935)):
```

In `tests/test_manifest.py`:

```python
assert data.get("version") == "1.0.1"
...
expected_properties = {
    "ntp_background_alignment": "right bottom",
    "ntp_background_repeat": "no-repeat",
}
```

- [ ] **Step 2: Run tests to verify they fail**

Run: `.venv/Scripts/pytest.exe tests/test_assets.py tests/test_manifest.py -v`
Expected: FAIL on the size assertion (`(2304, 1296)`) and on the version / alignment assertions.

- [ ] **Step 3: Change the code**

- `scripts/build_assets.py` `build_ntp_background`: `target_size = (1664, 936)`; docstring becomes "Scale source artwork to 1664x936 PNG (fits a 1920x1080 screen's NTP viewport when anchored bottom right) and blend outer edges into #450a0a."
- `manifest.json`: `"version": "1.0.1"`, `"ntp_background_alignment": "right bottom"`.

- [ ] **Step 4: Regenerate the image**

Run: `.venv/Scripts/python.exe scripts/build_assets.py`
Expected: `git status` shows only `images/theme_ntp_background.png` changed among images (frame, toolbar and icon are deterministic).

- [ ] **Step 5: Run the full test suite**

Run: `.venv/Scripts/pytest.exe -v`
Expected: all PASS.

- [ ] **Step 6: Commit**

```bash
git add tests/test_assets.py tests/test_manifest.py scripts/build_assets.py manifest.json images/theme_ntp_background.png
git commit -m "fix: shrink NTP background and anchor it bottom right so the tree fits 1920x1080"
```

### Task 2: Verify in Chrome and package

**Files:**
- Possibly modify (only if tuning is needed): `scripts/build_assets.py`, `tests/test_assets.py`, `images/theme_ntp_background.png`
- Build: `dist/chrome-xmas-theme.zip` (git-ignored)

**Interfaces:**
- Consumes: Task 1 outputs.
- Produces: a verified theme and a zip ready for the Chrome Web Store.

- [ ] **Step 1: Load the theme in Chrome**

`chrome://extensions` -> Developer mode -> Load unpacked -> repository folder (or Reload if already loaded). Display scale 100%.

- [ ] **Step 2: Check three window sizes on a new tab**

At 1920x1080 (maximized), 1536x864 and 2560x1440 (or the largest available), confirm each Review Focus line. Record the actual viewport height at 1920x1080 (`window.innerHeight` in DevTools on any page).

- [ ] **Step 3: Tune the size only if the star or gifts are cropped at 1920x1080**

Pick a height at or below the recorded viewport height plus 30, keep 16:9, stay within 1600x900 to 1664x936. Update `target_size` and the test's size and corner coordinates together, regenerate, rerun `.venv/Scripts/pytest.exe -v`, and commit with `fix: tune NTP background size to measured viewport`.

- [ ] **Step 4: Build the zip**

Run: `.venv/Scripts/python.exe scripts/package.py`
Expected: `dist/chrome-xmas-theme.zip` exists and `tests/test_package.py` passes.

`store_assets/` needs no regeneration: `scripts/build_store_assets.py` reads the source JPG, not the theme PNG.

---

## Revision 2 (2026-12-02): extended background

Implements "Revision 2" of the spec. Tasks 1 and 2 above are done; this task replaces the image they produced.

### Task 3: Paint the background on around the artwork

**Files:**
- Modify: `tests/test_assets.py`, `scripts/build_assets.py`
- Create: `pytest.ini` (`pythonpath = .` so tests can import `scripts.build_assets`; also makes bare `pytest` work)
- Regenerate: `images/theme_ntp_background.png`
- Modify: `docs/chrome-web-store-listing.md` (wording)

**Interfaces:**
- Consumes: `manifest.json` from Task 1 (`ntp_background_alignment: "right bottom"`, `version: "1.0.1"`), unchanged.
- Produces: `build_ntp_background(source_path: Path, output_path: Path) -> None` writing a `3440x1440` PNG with the `1664x936` artwork in the bottom-right corner.

- [x] **Step 1: Write the failing tests** in `tests/test_assets.py`
  - `test_ntp_background_is_large_canvas_png`: size `(3440, 1440)`, PNG.
  - `test_ntp_artwork_sits_unscaled_in_bottom_right_corner`: the canvas region at the artwork's inner box `(300, 60, 1574, 886)` equals `ImageOps.fit(source, (1664, 936), LANCZOS)` exactly.
  - `test_ntp_background_has_no_visible_seam_around_artwork`: median red step across the left and top seams is at most 3.
  - `test_ntp_extension_has_bright_area_that_fades_out_smoothly`: extension is at least 20 red levels brighter around `(ox - 720, oy + 400)` than at the seam, and the brightness added over the artwork between x = 100 and 260 never steps by more than 2 and ends at 0.
  - `test_ntp_background_matches_build_script_output`: rebuilding into `tmp_path` reproduces the committed PNG pixel for pixel.
  - Keep `test_ntp_background_outer_border_blends_into_fallback_color`.
- [x] **Step 2: Run** `.venv/Scripts/pytest.exe` — the first four fail.
- [x] **Step 3: Implement** `build_ntp_background` in `scripts/build_assets.py` as small helpers: clean artwork, extended background, glows, decorations (drawn at 2x and scaled down), edge fade. Constants at the top of the section.
- [x] **Step 4: Regenerate** with `.venv/Scripts/python.exe scripts/build_assets.py` and run the suite — all pass.
- [x] **Step 5: Verify in Chrome** at the seven viewport sizes used for the comparison screenshots; build the zip with `scripts/package.py`.
- [x] **Step 6: Commit.**
