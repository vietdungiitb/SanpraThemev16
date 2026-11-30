"""Guard: trên smart-home phải giữ subrail + dùng shell compact smart_edu_tong_quan."""

import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
JS = ROOT / "sanpra_uiv16" / "public" / "js" / "sanpra_uiv16_v2.js"
HOOKS = ROOT / "sanpra_uiv16" / "hooks.py"


class OverviewShellFixTest(unittest.TestCase):
    def test_route_fix_file_exists(self):
        self.assertTrue(JS.is_file())
        src = JS.read_text(encoding="utf-8")
        self.assertIn("smart-home", src)
        self.assertIn("smart_edu_tong_quan", src)
        self.assertIn('var activeApp = onSmartHome ? "smart_edu_core"', src)

    def test_hook_loads_new_path(self):
        self.assertIn("sanpra_uiv16_v2.js?v=1", HOOKS.read_text(encoding="utf-8"))


if __name__ == "__main__":
    unittest.main()
