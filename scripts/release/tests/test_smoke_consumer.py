import base64
import hashlib
import importlib.util
import json
import tempfile
import unittest
from pathlib import Path
from xml.etree import ElementTree as ET

SCRIPT = Path(__file__).resolve().parents[1] / 'smoke_consumer.py'
spec = importlib.util.spec_from_file_location('smoke_consumer', SCRIPT)
smoke = importlib.util.module_from_spec(spec)
spec.loader.exec_module(smoke)


class CandidateConsumerTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        self.package = self.root / 'AtomUI.Icons.IconPark.6.2.7.nupkg'
        self.package.write_bytes(b'exact candidate bytes')
        self.assets = self.root / 'project.assets.json'

    def write_assets(self, **changes):
        library = {'type': 'package', 'sha512': base64.b64encode(hashlib.sha512(self.package.read_bytes()).digest()).decode()}
        library.update(changes)
        self.assets.write_text(json.dumps({'libraries': {'AtomUI.Icons.IconPark/6.2.7': library}}))

    def test_accepts_only_the_exact_candidate_package_hash(self):
        self.write_assets()
        smoke.verify_candidate_assets(self.assets, self.package, '6.2.7')
        self.write_assets(sha512='other-published-package')
        with self.assertRaises(ValueError):
            smoke.verify_candidate_assets(self.assets, self.package, '6.2.7')

    def test_rejects_project_reference_and_missing_candidate(self):
        self.write_assets(type='project')
        with self.assertRaises(ValueError):
            smoke.verify_candidate_assets(self.assets, self.package, '6.2.7')
        self.assets.write_text('{"libraries": {}}')
        with self.assertRaises(ValueError):
            smoke.verify_candidate_assets(self.assets, self.package, '6.2.7')

    def test_source_mapping_reserves_iconpark_for_candidate_feed(self):
        config = self.root / 'NuGet.Config'
        smoke.write_source_config(config, self.root)
        xml = ET.parse(config).getroot()
        mappings = {source.attrib['key']: [p.attrib['pattern'] for p in source] for source in xml.findall('packageSourceMapping/packageSource')}
        self.assertEqual(['AtomUI.Icons.IconPark'], mappings['candidate'])
        self.assertEqual(['*'], mappings['nuget'])
        self.assertIsNotNone(xml.find('packageSources/clear'))


if __name__ == '__main__':
    unittest.main()
