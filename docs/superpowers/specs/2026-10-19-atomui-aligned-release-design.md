> Historical plan: superseded by the 2026-10-20 material-pattern-iconpark-refactor design and plan. Use the current release skill for authorization and artifact promotion.

# AtomUI-Aligned IconPark Release Design

## Intent

`AtomUI.Icons.IconPark` follows the latest complete stable AtomUI release. When the user asks to “发布新版本”, the release workflow determines the latest compatible AtomUI version from NuGet.org, upgrades this repository to that exact version when it is behind, refactors the Gallery onto the matching public AtomUI Gallery infrastructure, validates one immutable package candidate, and publishes that candidate to NuGet.org after one final confirmation.

This replaces the previous policy that treated `IconParkVersion` as independent from `AtomUIVersion` during a release.

## Success criteria

- `IconParkVersion` and `AtomUIVersion` are identical for every new stable release.
- `AvaloniaVersion` comes from the selected `AtomUI.Core` package dependency contract rather than from an independent “latest Avalonia” lookup.
- The selected AtomUI package family is complete and internally version-aligned before migration begins.
- The Gallery consumes the public `AtomUI.Toolkits.GalleryBase` package and follows the bootstrap, routing, shell, theme, language, and window patterns published for the selected AtomUI version.
- Debug validates project-reference development; Release validates the exact locally packed `AtomUI.Icons.IconPark` candidate.
- CI publishes the same artifact that was reviewed instead of rebuilding it.
- A failed NuGet push fails the workflow, and successful publication is verified against NuGet.org.
- Existing unrelated working-tree changes are preserved and never silently included in a release.

## Non-goals

- Do not automatically follow prerelease, release-candidate, preview, or build-suffixed AtomUI versions.
- Do not publish a new IconPark version when IconPark is already aligned with the newest complete stable AtomUI release and there are no independently approved package changes.
- Do not copy the whole AtomUI control Gallery into this repository.
- Do not edit the vendored `iconpark/` source unless an upstream icon-source synchronization is explicitly requested.
- Do not add package signing, symbol packages, installers, or Gallery distribution artifacts as a side effect.
- Do not publish from historical packages under `output/Nuget`.

## Current baseline

The baseline observed on 2026-10-19 is:

- NuGet.org latest stable `AtomUI.Core`, `AtomUI.Desktop.Controls`, `AtomUI.Generator`, and `AtomUI.Toolkits.GalleryBase`: `6.2.6`.
- `AtomUI.Core 6.2.6` requires Avalonia `12.1.4` for both `net8.0` and `net10.0`.
- NuGet.org latest `AtomUI.Icons.IconPark`: `6.1.3`.
- The local `AtomUIV6` tag `v6.2.6` resolves to commit `6e75aeb452db0782721fdfd893053d90fb37e470`, matching the repository commit recorded by the NuGet package.
- This repository’s working tree already contains an uncommitted partial migration to AtomUI `6.2.6` and Avalonia `12.1.4`; `IconParkVersion` remains `6.1.3`.
- The Gallery has partially adopted the AtomUI 6.2.6 bootstrap and generated registration model, but it still owns a separate navigation/workspace implementation and does not reference `AtomUI.Toolkits.GalleryBase`.

The implementation must treat this working tree as user-owned input. It must classify and preserve the existing changes rather than resetting or recreating them.

## Version resolution contract

### Authoritative packages

The resolver queries the NuGet V3 flat-container indexes for:

- `AtomUI.Core`
- `AtomUI.Desktop.Controls`
- `AtomUI.Generator`
- `AtomUI.Toolkits.GalleryBase`
- `AtomUI.Icons.IconPark`

Only normalized stable versions without a prerelease suffix are eligible. The first four packages form the required AtomUI release family.

### Resolution algorithm

1. Select the highest stable version present in all four required AtomUI package indexes.
2. Require that this common version is also the latest stable version of each required package. If one package is ahead or missing, stop because the AtomUI release family is incomplete.
3. Read the selected `AtomUI.Core` nuspec. Require the `net8.0` and `net10.0` groups to specify the same Avalonia dependency version, then use that version as `AvaloniaVersion`.
4. Read the latest stable `AtomUI.Icons.IconPark` version.
5. Compare IconPark with the resolved AtomUI version:
   - IconPark lower than AtomUI: migration and release are required; the AtomUI version becomes both `AtomUIVersion` and `IconParkVersion`.
   - IconPark equal to AtomUI: report “already aligned” and stop before editing or publishing unless the user separately approves an independent package correction under a new version.
   - IconPark greater than AtomUI: stop and request investigation because repository policy has been violated.
