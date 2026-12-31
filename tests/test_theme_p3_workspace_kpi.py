"""Phase 3 PM-SB-174: workspace KPI nhip label -> so -> meta (chi polish.css).

Presence guards (fail-before, plan docs/PLAN_THEME_P3_20261229.md muc 2):
- Section PHASE 3 cuoi polish.css.
- Nhan: selector head da do tu base_widget.js container (widget-head >
  widget-label > widget-title; set_title ghi vao .widget-title) -> muted/600.
- So: 1.75rem/700/tabular + guard tran min-width:0/overflow-wrap:anywhere
  trong cung rule voi font-size (B3-B). Khong dat color (giu inline core).
- Stats green/red/grey theo ink token --st-*.
- Trang Number Card doc lap: chi tabular cho .count/.number (khong doi
  2rem/700/accent o sanpra_uiv16.css).
- Hover scoped #editorjs.desk-page transform:none (tat translateY gay nhay).
- Section khong height/align-items/translateY/var(--edu-, khong hex moi.
- hooks bump polish.css?v=12 (P0 desk sheet).
"""

import re
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
POLISH = ROOT / "sanpra_uiv16" / "public" / "css" / "polish.css"
HOOKS = ROOT / "sanpra_uiv16" / "hooks.py"

P3_MARKER = "PHASE 3 — WORKSPACE KPI RHYTHM"
HEAD_SEL = "#editorjs.desk-page .widget.number-widget-box .widget-head .widget-title"
NUMBER_SEL = "#editorjs.desk-page .widget.number-widget-box .widget-content .number"
HOVER_SEL = "#editorjs.desk-page .widget.number-widget-box:hover"


class ThemeP3WorkspaceKpiTest(unittest.TestCase):
    def setUp(self):
        self.polish = POLISH.read_text(encoding="utf-8")
        self.hooks = HOOKS.read_text(encoding="utf-8")
        self.assertIn(P3_MARKER, self.polish)
        self.p3 = self.polish[self.polish.index(P3_MARKER):]
        self.p3_nc = re.sub(r"/\*.*?\*/", "", self.p3, flags=re.S)

    def _block(self, selector):
        m = re.search(re.escape(selector) + r"[^{]*\{([^}]*)\}", self.p3, re.S)
        self.assertIsNotNone(m, f"khong tim thay block {selector}")
        return m.group(1)

    def test_head_label_muted_600_letter_spacing(self):
        blk = self._block(HEAD_SEL)
        self.assertIn("color: var(--st-text-muted);", blk)
        self.assertIn("font-size: 0.8125rem;", blk)
        self.assertIn("font-weight: 600;", blk)
        self.assertIn("letter-spacing: 0.04em;", blk)

    def test_number_175rem_700_tabular_keo_guard_tran(self):
        blk = self._block(NUMBER_SEL)
        self.assertIn("font-size: 1.75rem;", blk)
        self.assertIn("font-weight: 700;", blk)
        self.assertIn("line-height: 1.15;", blk)
        self.assertIn("font-variant-numeric: tabular-nums;", blk)
        self.assertIn("min-width: 0;", blk)
        self.assertIn("overflow-wrap: anywhere;", blk)
        self.assertNotIn("color:", blk)

    def test_stats_theo_ink_tokens(self):
        self.assertIn(
            "color: var(--st-success-ink);",
            self._block(".widget.number-widget-box .green-stat"),
        )
        self.assertIn(
            "color: var(--st-error-ink);",
            self._block(".widget.number-widget-box .red-stat"),
        )
        self.assertIn(
            "color: var(--st-text-muted);",
            self._block(".widget.number-widget-box .grey-stat"),
        )

    def test_number_card_doc_lap_chi_tabular(self):
        blk = self._block(".number-card .number-card-body .count")
        self.assertIn("font-variant-numeric: tabular-nums;", blk)
        self.assertIn(".number-card .number-card-body .number", self.p3)
        self.assertNotIn("2rem", self.p3_nc)

    def test_hover_transform_none_scoped_editorjs(self):
        blk = self._block(HOVER_SEL)
        self.assertIn("transform: none;", blk)

    def test_p3_khong_layout_height_align_translate_edu_hex(self):
        self.assertIsNone(re.search(r"(?<![\w-])height\s*:", self.p3_nc))
        self.assertNotIn("align-items", self.p3_nc)
        self.assertNotIn("translateY", self.p3_nc)
        self.assertNotIn("var(--edu-", self.p3_nc)
        self.assertIsNone(re.search(r"#[0-9a-fA-F]{3,8}\b", self.p3_nc))

    def test_hooks_polish_v12(self):
        # Parse thay vi ghim chuoi ?v=<so>" (guard test_test_files_utf8).
        m = re.search(r"polish\.css\?v=(\d+)", self.hooks)
        self.assertIsNotNone(m)
        self.assertGreaterEqual(int(m.group(1)), 12)
        self.assertLess(m.start(), self.hooks.index("dark_mode.css"))


if __name__ == "__main__":
    unittest.main()
