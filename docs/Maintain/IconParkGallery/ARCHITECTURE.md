# IconPark Gallery architecture

The Gallery consumes the public AtomUI GalleryBase shell. `IconParkGalleryModule` owns immutable branding, navigation and lazy route/view factories; it reads `IconCategoryCatalog.Categories`, generated from IconPark's source configuration without constructing an AvaloniaObject during configuration. The independent-process startup test checks that no Dispatcher is created and has an intentional AvaloniaObject negative control.

The desktop and headless test hosts enable Ant Design and its desktop control values at startup, with Daybreak Blue as the default. The shared Gallery registers its control package and derives its catalog tokens from the active language's global tokens.

The sidebar contains Overview, Community and an expanded Categories group with 39 localized child routes and semantic outlined icons. Categories is not a route. The 41 pages use three view implementations under `Features`: Overview, Community and IconCatalog. `IconParkNavigation` adapts the configured NavMenu, accessible collapse action and language changes. GalleryBase owns shared theme/language/navigation presentation; WorkspaceWindow wires the native titlebar and Settings/Theme/Language menu to the shared commands.

Overview displays the version-free 1536×512 IconPark banner and three versioned install-command tabs. `GalleryVersionInfo` reads compiled IconParkVersion metadata. The browse action routes internally to Abstract. Community retains the final AtomUI reference layout and official SVG/QR assets; its 820-wide content can scroll horizontally at narrow widths. SVG variants follow the active theme.

Workspace owns the selected Outlined/Filled/TwoTone/MultiColor preference. Each category route creates a fresh IconCatalogPageViewModel and IconMetaInfoRepository. Category is route state; search and scrolling are page state. Theme changes preserve the query, while category changes start a new query. Condition changes reset scrolling and load 96 icons, with 96-item incremental batches. Both names and Tags are searched case-insensitively. Old materialized icons and subscriptions are released when resetting or leaving a route.

IconCatalog places category/count and four theme choices above search and the independently scrollable grid. Long translations at small widths use a vertical Segmented below the title so all choices remain available. The default 1300×900 window retains its original minimum width of 520; compact geometry must be validated rather than increasing the minimum.

Copy feedback belongs to the attached page and latest successful request. Clipboard failures, superseded requests and detached pages never display success. Overview and catalog cancel their outstanding copy feedback on detachment.

Brand resources have distinct roles: sidebar `atomui-oss.svg`, native window icon, package `resources/logo.png` copied from the matching AtomUI tag, and the product banner. The PNG banner is an authoring master excluded from runtime resources; only its compressed WebP ships with the Gallery.

Build outputs use `.artifacts/bin/<configuration>/<framework>`, `.artifacts/<project>/obj`, and `.artifacts/Nuget/<configuration>`. `global.json` selects the .NET 11 SDK and Debug targets `net11.0`. Release builds target `net11.0`, `net10.0`, and `net8.0`. Gallery uses project references by default. `UsePublishedIconParkPackage=true` switches to an exact package for consumer validation.

`version-release` resolves the latest complete stable AtomUI candidate before editing. CI builds one candidate and records its source, version, and hash in a manifest. The `production` job verifies the candidate and tag, obtains a short-lived key from NuGet through GitHub OIDC, and uploads the verified artifact.
