"""Phase 0 PM-SB-174: hop nhat focus ve --st-focus + pill purple/gray theo token.

Presence guards:
- --st-shadow-glow lay tu --st-focus/--st-focus-width (fallback --st-accent).
- 4 he focus (main generic, light inputs, polish focus-visible/input, list filter)
  cung dung --st-focus + --st-shadow-glow; border navbar/options search theo token.
- Bo rgba vang cung; purple/gray dung color-mix 14% + ink token light/dark.
- hooks bump sanpra v88 / polish v7 / dark v19.
"""

import re
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
CSS_DIR = ROOT / "sanpra_uiv16" / "public" / "css"
MAIN = CSS_DIR / "sanpra_uiv16.css"
POLISH = CSS_DIR / "polish.css"
DARK = CSS_DIR / "dark_mode.css"
HOOKS = ROOT / "sanpra_uiv16" / "hooks.py"


def _block(css, selector_regex):
    m = re.search(selector_regex + r"[^{]*\{([^}]*)\}", css, re.S)
    assert m, f"khong tim thay block {selector_regex}"
    return m.group(1)


class ThemeP0FocusPillTest(unittest.TestCase):
    def setUp(self):
        self.main = MAIN.read_text(encoding="utf-8")
        self.polish = POLISH.read_text(encoding="utf-8")
        self.dark = DARK.read_text(encoding="utf-8")
        self.hooks = HOOKS.read_text(encoding="utf-8")

    def test_shadow_glow_dung_st_focus_va_width(self):
        m = re.search(r"--st-shadow-glow\s*:\s*([^;]+);", self.main)
        self.assertIsNotNone(m)
        value = m.group(1)
        self.assertIn("var(--st-focus-width, 3px)", value)
        self.assertIn("var(--st-focus, var(--st-accent))", value)

    def test_main_input_focus_dung_st_focus(self):
        blk = _block(self.main, r"\.form-control:focus,\s*input:focus,\s*textarea:focus,\s*select:focus")
        self.assertIn("border-color: var(--st-focus, var(--st-accent)) !important;", blk)
        self.assertIn("box-shadow: var(--st-shadow-glow) !important;", blk)

    def test_light_input_focus_dung_st_focus_va_glow(self):
        blk = _block(
            self.main,
            r'html:not\(\[data-theme="dark"\]\) \.form-control:focus,\s*'
            r'html:not\(\[data-theme="dark"\]\) input\[type="text"\]:focus',
        )
        self.assertIn("border-color: var(--st-focus, var(--st-accent)) !important;", blk)
        self.assertIn("box-shadow: var(--st-shadow-glow) !important;", blk)
        self.assertNotIn("color-mix", blk)

    def test_polish_focus_visible_dung_st_focus(self):
        blk = _block(self.polish, r":focus-visible")
        self.assertIn("var(--st-focus, var(--st-brand)) 35%", blk)
        self.assertIn("calc(2px + var(--st-focus-width, 3px))", blk)

    def test_polish_form_focus_dung_st_focus_va_glow(self):
        blk = _block(
            self.polish,
            r"input\.form-control:focus,\s*select\.form-control:focus,\s*"
            r"textarea\.form-control:focus,\s*\.input-with-feedback:focus",
        )
        self.assertIn("border-color: var(--st-focus, var(--st-brand)) !important;", blk)
        self.assertIn("box-shadow: var(--st-shadow-glow) !important;", blk)

    def test_polish_list_filter_focus_bo_rgba_vang(self):
        blk = _block(
            self.polish,
            r"html body \.layout-main-list \.page-form \.frappe-control \.form-control:focus",
        )
        self.assertIn("background: var(--st-card-bg, var(--edu-white)) !important;", blk)
        self.assertIn("border-color: var(--st-focus, var(--st-accent)) !important;", blk)
        self.assertIn("box-shadow: var(--st-shadow-glow) !important;", blk)
        self.assertNotIn("rgba(138, 100, 27", blk)
        self.assertNotIn("rgba(138, 100, 27", self.polish)

    def test_navbar_va_options_search_border_theo_token(self):
        nav = _block(self.main, r"\.navbar \.search-bar input:focus,\s*\.navbar \.global-search-input:focus")
        self.assertIn("border-color: var(--st-focus, var(--st-accent)) !important;", nav)
        self.assertIn("box-shadow: var(--st-shadow-glow) !important;", nav)
        opt = _block(self.main, r"#st-options-search:focus")
        self.assertIn("border-color: var(--st-focus, var(--st-accent));", opt)
        self.assertIn("box-shadow: var(--st-shadow-glow);", opt)

    def test_pill_purple_gray_color_mix_va_ink_token(self):
        self.assertIn(
            ".indicator-pill.purple { background: color-mix(in srgb, var(--sanpra-c-7c3aed) 14%, transparent) !important; color: var(--st-purple-ink) !important; }",
            self.main,
        )
        self.assertIn(
            ".indicator-pill.grey   { background: color-mix(in srgb, var(--sanpra-c-6b7280) 14%, transparent) !important; color: var(--st-gray-ink) !important; }",
            self.main,
        )
        self.assertNotIn("rgba(139,92,246", self.main)
        self.assertNotIn("rgba(107,114,128", self.main)

    def test_ink_token_purple_gray_light_dark(self):
        self.assertIn(
            "--st-purple-ink: color-mix(in srgb, var(--sanpra-c-7c3aed) 65%, black);",
            self.polish,
        )
        self.assertIn(
            "--st-gray-ink: color-mix(in srgb, var(--sanpra-c-4b5563) 65%, black);",
            self.polish,
        )
        self.assertIn(
            "--st-purple-ink: color-mix(in srgb, var(--sanpra-c-7c3aed) 60%, white);",
            self.dark,
        )
        self.assertIn(
            "--st-gray-ink: color-mix(in srgb, var(--sanpra-c-4b5563) 60%, white);",
            self.dark,
        )
        for ink in ("success", "error", "warning", "info"):
            self.assertIn(
                f"--st-{ink}-ink: color-mix(in srgb, var(--st-{ink}) 72%, white);",
                self.dark,
            )

    def test_login_khong_dung_shadow_glow(self):
        blk = _block(
            self.main,
            r"\.for-login \.page-card \.form-control:focus,\s*\.for-forgot \.page-card \.form-control:focus",
        )
        self.assertNotIn("--st-shadow-glow", blk)
        blk_dark = _block(
            self.main,
            r'html\[data-theme="dark"\] \.for-login \.page-card \.form-control:focus,\s*'
            r'html\[data-theme="dark"\] \.for-forgot \.page-card \.form-control:focus',
        )
        self.assertNotIn("--st-shadow-glow", blk_dark)

    def test_hooks_bump_versions(self):
        self.assertRegex(self.hooks, r"sanpra_uiv16\.css\?v=88\b")
        m = re.search(r"polish\.css\?v=(\d+)", self.hooks)
        self.assertIsNotNone(m)
        self.assertGreaterEqual(int(m.group(1)), 12)
        self.assertRegex(self.hooks, r"dark_mode\.css\?v=20\b")


if __name__ == "__main__":
    unittest.main()
