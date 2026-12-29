"""Static contrast guard for the theme's default accent (T002/T202).

The default accent must be #B35200 (not the legacy #F57C00) and must reach
WCAG AA (>= 4.5:1) against white. This test is intentionally RED against
the old default so a regression back to #F57C00 is caught before deploy.
"""

import importlib.util
import sys
import re
import types
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
ENGINE_PATH = ROOT / "sanpra_uiv16" / "theme_engine.py"

ACCENT_KEYS = ("accent_color", "sidebar_active_color", "primary_button_color",
               "focus_color", "checkbox_color")
REQUIRED_ACCENT = "#B35200"
LEGACY_ACCENT = "#F57C00"
MIN_CONTRAST = 4.5


class FrappeStub(types.ModuleType):
    def throw(self, message):
        raise ValueError(message)


def load_engine():
    previous = sys.modules.get("frappe")
    sys.modules["frappe"] = FrappeStub("frappe")
    try:
        spec = importlib.util.spec_from_file_location("theme_contrast_module", ENGINE_PATH)
        module = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(module)
        return module
    finally:
        if previous is None:
            del sys.modules["frappe"]
        else:
            sys.modules["frappe"] = previous


def test_default_accent_is_b35200():
    engine = load_engine()
    cfg = engine.DEFAULT_CONFIG
    for key in ACCENT_KEYS:
        assert cfg[key] == REQUIRED_ACCENT, (
            f"DEFAULT_CONFIG[{key!r}] = {cfg[key]!r}, expected {REQUIRED_ACCENT!r} "
            f"(legacy {LEGACY_ACCENT!r} must not be the default)"
        )


def test_default_accent_contrast_against_white():
    engine = load_engine()
    cfg = engine.DEFAULT_CONFIG
    for key in ACCENT_KEYS:
        ratio = engine.contrast_ratio(cfg[key], "#FFFFFF")
        assert ratio >= MIN_CONTRAST, (
            f"DEFAULT_CONFIG[{key!r}] = {cfg[key]!r} has contrast {ratio:.2f}:1 "
            f"against white, below WCAG AA {MIN_CONTRAST}:1"
        )


CSS_DIR = ROOT / "sanpra_uiv16" / "public" / "css"
FALLBACK_RE = re.compile(r"var\(\s*--st-accent\s*,\s*#f57c00\s*\)", re.I)


def test_no_accent_fallback_in_css():
    hits = []
    for pth in CSS_DIR.glob("*.css"):
        for i, line in enumerate(pth.read_text(encoding="utf-8").splitlines(), 1):
            if FALLBACK_RE.search(line):
                hits.append(f"{pth.name}:{i}")
    assert not hits, f"con fallback accent: {hits}"


def test_login_css_no_override_cam():
    text = (CSS_DIR / "login.css").read_text(encoding="utf-8")
    assert not re.search(r"--st-accent\s*:\s*#F57C00", text, re.I)


def test_boot_py_no_fallback_cam():
    text = (ROOT / "sanpra_uiv16" / "boot.py").read_text(encoding="utf-8")
    assert 'bootinfo.st_accent = "#F57C00"' not in text


AA_PROFILES = {
    # key = mau dung lam nen voi chu trang (button/accent); High Contrast giu
    # sidebar_active #FFD800 vi chu tren do duoc tinh bang contrast_text (den).
    "builtin-sanpra": ("accent_color", "primary_button_color", "focus_color", "sidebar_active_color"),
    "builtin-forest": ("accent_color", "primary_button_color", "focus_color", "sidebar_active_color"),
    "builtin-high-contrast": ("accent_color", "primary_button_color"),
}


def test_builtin_presets_dat_aa_voi_chu_trang():
    engine = load_engine()
    profiles = {p["id"]: p["config"] for p in engine.builtin_profiles()}
    for pid, keys in AA_PROFILES.items():
        for key in keys:
            color = profiles[pid][key]
            ratio = engine.contrast_ratio(color, "#FFFFFF")
            assert ratio >= 4.5, f"{pid}.{key} = {color}: {ratio:.2f}:1 < 4.5"


