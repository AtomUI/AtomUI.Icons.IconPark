#!/usr/bin/env python3
"""Compile consumers and the Gallery against the exact candidate package bytes."""
import argparse
import base64
import hashlib
import json
import os
import subprocess
import tempfile
from pathlib import Path
from xml.sax.saxutils import escape
from validate_nupkg import FRAMEWORKS, PACKAGE_ID

def write_source_config(path, feed):
    path.write_text(f'''<configuration><packageSources><clear />
<add key="candidate" value="{escape(str(feed.resolve()))}" />
<add key="nuget" value="https://api.nuget.org/v3/index.json" />
</packageSources><packageSourceMapping><clear />
<packageSource key="candidate"><package pattern="AtomUI.Icons.IconPark" /></packageSource>
<packageSource key="nuget"><package pattern="*" /></packageSource>
</packageSourceMapping></configuration>''')

def verify_candidate_assets(assets, candidate, version, frameworks):
    resolved = json.loads(assets.read_text(encoding='utf-8-sig'))
    package_key = f'{PACKAGE_ID}/{version}'
    library = resolved['libraries'].get(package_key)
    expected_hash = base64.b64encode(hashlib.sha512(candidate.read_bytes()).digest()).decode()
    if not library or library.get('type') != 'package' or library.get('sha512') != expected_hash:
        raise ValueError(f'{assets}: restored IconPark must be the exact candidate package')
    for framework in frameworks:
        compile_assets = resolved['targets'].get(framework, {}).get(package_key, {}).get('compile', {})
        if f'lib/{framework}/{PACKAGE_ID}.dll' not in compile_assets:
            raise ValueError(f'{assets}: {framework} must compile against its own IconPark assembly')
    print(f'Candidate SHA-512 and compile assets verified for {", ".join(frameworks)}: {assets}')

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('feed',type=Path)
    parser.add_argument('--version',required=True)
    parser.add_argument('--gallery',type=Path,help='Compile the full Gallery using the candidate PackageReference')
    args=parser.parse_args()
    # Avalonia's telemetry collector and persistent MSBuild workers can keep DLLs
    # from the temporary package cache locked after a build on Windows.
    consumer_env = {**os.environ, 'AVALONIA_TELEMETRY_OPTOUT': '1'}
    packages = list(args.feed.glob('*.nupkg'))
    if len(packages) != 1:
        raise ValueError('Candidate feed must contain exactly one nupkg')
    candidate = packages[0]
    with tempfile.TemporaryDirectory(prefix='iconpark-consumer-') as temp:
        root=Path(temp)
        config=root/'NuGet.Config'
        write_source_config(config,args.feed)
        for framework in FRAMEWORKS:
            project=root/framework;project.mkdir()
            (project/'Smoke.csproj').write_text(f'''<Project Sdk="Microsoft.NET.Sdk"><PropertyGroup><TargetFramework>{framework}</TargetFramework><RestorePackagesPath>{escape(str(root/'packages'))}</RestorePackagesPath></PropertyGroup><ItemGroup><PackageReference Include="AtomUI.Icons.IconPark" Version="{escape(args.version)}" /></ItemGroup></Project>''')
            (project/'Smoke.cs').write_text('''using AtomUI.Controls;
using AtomUI.Icons.IconPark;
public static class Smoke {
 public static IconParkIcon Create(IconThemeType theme) => new AdProduct { IconTheme = theme };
 public static IconParkIcon[] All() => new[] { Create(IconThemeType.Outlined), Create(IconThemeType.Filled), Create(IconThemeType.TwoTone), Create(IconThemeType.MultiColor) };
}''')
            subprocess.run(['dotnet','restore',str(project/'Smoke.csproj'),'--no-cache','--configfile',str(config),'--disable-build-servers'],check=True,env=consumer_env)
            verify_candidate_assets(project/'obj'/'project.assets.json',candidate,args.version,(framework,))
            subprocess.run(['dotnet','build',str(project/'Smoke.csproj'),'--no-restore','-c','Release','--disable-build-servers'],check=True,env=consumer_env)
        if args.gallery:
            properties=['-p:Configuration=Release','-p:UsePublishedIconParkPackage=true',
                        '-p:EmitCompilerGeneratedFiles=false',f'-p:RestorePackagesPath={root / "packages"}']
            subprocess.run(['dotnet','restore',str(args.gallery),'--no-cache','--configfile',str(config),'--disable-build-servers',*properties],check=True,env=consumer_env)
            assets=subprocess.check_output(['dotnet','msbuild',str(args.gallery),'-nr:false','-getProperty:ProjectAssetsFile',*properties],text=True,env=consumer_env).strip()
            verify_candidate_assets(Path(assets),candidate,args.version,FRAMEWORKS)
            subprocess.run(['dotnet','build',str(args.gallery),'-c','Release','--no-restore','-m:1','--disable-build-servers',*properties],check=True,env=consumer_env)
    return 0
if __name__=='__main__':raise SystemExit(main())
