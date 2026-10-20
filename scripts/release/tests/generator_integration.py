"""Run explicitly after building the Release net10 generator."""
import json
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT=Path(__file__).resolve().parents[3]
DLL=ROOT/'.artifacts/bin/Release/net10.0/AtomUI.Icons.IconPark.Generator.dll'

class GeneratorInputTests(unittest.TestCase):
    def setUp(self):
        self.temporary=tempfile.TemporaryDirectory(prefix='iconpark-generator-')
        self.addCleanup(self.temporary.cleanup)
        self.root=Path(self.temporary.name)
        self.cwd=self.root/'.artifacts/bin/Release/net10.0';self.cwd.mkdir(parents=True)
        self.target=self.root/'src/AtomUI.Icons.IconPark/GeneratedIcons';self.target.mkdir(parents=True)
        self.sentinel=self.target/'sentinel.txt';self.sentinel.write_text('previous valid output')
        (self.root/'gallery/IconParkGallery/Models').mkdir(parents=True)
        source=self.root/'iconpark/source';source.mkdir(parents=True)
        self.config=source/'icons-config.json'
        entry=next(i for i in json.loads((ROOT/'iconpark/source/icons-config.json').read_text()) if i['name']=='ad-product')
        self.config.write_text(json.dumps([entry]))
        icons=self.root/'iconpark/packages/react/src/icons';icons.mkdir(parents=True)
        shutil.copyfile(ROOT/'iconpark/packages/react/src/icons/AdProduct.tsx',icons/'AdProduct.tsx')

    def run_generator(self):
        return subprocess.run(['dotnet',str(DLL)],cwd=self.cwd,capture_output=True,text=True)

    def test_source_metadata_does_not_deserialize_ui_runtime_objects(self):
        result=self.run_generator()
        self.assertEqual(0,result.returncode,result.stdout+result.stderr)
        generated=self.target/'AdProduct.g.cs'
        self.assertTrue(generated.exists())
        self.assertFalse((self.root/'src/AtomUI.Icons.IconPark/IconParkIconCatalog.g.cs').exists(),
                         'Gallery refactor must not introduce a new public icon catalog API')
        self.assertIn('HasGeneratedGeometryMetadata',generated.read_text())
        catalog=self.root/'gallery/IconParkGallery/Models/IconCategoryCatalog.g.cs'
        self.assertIn('"Abstract"',catalog.read_text())

    def test_invalid_source_preserves_previous_generated_output(self):
        self.config.write_text('{invalid json')
        result=self.run_generator()
        self.assertNotEqual(0,result.returncode)
        self.assertTrue(self.sentinel.exists(),'Invalid input must not clear the previous output')

if __name__=='__main__':unittest.main()