def test_python_khong_con_fallback_cam_legacy():
    rel = "sanpra_uiv16/sanpra_ui_v16/doctype/theme_settings/theme_settings.py"
    text = (ROOT / rel).read_text(encoding="utf-8")
    assert "#F57C00" not in text, f"{rel} con fallback #F57C00"

# --- Phase 0 PM-SB-174: contrast 6 pill light/dark (nen hieu dung + ink token) ---
PILL_BG_RE = re.compile(
    r"background:\s*color-mix\(in srgb,\s*var\((--[\w-]+)\)\s*(\d+)%,\s*transparent\)"
)
INK_DECL_RE = re.compile(
    r"(--st-(?:success|error|warning|info|purple|gray)-ink)\s*:\s*"
    r"color-mix\(in srgb,\s*var\((--[\w-]+)\)\s*(\d+)%,\s*(black|white)\)"
)


def _hex_to_rgb(value):
    v = value.lstrip("#")
    if len(v) == 3:
        v = "".join(c * 2 for c in v)
    return tuple(int(v[i:i + 2], 16) for i in (0, 2, 4))


def _rgb_to_hex(rgb):
    return "#%02X%02X%02X" % tuple(max(0, min(255, round(c))) for c in rgb)


def _mix_hex(fg_hex, bg_hex, pct):
    fg, bg = _hex_to_rgb(fg_hex), _hex_to_rgb(bg_hex)
    p = pct / 100.0
    return _rgb_to_hex(tuple(p * a + (1 - p) * b for a, b in zip(fg, bg)))


def _resolve_css_color(css, var_name):
    if var_name.startswith("--sanpra-c-"):
        return "#" + var_name[len("--sanpra-c-"):]
    m = re.search(
        re.escape(var_name) + r"\s*:\s*var\((--sanpra-c-[0-9a-fA-F]+)\)", css
    )
    assert m, f"khong resolve duoc {var_name}"
    return "#" + m.group(1)[len("--sanpra-c-"):]


def _ink_map(css, main_css):
    inks = {}
    for name, base_var, pct, target in INK_DECL_RE.findall(css):
        inks[name] = (
            _resolve_css_color(main_css, base_var),
            int(pct),
            "#000000" if target == "black" else "#FFFFFF",
        )
    return inks


def _pill_bg(css, cls, ink_key):
    for m in re.finditer(r"\.indicator-pill\." + cls + r"[^{]*\{([^}]*)\}", css):
        blk = m.group(1)
        b = PILL_BG_RE.search(blk)
        if b and f"var(--st-{ink_key}-ink)" in blk:
            return b.group(1), int(b.group(2)), blk
    raise AssertionError(f"pill .{cls} khong dung color-mix tint + ink token")


def _pill_contrast_table():
    engine = load_engine()
    main_css = (CSS_DIR / "sanpra_uiv16.css").read_text(encoding="utf-8")
    polish_css = (CSS_DIR / "polish.css").read_text(encoding="utf-8")
    dark_css = (CSS_DIR / "dark_mode.css").read_text(encoding="utf-8")
    light_inks = _ink_map(polish_css, main_css)
    dark_inks = _ink_map(dark_css, main_css)
    pills = [
        ("success", "green", polish_css, "success"),
        ("error", "red", polish_css, "error"),
        ("warning", "yellow", polish_css, "warning"),
        ("info", "blue", polish_css, "info"),
        ("purple", "purple", main_css, "purple"),
        ("gray", "gray", main_css, "gray"),
    ]
    cards = {"light": "#FFFFFF", "dark": "#1A1D27"}
    rows = []
    for name, cls, css, ink_key in pills:
        tint_var, alpha, blk = _pill_bg(css, cls, ink_key)
        tint_hex = _resolve_css_color(main_css, tint_var)
        for mode, inks in (("light", light_inks), ("dark", dark_inks)):
            base_hex, ink_pct, target_hex = inks[f"--st-{ink_key}-ink"]
            bg_hex = _mix_hex(tint_hex, cards[mode], alpha)
            ink_hex = _mix_hex(base_hex, target_hex, ink_pct)
            ratio = engine.contrast_ratio(ink_hex, bg_hex)
            rows.append((mode, name, ink_hex, bg_hex, ratio))
    return rows


