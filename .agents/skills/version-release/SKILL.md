---
name: version-release
description: Use when preparing, validating, tagging, or publishing an AtomUI.Icons.IconPark release, including “发布新版本” and release-readiness reviews. Excludes dependency-only upgrades and planning requests.
---

# IconPark Version Release

“发布新版本” requests the complete AtomUI-aligned release: resolve upstream, prepare compatibility changes including Gallery, verify, commit, push a candidate, validate its CI artifact, tag, promote that artifact and finish when the publication GitHub Actions run succeeds. Perform the authorized normal sequence without adding a fixed second confirmation. A dependency-only upgrade, review or plan does not authorize publication; honor its stated boundary.

Read [the release checklist](references/release-checklist.md) when executing a release. Repository scripts under `scripts/release/` are the source of executable truth.

1. Run `python3 scripts/release/resolve_release_version.py --atomui-repo /path/to/AtomUIV6` before editing versions; omit the option if no checkout exists. Use the machine-readable result, not search snippets or remembered versions.
2. `release-required`: align AtomUIVersion and IconParkVersion with target_version; derive AvaloniaVersion from the selected Core nuspec. `aligned`: report no release needed. `blocked`: report the evidence and stop the affected release actions. The latest stable Core candidate must exist in every actual AtomUI dependency; do not fall back to an older intersection.
3. Audit the prior tag range, public API, icon names/geometry, framework/dependency changes, and all included dirty-worktree changes. Preserve unrelated work and `iconpark/` vendored inputs. Resolve existing target versions/tags before publishing.
4. Validate GalleryBase compatibility, four IconPark themes, name/tag search, 96-item loading, clipboard, visible scrollbars and full hit targets. Regenerate changed generator outputs reproducibly; retain reviewed Gallery GeneratedFiles snapshots.
5. Use the .NET 11 SDK to build and test Debug and Release. Inspect exactly one package and compile consumers targeting net11.0, net10.0, and net8.0. Use `.artifacts` outputs and isolated temporary feeds and caches.
6. In an authorized release, commit only the reviewed scope and push the candidate branch. Dispatch `.github/workflows/release-iconpark.yml` with SourceRef=<full SHA>, PublishToNuget=false; its dispatch ref must resolve to the same SHA. Download that successful run's NuGetPackages artifact and inspect manifest, checksum, source metadata and exact-package consumers.
7. The reviewed CI artifact is authoritative even when a separately built local package has different bytes. Record its CandidateRunId, source SHA and package SHA256. Create/push an annotated v<version> tag pointing at the verified source, check remote branch/tag SHAs, then dispatch PublishToNuget=true with the same SourceRef and CandidateRunId. Normally the publisher ref matches SourceRef. If publication tooling needs a repair after the candidate was tagged, keep that tag and artifact immutable: the publisher ref may be a descendant containing only paths allowlisted by verify_publisher_revision. The workflow verifies its own checkout SHA, candidate ancestry and allowed diff; package/version/source changes are rejected. The publish path downloads that candidate; it must not rebuild or repack.
8. Wait for the publication GitHub Actions run to finish successfully and confirm its upload step succeeded. This is the release completion criterion. Report the version, run URL and candidate identity; do not poll nuget.org, wait for indexing, download the official package or compare signed ZIP entries as a release step. Do not add a post-publication verification workflow.

Never force-push, move a release tag, reuse a published version, use skip-duplicate to hide an occupied version, or downgrade push failures to warnings. If Actions or the upload fails, report the failure and inspect its log; an ambiguous or already accepted upload must not be blindly retried. NuGet indexing delay alone is no reason to repeat an accepted upload.

Report audited scope, resolved versions, compatibility, actual verification counts, visual coverage/limitations, exact candidate identity, and external actions actually performed. Requests outside complete release scope stop at their own boundary.
