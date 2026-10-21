# IconPark release checklist

## Resolve and audit

Run `python3 scripts/release/resolve_release_version.py` before changing `build/Version.props`. Optional `--atomui-repo /path/to/AtomUIV6` checks the local v<version> tag against the Core nuspec repository commit.

Statuses are `release-required`, `aligned`, `blocked`. All actual AtomUI dependencies must contain the exact latest stable Core candidate. Avalonia is derived from consistent net8.0/net10.0 Core dependency groups. When aligned, do not edit/release again; when blocked, report the missing package or metadata evidence.

Inspect git status, branch/upstream, previous tag range and current uncommitted changes separately. Audit public API removals/renames, icon names/defaults/geometry, TFM/dependency changes, package metadata and generated code. Check target absence in NuGet and local/remote tags. Never stage unrelated work or change `iconpark/` unless upstream synchronization was explicitly requested.

## Generation and local validation

Default Gallery builds use project references. To verify a particular packed candidate, use `-p:UsePublishedIconParkPackage=true`, an isolated NuGet cache and that exact local feed.

When generator/template/icon inputs change:

```sh
dotnet build src/AtomUI.Icons.IconPark.Generator/AtomUI.Icons.IconPark.Generator.csproj -c Release -f net10.0
(cd .artifacts/bin/Release/net10.0 && dotnet AtomUI.Icons.IconPark.Generator.dll)
```

Run again and require identical outputs. Gallery `GeneratedFiles` is a tracked review snapshot: back it up outside the repository, regenerate from an empty destination with a serialized Debug net10 rebuild, compare a second clean generation, then use `-p:EmitCompilerGeneratedFiles=false` for later verification. Do not hand-edit generated registrations.

```sh
python3 -m unittest discover -s scripts/release/tests -p 'test_*.py' -v
dotnet restore IconPark.slnx -p:Configuration=Release -p:EmitCompilerGeneratedFiles=false
dotnet build IconPark.slnx -c Release --no-restore -m:1 -nr:false -p:EmitCompilerGeneratedFiles=false
dotnet test tests/IconParkGallery.Tests/IconParkGallery.Tests.csproj -c Release --no-build --no-restore
```

Repeat Debug validation; report discovered test counts, not only exit codes. Verify the independent startup probe, Gallery launch, all four themes/languages, name and tag search, 96-item batches, copy race/failure/detachment, hover, viewport geometry, visible scrollbars and boundary chaining. Do not hide failures by disabling Motion or removing size/overflow constraints.

Pack the library only into a clean directory; use `validate_nupkg.py` with expected version, AtomUI version and source commit. Both net8.0 and net10.0 DLLs, aligned Core groups, LICENSE, README and logo must be present; Gallery/generator/temp files must be absent. `python3 scripts/release/smoke_consumer.py <feed> --version <version> --gallery gallery/IconParkGallery/IconParkGallery.csproj` compiles both consumer frameworks and the full Gallery with a fresh cache. Source mapping reserves the exact IconPark ID for this feed; project.assets.json must report a package reference and the candidate SHA-512. Restore the solution with default properties after the temporary cache is removed.

## Candidate build and promotion

For an authorized complete release, push the reviewed candidate commit before CI preflight; do not tag an unverified candidate. Dispatch the release workflow on a ref resolving to SourceRef, with `PublishToNuget=false` and full SourceRef. Only its successful NuGetPackages artifact is the authoritative publication candidate.

Download the artifact, retrieve the candidate run's JSON as `run.json` in that directory, and run:

```sh
python3 scripts/release/verify_release_artifact.py <candidate-directory> --source <full-sha> --run-id <candidate-run-id> --repository AtomUI/AtomUI.Icons.IconPark --version <version>
```

The tool verifies same-repository workflow provenance, successful run, full source SHA, version, one package, release-manifest.json and SHA256SUMS. Inspect/consume this exact package. A local build's different hash does not supersede the CI candidate.

Create and push an annotated `v<version>` tag for the verified source. Check the remote release branch/publisher SHA and peeled candidate tag SHA. Promote using `PublishToNuget=true`, unchanged SourceRef and CandidateRunId. Candidate builds require dispatch ref = SourceRef. Publication normally uses the same ref; a later publisher revision is allowed only when it descends from SourceRef and its entire diff is limited to the exact release-tool repair paths in verify_publisher_revision. Pass `--publisher-sha <workflow-sha>` to verify this checkout. Product source, build/Version.props and dependencies cannot change. Preserve the original tag and candidate hash; never retag or repack to repair publication tooling. This path downloads the previous run's artifact and must not restore, build or pack. No fixed extra confirmation is required when the current user explicitly requested the complete release.

Release completion is the successful publication GitHub Actions run, including its successful `dotnet nuget push` step. Record the run URL, version, candidate source/run/hash and pushed tag. Stop after this result: no nuget.org visibility checks, index polling, official-package downloads, signed-entry comparisons or verification-only dispatches are part of release completion.

NuGet push failures are fatal. If a workflow fails, inspect the failed step and report its actual outcome. An upload already accepted before a later, unrelated step failed must not be repeated; report the upload and workflow outcomes separately. Ambiguous upload results require investigation before any retry, not an automatic push. Never overwrite/move published versions or tags; correct forward under a separately authorized unused version.

Planning, compatibility review and dependency-only requests do not authorize remote release actions. For these, report completed local work and stop at the user's scope boundary.
