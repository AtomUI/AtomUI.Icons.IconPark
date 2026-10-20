> Historical plan: superseded by the 2026-10-20 material-pattern-iconpark-refactor design and plan. Use the current release skill for authorization and artifact promotion.

# AtomUI-Aligned IconPark Release Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Make “发布新版本” resolve the latest complete stable AtomUI release, align IconPark to it, migrate the Gallery to matching GalleryBase infrastructure, validate one package artifact, and publish that artifact after one final confirmation.

**Architecture:** A read-only skill helper resolves authoritative NuGet versions and emits JSON consumed by the release skill. The Gallery becomes an IconPark product module on `AtomUI.Toolkits.GalleryBase`; a hardened workflow builds, validates, stores, and publishes one artifact without rebuilding it.

**Tech Stack:** Python 3 standard library, .NET 10/.NET 8, Avalonia 12, AtomUI 6, ReactiveUI, xUnit v3, Avalonia Headless, PowerShell, GitHub Actions, NuGet V3 API.

**Spec:** `docs/superpowers/specs/2026-10-19-atomui-aligned-release-design.md`

## Global Constraints

- Follow stable AtomUI releases only; reject every prerelease suffix.
- For a release, `IconParkVersion` must equal `AtomUIVersion`.
- Derive `AvaloniaVersion` from both `AtomUI.Core` nuspec TFM groups and require agreement.
- Use public GalleryBase APIs and inspect `/Users/chinboy/Projects/dotnet/AtomUIV6` only through the matching immutable tag.
- Preserve the dirty working tree; never reset, clean broadly, overwrite, or stage unrelated changes.
- Rename the current category/theme `Navigation` control to `IconFilterPanel`; do not remove its UX.
- Never reuse a published package version or move a pushed release tag.
- Tasks 1–7 end in reviewed diff checkpoints. No commit, tag, push, dispatch, or publication occurs before the Task 8 release gate.

## Review Focus

- One AtomUI package ahead of its siblings must block instead of silently choosing an older intersection: Task 1 test `test_incomplete_latest_family_is_blocking`.
- Different `net8.0`/`net10.0` Avalonia dependencies must block before edits: Task 1 test `test_mismatched_avalonia_groups_are_blocking`.
- The GalleryBase migration must preserve category/theme filtering and scrolling: Task 4 tests plus Task 6 visual acceptance.
- Release validation must prove the Gallery consumed the exact local candidate, not a global-cache copy: Task 8 inspects isolated `project.assets.json`.
- Publish must consume the build artifact and fail on push errors: Task 7 workflow contract tests.

---

### Task 1: Implement the read-only release resolver

**Files:**
- Create: `.agents/skills/version-release/scripts/resolve_atomui_release.py`
- Create: `.agents/skills/version-release/tests/test_resolve_atomui_release.py`
- Create: `.agents/skills/version-release/tests/fixtures/package-indexes.json`
- Create: `.agents/skills/version-release/tests/fixtures/atomui-core-6.2.6.nuspec`

**Interfaces:**
- Produces `ReleaseResolution(atomui_version, avalonia_version, published_iconpark_version, target_iconpark_version, atomui_repository_commit, needs_release)`.
- Produces `resolve_release(package_indexes: Mapping[str, Sequence[str]], atomui_core_nuspec: str) -> ReleaseResolution`.
- CLI: `python3 resolve_atomui_release.py [--atomui-repo PATH]`; JSON on stdout, diagnostics on stderr, nonzero exit on blocking states.

- [ ] Write `unittest` cases for the 6.2.6/12.1.4/6.1.3 happy path, prerelease exclusion, incomplete latest package family, mismatched Avalonia TFM groups, already aligned, IconPark ahead, and nuspec repository commit extraction.
- [ ] Run `python3 -m unittest discover -s .agents/skills/version-release/tests -p 'test_resolve_atomui_release.py' -v`; expect failure because the module is absent.
- [ ] Implement the pure resolver and NuGet adapter with `dataclasses`, `json`, `pathlib`, `re`, `subprocess`, `urllib.request`, and `xml.etree.ElementTree`; add no third-party dependency.
- [ ] Require `AtomUI.Core`, `AtomUI.Desktop.Controls`, `AtomUI.Generator`, and `AtomUI.Toolkits.GalleryBase` to have the same latest stable version; compare an optional local tag commit with the nuspec commit.
- [ ] Run the unit tests and live probe with `--atomui-repo /Users/chinboy/Projects/dotnet/AtomUIV6`; expect target `6.2.6`, Avalonia `12.1.4`, published IconPark `6.1.3`, matching commit, `needsRelease: true`.
- [ ] Run `git diff --check -- .agents/skills/version-release` and record the checkpoint without committing.

