"""Guard cho nhóm 'Ưu tiên hôm nay' trên Smart Home (slice 2026-11-29).

Vì sao cần: server đã trả `profile.priority`, nhưng nếu theme không render
thành một nhóm riêng thì người dùng không thấy khác biệt gì giữa v1 và v2.
"""

import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
JS = ROOT / "sanpra_uiv16" / "sanpra_ui_v16" / "page" / "smart_home" / "smart_home.js"
CSS = ROOT / "sanpra_uiv16" / "public" / "css" / "smart_home.css"


class SmartHomePriorityTest(unittest.TestCase):
    def test_js_renders_priority_group_header(self):
        src = JS.read_text(encoding="utf-8")
        self.assertIn("st-sh-priority-header", src)
        self.assertIn("Ưu tiên hôm nay", src)

    def test_js_deduplicates_priority_kpis(self):
        # KPI đã hiện trong nhóm ưu tiên thì không được render lại ở hàng thường.
        src = JS.read_text(encoding="utf-8")
        self.assertIn("priorityIds", src)
        self.assertIn("priorityIds.indexOf", src)

    def test_css_styles_priority_header(self):
        css = CSS.read_text(encoding="utf-8")
        self.assertIn(".st-sh-priority-header", css)


if __name__ == "__main__":
    unittest.main()
