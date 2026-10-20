import hashlib
import json
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch
import zipfile
from pathlib import Path
import test_validate_nupkg as fixtures

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

class ArtifactPromotionTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.directory = Path(self.temp.name)
        self.package = fixtures.PackageValidationTests.package(self)
        self.manifest = dict(package_id='AtomUI.Icons.IconPark', version='6.2.7', atomui_version='6.2.7',
            avalonia_version='12.1.4', source_commit='a'*40, run_id='123',
            package_sha256=hashlib.sha256(self.package.read_bytes()).hexdigest())
        self.run = dict(id=123, status='completed', conclusion='success', head_sha='a'*40,
            path='.github/workflows/release-iconpark.yml', event='workflow_dispatch',
            repository={'full_name':'AtomUI/AtomUI.Icons.IconPark'})
        self.save()

    def save(self):
        (self.directory/'release-manifest.json').write_text(json.dumps(self.manifest))
        (self.directory/'run.json').write_text(json.dumps(self.run))
        (self.directory/'SHA256SUMS').write_text(self.manifest['package_sha256']+'  '+self.package.name+'\n')

    def verify(self):
        from verify_release_artifact import verify_release_artifact
        return verify_release_artifact(self.directory, 'a'*40, '123', 'AtomUI/AtomUI.Icons.IconPark')

    def test_accepts_the_exact_successful_candidate(self):
        report=self.verify()
        self.assertEqual(self.manifest['package_sha256'], report.sha256)

    def test_api_metadata_is_utf8_even_with_a_windows_legacy_default(self):
        self.run['repository']['description'] = '避免锁定缓存'
        (self.directory/'run.json').write_text(json.dumps(self.run, ensure_ascii=False), encoding='utf-8')
        original = Path.read_text
        def legacy_default(path, encoding=None, **kwargs):
            return original(path, encoding=encoding or 'cp1252', **kwargs)
        with patch.object(Path, 'read_text', legacy_default):
            self.assertEqual(self.manifest['package_sha256'], self.verify().sha256)

    def test_rejects_wrong_source_run_repository_workflow_or_conclusion(self):
        for key,value in [('head_sha','b'*40),('id',124),('path','other.yml'),('conclusion','failure'),
                          ('repository',{'full_name':'Other/Repo'})]:
            with self.subTest(key=key):
                previous=self.run[key];self.run[key]=value;self.save()
                with self.assertRaises(ValueError): self.verify()
                self.run[key]=previous
        self.save()

    def test_rejects_replaced_package_or_manifest(self):
        self.package.write_bytes(self.package.read_bytes()+b'changed')
        with self.assertRaises(ValueError):self.verify()

    def test_signed_package_must_preserve_every_original_entry(self):
        from verify_release_artifact import verify_signed_package
        signed=self.directory/'signed.nupkg'
        with zipfile.ZipFile(self.package) as source,zipfile.ZipFile(signed,'w') as target:
            for name in source.namelist():target.writestr(name, source.read(name))
            target.writestr('.signature.p7s',b'signature')
        verify_signed_package(self.package,signed)
        with zipfile.ZipFile(signed,'a') as target:target.writestr('unexpected.txt','changed')
        with self.assertRaises(ValueError):verify_signed_package(self.package,signed)

class PublisherRevisionTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        self.git('init', '-q')
        self.git('config', 'user.name', 'Release fixture')
        self.git('config', 'user.email', 'fixture@example.invalid')
        (self.root/'build').mkdir()
        (self.root/'build/Version.props').write_text('6.2.7')
        self.source = self.commit('candidate')

    def git(self, *args):
        return subprocess.check_output(['git', *args], cwd=self.root, text=True).strip()

    def commit(self, message):
        self.git('add', '-A')
        self.git('commit', '-qm', message)
        return self.git('rev-parse', 'HEAD')

    def verify(self, publisher):
        from verify_release_artifact import verify_publisher_revision
        verify_publisher_revision(self.root, self.source, publisher)

    def test_accepts_the_candidate_and_a_release_tool_only_descendant(self):
        self.verify(self.source)
        (self.root/'scripts/release').mkdir(parents=True)
        (self.root/'scripts/release/verify_release_artifact.py').write_text('UTF-8 repair')
        self.verify(self.commit('repair publisher'))

    def test_rejects_version_or_product_changes_after_the_candidate(self):
        for name in ('build/Version.props', 'src/Icon.cs'):
            with self.subTest(name=name):
                self.git('reset', '--hard', self.source)
                file = self.root/name
                file.parent.mkdir(parents=True, exist_ok=True)
                file.write_text('unverified change')
                publisher = self.commit('unverified product change')
                with self.assertRaises(ValueError): self.verify(publisher)

    def test_rejects_a_different_checkout_or_non_descendant_publisher(self):
        with self.assertRaises(ValueError): self.verify('b'*40)
        self.git('checkout', '--orphan', 'unrelated')
        self.git('rm', '-rf', '.')
        (self.root/'other.txt').write_text('other history')
        with self.assertRaises(ValueError): self.verify(self.commit('unrelated history'))

if __name__=='__main__':unittest.main()
