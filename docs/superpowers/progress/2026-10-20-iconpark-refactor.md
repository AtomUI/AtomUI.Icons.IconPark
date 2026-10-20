# IconPark refactor progress

> Follow-up 2026-10-21: the user authorized committing all changes and publishing the complete release. The local-only boundary below describes the 2026-10-20 snapshot; release results are tracked by the v6.2.7 tag, GitHub Actions runs and NuGet.

Approved plan: [implementation plan](../plans/2026-10-20-material-pattern-iconpark-refactor.md).

Local implementation and verification completed on 2026-10-20. Remote CI rehearsal, commits, pushes, tags and publication were not performed. Native animation timing remains an evidence limitation below.

## Baseline and references

- User authorized execution with “开始做”. Existing dirty work was continued in place on `release/6.0`, base HEAD `8378939cd48a1976d2e6e41f52e0a9ee60a58d71`.
- Existing changes were backed up to `/tmp/iconpark-refactor-baseline.tar.gz`; baseline diff/status and execution ledger remain in `.superpowers/sdd/2026-10-20-material-pattern-iconpark-refactor/`. They are retained because this work has not been committed.
- Baseline Debug build and 22 Gallery tests passed; original release tooling/skill suite passed 15 tests.
- Reference chat: “更新 AtomUI 的依赖到 AtomUI 6.2.6”, thread `01a15324-3f83-7b82-986c-73f735f5eda9`. Final Material reference commit: `714fd729bdd4b3655060f02adec66bc4ebe2cdde`.
- Read-only release resolution selected AtomUI/IconPark 6.2.7 and Avalonia 12.1.4. The eight actual AtomUI dependencies contain this version; Core nuspec and local upstream `v6.2.7` agree on `4021b4ed7ab49e12fa047fa8ad8cc42870937222`. This is execution-time evidence, not a permanently hardcoded latest release.

## Tasks and delivered behavior

| Task | Result |
|---|---|
| 1. Baseline | Preserved existing work, recorded reference and passing baseline. |
| 2. Release tools | Shared resolver, compatible legacy entrypoint, package/provenance/signature validators and negative fixtures. |
| 3. Dependencies/build | 6.2.7/12.1.4 aligned; `.artifacts` output; default project references and explicit package-consumption switch; official independent branding resources. |
| 4. Shell/navigation | GalleryBase bootstrap; pure 39-category catalog; 41 page routes; semantic sidebar icons; Settings/Theme/Language and accessible collapse. |
| 5. Banner | Real generated IconPark candidate integrated; 1536×512 WebP, 147,102 bytes; PNG master excluded from runtime resources. Displayed for user review; user acceptance is not inferred. |
| 6. Overview | Dynamic versioned installation commands, copy feedback and internal Browse icons navigation. |
| 7. Community | Final accepted Material structure/assets retained: About/Vision/Mission, TLAIC, four QR channels, 820 width, 32 margin, 18 spacing, QR 144. |
| 8. Catalog | Four themes, name/Tags queries, 96-item batches, counts/empty state, per-route disposal, guarded latest-copy feedback. Narrow long labels use a vertical selector. |
| 9. Generation/UI | Repeated generation verified; headless geometry/input/lifecycle/startup tests passed; native observations and limits below. |
| 10. CI candidate promotion | Build packs once; promotion consumes a specified successful run; source/run/hash/tag checks; exact-package consumers and Gallery compile before upload. Online rehearsal unexecuted. |
| 11. Skills/docs | Release and maintenance skills rewritten and validated; architecture/validation docs match actual paths and commands. |
| 12. Integration | Independent review findings addressed, draft package verified, final local checks and evidence cleanup recorded. |

## Verification evidence

| Check | Actual result |
|---|---|
| Debug solution restore/build and Gallery tests | Build succeeded; 47 discovered, 47 passed, 0 skipped. |
| Release solution restore/build and Gallery tests | Build succeeded for net8/net10; 47 discovered, 47 passed, 0 skipped. |
| Release-tool Python suite | 18/18 passed, including rejecting substituted candidate hashes and project references. |
| Legacy resolver/skill compatibility suite | 8/8 passed. |
| Generator integration fixtures | 2/2 passed: runtime JSON isolation and invalid-source preservation; unsolicited public catalog output rejected. |
| Skill structure validators | Both version-release and update-gallery-maintain-docs passed. |
| Skill scenario evaluation | Original redundant approval/missing candidate selector/stale paths reproduced; updated full-release, aligned, partial-upstream, dependency-only and maintenance scenarios passed independent evaluation. |
| Full icon generation | Two runs: 2,668 C# files byte-identical; tracked icon library unchanged. |
| Clean Gallery generation | Two clean Debug net10 rebuilds: 18 C# snapshot files byte-identical; subsequent builds preserve the accepted snapshot. |
| Package validation | One IconPark 6.2.7 package; net8/net10 DLLs, Core 6.2.7 groups, LICENSE/README/logo and base commit metadata verified. |
| Exact package consumption | Empty cache, exact-ID candidate source mapping; net8/net10 consumers and full Release Gallery compiled. All three assets files report package type and candidate SHA-512. Default project-reference restore performed afterwards. |
| Workflow validation | YAML parses; build_candidate/publish separate; publish contains no restore/build/pack. actionlint and actual Windows/GitHub runs were not available/executed. |
| Diff check | Whitespace findings corrected; final git diff --check passed. Generated CRLF normalization warning is informational. |