def test_pill_contrast_6_mau_light_dark():
    rows = _pill_contrast_table()
    for mode, name, ink_hex, bg_hex, ratio in rows:
        print(f"{mode:5} {name:7} ink={ink_hex} bg={bg_hex} {ratio:.2f}:1")
    bad = [
        f"{mode} {name}: {ratio:.2f}:1 (< {MIN_CONTRAST})"
        for mode, name, ink_hex, bg_hex, ratio in rows
        if ratio < MIN_CONTRAST
    ]
    assert not bad, "pill contrast duoi AA: " + "; ".join(bad)


# --- Phase 2 PM-SB-174: breadcrumb/page-head light+dark (nen hieu dung) ---
# Resolver tach scope (B3-B): _resolve_css_color() lay match dau tien nen sai
# voi token khai bao ca light lan dark (--st-text o :root light va o block
# [data-theme="dark"] rieng). Cac cap dark duoi day resolve dung block dark,
# roi giai var(--sanpra-c-*) sang hex.
def _selector_blocks(css, selector):
    blocks = []
    for m in re.finditer(re.escape(selector) + r"\s*\{", css):
        depth, i = 0, m.end() - 1
        start = i + 1
        while i < len(css):
            if css[i] == "{":
                depth += 1
            elif css[i] == "}":
                depth -= 1
                if depth == 0:
                    break
            i += 1
        blocks.append(css[start:i])
    return blocks


def _norm_hex(value):
    return _rgb_to_hex(_hex_to_rgb(value))


def _resolve_scoped(css, selector, var_name):
    values = []
    for blk in _selector_blocks(css, selector):
        values += re.findall(re.escape(var_name) + r"\s*:\s*([^;]+);", blk)
    assert values, f"khong tim thay {var_name} trong block {selector}"
    val = values[-1].strip()  # block sau ghi de block truoc (vd 3 :root)
    m = re.fullmatch(r"var\((--sanpra-c-[0-9a-fA-F]+)\)", val)
    if m:
        return _norm_hex("#" + m.group(1)[len("--sanpra-c-"):])
    m = re.fullmatch(r"var\((--[\w-]+)\)", val)
    if m:
        return _resolve_scoped(css, selector, m.group(1))
    assert re.fullmatch(r"#[0-9a-fA-F]{3}(?:[0-9a-fA-F]{3})?", val), (
        f"{var_name} trong {selector} khong phai hex/var don: {val!r}"
    )
    return _norm_hex(val)


def _dark_gradient_ends(main_css, dark_css):
    # Nen page-head dark hieu dung: gradient thang o dark_mode.css
    # (.desk-page/.layout-main-section > .page-head, (0,3,1) nap sau thang
    # gradient brand o sanpra_uiv16.css cung specificity) — lay 2 bien tu rule.
    m = re.search(
        r"linear-gradient\(120deg,\s*var\((--[\w-]+)\)\s*0%,\s*var\((--[\w-]+)\)\s*100%\)",
        dark_css,
    )
    assert m, "khong tim thay gradient page-head dark hieu dung trong dark_mode.css"
    return [_resolve_scoped(main_css, '[data-theme="dark"]', v) for v in m.groups()]


def _dark_container_alpha(main_css):
    m = re.search(
        r'html\[data-theme="dark"\][^{]*\.breadcrumb-area[^{]*\{[^}]*?'
        r"rgba\(\s*255\s*,\s*255\s*,\s*255\s*,\s*([\d.]+)\s*\)",
        main_css,
        re.S,
    )
    assert m, "khong tim thay mau container breadcrumb dark rgba(255,255,255,a)"
    return float(m.group(1))


