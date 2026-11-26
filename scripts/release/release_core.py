#!/usr/bin/env python3
"""Resolve the next IconPark release from public NuGet metadata."""

from __future__ import annotations

import json
import re
import subprocess
import sys
import urllib.error
import urllib.request
import xml.etree.ElementTree as ET
from dataclasses import asdict, dataclass
from pathlib import Path
from typing import Mapping, Optional, Sequence, Tuple


ATOMUI_PACKAGES = (
    "AtomUI.Core",
    "AtomUI.Desktop.Controls",
    "AtomUI.Generator",
    "AtomUI.Toolkits.GalleryBase",
    "AtomUI.Icons.Shared",
    "AtomUI.Icons.AntDesign",
    "AtomUI.Controls.I18n.PtBR",
    "AtomUI.Desktop.Controls.I18n.PtBR",
)
ANT_DESIGN_PACKAGES = ("AtomUI.DesignLanguages.AntDesign", "AtomUI.Desktop.Controls.Themes.AntDesign")
ICONPARK_PACKAGE = "AtomUI.Icons.IconPark"
NUGET_FLAT_CONTAINER = "https://api.nuget.org/v3-flatcontainer"
STABLE_VERSION_PATTERN = re.compile(
    r"^(?P<major>0|[1-9]\d*)\."
    r"(?P<minor>0|[1-9]\d*)\."
    r"(?P<patch>0|[1-9]\d*)"
    r"(?:\.(?P<revision>0|[1-9]\d*))?"
    r"(?:\+[0-9A-Za-z.-]+)?$"
)
DEPENDENCY_VERSION_PATTERN = re.compile(r"\d+\.\d+\.\d+(?:\.\d+)?")


class ReleaseResolutionError(ValueError):
    """A public release state is incomplete, inconsistent, or unsafe."""


@dataclass(frozen=True)
class ReleaseResolution:
    atomui_version: str
    avalonia_version: str
    published_iconpark_version: str
    target_iconpark_version: str
    atomui_repository_commit: str
    needs_release: bool

    def to_json_dict(self) -> Mapping[str, object]:
        values = asdict(self)
        return {
            "atomuiVersion": values["atomui_version"],
            "avaloniaVersion": values["avalonia_version"],
            "publishedIconParkVersion": values["published_iconpark_version"],
            "targetIconParkVersion": values["target_iconpark_version"],
            "atomuiRepositoryCommit": values["atomui_repository_commit"],
            "needsRelease": values["needs_release"],
        }


def _parse_stable_version(version: str) -> Optional[Tuple[int, int, int, int]]:
    match = STABLE_VERSION_PATTERN.fullmatch(version.strip())
    if match is None:
        return None
    return (
        int(match.group("major")),
        int(match.group("minor")),
        int(match.group("patch")),
        int(match.group("revision") or 0),
    )


def _latest_stable(package_id: str, versions: Sequence[str]) -> str:
    stable_versions = [
        (parsed, version)
        for version in versions
        if (parsed := _parse_stable_version(version)) is not None
    ]
    if not stable_versions:
        raise ReleaseResolutionError(f"{package_id} has no stable versions")
    return max(stable_versions, key=lambda item: item[0])[1]


def _package_versions(
    package_indexes: Mapping[str, Sequence[str]], package_id: str
) -> Sequence[str]:
    by_lower_name = {name.lower(): versions for name, versions in package_indexes.items()}
    try:
        return by_lower_name[package_id.lower()]
    except KeyError as error:
        raise ReleaseResolutionError(f"missing NuGet index for {package_id}") from error


def _required_atomui_packages(version: str) -> tuple[str, ...]:
    parsed = _parse_stable_version(version)
    if parsed is not None and parsed >= (6, 3, 0, 0):
        return (*ATOMUI_PACKAGES, *ANT_DESIGN_PACKAGES)
    return ATOMUI_PACKAGES


def _missing_atomui_packages(package_indexes: Mapping[str, Sequence[str]], version: str) -> tuple[str, ...]:
    by_lower_name = {name.lower(): versions for name, versions in package_indexes.items()}
    return tuple(package for package in _required_atomui_packages(version)
                 if version not in by_lower_name.get(package.lower(), ()))


