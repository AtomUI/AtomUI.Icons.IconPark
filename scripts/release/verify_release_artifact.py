#!/usr/bin/env python3
"""Verify a successful same-repository release candidate, or NuGet's signed copy."""
from __future__ import annotations
import argparse
import hashlib
import json
import re
import zipfile
from pathlib import Path
from validate_nupkg import validate_package, find_single_package


def verify_release_artifact(directory: Path, expected_source: str, expected_run_id: str,
                            expected_repository: str, expected_version: str | None = None):
    if not re.fullmatch(r'[a-fA-F0-9]{40}', expected_source) or not str(expected_run_id).isdigit():
        raise ValueError('A full source SHA and numeric candidate run ID are required')
    directory = Path(directory)
    manifest = json.loads((directory/'release-manifest.json').read_text())
    run = json.loads((directory/'run.json').read_text())
    if (str(run.get('id')) != str(expected_run_id) or run.get('status') != 'completed'
        or run.get('conclusion') != 'success' or run.get('head_sha','').lower() != expected_source.lower()
        or run.get('repository',{}).get('full_name') != expected_repository
        or run.get('path') != '.github/workflows/release-iconpark.yml'
        or run.get('event') != 'workflow_dispatch'):
        raise ValueError('Candidate run provenance does not match the successful release workflow')
    if (str(manifest.get('run_id')) != str(expected_run_id)
        or manifest.get('source_commit','').lower() != expected_source.lower()
        or manifest.get('package_id') != 'AtomUI.Icons.IconPark'
        or manifest.get('version') != manifest.get('atomui_version')
        or expected_version is not None and manifest.get('version') != expected_version):
        raise ValueError('Candidate manifest does not match the requested release')
    package = find_single_package(directory)
    digest = hashlib.sha256(package.read_bytes()).hexdigest()
    checksum = (directory/'SHA256SUMS').read_text().strip()
    if digest != manifest.get('package_sha256') or checksum != f'{digest}  {package.name}':
        raise ValueError('Candidate artifact checksum mismatch')
    return validate_package(package, manifest['version'], manifest['atomui_version'], expected_source)


def verify_signed_package(candidate: Path, signed: Path):
    with zipfile.ZipFile(candidate) as original, zipfile.ZipFile(signed) as published:
        baseline = original.namelist(); actual = published.namelist()
        if len(actual) != len(set(actual)) or set(actual) - set(baseline) not in (set(), {'.signature.p7s'}):
            raise ValueError('Published package has unexpected additional entries')
        if not set(baseline).issubset(actual):
            raise ValueError('Published package lost original entries')
        for name in baseline:
            if original.read(name) != published.read(name):
                raise ValueError(f'Published entry changed: {name}')


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('directory',type=Path)
    parser.add_argument('--source',required=True)
    parser.add_argument('--run-id',required=True)
    parser.add_argument('--repository',required=True)
    parser.add_argument('--version',required=True)
    parser.add_argument('--signed-package',type=Path)
    args=parser.parse_args()
    try:
        report=verify_release_artifact(args.directory,args.source,args.run_id,args.repository,args.version)
        if args.signed_package: verify_signed_package(find_single_package(args.directory),args.signed_package)
    except (OSError,ValueError,KeyError,TypeError,zipfile.BadZipFile) as error:
        parser.exit(1,f'Artifact verification failed: {error}\n')
    print(json.dumps({'version':report.version,'sha256':report.sha256,'source_commit':report.repository_commit}))
    return 0

if __name__=='__main__':raise SystemExit(main())