6. Confirm the target IconPark version is absent from local tags, remote tags, and NuGet.org.
7. If `/Users/chinboy/Projects/dotnet/AtomUIV6` has the resolved `v{version}` tag, require its peeled commit to match the NuGet nuspec repository commit. Read migration references with `git show v{version}:{repository-path}` so unrelated changes in that checkout cannot affect the migration baseline.

Network errors, malformed indexes, missing nuspec groups, mismatched dependency versions, or inconsistent repository commits are blocking errors. The resolver must report evidence and make no edits.

### Resolver interface

Add a repository-local skill helper under `.agents/skills/version-release/scripts/` that performs read-only resolution and emits machine-readable JSON containing:

```json
{
  "atomuiVersion": "6.2.6",
  "avaloniaVersion": "12.1.4",
  "publishedIconParkVersion": "6.1.3",
  "targetIconParkVersion": "6.2.6",
  "atomuiRepositoryCommit": "6e75aeb452db0782721fdfd893053d90fb37e470",
  "needsRelease": true
}
```

The helper never modifies files, creates Git objects, or publishes packages. Its version comparison behavior is covered by fixture-based tests for stable/prerelease ordering, incomplete AtomUI package families, already-aligned releases, IconPark-ahead releases, and mismatched Avalonia dependency groups.

## Gallery architecture

### Dependency model

`Directory.Packages.props` centrally declares `AtomUI.Toolkits.GalleryBase` at `$(AtomUIVersion)`. The Gallery continues using `AtomUI.Desktop.Controls` and `AtomUI.Generator` from the same version family.

The Gallery integrates public package APIs only. It does not link or copy source from `AtomUIV6`.

### Module configuration

Create `gallery/IconParkGallery/IconParkGalleryModule.cs` as the single Gallery composition root. It owns:

- `GalleryBaseOptions` branding for the IconPark Gallery;
- version display derived from the IconPark assembly/package version;
- the default navigation route;
- the icon Gallery route descriptor;
- View/ViewModel factory registration;
- Gallery shell options needed by this application.

Configuration is immutable after `GalleryBaseOptions.BuildConfiguration()` completes. Navigation entries and route descriptors use the same stable route key, and invalid or duplicate routes fail during configuration.

### Icon page

The existing IconPark icon browser remains the product-specific feature. It is adapted into one GalleryBase route with a ReactiveUI-compatible ViewModel/View pair. The current `Controls/Navigation` is a category/theme filter rather than an application-shell navigator; rename it to `IconFilterPanel` and keep it inside the icon route so its role is unambiguous. The route preserves:

- icon catalog loading;
- search/filter behavior;
- scrolling and virtualization behavior;
- icon preview and copy behavior;
- current package-specific styling and resources.

GalleryBase owns the surrounding shell, responsive sidebar, routing host, theme/language controls, and window-level presentation. Product-specific logic does not duplicate those facilities.

### Application bootstrap

`GalleryApplication.Configure(IAtomUIBuilder)` follows the selected AtomUI tag’s public startup pattern:

- assign an application ID;
- enable user theme storage;
- configure supported languages and the initial theme;
- register desktop controls;
- call `UseGalleryBase(IconParkGalleryModule.Configure)`;
- register IconPark Gallery controls;
- register the main window through `UseMainWindow`.

`Program.BuildAvaloniaApp`:

- accepts startup arguments;
- configures the ReactiveUI view locator from `IconParkGalleryModule`;
- uses `UseAtomUIPlatformDetect`;
- calls `WithAtomUIDefaultOptions` and `UseAtomUI(GalleryApplication.Configure)`;
- retains developer tools only in Debug.

### Workspace migration

The workspace ViewModel derives from `GalleryWorkspaceViewModel`, and the workspace view hosts `GalleryShellView`. The migration reuses the latest published GalleryBase theme, language, navigation, and responsive behavior.

After parity is demonstrated, remove duplicated shell navigation, theme/language commands, and localization entries used only by the old workspace. Keep the renamed `IconFilterPanel`, its category/theme behavior, and its localized category resources as product-specific page functionality. Deletions occur only after route, visual, and interaction tests prove the replacement.

### Generated source

After version and Gallery changes, move `gallery/IconParkGallery/GeneratedFiles` to a repository-external backup and regenerate from an empty destination with a serialized Debug `net10.0` rebuild. Review the complete addition/modification/deletion set. Later builds disable compiler-generated-file emission so the accepted snapshot is not overwritten.

## Release lifecycle

### Trigger semantics

The phrase “发布新版本” authorizes read-only version resolution, local migration, tests, and creation of a local package candidate. It does not itself authorize remote Git changes or NuGet publication.

After local validation, present one release gate containing:

- resolved AtomUI, Avalonia, and IconPark versions;
- compatibility audit and Gallery migration summary;
- exact staged release diff;
- candidate package path, content summary, and SHA-256;
- validation results and unresolved warnings;
- proposed commit, tag, push, workflow, and publication commands.

