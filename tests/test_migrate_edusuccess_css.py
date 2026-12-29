"""Slice migrate CSS tu ERP edusuccess_desk.css -> Sanpra polish.css (2026-12-29).

Presence guards: polish.css chua cac marker section da chuyen (ten section nguon),
hooks chua polish.css?v=6. Phan TKB calendar/app-specific giu lai ERP.
"""

from pathlib import Path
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

    def test_hooks_polish_v6(self):
        self.assertIn("polish.css?v=6", self._hooks())

    def test_hooks_polish_before_dark_mode(self):
        hooks = self._hooks()
        self.assertLess(hooks.index("polish.css?v=6"), hooks.index("dark_mode.css"))


if __name__ == "__main__":
    unittest.main()