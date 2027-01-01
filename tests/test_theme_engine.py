"""Unit coverage for theme validation, profile resolution, and CSS rendering."""

import importlib.util
import json
from pathlib import Path
import sys
import types
import unittest


ROOT = Path(__file__).resolve().parents[1]
ENGINE_PATH = ROOT / "sanpra_uiv16" / "theme_engine.py"
DESK_CSS_PATH = ROOT / "sanpra_uiv16" / "public" / "css" / "sanpra_uiv16.css"


class FrappeStub(types.ModuleType):
    def throw(self, message):
        raise ValueError(message)


class FakeSettings:
    """Minimal stand-in for a Theme Settings doc — only the attributes a
    test explicitly sets exist; theme_engine's getattr(..., default) calls
    handle everything else exactly like an unset field would."""

    def __init__(self, **kwargs):
        for key, value in kwargs.items():
            setattr(self, key, value)


def load_engine():
    previous = sys.modules.get("frappe")
    sys.modules["frappe"] = FrappeStub("frappe")
    try:
        spec = importlib.util.spec_from_file_location("theme_engine_test_module", ENGINE_PATH)
        module = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(module)
        return module
    finally:
        if previous is None:
            sys.modules.pop("frappe", None)
        else:
            sys.modules["frappe"] = previous


ENGINE = load_engine()


