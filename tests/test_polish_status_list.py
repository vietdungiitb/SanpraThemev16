"""Polish status pill + list view refinement (2026-12-29).

Hoc tu trang Lich trong giao vien: pill tuong phan cao hon bang ink token
derive tu semantic, focus ring accent cho btn-primary. Khong hex moi.
"""

import importlib.util
import sys
import types
from pathlib import Path
import re
import unittest

ROOT = Path(__file__).resolve().parents[1]
POLISH = ROOT / "sanpra_uiv16" / "public" / "css" / "polish.css"
HOOKS = ROOT / "sanpra_uiv16" / "hooks.py"
DARK = ROOT / "sanpra_uiv16" / "public" / "css" / "dark_mode.css"
ENGINE_PATH = ROOT / "sanpra_uiv16" / "theme_engine.py"


def _load_engine():
    previous = sys.modules.get("frappe")
    sys.modules["frappe"] = types.ModuleType("frappe")
    try:
        spec = importlib.util.spec_from_file_location("theme_engine_status_list", ENGINE_PATH)
        module = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(module)
        return module
    finally:
        if previous is None:
            sys.modules.pop("frappe", None)
        else:
            sys.modules["frappe"] = previous


class PolishStatusListTest(unittest.TestCase):
    def _css(self):
        return POLISH.read_text(encoding="utf-8")

    def _hooks(self):
        return HOOKS.read_text(encoding="utf-8")

    def _dark(self):
        return DARK.read_text(encoding="utf-8")

    def test_section_marker(self):
        css = self._css()
        self.assertIn("STATUS & LIST REFINEMENT", css)

    def test_status_ink_token(self):
        css = self._css()
        self.assertIn("--st-success-ink", css)

    def test_btn_primary_focus_visible(self):
        css = self._css()
        self.assertIn(".btn-primary:focus-visible", css)

    def test_hooks_polish_v6(self):
        hooks = self._hooks()
        m = re.search(r"polish\.css\?v=(\d+)", hooks)
        self.assertIsNotNone(m)
        self.assertGreaterEqual(int(m.group(1)), 12)

    def test_hooks_polish_before_dark_mode(self):
        hooks = self._hooks()
        m = re.search(r"polish\.css\?v=\d+", hooks)
        self.assertIsNotNone(m)
        self.assertLess(m.start(), hooks.index("dark_mode.css"))

    def test_theme_engine_pill_uses_ink_and_16(self):
        engine = _load_engine()
        css = engine.render_css(engine.DEFAULT_CONFIG)
        self.assertIn("var(--st-success-ink)", css)
        self.assertIn("16%,transparent", css)

    def test_dark_mode_defines_ink_with_white(self):
        dark = self._dark()
        self.assertIn("--st-success-ink: color-mix(in srgb, var(--st-success) 72%, white)", dark)
        self.assertIn("--st-error-ink: color-mix(in srgb, var(--st-error) 72%, white)", dark)


if __name__ == "__main__":
    unittest.main()