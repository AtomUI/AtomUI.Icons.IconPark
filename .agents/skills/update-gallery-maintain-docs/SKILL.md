---
name: update-gallery-maintain-docs
description: Use when an IconPark Gallery refactor or API change requires updating its architecture or validation maintenance documentation.
---

# Maintain IconPark Gallery Documentation

Read the relevant diff and existing documentation, then reconcile the actual implementation into the affected maintenance documents.

Sources:

- `gallery/IconParkGallery`: product module, Workspace shell adapters, Features pages, Controls, Models and generated localization/themes.
- `gallery/IconParkGallery.Desktop`: native startup, platform detection and main window registration.
- `tests/IconParkGallery.Tests`, `scripts/release`, and `.github/workflows/release-iconpark.yml`: actual validation and candidate-promotion behavior.

Maintained documents are `docs/Maintain/IconParkGallery/ARCHITECTURE.md` and `VALIDATION.md`. Update existing files in place. If a requested document does not exist, create the focused document justified by the change. Do not create unrelated documentation or a changelog for every code edit.

Use the user's commit range or file list when supplied; otherwise inspect current relevant changes and state the comparison basis. Distinguish inherited working-tree changes from new edits. Describe component boundaries, state ownership, pure configuration, lifecycle/disposal and commands that an engineer can actually run.

Record test counts, frameworks/configurations, real desktop interactions, and platform or CI checks not executed. A screenshot or successful event injection alone does not prove interaction. Keep temporary screenshots/video outside the repository; preserve only textual observations in maintenance records.

Use IconPark names and real paths. Versions come from `build/Version.props` and release resolution, not hard-coded historical examples. Do not reference `controlgallery/AtomUIGallery`, another repository's output, or nonexistent docs trees as local sources.

Report the documents changed, important implementation changes and remaining evidence gaps. Updating documentation does not authorize commits, pushes or publication.