def _dependency_version(raw_version: str, dependency_id: str) -> str:
    match = re.fullmatch(r"\[?(\d+\.\d+\.\d+(?:\.\d+)?)\]?", raw_version)
    if match is None:
        raise ReleaseResolutionError(
            f"{dependency_id} has an unsupported dependency version: {raw_version}"
        )
    return match.group(1)


def _nuspec_metadata(atomui_core_nuspec: str) -> Tuple[str, str, str]:
    try:
        root = ET.fromstring(atomui_core_nuspec)
    except ET.ParseError as error:
        raise ReleaseResolutionError(f"invalid AtomUI.Core nuspec: {error}") from error

    metadata = root.find("{*}metadata")
    if metadata is None:
        raise ReleaseResolutionError("AtomUI.Core nuspec is missing metadata")

    version_element = metadata.find("{*}version")
    repository_element = metadata.find("{*}repository")
    nuspec_version = (version_element.text or "").strip() if version_element is not None else ""
    repository_commit = (
        repository_element.attrib.get("commit", "").strip()
        if repository_element is not None
        else ""
    )
    if not nuspec_version:
        raise ReleaseResolutionError("AtomUI.Core nuspec is missing its version")
    if not repository_commit:
        raise ReleaseResolutionError("AtomUI.Core nuspec is missing its repository commit")

    avalonia_by_framework = {}
    for group in metadata.findall(".//{*}dependencies/{*}group"):
        framework = group.attrib.get("targetFramework", "unspecified")
        for dependency in group.findall("{*}dependency"):
            if dependency.attrib.get("id", "").lower() == "avalonia":
                raw_version = dependency.attrib.get("version", "")
                avalonia_by_framework[framework] = _dependency_version(
                    raw_version, "Avalonia"
                )

    if not {"net8.0", "net10.0"}.issubset(avalonia_by_framework):
        raise ReleaseResolutionError("AtomUI.Core requires net8.0 and net10.0 Avalonia groups")
    if not avalonia_by_framework:
        raise ReleaseResolutionError("AtomUI.Core nuspec has no Avalonia dependency")
    avalonia_versions = set(avalonia_by_framework.values())
    if len(avalonia_versions) != 1:
        details = ", ".join(
            f"{framework}={version}"
            for framework, version in sorted(avalonia_by_framework.items())
        )
        raise ReleaseResolutionError(
            f"AtomUI.Core Avalonia versions differ across TFM groups: {details}"
        )

    return nuspec_version, avalonia_versions.pop(), repository_commit


def resolve_release(
    package_indexes: Mapping[str, Sequence[str]], atomui_core_nuspec: str
) -> ReleaseResolution:
    atomui_version = _latest_stable("AtomUI.Core", _package_versions(package_indexes, "AtomUI.Core"))
    missing = _missing_atomui_packages(package_indexes, atomui_version)
    if missing:
        raise ReleaseResolutionError(
            "AtomUI latest stable versions differ: missing " + atomui_version + " in " + ", ".join(missing))

    nuspec_version, avalonia_version, repository_commit = _nuspec_metadata(
        atomui_core_nuspec
    )
    if nuspec_version != atomui_version:
        raise ReleaseResolutionError(
            f"AtomUI.Core nuspec version {nuspec_version} does not match {atomui_version}"
        )

    published_iconpark_version = _latest_stable(
        ICONPARK_PACKAGE, _package_versions(package_indexes, ICONPARK_PACKAGE)
    )
    atomui_comparable = _parse_stable_version(atomui_version)
    iconpark_comparable = _parse_stable_version(published_iconpark_version)
    if atomui_comparable is None or iconpark_comparable is None:
        raise ReleaseResolutionError("resolved package versions must be stable")
    if iconpark_comparable > atomui_comparable:
        raise ReleaseResolutionError(
            f"IconPark {published_iconpark_version} is ahead of AtomUI {atomui_version}"
        )

    return ReleaseResolution(
        atomui_version=atomui_version,
        avalonia_version=avalonia_version,
        published_iconpark_version=published_iconpark_version,
        target_iconpark_version=atomui_version,
        atomui_repository_commit=repository_commit,
        needs_release=iconpark_comparable < atomui_comparable,
    )


