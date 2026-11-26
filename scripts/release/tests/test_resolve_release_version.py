import json
import subprocess
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "scripts/release"))

class ReleaseResolverTests(unittest.TestCase):
    def test_full_cohort_and_core_candidate(self):
        from resolve_release_version import resolve_release
        nuspec = (ROOT / ".agents/skills/version-release/tests/fixtures/atomui-core-6.2.6.nuspec").read_text()
        packages = ["AtomUI.Core", "AtomUI.Desktop.Controls", "AtomUI.Generator", "AtomUI.Icons.Shared", "AtomUI.Toolkits.GalleryBase", "AtomUI.Icons.AntDesign", "AtomUI.Controls.I18n.PtBR", "AtomUI.Desktop.Controls.I18n.PtBR"]
        indexes = {name: ["6.2.6"] for name in packages}
        indexes["AtomUI.Icons.IconPark"] = ["6.1.3"]
        result = resolve_release(indexes, nuspec)
        self.assertEqual("release-required", result.status)
        self.assertEqual("6.2.6", result.target_version)
        self.assertEqual("12.1.4", result.avalonia_version)
        indexes["AtomUI.Core"].append("6.2.7")
        result = resolve_release(indexes, nuspec)
        self.assertEqual("blocked", result.status)
        self.assertIn("AtomUI.Icons.Shared", result.missing_packages)

    def test_exact_bracketed_avalonia_version_is_normalized(self):
        from release_core import _nuspec_metadata
        nuspec = (ROOT / ".agents/skills/version-release/tests/fixtures/atomui-core-6.2.6.nuspec").read_text()
        self.assertEqual("12.1.4", _nuspec_metadata(nuspec.replace('version="12.1.4"', 'version="[12.1.4]"'))[1])

    def test_630_requires_both_ant_design_packages(self):
        from release_core import ATOMUI_PACKAGES
        from resolve_release_version import resolve_release

        nuspec = (ROOT / ".agents/skills/version-release/tests/fixtures/atomui-core-6.2.6.nuspec").read_text()
        nuspec = nuspec.replace("6.2.6", "6.3.0").replace("12.1.4", "12.1.6")
        indexes = {name: ["6.3.0"] for name in ATOMUI_PACKAGES}
        indexes["AtomUI.Icons.IconPark"] = ["6.2.7"]
        result = resolve_release(indexes, nuspec)
        self.assertEqual("blocked", result.status)
        self.assertEqual(("AtomUI.DesignLanguages.AntDesign", "AtomUI.Desktop.Controls.Themes.AntDesign"),
                         result.missing_packages)
        for name in result.missing_packages:
            indexes[name] = ["6.3.0"]
        self.assertEqual("release-required", resolve_release(indexes, nuspec).status)

    def test_malformed_and_missing_framework_block(self):
        from resolve_release_version import resolve_release
        result = resolve_release({}, "broken")
        self.assertEqual("blocked", result.status)
        self.assertTrue(result.reason)

if __name__ == "__main__":
    unittest.main()