### Task 2: Encode the aligned-release policy in the skill

**Files:**
- Modify: `.agents/skills/version-release/SKILL.md`
- Modify: `.agents/skills/version-release/references/release-checklist.md`
- Create: `.agents/skills/version-release/tests/test_skill_contract.py`

**Interfaces:**
- Consumes Task 1 JSON.
- Produces “发布新版本” → resolve → local migrate/test/package → one final release gate.

- [ ] Write contract tests asserting resolver-first execution, stable-only equality, Avalonia derivation, already-aligned/occupied stops, GalleryBase/tag requirements, one final gate, same-artifact publication, and existing tag/version-reuse prohibitions.
- [ ] Run the contract test; expect failure because the current skill treats IconPark and AtomUI versions independently.
- [ ] Rewrite the concise entry and detailed checklist. Remove the independent-version rule without weakening uniqueness, dirty-tree, or publication safeguards.
- [ ] Run all skill tests, `quick_validate.py .agents/skills/version-release`, and `git diff --check -- .agents/skills/version-release`; expect PASS and `Skill is valid!`.
- [ ] Review only `.agents/skills/version-release/**` and record the checkpoint without committing.

### Task 3: Add GalleryBase and the headless test foundation

**Files:**
- Modify: `Directory.Packages.props`
- Modify: `IconPark.slnx`
- Modify: `gallery/IconParkGallery/IconParkGallery.csproj`
- Create: `tests/IconParkGallery.Tests/IconParkGallery.Tests.csproj`
- Create: `tests/IconParkGallery.Tests/AvaloniaTestApp.cs`
- Create: `tests/IconParkGallery.Tests/GlobalUsings.cs`
- Create: `tests/IconParkGallery.Tests/Toolkits/IconParkGalleryModuleTests.cs`
- Create: `gallery/IconParkGallery/IconParkGalleryModule.cs`

**Interfaces:**
- Add `AtomUI.Toolkits.GalleryBase=$(AtomUIVersion)`.
- Produce `IconParkGalleryModule.CreateConfiguration()`, `GetConfiguration()`, `Configure(GalleryBaseOptions)`, and `RegisterViews(DefaultViewLocator)`.

- [ ] Add central versions from AtomUI `v6.2.6`: `Avalonia.Headless.XUnit=$(AvaloniaVersion)`, `Microsoft.NET.Test.Sdk=18.3.0`, `Shouldly=4.3.0`, `xunit.v3=3.2.2`, `xunit.runner.visualstudio=3.1.5`. The test project references both `gallery/IconParkGallery/IconParkGallery.csproj` and `gallery/IconParkGallery.Desktop/IconParkGallery.Desktop.csproj`, plus Avalonia Headless/xUnit packages, and is added to `IconPark.slnx`.
- [ ] Write module tests asserting default route `Icons`, one matching navigation/route pair, Task 4 View/ViewModel types, branding `IconPark Icons Gallery`, source display disabled, and deterministic failure for invalid route configuration.
- [ ] Run the filtered module tests; expect failure because the module does not exist.
- [ ] Implement a lazy immutable descriptor set and the four module methods, using minimal Task 4 type stubs only where compilation requires them.
- [ ] Re-run the filtered tests; expect PASS with one route.
- [ ] Run `git diff --check` on these paths and record the checkpoint.

### Task 4: Adapt the icon browser into a GalleryBase route

**Files:**
- Create: `gallery/IconParkGallery/ShowCases/Icons/ViewModels/IconGalleryPageViewModel.cs`
- Create: `gallery/IconParkGallery/ShowCases/Icons/Views/IconGalleryPage.axaml`
- Create: `gallery/IconParkGallery/ShowCases/Icons/Views/IconGalleryPage.axaml.cs`
- Rename: `gallery/IconParkGallery/Controls/Navigation/` → `gallery/IconParkGallery/Controls/IconFilterPanel/`
- Rename contained `Navigation*` types/files to `IconFilterPanel*`; rename `NavigateRequestEventArgs` to `IconFilterChangedEventArgs`.
- Create: `tests/IconParkGallery.Tests/ShowCases/IconGalleryPageTests.cs`
- Create: `tests/IconParkGallery.Tests/Controls/IconFilterPanelTests.cs`

**Interfaces:**
- `IconGalleryPageViewModel(IScreen hostScreen, IconMetaInfoRepository? repository = null) : IRoutableViewModel` exposes `UrlPathSegment == "Icons"`, `HostScreen`, `IconInfoRepository`, and read-only `Categories`.
- `IconGalleryPage : GalleryReactiveUserControl<IconGalleryPageViewModel>`.
- `IconFilterPanel` preserves `Categories`, `Category`, `IconTheme`, localized labels, and emits `FilterChanged`.