def _read_json(url: str) -> Mapping[str, object]:
    request = urllib.request.Request(url, headers={"User-Agent": "IconPark-release-resolver"})
    try:
        with urllib.request.urlopen(request, timeout=30) as response:
            return json.loads(response.read().decode("utf-8"))
    except (OSError, urllib.error.URLError, json.JSONDecodeError) as error:
        raise ReleaseResolutionError(f"failed to read {url}: {error}") from error


def _read_text(url: str) -> str:
    request = urllib.request.Request(url, headers={"User-Agent": "IconPark-release-resolver"})
    try:
        with urllib.request.urlopen(request, timeout=30) as response:
            return response.read().decode("utf-8")
    except (OSError, urllib.error.URLError, UnicodeDecodeError) as error:
        raise ReleaseResolutionError(f"failed to read {url}: {error}") from error


def _fetch_package_indexes() -> Mapping[str, Sequence[str]]:
    package_indexes = {}
    for package_id in (*ATOMUI_PACKAGES, *ANT_DESIGN_PACKAGES, ICONPARK_PACKAGE):
        url = f"{NUGET_FLAT_CONTAINER}/{package_id.lower()}/index.json"
        document = _read_json(url)
        versions = document.get("versions")
        if not isinstance(versions, list) or not all(
            isinstance(version, str) for version in versions
        ):
            raise ReleaseResolutionError(f"invalid NuGet index for {package_id}")
        package_indexes[package_id] = versions
    return package_indexes


def _fetch_atomui_core_nuspec(version: str) -> str:
    url = (
        f"{NUGET_FLAT_CONTAINER}/atomui.core/{version}/"
        f"atomui.core.nuspec"
    )
    return _read_text(url)


def _verify_local_tag(
    atomui_repo: Path, version: str, expected_commit: str
) -> Optional[str]:
    if not atomui_repo.is_dir():
        raise ReleaseResolutionError(f"AtomUI repository does not exist: {atomui_repo}")
    probe = subprocess.run(
        ["git", "-C", str(atomui_repo), "rev-parse", "--is-inside-work-tree"],
        capture_output=True,
        text=True,
        check=False,
    )
    if probe.returncode != 0:
        raise ReleaseResolutionError(f"not a Git repository: {atomui_repo}")

    result = subprocess.run(
        ["git", "-C", str(atomui_repo), "rev-parse", f"v{version}^{{}}"],
        capture_output=True,
        text=True,
        check=False,
    )
    if result.returncode != 0:
        return None
    local_commit = result.stdout.strip()
    if local_commit.lower() != expected_commit.lower():
        raise ReleaseResolutionError(
            f"AtomUI v{version} resolves to {local_commit}, but NuGet records {expected_commit}"
        )
    return local_commit


def _parse_args(arguments: Sequence[str]) -> Optional[Path]:
    if not arguments:
        return None
    if len(arguments) == 2 and arguments[0] == "--atomui-repo":
        return Path(arguments[1]).expanduser().resolve()
    raise ReleaseResolutionError(
        "usage: resolve_atomui_release.py [--atomui-repo PATH]"
    )


def main(arguments: Sequence[str]) -> int:
    try:
        atomui_repo = _parse_args(arguments)
        package_indexes = _fetch_package_indexes()
        atomui_version = _latest_stable(
            "AtomUI.Core", _package_versions(package_indexes, "AtomUI.Core")
        )
        nuspec = _fetch_atomui_core_nuspec(atomui_version)
        resolution = resolve_release(package_indexes, nuspec)
        if atomui_repo is not None:
            _verify_local_tag(
                atomui_repo,
                resolution.atomui_version,
                resolution.atomui_repository_commit,
            )
        print(json.dumps(resolution.to_json_dict(), indent=2, sort_keys=True))
        return 0
    except ReleaseResolutionError as error:
        print(f"release resolution blocked: {error}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
