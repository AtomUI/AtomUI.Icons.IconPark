import hashlib
import json
import sys
import tempfile
import unittest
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

if __name__=='__main__':unittest.main()
