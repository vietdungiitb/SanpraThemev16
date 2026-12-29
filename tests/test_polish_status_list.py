"""Polish status pill + list view refinement (2026-12-29).

Hoc tu trang Lich trong giao vien: pill tuong phan cao hon bang ink token
derive tu semantic, focus ring accent cho btn-primary. Khong hex moi.
"""

from pathlib import Path
import unittest

ROOT = Path(__file__).resolve().parents[1]
POLISH = ROOT / "sanpra_uiv16" / "public" / "css" / "polish.css"
HOOKS = ROOT / "sanpra_uiv16" / "hooks.py"


class PolishStatusListTest(unittest.TestCase):
    def _css(self):
        return POLISH.read_text(encoding="utf-8")

    def _hooks(self):
        return HOOKS.read_text(encoding="utf-8")

    def test_section_marker(self):
        css = self._css()
        self.assertIn("STATUS & LIST REFINEMENT", css)

    def test_status_ink_token(self):
        css = self._css()
        self.assertIn("--st-success-ink", css)

    def test_btn_primary_focus_visible(self):
        css = self._css()
        self.assertIn(".btn-primary:focus-visible", css)

    def test_hooks_polish_v5(self):
        hooks = self._hooks()
        self.assertIn("polish.css?v=5", hooks)


if __name__ == "__main__":
    unittest.main()