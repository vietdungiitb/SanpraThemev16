"""Phase 1 PM-SB-174: list selected/focus row + .st-filter-chip token-only.

Presence guards (fail-before):
- Section PHASE 1 trong polish.css.
- Nen chon tinh khop theme_engine.py:1205 (var(--st-row-selected, ...)).
- Chon checkbox list view chuan: .list-row-container:has(.list-row-checkbox:checked)
  + selector con .list-row de nen chon khong bi nen hang che khi hover.
- Focus ban phim container: chi box-shadow inset --st-focus, khong outline/focus-within.
- .st-filter-chip + .active token-only (khong hex literal, khong var(--edu-)).
- hooks bump polish.css?v=12.
"""

import re
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
POLISH = ROOT / "sanpra_uiv16" / "public" / "css" / "polish.css"
HOOKS = ROOT / "sanpra_uiv16" / "hooks.py"

P1_MARKER = "PHASE 1 — LIST SELECTED/FOCUS + FILTER CHIP"
SELECTED_BG = (
    "var(--st-row-selected, color-mix(in srgb, var(--st-accent) 12%, transparent)) !important;"
)


class ThemeP1ListChipTest(unittest.TestCase):
    def setUp(self):
        self.polish = POLISH.read_text(encoding="utf-8")
        self.hooks = HOOKS.read_text(encoding="utf-8")
        self.assertIn(P1_MARKER, self.polish)
        self.p1 = self.polish[self.polish.index(P1_MARKER):]
        self.p1_nc = re.sub(r"/\*.*?\*/", "", self.p1, flags=re.S)

    def _block(self, selector):
        m = re.search(re.escape(selector) + r"[^{]*\{([^}]*)\}", self.p1, re.S)
        self.assertIsNotNone(m, f"khong tim thay block {selector}")
        return m.group(1)

    def test_selected_tinh_fallback_khop_engine(self):
        self.assertRegex(
            self.p1_nc,
            r"\.list-row\.list-row--selected,\s*\.dt-row--highlight,\s*\.grid-row\.selected\s*\{",
        )
        blk = self._block(".list-row.list-row--selected")
        self.assertIn("background-color: " + SELECTED_BG, blk)

    def test_selected_checkbox_container_va_selector_con(self):
        blk = self._block(".list-row-container:has(.list-row-checkbox:checked)")
        self.assertIn("background-color: " + SELECTED_BG, blk)
        self.assertIn(".list-row-container:has(.list-row-checkbox:checked) .list-row", self.p1)

    def test_container_focus_visible_box_shadow_inset(self):
        blk = self._block(".list-row-container:focus-visible")
        self.assertIn(
            "box-shadow: inset 0 0 0 var(--st-focus-width, 3px) "
            "color-mix(in srgb, var(--st-focus, var(--st-accent)) 42%, transparent);",
            blk,
        )
        self.assertNotIn("outline", blk)

    def test_khong_focus_within_inset_trong_p1(self):
        self.assertNotIn(":focus-within", self.p1_nc)

    def test_filter_chip_token_only(self):
        blk = self._block(".st-filter-chip")
        self.assertIn("border-radius: var(--st-radius-pill);", blk)
        self.assertIn("border: 1px solid var(--st-border);", blk)
        self.assertIn("background: var(--st-card-bg);", blk)
        self.assertIn("color: var(--st-text);", blk)

    def test_filter_chip_active_token_only(self):
        blk = self._block(".st-filter-chip.active")
        self.assertIn("background: var(--st-accent);", blk)
        self.assertIn("color: var(--st-btn-primary-text, var(--sanpra-c-fff));", blk)

    def test_filter_chip_hover_focus_dung_st_focus(self):
        hover = self._block(".st-filter-chip:hover")
        self.assertIn("--st-focus", hover)
        focus = self._block(".st-filter-chip:focus-visible")
        self.assertIn("box-shadow:", focus)
        self.assertIn("var(--st-focus, var(--st-accent))", focus)

    def test_p1_khong_hex_moi_va_khong_edu_var(self):
        self.assertNotIn("var(--edu-", self.p1_nc)
        self.assertNotIn("--edu-", self.p1_nc)
        self.assertIsNone(re.search(r"#[0-9a-fA-F]{3,8}\b", self.p1_nc))

    def test_hooks_polish_v8(self):
        m = re.search(r"polish\.css\?v=(\d+)", self.hooks)
        self.assertIsNotNone(m)
        self.assertGreaterEqual(int(m.group(1)), 12)
        self.assertLess(m.start(), self.hooks.index("dark_mode.css"))


if __name__ == "__main__":
    unittest.main()
