from __future__ import annotations

import json
import sys
import unittest
from pathlib import Path


TESTS_DIR = Path(__file__).resolve().parent
SKILL_DIR = TESTS_DIR.parent
sys.path.insert(0, str(SKILL_DIR / "scripts"))

from resolve_atomui_release import ReleaseResolution, ReleaseResolutionError, resolve_release


class ResolveAtomUIReleaseTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        fixtures = TESTS_DIR / "fixtures"
        cls.package_indexes = json.loads(
            (fixtures / "package-indexes.json").read_text(encoding="utf-8")
        )
        cls.nuspec = (fixtures / "atomui-core-6.2.6.nuspec").read_text(
            encoding="utf-8"
        )

    def test_resolves_626_release_with_avalonia_1214(self) -> None:
        resolution = resolve_release(self.package_indexes, self.nuspec)

        self.assertEqual(
            ReleaseResolution(
                atomui_version="6.2.6",
                avalonia_version="12.1.4",
                published_iconpark_version="6.1.3",
                target_iconpark_version="6.2.6",
                atomui_repository_commit="6e75aeb452db0782721fdfd893053d90fb37e470",
                needs_release=True,
            ),
            resolution,
        )

    def test_prerelease_versions_are_ignored(self) -> None:
        indexes = {key: list(versions) for key, versions in self.package_indexes.items()}
        indexes["AtomUI.Core"].append("9.0.0-preview.1")
        indexes["AtomUI.Icons.IconPark"].append("9.0.0-rc.1")

        resolution = resolve_release(indexes, self.nuspec)

        self.assertEqual("6.2.6", resolution.atomui_version)
        self.assertEqual("6.1.3", resolution.published_iconpark_version)

    def test_incomplete_latest_atomui_package_family_is_blocking(self) -> None:
        indexes = {key: list(versions) for key, versions in self.package_indexes.items()}
        indexes["AtomUI.Core"].append("6.2.7")

        with self.assertRaisesRegex(ReleaseResolutionError, "latest stable versions differ"):
            resolve_release(indexes, self.nuspec)

    def test_mismatched_avalonia_tfm_groups_are_blocking(self) -> None:
        nuspec = self.nuspec.replace(
            '<dependency id="Avalonia" version="12.1.4" exclude="Build,Analyzers" />',
            '<dependency id="Avalonia" version="12.1.5" exclude="Build,Analyzers" />',
            1,
        )

        with self.assertRaisesRegex(ReleaseResolutionError, "Avalonia versions differ"):
            resolve_release(self.package_indexes, nuspec)

    def test_already_aligned_release_needs_no_release(self) -> None:
        indexes = {key: list(versions) for key, versions in self.package_indexes.items()}
        indexes["AtomUI.Icons.IconPark"].append("6.2.6")

        resolution = resolve_release(indexes, self.nuspec)

        self.assertEqual("6.2.6", resolution.target_iconpark_version)
        self.assertFalse(resolution.needs_release)

    def test_iconpark_ahead_of_atomui_is_blocking(self) -> None:
        indexes = {key: list(versions) for key, versions in self.package_indexes.items()}
        indexes["AtomUI.Icons.IconPark"].append("6.2.7")

        with self.assertRaisesRegex(ReleaseResolutionError, "ahead of AtomUI"):
            resolve_release(indexes, self.nuspec)

    def test_repository_commit_is_extracted_from_nuspec(self) -> None:
        resolution = resolve_release(self.package_indexes, self.nuspec)

        self.assertEqual(
            "6e75aeb452db0782721fdfd893053d90fb37e470",
            resolution.atomui_repository_commit,
        )


if __name__ == "__main__":
    unittest.main()
