"""Guard: icon "Tổng quan" phải đi tới route smart-home KHÔNG có shell prefix.

Frappe get_route tự thêm `/desk/smart_edu_core/...` ⇒ shell smart_edu_core
(cây 44 item) vẫn thắng, subbar không đổi dù Dock đã trỏ URL.
"""

import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
JS = ROOT / "sanpra_uiv16" / "public" / "js" / "sanpra_uiv16.js"
HOOKS = ROOT / "sanpra_uiv16" / "hooks.py"


class OverviewRailRouteTest(unittest.TestCase):
    def test_overview_entry_uses_plain_smart_home_route(self):
        src = JS.read_text(encoding="utf-8")
        self.assertIn('frappe.set_route(["smart-home"])', src)
        self.assertIn('entry.label === "Tổng quan"', src)
        self.assertIn('entry.url === "/desk/smart-home"', src)

    def test_js_cache_buster_bumped(self):
        src = HOOKS.read_text(encoding="utf-8")
        self.assertIn("sanpra_uiv16.js?v=81", src)
        self.assertNotIn("sanpra_uiv16.js?v=80", src)


if __name__ == "__main__":
    unittest.main()
