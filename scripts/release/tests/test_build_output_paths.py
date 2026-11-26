import json
import subprocess
import unittest
from pathlib import Path


REPOSITORY = Path(__file__).resolve().parents[3]


class BuildOutputPathsTests(unittest.TestCase):
    def test_projects_evaluate_to_the_shared_artifacts_layout(self):
        projects = (
            "src/AtomUI.Icons.IconPark/AtomUI.Icons.IconPark.csproj",
            "src/AtomUI.Icons.IconPark.Generator/AtomUI.Icons.IconPark.Generator.csproj",
            "gallery/IconParkGallery.Desktop/IconParkGallery.Desktop.csproj",
        )
        for project in projects:
            for configuration in ("Debug", "Release"):
                with self.subTest(project=project, configuration=configuration):
                    result = subprocess.run([
                        "dotnet", "msbuild", str(REPOSITORY / project), "-nologo",
                        f"-p:Configuration={configuration}", "-p:TargetFramework=net11.0",
                        "-getProperty:TargetFrameworks,OutputPath,BaseIntermediateOutputPath,IntermediateOutputPath,PackageOutputPath",
                    ], capture_output=True, text=True, check=True)
                    actual = json.loads(result.stdout)["Properties"]
                    frameworks = "net11.0" if configuration == "Debug" else "net11.0;net10.0;net8.0"
                    self.assertEqual(frameworks, actual["TargetFrameworks"])
                    artifacts = REPOSITORY / ".artifacts"
                    intermediate = artifacts / Path(project).stem / "obj"
                    expected = {
                        "OutputPath": artifacts / "bin" / configuration / "net11.0",
                        "BaseIntermediateOutputPath": intermediate,
                        "IntermediateOutputPath": intermediate / configuration / "net11.0",
                        "PackageOutputPath": artifacts / "Nuget" / configuration,
                    }
                    for name, path in expected.items():
                        self.assertEqual(path.resolve(), Path(actual[name]).resolve(), name)


if __name__ == "__main__":
    unittest.main()