- [ ] Write tests for repository creation/categories, name/tag filtering, incremental loading, default `Abstract` category, four icon themes, localized header refresh, shared page repository bindings, Headless clipboard copy, and copy feedback.
- [ ] Run the route/filter tests; expect failure because the final types do not exist.
- [ ] Perform the semantic rename without deleting category/theme behavior; update theme attributes, resource classes, namespaces, XAML, and localization references.
- [ ] Move repository initialization and icon-copy handling from `WorkspaceWindow` into `IconGalleryPage`; complete module route factories and ViewLocator registration.
- [ ] Run Task 3–4 tests; expect all PASS.
- [ ] Review the rename as a behavior-preserving move and record the checkpoint.

### Task 5: Replace the custom workspace lifecycle with GalleryBase

**Files:**
- Create: `gallery/IconParkGallery/Workspace/ViewModels/IconParkNavigationViewModel.cs`
- Create: `gallery/IconParkGallery/Workspace/Views/IconParkNavigation.axaml`
- Create: `gallery/IconParkGallery/Workspace/Views/IconParkNavigation.axaml.cs`
- Modify: `gallery/IconParkGallery/Workspace/ViewModels/WorkspaceWindowViewModel.cs`
- Modify: `gallery/IconParkGallery/Workspace/Views/WorkspaceWindow.axaml`
- Modify: `gallery/IconParkGallery/Workspace/Views/WorkspaceWindow.axaml.cs`
- Modify: `gallery/IconParkGallery.Desktop/GalleryApplication.cs`
- Modify: `gallery/IconParkGallery.Desktop/Program.cs`
- Create: `tests/IconParkGallery.Tests/Workspace/WorkspaceShellTests.cs`
- Create: `tests/IconParkGallery.Tests/Workspace/ApplicationBootstrapTests.cs`

**Interfaces:**
- `IconParkNavigationViewModel(IScreen) : GalleryNavigationViewModel`.
- `IconParkNavigation : GalleryReactiveUserControl<IconParkNavigationViewModel>, IGallerySidebarNavMenuHost`.
- `WorkspaceWindowViewModel() : GalleryWorkspaceViewModel` exposes `IconParkNavigation`.
- `Program.BuildAvaloniaApp(string[]? args = null) -> AppBuilder`.

- [ ] Write tests for GalleryBase inheritance, navigation adapter/command routing, exactly one `GalleryShellView`, removal of workspace-owned icon initialization/copy and duplicate commands, complete `GalleryApplication.Configure`, AtomUI platform detection, product ViewLocator registration, and Headless activation of route `Icons`.
- [ ] Run shell/bootstrap tests; expect failure on the current custom lifecycle.
- [ ] Build the navigation adapter and workspace shell using `GalleryShellView(IconParkGalleryModule.GetConfiguration(), navigationView, ViewModel.Router)` and deterministic disposal.
- [ ] Update bootstrap with application ID `IconParkGallery`, user theme directory, languages, desktop controls, `UseGalleryBase`, IconPark controls, `UseMainWindow`, and `UseAtomUIPlatformDetect`.
- [ ] Run the full `IconParkGallery.Tests` project; expect PASS.
- [ ] Verify GalleryBase owns shell behavior while `IconFilterPanel` owns icon filtering; record the checkpoint.

### Task 6: Remove legacy shell code and reconcile generated/UI output

**Files:**
- Delete after proof: unused `gallery/IconParkGallery/Workspace/Localization/WorkspaceWindow/**`
- Modify/Delete after proof: duplicated workspace title-bar theme/language code
- Regenerate: `gallery/IconParkGallery/GeneratedFiles/**`
- Create: `tests/IconParkGallery.Tests/Repository/LegacyShellContractTests.cs`

**Interfaces:**
- Produces a clean, repeatable generated snapshot for aligned version `6.2.6`.

- [ ] Write a boundary test proving workspace source has no local theme/language commands, repository initialization, or icon-click handling, while `IconFilterPanel` and all four localized category files remain.
- [ ] Run it; expect failure while old responsibilities remain.
- [ ] Remove only reference-proven obsolete shell code/resources, then make the boundary test pass.
- [ ] Move `GeneratedFiles` to a repository-external backup and rebuild from an empty destination with `dotnet build gallery/IconParkGallery/IconParkGallery.csproj -c Debug -f net10.0 -t:Rebuild -m:1 /p:BuildInParallel=false /p:UseSharedCompilation=false`.
- [ ] Preserve backup and partial output on failure. On success, compare all files and repeat from empty output to prove stability; keep the backup path through the release gate.
- [ ] Run full Gallery tests, `dotnet build IconPark.slnx -c Debug /p:EmitCompilerGeneratedFiles=false`, and `git diff --check`.
- [ ] Use the `scripted-visual-acceptance` skill on the real Gallery at normal/minimum sizes for light/dark/compact, languages, sidebar states, high DPI, filter/search, scrolling, and copy feedback. Any regression blocks release.
- [ ] Record generated reconciliation and visual evidence without committing.

