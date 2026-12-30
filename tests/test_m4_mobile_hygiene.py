"""M4 (PM-SB-175) — Desk mobile hygiene + /login white-label (fork noi bo).

Test tĩnh trên file nguồn, không cần site: khoá các bất biến sau khi sửa.
Chạy: python -m pytest tests/test_m4_mobile_hygiene.py -q
"""

from pathlib import Path
import unittest

ROOT = Path(__file__).resolve().parents[1]
PUBLIC = ROOT / "sanpra_uiv16" / "public"
POLISH = PUBLIC / "css" / "polish.css"
LOGIN_CSS = PUBLIC / "css" / "login.css"
HOOKS = ROOT / "sanpra_uiv16" / "hooks.py"
THEME_ENGINE = ROOT / "sanpra_uiv16" / "theme_engine.py"
LOGIN_CONFIG = ROOT / "sanpra_uiv16" / "login_config.py"


class MobileHygieneTest(unittest.TestCase):
    def test_polish_co_media_mobile_chuan(self):
        css = POLISH.read_text(encoding="utf-8")
        self.assertIn("@media (max-width: 767.98px)", css)
        self.assertIn("@media (max-width: 479.98px)", css)
        self.assertIn("M4-MOBILE-HYGIENE", css)

    def test_filter_bar_wrap_tren_mobile(self):
        css = POLISH.read_text(encoding="utf-8")
        self.assertIn(".layout-main-list .page-form { flex-wrap: wrap", css)

    def test_login_khong_con_powered_by_sanpra(self):
        css = LOGIN_CSS.read_text(encoding="utf-8")
        self.assertNotIn('content: "Powered by Sanpra"', css)

    def test_hide_powered_mac_dinh_bat(self):
        self.assertIn('"hide_powered": True', THEME_ENGINE.read_text(encoding="utf-8"))

    def test_login_early_return_co_hide_powered_va_copy(self):
        src = LOGIN_CONFIG.read_text(encoding="utf-8")
        early = [line for line in src.splitlines() if "enabled=False" in line]
        self.assertTrue(early, "khong tim thay early-return khi designer tat")
        joined = " ".join(early)
        self.assertIn("hide_powered=True", joined)
        self.assertIn("card_heading", joined)

    def test_hooks_bump_cache_buster(self):
        # Khong ghim cung so ?v= (guard test_test_files_utf8): chi khoa dai so.
        hooks = HOOKS.read_text(encoding="utf-8")
        self.assertRegex(hooks, r"login\.css\?v=1[6-9]")
        self.assertRegex(hooks, r"polish\.css\?v=1[1-9]")

    def test_login_copy_mac_dinh_tieng_viet(self):
        # M4b: heading/description mac dinh phai la tieng Viet (trang login
        # khach chua dang nhap khong co duoc dich qua).
        src = THEME_ENGINE.read_text(encoding="utf-8")
        self.assertIn('"login_heading": "Chào mừng bạn trở lại"', src)
        self.assertIn('"login_description": "Đăng nhập vào tài khoản Edusuccess của bạn để tiếp tục."', src)

    def test_login_label_tuong_phan_aa(self):
        # M4b: ghi de mau nhan core #7c7c7c (4.17:1, axe serious) bang #4b5563.
        css = LOGIN_CSS.read_text(encoding="utf-8")
        self.assertIn('html:not([data-theme="dark"]) .for-login label', css)
        self.assertIn('html:not([data-theme="dark"]) .for-signup label', css)
        self.assertIn("var(--sanpra-c-4b5563)", css)
        self.assertNotIn("color: #4b5563", css)


if __name__ == "__main__":
    unittest.main()