The final input assertions additionally exercise icon-card left/center/right pointer-over and actual headless wheel events, alongside the existing sidebar overlay negative control. The final rerun after those assertions passed 47/47 in Debug and 47/47 in Release; the execution ledger records the same evidence.

Local text logs: `/tmp/iconpark-final-builds.log`, `/tmp/iconpark-geometry-final.log`, `/tmp/iconpark-tools-final.log`, `/tmp/iconpark-legacy-final.log`, `/tmp/iconpark-generator-final.log`, `/tmp/iconpark-exact-consumer.log`. These are temporary diagnostics; the durable result is this summary.

## Local draft identity

- Path: `.artifacts/Nuget/Release/refactor-local/AtomUI.Icons.IconPark.6.2.7.nupkg`.
- SHA-256: `6cfa24bdafeff7520230c3453bd68dd5d6a42c59bc048f3b44c45f792ab1ea1a`.
- Repository metadata names the unchanged base HEAD above. This package includes the dirty local implementation and is **not** a committed immutable CI publication candidate.
- A future authorized release must commit the reviewed scope, build its exact SHA in CI, verify that run's artifact, then promote the same CandidateRunId. Local draft identity must not be substituted for CI provenance.

## Native macOS acceptance

Target: actual `.artifacts/bin/Debug/net10.0/IconParkGallery.Desktop`, owned PID 23483, native window 15113. Window identity and actual resize were checked before native input. Initial/default size 1300×900; 1040×720 and 520×520 outer sizes reached. Headless geometry also covers 520×720.

- Viewed Overview with the actual Banner, version 6.2.7 installation command and official sidebar/footer branding.
- Real clicks navigated to Community, Abstract and the last Weather category. Native sidebar wheel reached the final categories without moving the icon grid; native grid wheel changed the first visible icon rows.
- Abstract initially reports 121 matches. The `api` query reports one ApiApp; Filled and MultiColor selection retained that query. TwoTone and Outlined were also visibly checked during the run. A fresh category session clears the query.
- Real icon clicks changed the system clipboard to `AdProduct` and later `Cloudy`, with corresponding visible success toasts. Input posting alone was not counted as success.
- English, 简体中文, 繁體中文 and Português (Brasil) menu selection produced visible language changes. Light/dark and compact mode visibly changed the actual UI. Motion and WaveSpirit remained enabled.
- At 520×520 the responsive sidebar collapsed, simplified-Chinese four-theme row remained reachable, and long Portuguese theme labels switched to a complete vertical selector without raising MinWidth. Grid scrollbar remained visible.
- Community at 520 width retained its fixed reference layout and both scrollbars; a real horizontal thumb drag and vertical wheel exposed rightmost WeChat/QQ QR cards at the bottom. Normal-width reference assets and all four QR channels were viewed separately.
- Final app restored to English, light, regular density, 1300×900 Overview and left running for review.

Native pointer-move-only attempts did not reliably show the hovered card changing, whereas clicks produced the correct full-card highlight and clipboard result. No frame-time measurements, animation-speed baseline, or platform/input root cause was established. Therefore continuous native hover smoothness is **unconfirmed**, not reported as a performance fix. Headless full-width pointer and native click/scroll evidence do not replace this missing timing evidence. Windows native CSD/animation and an online Windows CI run are also unexecuted.

## Banner production

Used the built-in imagegen tool to edit the finally accepted Material reference: preserve panoramic red/black circuits, white futuristic title, gray subtitle and five home/palette/search/bell/gear symbols; replace text with `ATOMUI ICONPARK ICONS` and `ByteDance IconPark Icons for Avalonia`; no version, badge or watermark. Generated 2172×724 output was resized to 1536×512, saved as a recoverable PNG master and encoded with WebP quality 100/method 6. Runtime WebP is 147,102 bytes (under 200,000); lossy WebP is not described as pixel-lossless.

Product paths: `gallery/IconParkGallery/Assets/atomui-iconpark-icons-banner.png` and `.webp`. Generated-image source is in the Codex generated_images directory. The integrated candidate is reviewable; no new user acceptance has been claimed.

## Review and decisions

Independent read-only final review found no Critical issue, one Important exact-candidate-consumption gap and one Minor stale-progress issue. Both were addressed: source mapping plus SHA-512 proof plus package-reference Gallery build now run before CI upload, and this document replaces the stale placeholder. Implementation itself remained native; independent agents were used only for skill scenario evaluation and final read-only review as required by the applicable skill workflows.

The literal `GeneratedFiles/**/*.cs` compile exclusion is retained because disabling compiler output emission clears the interpolated property and otherwise expands a root glob. Invalid generator JSON is validated before destructive cleanup. New upstream public catalog generation is suppressed to preserve the approved API boundary. Original icon geometry/API and vendored source remain unchanged.

Evidence screenshots, helper binaries and caches were registered outside the repository, actually opened, and audited clean. Only textual observations are retained. Final audit reported clean with no findings; cleanup succeeded and removed 130 registered temporary files. Permanent Banner/Logo/QR product assets remain. No evidence media was committed, copied into reports or encoded into repository text.