def _dark_title_color(main_css):
    # Title dark hieu dung la #fff: selector scoped (0,4,1) o sanpra_uiv16.css
    # thang dark_mode.css (0,3,1) du nap truoc (plan muc 1, B3-A).
    m = re.search(
        r'html\[data-theme="dark"\][^{]*\.page-head \.page-title[^{]*\{[^}]*?'
        r"color:\s*var\((--[\w-]+)\)",
        main_css,
        re.S,
    )
    assert m, "khong tim thay mau title dark hieu dung"
    var = m.group(1)
    if var.startswith("--sanpra-c-"):
        return _norm_hex("#" + var[len("--sanpra-c-"):])
    return _resolve_scoped(main_css, '[data-theme="dark"]', var)


def _blend_alpha(fg_hex, bg_hex, alpha):
    # Kenh hieu dung = alpha*fg + (1-alpha)*nen (plan 2.1).
    fg, bg = _hex_to_rgb(fg_hex), _hex_to_rgb(bg_hex)
    return _rgb_to_hex(tuple(alpha * a + (1 - alpha) * b for a, b in zip(fg, bg)))


def _pagehead_contrast_rows():
    engine = load_engine()
    main_css = (CSS_DIR / "sanpra_uiv16.css").read_text(encoding="utf-8")
    dark_css = (CSS_DIR / "dark_mode.css").read_text(encoding="utf-8")
    ends = _dark_gradient_ends(main_css, dark_css)
    rows = []
    # (a) light breadcrumb: --st-text-muted (scope :root) tren trang #FFFFFF.
    fg = _resolve_scoped(main_css, ":root", "--st-text-muted")
    rows.append(("light-breadcrumb", fg, "#FFFFFF", engine.contrast_ratio(fg, "#FFFFFF")))
    # (b) dark breadcrumb span/a: --st-text (scope dark) tren ca 2 dau gradient.
    fg_dark = _resolve_scoped(main_css, '[data-theme="dark"]', "--st-text")
    for end in ends:
        rows.append((f"dark-breadcrumb@{end}", fg_dark, end, engine.contrast_ratio(fg_dark, end)))
    # (c) dark container: rgba(255,255,255,a) blend tren tung dau, so voi chinh dau do.
    alpha = _dark_container_alpha(main_css)
    for end in ends:
        eff = _blend_alpha("#FFFFFF", end, alpha)
        rows.append((f"dark-container@{end}", eff, end, engine.contrast_ratio(eff, end)))
    # (d) page title: light --st-text tren trang; dark mau hieu dung tren 2 dau.
    fg_lt = _resolve_scoped(main_css, ":root", "--st-text")
    rows.append(("light-title", fg_lt, "#FFFFFF", engine.contrast_ratio(fg_lt, "#FFFFFF")))
    fg_dt = _dark_title_color(main_css)
    for end in ends:
        rows.append((f"dark-title@{end}", fg_dt, end, engine.contrast_ratio(fg_dt, end)))
    return rows


def _assert_pagehead_rows(prefix):
    rows = [r for r in _pagehead_contrast_rows() if r[0].startswith(prefix)]
    assert rows, f"khong co hang nao voi prefix {prefix!r}"
    for label, fg_hex, bg_hex, ratio in rows:
        print(f"{label:24} fg={fg_hex} bg={bg_hex} {ratio:.2f}:1")
    bad = [
        f"{label}: {ratio:.2f}:1 (< {MIN_CONTRAST})"
        for label, _fg, _bg, ratio in rows
        if ratio < MIN_CONTRAST
    ]
    assert not bad, "page-head contrast duoi AA: " + "; ".join(bad)


def test_p2_light_breadcrumb_muted_tren_trang():
    _assert_pagehead_rows("light-breadcrumb")


def test_p2_dark_breadcrumb_text_tren_2_dau_gradient():
    _assert_pagehead_rows("dark-breadcrumb@")


def test_p2_dark_container_alpha_blend_tren_2_dau_gradient():
    _assert_pagehead_rows("dark-container@")


def test_p2_page_title_light_dark_tren_nen_hieu_dung():
    _assert_pagehead_rows("light-title")
    _assert_pagehead_rows("dark-title@")
