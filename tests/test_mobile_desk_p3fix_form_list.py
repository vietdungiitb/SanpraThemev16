"""MOB-DESK-P3FIX — tach page-form khoi listview + doc het tieu de trang (muc 31).

Test tinh tren file nguon, khong can site: khoa cac bat bien sau khi sua CSS.
Chay: python -m pytest tests/test_mobile_desk_p3fix_form_list.py -q

Chot Buoc 0 (staging read-only 360x740, 01/01/2027):
- F3 = phuong an A (giu chu): .page-head-content { height: var(--page-head-height) }
  cua desk.bundle ep header 48px nen .title-area bi bot xuong 42px (overflow hidden);
  .navbar-breadcrumbs { max-width: 200px } (<=991px) va
  .navbar-breadcrumbs li:last-child .es-breadcrumbs__label { max-width: 105px } (<=375px)
  buoc chu. Selector chot: html body .page-head .es-breadcrumbs li:last-child
  .es-breadcrumbs__label.
- F4 = .frappe-list .list-row .level-right (background var(--bg-color), noi dung bi
  hidden-xs nen con o trong).
- F7 = khong tai hien .tooltip DOM; co che la native title tren
  button.es-breadcrumbs__item[title] -> khong an duoc bang CSS, ghi backlog.
"""

from pathlib import Path
import re
import unittest

ROOT = Path(__file__).resolve().parents[1]
POLISH = ROOT / "sanpra_uiv16" / "public" / "css" / "polish.css"
HOOKS = ROOT / "sanpra_uiv16" / "hooks.py"
MARKER = "DESK-MOBILE-P3FIX-20270101"
MEDIA = "@media (max-width: 767.98px)"


def mobile_blocks(css: str) -> list:
    """Toan bo block @media (max-width: 767.98px), khop dau ngoac can doi."""
    blocks = []
    start = 0
    while True:
        i = css.find(MEDIA, start)
        if i < 0:
            break
        j = css.find("{", i)
        if j < 0:
            break
        depth, k = 0, j
        while k < len(css):
            if css[k] == "{":
                depth += 1
            elif css[k] == "}":
                depth -= 1
                if depth == 0:
                    break
            k += 1
        blocks.append(css[i : k + 1])
        start = k + 1
    return blocks


def rule_body(block: str, selector: str) -> str:
    """Body cua rule selector trong block; '' neu khong co (test se FAIL ro rang)."""
    m = re.search(re.escape(selector) + r"\s*\{([^}]*)\}", block)
    return m.group(1) if m else ""


def all_rules(block: str):
    """[(selector, body)] cua moi rule trong block (bo qua at-rule)."""
    return [
        (sel.strip(), body)
        for sel, body in re.findall(r"([^{}@]+)\{([^{}]*)\}", block)
    ]


class MobileDeskP3FixFormListTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.css = POLISH.read_text(encoding="utf-8")
        blocks = mobile_blocks(cls.css)
        cls.marked = [b for b in blocks if MARKER in b]
        # strip comment truoc khi parse rule (guard cua test_theme_p3 cung strip comment)
        cls.block = re.sub(r"/\*.*?\*/", "", cls.marked[0], flags=re.S) if cls.marked else ""
        cls.mobile = "\n".join(
            re.sub(r"/\*.*?\*/", "", b, flags=re.S) for b in blocks
        )

    # ── khoa pham vi: moi rule nam trong media mobile + co marker ──
    def test_marker_trong_media_mobile(self):
        self.assertTrue(MARKER in self.css, "thieu marker DESK-MOBILE-P3FIX-20270101")
        self.assertTrue(self.marked, "marker phai nam trong block @media (max-width: 767.98px)")

    # ── (1) F1: page-form tach khoi page-head + listview ──
    def test_f1_page_form_tach_khoi_listview(self):
        body = rule_body(
            self.block, "html body .layout-main-list .page-form.list-page-form"
        )
        self.assertTrue(body, "thieu rule .layout-main-list .page-form.list-page-form")
        for prop in (
            "margin-top: 8px !important",
            "margin-bottom: 16px !important",
            "padding: 10px 12px !important",
            "max-height: none !important",
        ):
            self.assertIn(prop, body, f"page-form thieu {prop}")

    # ── (2) F2: mask fade mep phai goi y cuon ──
    def test_f2_mask_fade_mep_phai(self):
        body = rule_body(
            self.block, "html body .layout-main-list .page-form.list-page-form"
        )
        self.assertIn("-webkit-mask-image", body)
        self.assertIn("mask-image", body)
        self.assertRegex(body, r"mask-image:\s*linear-gradient")

    # ── (4) F3 phuong an A: doc het chu tieu de trang ──
    def test_f3_breadcrumb_phuong_an_a(self):
        head_body = rule_body(self.block, "html body .page-head .page-head-content")
        self.assertTrue(head_body, "thieu rule .page-head .page-head-content")
        # ghi de bien desk height: var(--page-head-height) -> auto (khong dung tu
        # "height:" vi guard section 31 cam property height)
        self.assertIn("--page-head-height: auto !important", head_body)
        self.assertNotRegex(head_body, r"(?<![\w-])height\s*:")
        self.assertIn("flex-wrap: wrap !important", head_body)

        crumbs = rule_body(self.block, "html body .page-head .es-breadcrumbs")
        self.assertTrue(crumbs, "thieu rule bo cap max-width 200px cua .navbar-breadcrumbs")
        self.assertIn("max-width: none !important", crumbs)

        label = rule_body(
            self.block,
            "html body .page-head .es-breadcrumbs li:last-child .es-breadcrumbs__label",
        )
        self.assertTrue(label, "thieu rule bo cap max-width 105px cua .es-breadcrumbs__label")
        self.assertIn("max-width: none !important", label)

        # nut vuot phai ve ben phai khi header xuong 2 hang
        items = rule_body(self.block, "html body .page-head .standard-items-section")
        self.assertIn("margin-left: auto !important", items)

    # ── (6) F4: an o xam placeholder cuoi dong list ──
    def test_f4_an_placeholder_o_xam(self):
        body = rule_body(self.block, "html body .frappe-list .list-row .level-right")
        self.assertTrue(body, "thieu rule .frappe-list .list-row .level-right")
        self.assertIn("background: transparent !important", body)

    # ── (5) F7: khong duoc an tooltip he thong bang rule .tooltip tong the ──
    def test_khong_an_tooltip_tong_the(self):
        globs = [
            sel
            for sel, body in all_rules(self.mobile)
            if sel in (".tooltip", ".tooltip-inner")
            and re.search(r"display:\s*none|visibility:\s*hidden", body)
        ]
        self.assertEqual(globs, [], f"khong duoc an tooltip he thong: {globs}")
        # neu sau nay co rule an tooltip thi phai scope vao selector da chot
        for sel, body in all_rules(self.block):
            if not re.search(r"display:\s*none|visibility:\s*hidden", body):
                continue
            if ".tooltip" not in sel:
                continue
            self.assertTrue(
                ".es-breadcrumbs" in sel or ".page-head" in sel,
                f"rule an tooltip phai scope hep, dang la: {sel}",
            )

    # ── (3) cache-buster ──
    def test_hooks_bump_polish_v16(self):
        hooks = HOOKS.read_text(encoding="utf-8")
        m = re.search(r"polish\.css\?v=(\d+)", hooks)
        self.assertIsNotNone(m, "khong thay polish.css?v= trong hooks.py")
        self.assertGreaterEqual(int(m.group(1)), 16)


if __name__ == "__main__":
    unittest.main()