### Task 7: Harden CI to publish the built artifact

**Files:**
- Modify: `.github/workflows/release-iconpark.yml`
- Create: `tests/IconParkGallery.Tests/Repository/ReleaseWorkflowContractTests.cs`

**Interfaces:**
- Required workflow input `TargetCommit` with no default; `PublishToNuget` defaults false.
- `build` produces artifact `NuGetPackages` containing exactly one `.nupkg` and `.sha256`.
- Conditional `publish` downloads that artifact and never restores, builds, or packs.

- [ ] Write text-level workflow tests for required immutable checkout, full tests/build/pack, exactly-one package, SHA upload, `publish needs build`, `download-artifact`, no pack in publish, no `--skip-duplicate`, no warning-only push, no local-publish script, and post-publish NuGet verification.
- [ ] Run the workflow tests; expect failure on default `main`, combined build/publish, duplicate skipping, and swallowed errors.
- [ ] Split `build` and `publish`; make PowerShell fail fast, validate/pack once, hash/upload once, and publish only the downloaded artifact.
- [ ] Add bounded NuGet-index polling and published nuspec checks for both TFM dependency groups.
- [ ] Run the full test project and `actionlint .github/workflows/release-iconpark.yml` when available; report unavailable syntax tooling explicitly.
- [ ] Review exact remote commands and record the checkpoint.

### Task 8: Build candidate 6.2.6 and execute the final release gate

**Files:**
- Modify: `build/Version.props`
- Inspect: `build/PackageMetaInfo.props`
- Inspect: `src/AtomUI.Icons.IconPark/AtomUI.Icons.IconPark.csproj`
- Stage only approved Task 1–7 paths, the version tuple, and regenerated snapshot

**Interfaces:**
- Produces exactly one `AtomUI.Icons.IconPark.6.2.6.nupkg`, SHA-256, and release-gate report.

- [ ] Re-run live resolution and uniqueness checks; require AtomUI/IconPark target `6.2.6`, Avalonia `12.1.4`, published IconPark `6.1.3`, and unused target tag/version.
- [ ] Set `AvaloniaVersion=12.1.4`, `AtomUIVersion=6.2.6`, and `IconParkVersion=6.2.6`; do not change `iconpark/` metadata.
- [ ] Clean only the package project’s Release outputs; build with generated emission disabled and pack with `--no-build` into an empty external directory.
- [ ] Require one package; inspect ID/version, DLL assembly/file/informational versions, `lib/net8.0`, `lib/net10.0`, both `AtomUI.Core 6.2.6` groups, license/readme/logo, exclusions, and SHA-256.
- [ ] Restore/build Release with a fresh `NUGET_PACKAGES`, local candidate source plus NuGet.org, `--no-cache --force-evaluate`, then inspect `output/IconParkGallery/obj/project.assets.json` for the exact local candidate.
- [ ] Build external `net8.0` and `net10.0` consumers that reference `IconParkIcon` and one generated icon from the exact local package.
- [ ] Stage only approved files and present one gate: staged diff/exclusions, resolver JSON, breaking audit, Gallery/generated/visual evidence, tests/builds, candidate path/content/hash, commit message `Release AtomUI.Icons.IconPark 6.2.6`, and exact commit/tag/push/dispatch/verification commands. Stop for confirmation.
- [ ] After confirmation, commit the exact staged diff, record full SHA, create annotated `v6.2.6`, push branch/tag without force, and dispatch the hardened workflow with `TargetCommit=<full-sha>` and `PublishToNuget=true`.
- [ ] Require successful workflow completion, remote branch/tag SHA equality, NuGet.org version/nuspec visibility, and downloaded-package SHA equality with the workflow artifact before reporting completion.

## Plan-wide Verification

Before the Task 8 release gate, run:

```bash
python3 -m unittest discover -s .agents/skills/version-release/tests -v
python3 /Users/chinboy/.codex/skills/.system/skill-creator/scripts/quick_validate.py .agents/skills/version-release
dotnet test tests/IconParkGallery.Tests/IconParkGallery.Tests.csproj -c Debug
dotnet build IconPark.slnx -c Debug /p:EmitCompilerGeneratedFiles=false
git diff --check
```

Also report actionlint availability, real Gallery visual evidence, Release exact-package results, both consumer builds, and every skipped or unavailable platform check.
