"""P1 (Desk mobile refactor) — theme mobile dung chung cho moi trang Desk.

Test tinh tren file nguon, khong can site: khoa cac bat bien P1 sau khi sua.
Chay: python -m pytest tests/test_mobile_desk_p1_refactor.py -q
"""

from pathlib import Path
import re
import unittest

ROOT = Path(__file__).resolve().parents[1]
POLISH = ROOT / "sanpra_uiv16" / "public" / "css" / "polish.css"
HOOKS = ROOT / "sanpra_uiv16" / "hooks.py"


class MobileDeskP1RefactorTest(unittest.TestCase):
    def test_muc31_co_cac_rule_chinh(self):
        css = POLISH.read_text(encoding="utf-8")
        self.assertIn("DESK-MOBILE-REFRACTOR-20270101", css)
        self.assertIn("#st-top-toolbar", css)
        self.assertIn("overflow-x: auto", css)
        self.assertIn(".standard-filter-section", css)
        self.assertIn(".fc-event", css)
        self.assertIn("white-space: normal", css)

    def test_nut_trang_va_input_dung_chuan_cham(self):
        css = POLISH.read_text(encoding="utf-8")
        self.assertIn(".es-button.primary-action", css)
        self.assertIn("min-height: 44px !important", css)
        self.assertIn("font-size: 16px !important", css)

    def test_hooks_bump_polish_it_nhat_v15(self):
        hooks = HOOKS.read_text(encoding="utf-8")
        m = re.search(r"polish\.css\?v=(\d+)", hooks)
        self.assertIsNotNone(m)
        self.assertGreaterEqual(int(m.group(1)), 15)

    def test_vong3_filter_scroll_va_pills(self):
        # Page-form list cuon ngang (truong filter vuot toi duoc); hang chua
        # .es-tab-buttons wrap de nut chuyen view khong bi cat mep.
        css = POLISH.read_text(encoding="utf-8")
        self.assertIn(".page-form.list-page-form", css)
        self.assertIn(":has(> .es-tab-buttons)", css)

    def test_vong2_cascade_va_calendar_scroll(self):
        # Filter phai dung selector dac hieu cao (thang rule nowrap cu trong
        # chinh polish.css); calendar thang cuon ngang 700px; nut view wrap.
        css = POLISH.read_text(encoding="utf-8")
        self.assertIn(".layout-main-list .page-form .standard-filter-section", css)
        self.assertIn(".filter-section { flex-wrap: wrap", css)
        self.assertIn(".fc-view-harness", css)
        self.assertIn("min-width: 700px !important", css)
        self.assertIn(".es-tab-buttons", css)
        self.assertIn(".es-button.ellipsis", css)
        self.assertIn(".es-button.primary-action-menu", css)
        self.assertIn("min-width: 120px !important", css)


if __name__ == "__main__":
    unittest.main()
