"""Guard cache-buster cho CSS Smart Home sau khi đổi layout ưu tiên.

Không tăng `?v=` ⇒ browser phục vụ CSS cũ ⇒ header `st-sh-priority-header`
rơi vào 1 cột, 4 KPI bị đẩy xuống hàng khác (ảnh UAT 29/11/2026).
"""

import unittest
from pathlib import Path

HOOKS = Path(__file__).resolve().parents[1] / "sanpra_uiv16" / "hooks.py"


class SmartHomeCssCacheTest(unittest.TestCase):
    def test_smart_home_css_version_is_bumped(self):
        src = HOOKS.read_text(encoding="utf-8")
        self.assertIn("/assets/sanpra_uiv16/css/smart_home.css?v=17", src)
        self.assertNotIn("/assets/sanpra_uiv16/css/smart_home.css?v=16", src)


if __name__ == "__main__":
    unittest.main()
