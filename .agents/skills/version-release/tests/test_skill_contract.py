"""Exercise the legacy helper boundary, rather than matching instructional prose."""
import json
import sys
import unittest
from pathlib import Path

SKILL=Path(__file__).resolve().parent.parent
ROOT=SKILL.parents[2]
sys.path.insert(0,str(SKILL/'scripts'))
sys.path.insert(0,str(ROOT/'scripts/release'))
import resolve_atomui_release as legacy
import resolve_release_version as current

class ReleaseEntrypointCompatibilityTests(unittest.TestCase):
    def test_legacy_and_public_entrypoints_share_the_same_resolution(self):
        indexes=json.loads((SKILL/'tests/fixtures/package-indexes.json').read_text())
        nuspec=(SKILL/'tests/fixtures/atomui-core-6.2.6.nuspec').read_text()
        old=legacy.resolve_release(indexes,nuspec)
        public=current.resolve_release(indexes,nuspec)
        self.assertEqual(old.target_iconpark_version,public.target_version)
        self.assertEqual(old.atomui_repository_commit,public.repository_commit)
        self.assertEqual('release-required',public.status)
        indexes['AtomUI.Icons.IconPark'].append('6.2.6')
        self.assertFalse(legacy.resolve_release(indexes,nuspec).needs_release)
        self.assertEqual('aligned',current.resolve_release(indexes,nuspec).status)

if __name__=='__main__':unittest.main()