One explicit final confirmation authorizes the listed commit, tag, push, workflow dispatch, and NuGet publication sequence. Any material change to the SHA, version, artifact hash, commands, or scope invalidates that confirmation and requires a new gate.

### Local preparation

1. Resolve versions and classify committed versus working-tree changes.
2. Record a consumer-visible breaking-change table before editing.
3. Update `AvaloniaVersion`, `AtomUIVersion`, and `IconParkVersion` from the resolver result.
4. Migrate Gallery infrastructure against the matching immutable AtomUI tag.
5. Regenerate and reconcile the tracked generated-source snapshot.
6. Build and inspect one package candidate in fresh repository-external package/feed/cache directories.
7. Validate Debug project references, Release exact-package references, both shipped TFMs, and representative consumers.

### CI artifact promotion

Refactor `.github/workflows/release-iconpark.yml` so that:

- the reviewed commit SHA is required and has no `main` default;
- publication defaults to disabled;
- restore, build, tests, pack, package inspection, and hashing happen once;
- the candidate `.nupkg`, audit metadata, and SHA-256 are uploaded as a build artifact;
- the publish job downloads that exact artifact instead of rebuilding;
- package count must be exactly one;
- NuGet push failures terminate the job;
- the workflow does not use historical `output/Nuget` files or `scripts/PublishToLocalSources.ps1`;
- post-publication verification queries NuGet.org for the exact version and checks both TFM dependency groups.

The release tag is annotated and points to the reviewed commit SHA. A published version or pushed release tag is never moved or reused to repair a release; corrections use a new AtomUI-aligned version when one is available, otherwise publication stops for an explicit exception strategy.

## Validation strategy

### Version-policy tests

- stable versions outrank older stable versions;
- prereleases are excluded;
- all required AtomUI packages must converge on one latest stable version;
- Avalonia dependency groups must agree;
- already-aligned and IconPark-ahead states do not edit or publish;
- an occupied target version blocks release.

### Gallery tests

- configuration builds with one default route and one matching registered route;
- missing, duplicate, and non-page default routes fail deterministically;
- Gallery branding and shell options match the IconPark contract;
- ViewLocator creates the icon View for the icon ViewModel;
- Avalonia Headless can initialize the application, workspace, shell, and icon route;
- theme, language, search, scrolling, icon selection, and copy flows remain usable.

### Visual acceptance

Run the real desktop Gallery at normal and minimum supported window sizes. Check light, dark, compact, and supported languages; sidebar expanded/collapsed states; high-DPI scaling; icon search; full list scrolling; and copy feedback. Preserve the existing icon-gallery behavior while adopting the new shell.

### Package tests

- Debug solution build uses the IconPark project reference.
- Release restore/build consumes the exact local candidate with an isolated NuGet cache.
- temporary `net8.0` and `net10.0` consumers compile code that references `IconParkIcon` and a generated icon.
- the package contains the intended two library TFMs, license, README, and logo only.
- package, assembly, file, and informational versions match the target.
- both nuspec dependency groups require the aligned AtomUI version.
- the downloaded NuGet.org package matches the expected metadata after publication.

## Failure handling

- Do not edit when version resolution is incomplete or inconsistent.
- Preserve the old generated snapshot and partial new output separately when generation fails.
- Do not stage unrelated user changes.
- Stop before publication if Gallery runtime/visual verification fails, package contents differ from the inspected candidate, the target version becomes occupied, or the reviewed commit changes.
- A green workflow is not proof of publication; only NuGet.org visibility and metadata verification complete the release.
- An incorrect public package may be separately unlisted or deprecated with explicit authorization, but its version and tag are not reused.

## Expected repository changes

- Update `.agents/skills/version-release/SKILL.md` and its release checklist.
- Add the read-only version resolver and its fixture-based tests beneath `.agents/skills/version-release/`.
- Update `Directory.Packages.props` and `build/Version.props`.
- Add the IconPark Gallery module and route ViewModel/View.
- Refactor Gallery bootstrap and workspace integration.
- Rename the existing category/theme `Navigation` control to `IconFilterPanel`, and remove only obsolete shell-level navigation after parity tests pass.
- Regenerate `gallery/IconParkGallery/GeneratedFiles` from an empty destination.
- Add Gallery configuration/headless tests.
- Harden `.github/workflows/release-iconpark.yml` to promote one reviewed artifact.

## Acceptance boundary

The design is implemented when a “发布新版本” run can resolve a complete stable AtomUI release, align IconPark and Avalonia deterministically, migrate and validate the Gallery against the matching immutable AtomUI tag, produce one reviewed package, pause at one explicit release gate, publish the same artifact after confirmation, and verify the final NuGet.org package without incorporating unrelated working-tree changes.
