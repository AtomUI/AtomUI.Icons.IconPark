#!/usr/bin/env python3
"""Read-only, deterministic AtomUI-aligned IconPark release resolution."""
from __future__ import annotations
import argparse
import json
from dataclasses import dataclass, asdict
from pathlib import Path
import release_core as core

@dataclass(frozen=True)
class ReleaseDecision:
    status: str
    atomui_version: str | None = None
    iconpark_version: str | None = None
    target_version: str | None = None
    avalonia_version: str | None = None
    repository_commit: str | None = None
    missing_packages: tuple[str, ...] = ()
    reason: str = ""

def resolve_release(package_indexes, nuspec):
    candidate = None
    missing = ()
    try:
        candidate = core._latest_stable("AtomUI.Core", core._package_versions(package_indexes, "AtomUI.Core"))
        missing = tuple(p for p in core.ATOMUI_PACKAGES if candidate not in package_indexes.get(p, ()))
        resolution = core.resolve_release(package_indexes, nuspec)
        return ReleaseDecision("release-required" if resolution.needs_release else "aligned",
            resolution.atomui_version, resolution.published_iconpark_version,
            resolution.target_iconpark_version, resolution.avalonia_version,
            resolution.atomui_repository_commit, (), "Resolved from NuGet metadata")
    except (core.ReleaseResolutionError, ValueError, TypeError) as error:
        return ReleaseDecision("blocked", atomui_version=candidate, missing_packages=missing, reason=str(error))

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--atomui-repo", type=Path)
    args = parser.parse_args()
    try:
        indexes = core._fetch_package_indexes()
        candidate = core._latest_stable("AtomUI.Core", core._package_versions(indexes, "AtomUI.Core"))
        result = resolve_release(indexes, core._fetch_atomui_core_nuspec(candidate))
        if args.atomui_repo and result.status != "blocked":
            core._verify_local_tag(args.atomui_repo, candidate, result.repository_commit)
    except Exception as error:
        result = ReleaseDecision("blocked", reason=str(error))
    print(json.dumps(asdict(result), indent=2))
    return 1 if result.status == "blocked" else 0

if __name__ == "__main__":
    raise SystemExit(main())
