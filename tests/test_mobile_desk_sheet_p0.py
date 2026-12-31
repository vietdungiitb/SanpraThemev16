"""P0 (Desk mobile sheet) — sheet workspace phai doc duoc tren dien thoai.

Test tinh tren file nguon, khong can site: khoa cac bat bien P0 sau khi sua.
Chay: python -m pytest tests/test_mobile_desk_sheet_p0.py -q
"""

import re
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
POLISH = ROOT / "sanpra_uiv16" / "public" / "css" / "polish.css"
HOOKS = ROOT / "sanpra_uiv16" / "hooks.py"


class MobileDeskSheetP0Test(unittest.TestCase):
    def test_muc30_co_override_sheet_sidebar(self):
        css = POLISH.read_text(encoding="utf-8")
        self.assertIn("DESK-MOBILE-SHEET-20261231", css)
        self.assertIn(".desk-mobile-sheet .desk-mobile-sheet-sidebar", css)
        self.assertIn("min(300px, 88vw)", css)

    def test_label_hien_day_du_trong_sheet(self):
        css = POLISH.read_text(encoding="utf-8")
        self.assertIn(".desk-mobile-sheet .sidebar-item-label", css)
        self.assertIn("max-width: none !important", css)
        self.assertIn("opacity: 1 !important", css)

    def test_nut_toolbar_toi_thieu_44px(self):
        css = POLISH.read_text(encoding="utf-8")
        self.assertIn("#st-top-toolbar button", css)
        self.assertIn("min-width: 44px !important", css)
        self.assertIn("min-height: 44px !important", css)

    def test_sheet_neo_duoi_breadcrumb(self):
        css = POLISH.read_text(encoding="utf-8")
        self.assertIn(".es-bottom-sheet:has(.desk-mobile-sheet-sidebar)", css)

    def test_hooks_bump_polish_cache_buster(self):
        hooks = HOOKS.read_text(encoding="utf-8")
        m = re.search(r"polish\.css\?v=(\d+)", hooks)
        self.assertIsNotNone(m)
        self.assertGreaterEqual(int(m.group(1)), 12)


if __name__ == "__main__":
    unittest.main()