class ThemeEngineTest(unittest.TestCase):
    def test_sanitize_clamps_rejects_invalid_colors_and_deduplicates_layout(self):
        config = ENGINE.sanitize_config(
            {
                "brand_color": "not-a-color",
                "sidebar_width": 999,
                "button_height": 1,
                "layout": ["chart", "chart", "metrics"],
            },
            validate_contrast=False,
        )
        self.assertEqual(config["brand_color"], ENGINE.DEFAULT_CONFIG["brand_color"])
        self.assertEqual(config["sidebar_width"], 360)
        self.assertEqual(config["button_height"], 26)
        self.assertEqual(config["layout"], ["chart", "metrics", "activity", "quick_actions"])

    def test_builtin_profiles_include_required_modes(self):
        profiles = {profile["id"]: profile for profile in ENGINE.builtin_profiles()}
        self.assertIn("builtin-light", profiles)
        self.assertIn("builtin-dark", profiles)
        self.assertIn("builtin-high-contrast", profiles)
        self.assertTrue(profiles["builtin-high-contrast"]["config"]["high_contrast"])
        for profile in profiles.values():
            self.assertEqual(
                ENGINE.wcag_failures(profile["config"]),
                [],
                f'{profile["name"]} should pass bundled WCAG checks',
            )

    def test_renderer_outputs_complete_runtime_tokens(self):
        css = ENGINE.render_css(ENGINE.DEFAULT_CONFIG)
        for token in (
            "--st-toolbar-bg", "--st-sidebar-bg", "--st-btn-primary",
            "--st-input-bg", "--st-font-family", "--st-row-height",
            "--st-chart-1", "--st-login-gradient", "--st-workspace-width",
        ):
            self.assertIn(token, css)
        self.assertIn(".btn-primary", css)
        self.assertIn(".list-row", css)
        self.assertIn("body:has(.for-login)", css)
        self.assertIn(
            "#st-top-toolbar { height: var(--st-header-height) !important; position:fixed!important;",
            css,
        )
        self.assertNotIn("#st-top-toolbar { height: var(--st-header-height) !important; position:sticky", css)

    def test_actual_desk_status_pills_consume_semantic_theme_colors(self):
        static_css = DESK_CSS_PATH.read_text(encoding="utf-8")
        runtime_css = ENGINE.render_css(ENGINE.DEFAULT_CONFIG)
        selectors_by_token = {
            "--st-success": (".indicator-pill.green", ".badge-success"),
            "--st-warning": (".indicator-pill.orange", ".indicator-pill.yellow", ".badge-warning"),
            "--st-error": (".indicator-pill.red", ".badge-danger"),
            "--st-info": (".indicator-pill.blue", ".indicator-pill.cyan", ".badge-info"),
        }

        for token, selectors in selectors_by_token.items():
            for selector in selectors:
                self.assertIn(selector, static_css)
                self.assertIn(selector, runtime_css)
            for css in (static_css, runtime_css):
                self.assertIn(f"--indicator-color: var({token})", css)
            # Static stylesheet keeps the original 12% + semantic color;
            # runtime (st-dynamic-theme) is the source of truth after fix.
            self.assertIn(f"color: var({token}) !important", static_css)
            self.assertIn(f"color-mix(in srgb,var({token}) 12%,transparent)", static_css)
            self.assertIn(f"color: var({token}-ink) !important", runtime_css)
            self.assertIn(f"color-mix(in srgb,var({token}) 16%,transparent)", runtime_css)

    def test_non_sticky_toolbar_is_still_removed_from_flex_layout(self):
        config = dict(ENGINE.DEFAULT_CONFIG)
        config["sticky_navbar"] = False
        css = ENGINE.render_css(config)
        self.assertIn(
            "#st-top-toolbar { height: var(--st-header-height) !important; position:absolute!important;",
            css,
        )

    def test_light_profile_has_a_complete_derived_dark_palette(self):
        css = ENGINE.render_css(ENGINE.DEFAULT_CONFIG)
        dark_rule = css.split('html[data-theme="dark"] {', 1)[1].split("}", 1)[0]
        self.assertIn("--st-page-bg: #0F1117", dark_rule)
        self.assertIn("--st-card-bg: #1A1D27", dark_rule)
        self.assertIn("--st-text: #E8EDF5", dark_rule)
        self.assertIn("--st-sidebar-text: #FFFFFF", dark_rule)

    def test_dark_mode_on_a_light_palette_derives_dark_surfaces(self):
        config = dict(ENGINE.DEFAULT_CONFIG)
        config["preferred_mode"] = "Dark"
        css = ENGINE.render_css(config)
        dark_rule = css.split('html[data-theme="dark"] {', 1)[1].split("}", 1)[0]
        self.assertIn("--st-page-bg: #0F1117", dark_rule)
        self.assertIn("--st-card-bg: #1A1D27", dark_rule)
        self.assertNotIn("--st-card-bg: #FFFFFF", dark_rule)

    def test_dark_profile_has_a_complete_light_mode_override(self):
        dark_profile = next(
            profile["config"]
            for profile in ENGINE.builtin_profiles()
            if profile["id"] == "builtin-dark"
        )
        css = ENGINE.render_css(dark_profile)
        light_rule = css.split('html:not([data-theme="dark"]) {', 1)[1].split("}", 1)[0]
        self.assertIn("--st-page-bg: #F5F6F8", light_rule)
        self.assertIn("--st-card-bg: #FFFFFF", light_rule)
        self.assertIn("--st-text: #19202D", light_rule)

    def test_mixed_palette_always_emits_a_safe_light_mode_override(self):
        config = dict(ENGINE.DEFAULT_CONFIG)
        config.update(page_background="#1A1D27", card_background="#FFFFFF")

        css = ENGINE.render_css(config)
        light_rule = css.split('html:not([data-theme="dark"]) {', 1)[1].split("}", 1)[0]

        self.assertIn("--st-page-bg: #F5F6F8", light_rule)
        self.assertIn("--st-card-bg: #FFFFFF", light_rule)

    def test_high_contrast_profile_emits_accessibility_rules(self):
        high_contrast = next(
            profile["config"]
            for profile in ENGINE.builtin_profiles()
            if profile["id"] == "builtin-high-contrast"
        )
        css = ENGINE.render_css(high_contrast)
        self.assertIn("border-width:2px!important", css)
        self.assertIn("--st-focus-width: 3px", css)

    def test_wcag_checker_flags_low_contrast(self):
        config = dict(ENGINE.DEFAULT_CONFIG)
        config.update({"text_color": "#777777", "page_background": "#777777"})
        self.assertIn("Text / page", ENGINE.wcag_failures(config))

    def test_buttons_and_sidebar_hover_emit_contrast_aware_tokens(self):
        config = dict(ENGINE.DEFAULT_CONFIG)
        config.update(
            {
                "primary_button_color": "#FFF27A",
                "sidebar_hover_color": "#F4F7FB",
            }
        )
        css = ENGINE.render_css(config)
        self.assertIn("--st-btn-primary-text: #19202D", css)
        self.assertIn("--st-sidebar-hover-text: #19202D", css)
        dark_rule = css.split('html[data-theme="dark"] {', 1)[1].split("}", 1)[0]
        self.assertIn("--st-sidebar-hover: #242A37", dark_rule)
        self.assertIn("--st-sidebar-hover-text: #FFFFFF", dark_rule)
        self.assertIn("color: var(--st-btn-primary-text) !important", css)
        self.assertIn("color: var(--st-sidebar-hover-text) !important", css)

    def test_icon_buttons_and_workspace_headings_remain_visible(self):
        css = ENGINE.render_css(ENGINE.DEFAULT_CONFIG)
        self.assertIn(".btn-default:not(.icon-btn)", css)
        self.assertIn("min-width: var(--st-button-height) !important", css)
        self.assertIn(".btn.icon-btn .icon use", css)
        self.assertIn(".editor-js-container .ce-header .h4", css)

    def test_custom_css_cannot_escape_dynamic_style_element(self):
        config = ENGINE.sanitize_config(
            {
                "custom_css": ".safe{color:red}</STYLE><script>alert(1)</script>",
                "scoped_rules": [
                    {
                        "type": "Page",
                        "scope": "home",
                        "css": ".safe{color:blue}</style><img src=x>",
                    }
                ],
            },
            validate_contrast=False,
        )
        self.assertNotIn("</style", config["custom_css"].lower())
        self.assertNotIn("</style", config["scoped_rules"][0]["css"].lower())

    def test_assignment_maps_fail_soft_on_invalid_json_shapes(self):
        self.assertEqual(ENGINE.clean_string_map(["not", "a", "mapping"], 100), {})
        self.assertEqual(
            ENGINE.clean_string_map({"user@example.com": "builtin-dark"}, 180),
            {"user@example.com": "builtin-dark"},
        )

    def test_sanitize_config_includes_versioned_chart_payload(self):
        config = ENGINE.sanitize_config({}, validate_contrast=False)

        self.assertEqual(config["chart_system_version"], 1)
        self.assertEqual(config["chart_defaults"], {})
        self.assertEqual(config["chart_overrides"], {})

    def test_legacy_chart_colors_migrate_into_canonical_globals(self):
        config = ENGINE.sanitize_config(
            {"chart_background": "#112233", "chart_palette": ["#445566"]},
            validate_contrast=False,
        )

        self.assertEqual(
            config["chart_defaults"]["surface"]["background"], "#112233"
        )
        self.assertEqual(
            config["chart_defaults"]["series_defaults"]["palette"],
            ["#445566"],
        )

    def test_profile_chart_payload_replaces_base_instead_of_merging(self):
        chart_id = "v1|dashboard_chart|4:Base"
        base = ENGINE.sanitize_config(
            {
                "chart_system_version": 1,
                "chart_defaults": {"chart": {"height": 300}},
                "chart_overrides": {chart_id: {"chart": {"height": 320}}},
            },
            validate_contrast=False,
        )
        selected = ENGINE.sanitize_config(
            {
                "chart_system_version": 1,
                "chart_defaults": {"chart": {"height": 480}},
                "chart_overrides": {},
            },
            validate_contrast=False,
        )

        resolved = ENGINE.resolve_profile_config(base, selected)

        self.assertEqual(resolved["chart_defaults"]["chart"]["height"], 480)
        self.assertEqual(resolved["chart_overrides"], {})

    def test_renderer_uses_canonical_global_chart_projections(self):
        config = ENGINE.sanitize_config(
            {
                "chart_system_version": 1,
                "chart_defaults": {
                    "surface": {"background": "#123456"},
                    "series_defaults": {"palette": ["#111111", "#222222"]},
                },
            },
            validate_contrast=False,
        )

        css = ENGINE.render_css(config)

        self.assertIn("--st-chart-bg: #123456", css)
        self.assertIn("--st-chart-1: #111111", css)
        self.assertIn("--st-chart-2: #222222", css)

    def test_applying_a_profile_never_blanks_out_site_identity(self):
        """Regression test: every profile's stored config carries blank
        company_logo/app_title/favicon/tagline unless it explicitly set them
        (_profile() sanitizes overrides against DEFAULT_CONFIG, which
        defaults these to "") — confirmed live on erp.sanpra.com, where
        loading a built-in profile and publishing it silently erased the
        site's real logo and company name. resolve_profile_config() must
        always keep these from the base config regardless of what the
        profile itself carries."""
        base = ENGINE.sanitize_config(
            {
                "company_logo": "/files/my-logo.png",
                "app_title": "Acme Inc",
                "favicon": "/files/favicon.png",
                "tagline": "Built for Acme",
            },
            validate_contrast=False,
        )
        builtin = next(
            profile for profile in ENGINE.builtin_profiles() if profile["id"] == "builtin-frappe"
        )
        self.assertEqual(builtin["config"]["company_logo"], "")
        self.assertEqual(builtin["config"]["app_title"], "")

        resolved = ENGINE.resolve_profile_config(base, builtin["config"])

        self.assertEqual(resolved["company_logo"], "/files/my-logo.png")
        self.assertEqual(resolved["app_title"], "Acme Inc")
        self.assertEqual(resolved["favicon"], "/files/favicon.png")
        self.assertEqual(resolved["tagline"], "Built for Acme")
        # The profile's own visual theme still applies normally.
        self.assertEqual(resolved["brand_color"], "#2490EF")

    def test_a_profile_never_switches_off_the_site_sidebar_layout(self):
        """Regression test (30/10/2026): every profile's stored config carries
        sidebar_layout == "Tree" because _profile() sanitizes against
        DEFAULT_CONFIG, which defaults it to "Tree". Applying such a profile
        silently turned the rail off for that account even when the site was set
        to "Icon Rail" (no error, no log). resolve_profile_config() must always
        keep the site's own layout."""
        base = ENGINE.sanitize_config(
            {"sidebar_layout": "Icon Rail"}, validate_contrast=False
        )
        builtin = next(
            profile for profile in ENGINE.builtin_profiles() if profile["id"] == "builtin-forest"
        )
        self.assertEqual(builtin["config"]["sidebar_layout"], "Tree")

        resolved = ENGINE.resolve_profile_config(base, builtin["config"])

        self.assertEqual(resolved["sidebar_layout"], "Icon Rail")
        # The profile's own visual theme still applies normally.
        self.assertEqual(resolved["brand_color"], "#173F35")

    def test_a_profile_cannot_force_the_rail_on_a_site_that_chose_tree(self):
        """Symmetry: a profile is not allowed to override the site's layout in
        either direction. A site that chose "Tree" stays "Tree" even if a profile
        happens to store "Icon Rail"."""
        base = ENGINE.sanitize_config(
            {"sidebar_layout": "Tree"}, validate_contrast=False
        )
        selected = ENGINE.sanitize_config(
            {"sidebar_layout": "Icon Rail", "brand_color": "#2490EF"},
            validate_contrast=False,
        )

        resolved = ENGINE.resolve_profile_config(base, selected)

        self.assertEqual(resolved["sidebar_layout"], "Tree")
        self.assertEqual(resolved["brand_color"], "#2490EF")

    def test_a_profile_that_explicitly_sets_identity_is_still_honored(self):
        base = ENGINE.sanitize_config({"app_title": "Acme Inc"}, validate_contrast=False)
        selected = ENGINE.sanitize_config({"app_title": "New Brand"}, validate_contrast=False)

        resolved = ENGINE.resolve_profile_config(base, selected)

        self.assertEqual(resolved["app_title"], "New Brand")

    def test_publish_api_restores_identity_when_switching_to_a_profile_that_blanks_it(self):
        """Regression test: resolve_profile_config() only protects the read
        path (resolve_config, used for live CSS). publish_theme_config is a
        separately whitelisted API a client can call directly with any
        profile_id, bypassing theme_studio.js's own load-time merge — this
        is the server-side backstop for that same bug at the publish/save
        boundary."""
        settings = FakeSettings(
            active_profile="",
            logo="/files/my-logo.png",
            company_name="Acme Inc",
            favicon="/files/favicon.png",
            tagline="Built for Acme",
        )
        builtin = next(p for p in ENGINE.builtin_profiles() if p["id"] == "builtin-frappe")
        self.assertEqual(builtin["config"]["company_logo"], "")

        clean = {"company_logo": "", "app_title": "", "favicon": "", "tagline": ""}
        result = ENGINE.protect_identity_on_profile_switch(settings, clean, "builtin-frappe")

        self.assertEqual(result["company_logo"], "/files/my-logo.png")
        self.assertEqual(result["app_title"], "Acme Inc")
        self.assertEqual(result["favicon"], "/files/favicon.png")
        self.assertEqual(result["tagline"], "Built for Acme")

    def test_publish_api_respects_a_deliberate_clear_on_the_same_already_active_profile(self):
        """A publish that doesn't switch profiles (profile_id matches what
        was already active) must never restore a field the admin just
        cleared on purpose via Theme Studio's own clear control."""
        settings = FakeSettings(
            active_profile="builtin-frappe",
            logo="/files/my-logo.png",
            company_name="Acme Inc",
        )
        clean = {"company_logo": "", "app_title": "Acme Inc", "favicon": "", "tagline": ""}

        result = ENGINE.protect_identity_on_profile_switch(settings, clean, "builtin-frappe")

        self.assertEqual(result["company_logo"], "")

    def test_publish_api_honors_a_profile_that_explicitly_sets_identity_on_switch(self):
        settings = FakeSettings(active_profile="", logo="/files/my-logo.png", company_name="Acme Inc")
        settings.theme_profiles = json.dumps([
            {"id": "custom-1", "name": "Rebrand", "config": {"app_title": "New Brand"}}
        ])
        clean = {"company_logo": "", "app_title": "New Brand", "favicon": "", "tagline": ""}

        result = ENGINE.protect_identity_on_profile_switch(settings, clean, "custom-1")

        self.assertEqual(result["app_title"], "New Brand")
        # company_logo wasn't set by this profile, so it still falls back.
        self.assertEqual(result["company_logo"], "/files/my-logo.png")

    def test_publish_api_ignores_an_unknown_or_missing_profile_id(self):
        settings = FakeSettings(active_profile="", logo="/files/my-logo.png", company_name="Acme Inc")
        clean = {"company_logo": "", "app_title": "", "favicon": "", "tagline": ""}

        result = ENGINE.protect_identity_on_profile_switch(settings, clean, "")

        self.assertEqual(result["company_logo"], "")

    def test_legacy_config_prefers_website_app_logo_then_theme_logo(self):
        original = getattr(ENGINE.frappe, "get_website_settings", None)
        try:
            # ca hai co -> uu tien app_logo (Website Settings)
            ENGINE.frappe.get_website_settings = lambda key=None: (
                "/files/app-logo.png" if key == "app_logo" else ""
            )
            config = ENGINE.legacy_config(
                FakeSettings(logo="/assets/smart_edu_core/images/edusuccess.svg")
            )
            self.assertEqual(config["company_logo"], "/files/app-logo.png")

            # chi logo (app_logo rong) -> fallback settings.logo
            ENGINE.frappe.get_website_settings = lambda key=None: ""
            config = ENGINE.legacy_config(
                FakeSettings(logo="/assets/smart_edu_core/images/edusuccess.svg")
            )
            self.assertEqual(config["company_logo"], "/assets/smart_edu_core/images/edusuccess.svg")

            # ca hai rong -> ""
            config = ENGINE.legacy_config(FakeSettings(logo=""))
            self.assertEqual(config["company_logo"], "")

            # app_logo scheme sai + logo hop le -> clean_url tu choi app_logo, fallback logo
            ENGINE.frappe.get_website_settings = lambda key=None: (
                "javascript:alert(1)" if key == "app_logo" else ""
            )
            config = ENGINE.legacy_config(FakeSettings(logo="/files/good.png"))
            self.assertEqual(config["company_logo"], "/files/good.png")

            # get_website_settings nem loi -> fallback logo, khong crash
            def boom(key=None):
                raise RuntimeError("db down")

            ENGINE.frappe.get_website_settings = boom
            config = ENGINE.legacy_config(FakeSettings(logo="/files/fallback.png"))
            self.assertEqual(config["company_logo"], "/files/fallback.png")
        finally:
            if original is None:
                if hasattr(ENGINE.frappe, "get_website_settings"):
                    delattr(ENGINE.frappe, "get_website_settings")
            else:
                ENGINE.frappe.get_website_settings = original

        # get_website_settings khong ton tai -> fallback logo (khong crash)
        had = hasattr(ENGINE.frappe, "get_website_settings")
        original2 = getattr(ENGINE.frappe, "get_website_settings", None)
        try:
            if had:
                delattr(ENGINE.frappe, "get_website_settings")
            config = ENGINE.legacy_config(FakeSettings(logo="/files/only-logo.png"))
            self.assertEqual(config["company_logo"], "/files/only-logo.png")
        finally:
            if had:
                ENGINE.frappe.get_website_settings = original2


if __name__ == "__main__":
    unittest.main()
