# IconPark Gallery validation

Use the current `build/Version.props`; historical plan versions are not a source of release truth.

## Local commands

Run from the repository root with a stable .NET 11 SDK. `dotnet --version` should report `11.0.x`. Debug and the Gallery tests use `net11.0`. Release produces `net11.0`, `net10.0`, and `net8.0` assets.

```sh
python3 scripts/release/resolve_release_version.py --atomui-repo /path/to/AtomUIV6
python3 -m unittest discover -s scripts/release/tests -p 'test_*.py' -v
python3 -m unittest discover -s .agents/skills/version-release/tests -p 'test_*.py' -v
```

For each configuration Debug and Release, restore with `-p:Configuration=<configuration> -p:EmitCompilerGeneratedFiles=false`, build `IconPark.slnx` with `-m:1 -nr:false --no-restore`, and run `dotnet test tests/IconParkGallery.Tests/IconParkGallery.Tests.csproj -c <configuration> --no-build --no-restore`. Record discovered/passed counts; zero tests are not acceptance.

The startup test launches a separate filtered test process before platform initialization, checks Dispatcher.FromThread before and after pure configuration, and requires a deliberately eager AvaloniaObject control to fail. This prevents an already initialized headless application from hiding startup ordering regressions.

Geometry coverage includes the real WorkspaceWindow, titlebar/menu, sidebar/footer separation and collapse behavior at 1300×900, 1040×720 and 520-wide compact windows. A collapsed responsive sidebar intentionally hides its footer. Windows CSD can host its configured titlebar outside the client visual tree; tests observe NotifyConfigureTitleBar without altering production UI.

Catalog tests cover four themes, name/tag queries, 96-item batches, full icon hit targets, visible scrollbars, search/condition scroll reset, route disposal and latest-copy feedback. Community tests preserve the reference content/QR bounds and narrow horizontal/vertical reachability. Overview tests cover runtime Banner resources, dynamic installation strings and internal navigation.

## Generation

CI initializes the pinned `iconpark` Git submodule during candidate checkout; generator integration fixtures read its metadata and TSX input. Do not update the submodule revision as part of release validation.

Run the Release `net11.0` generator from `.artifacts/bin/Release/net11.0`, since it resolves source paths relative to that working directory. Compare two runs and inspect any changed generated output. After building the generator, `python3 scripts/release/tests/generator_integration.py -v` checks runtime JSON isolation, preservation of valid output on invalid input, and the public catalog API boundary.

Back up Gallery GeneratedFiles outside the repository, regenerate Debug `net11.0` from an empty directory with serialized Rebuild, repeat from empty and compare hashes. Later builds disable compiler output emission to preserve the accepted snapshot.

## Package and CI

Pack only the library into a fresh directory. Validate using `scripts/release/validate_nupkg.py` with exact expected version, AtomUI dependency and source SHA. Then run:

```sh
python3 scripts/release/smoke_consumer.py /path/to/candidate-feed --version <version> --gallery gallery/IconParkGallery/IconParkGallery.csproj
```

This reserves the exact IconPark ID for the candidate feed through `PackageSourceMapping` and restores into an empty temporary cache. It checks the package reference and SHA-512, verifies that each framework selects its matching IconPark DLL, and builds `net11.0`, `net10.0`, and `net8.0` consumers plus the full Release Gallery. The temporary builds disable Avalonia build telemetry and persistent build servers so Windows can remove the cache DLLs. Restore the solution with default properties after the temporary cache is removed.

Preflight workflow: SourceRef is the full verified commit; dispatch ref resolves to that SHA; PublishToNuget=false. Promotion: same SourceRef plus successful CandidateRunId and PublishToNuget=true. Publication checks out the workflow SHA. If it differs from candidate SourceRef, the verifier requires candidate ancestry and an exact allowlist of release-tool-only repairs; version/dependency/product changes are rejected. This permits repairing a publisher while preserving the original tag and validated package. The published tag always peels to candidate SourceRef, not a later publisher repair commit. Read API/manifest JSON as UTF-8 independently of Windows locale. Validate run.json, manifest, SHA256SUMS and the single package before promotion. Release completion is the successful publication GitHub Actions run, including the upload step. Do not poll nuget.org, wait for index propagation, download an official package or dispatch a post-publication verification run. Push failures remain fatal; inspect failed/ambiguous upload logs before considering a retry, and never repeat an already accepted upload just because a later step failed. Actual online CI requires separate remote-action authorization.

The NuGet trusted publishing policy matches repository `AtomUI/AtomUI.Icons.IconPark`, workflow file `release-iconpark.yml`, and GitHub environment `production`. Its scope is new versions of `AtomUI.Icons.IconPark`. Only the publish job requests an OIDC token, after the candidate artifact and tag pass verification.

## Desktop evidence

Use the scripted-visual-acceptance skill. Screenshots/video/helper binaries stay in its registered repository-external temporary directory, are actually viewed, and are removed after textual observations are recorded. Product Banner/Logo/QR assets are permanent application resources, not evidence screenshots.

At normal and compact window sizes, exercise sidebar expand/collapse, beginning/end categories, search/clear, all four themes, real copying, menu/theme/language controls, inner scrolling and boundaries. Preserve Motion and 96-item batches during continuous hover. Event posting alone does not prove arrival or visible state change. Native results cannot be inferred from headless tests; unexecuted platforms and missing evidence remain explicit limitations.

Current execution counts and native observations are recorded in `docs/superpowers/progress/2026-10-20-iconpark-refactor.md`, including any tests or CI checks not run.
