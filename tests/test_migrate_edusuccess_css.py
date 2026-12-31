"""Slice migrate CSS tu ERP edusuccess_desk.css -> Sanpra polish.css (2026-12-29).

Presence guards: polish.css chua cac marker section da chuyen (ten section nguon),
hooks chua polish.css?v=12. Phan TKB calendar/app-specific giu lai ERP.
"""

from pathlib import Path
import re
import unittest

ROOT = Path(__file__).resolve().parents[1]
POLISH = ROOT / "sanpra_uiv16" / "public" / "css" / "polish.css"
HOOKS = ROOT / "sanpra_uiv16" / "hooks.py"

TRANSFERRED_MARKERS = [
    "MIGRATED FROM ERP edusuccess_desk.css",
    "FIX-SIDEBAR-EDGE-1107",
    "REF-USER-FORM-1107",
    "REF-USER-COMPLETE-1107",
    "FIX-PROFILE-APPS-1110",
    "FORM-MAU-FIX2",
    "UIUX-FILTERBAR-1104",
    "UIUX-FILTERGROW-1104",
    "FIX-FILTERBAR-TRIM-1108",
    "FIX-FILTER-2BOX-1107",
    "UIUX-OPTIONS-PANEL-1104",
    "U0-SIDEBAR-EMPTY-SECTIONS",
    "RIGHT-PANEL-RESIZE-1124",
    "EDUSUCCESS-WORKSPACE-REFINE",
    "PM-SB-116",
    "CONTRAST-697386",
    "THEME-T11",
    "FIX-REPORT-FILTER-1111",
    "UI-LIST-REPORT-ALIGN-1105",
    "REPORT-UIFIX-20261218",
    "LISTVIEW-POLISH-20261124",
]

TRANSFERRED_DECLARATIONS = [
    "font-size: 13.5px !important;",
    "color: var(--edu-link-dense) !important;",
    "right: -1px !important;",
    "width: 28px !important;",
    "max-width: 1280px !important;",
    "padding-top: 4px !important;",
    "z-index: var(--zi-modal, 2000) !important;",
    "cursor: col-resize;",
    "font-variant-numeric: tabular-nums;",
    "color: var(--edu-gray-900) !important;",
    "color: var(--edu-gray-700) !important;",
    "padding: 20px 24px !important;",
    "grid-template-columns: repeat(4, minmax(0, 1fr)) !important;",
    "padding: 3px 12px !important;",
    "letter-spacing: .04em;",
]


class MigrateEdusuccessCssTest(unittest.TestCase):
    def _polish(self):
        return POLISH.read_text(encoding="utf-8")

    def _hooks(self):
        return HOOKS.read_text(encoding="utf-8")

    def test_migrated_section_header_present(self):
        self.assertIn("/* ── 14. MIGRATED FROM ERP edusuccess_desk.css (2026-12-29) ── */", self._polish())

    def test_transferred_markers_present(self):
        css = self._polish()
        missing = [m for m in TRANSFERRED_MARKERS if m not in css]
        self.assertEqual(missing, [], "thieu marker: %r" % missing)

    def test_transferred_declarations_present(self):
        css = self._polish()
        missing = [d for d in TRANSFERRED_DECLARATIONS if d not in css]
        self.assertEqual(missing, [], "thieu declaration: %r" % missing)

    def test_section_body_locked(self):
        css = self._polish()
        snippets = [
            ".body-sidebar .standard-sidebar-item.active-sidebar .sidebar-item-icon {\n  display: inline-flex !important;",
            ".body-sidebar .standard-sidebar-item .sidebar-item-icon:empty {\n  display: none !important;",
            "P0-4 (UIUX-4LINKS-20261103)",
            "html body .body-sidebar-container .sidebar-collapse-arrow {\n  left: auto !important;",
            "html body #page-query-report .page-form .frappe-control[data-original-title]::before {",
            "max-height: none !important;",
        ]
        missing = [s for s in snippets if s not in css]
        self.assertEqual(missing, [], "thieu body section: %r" % missing)

    def test_hooks_polish_v6(self):
        m = re.search(r"polish\.css\?v=(\d+)", self._hooks())
        self.assertIsNotNone(m)
        self.assertGreaterEqual(int(m.group(1)), 12)

    def test_hooks_polish_before_dark_mode(self):
        hooks = self._hooks()
        m = re.search(r"polish\.css\?v=\d+", hooks)
        self.assertIsNotNone(m)
        self.assertLess(m.start(), hooks.index("dark_mode.css"))


if __name__ == "__main__":
    unittest.main()
