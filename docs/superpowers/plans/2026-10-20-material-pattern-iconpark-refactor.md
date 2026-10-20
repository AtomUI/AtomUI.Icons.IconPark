# IconPark Material Pattern Refactor Implementation Plan

> **For agentic workers:** Use `superpowers:executing-plans` for the proposed Native execution. Steps use checkbox (`- [ ]`) syntax. No subagents are required by this plan; change execution method only on a direct user request.

**Goal:** 在现有 IconPark 工作区上实现 Material 最终被接受的 Gallery、Banner、品牌、构建及发布 skill 模式，并补齐可靠的候选产物晋升。

**Architecture:** GalleryBase 提供公共外壳；产品模块配置品牌和 41 条页面路由；Overview、Community、IconCatalog 按功能组织。纯生成分类元数据用于配置，页面会话承载查询与图标实例。发布工具提供确定性检查，CI build 产物作为 publish 的唯一输入。

**Tech Stack:** C#、Avalonia 12、AtomUI/GalleryBase、ReactiveUI、XAML/XLIFF、xUnit v3/Shouldly、Python unittest、GitHub Actions、WebP。

**Spec:** `docs/superpowers/specs/2026-10-20-material-pattern-iconpark-refactor-design.md`。

## Global Constraints

- 用户已确认执行；本轮实施并验证，不提交、不推送、不发布。
- 实施采用 Native；独立技能场景评估与最终只读审查依适用 skill 工作流执行，未委派产品实现。
- 原始工作区改动逐项审计、原地接续；禁止 reset、stash 或覆盖既有成果。
- 保留 `AtomUI.Icons.IconPark` API、39 分类、Outlined/Filled/TwoTone/MultiColor、名称和 Tags 搜索、96 项初始/增量批次。
- Debug `net10.0`；Release 库 `net10.0;net8.0`；四语言 en-US/zh-CN/zh-TW/pt-BR。
- 默认窗口 1300×900，保留 MinWidth=520，不新增 MinHeight=720；1040×720 是参考验收尺寸。
- Banner 1536×512、无版本、WebP ≤200,000 字节；标题 `ATOMUI ICONPARK ICONS`，副标题 `ByteDance IconPark Icons for Avalonia`。
- 不修改 `iconpark/`，不通过去掉 Motion、缩小批次或取消滚动约束规避缺陷。
- 所有产品路径以下均相对仓库根目录；实现时文件链接使用绝对路径。
- 本次开发完成不等于获得正式发布授权；后续明确“发布新版本”才触发完整远程流程。

## Review Focus

1. 模块配置首次调用尚未初始化平台：纯元数据、延迟 View/Icon 工厂不得提前实例化 AvaloniaObject；Task 4 加独立进程检查。
2. 用户连续复制后切分类：旧请求和旧页面不得提示成功、持有图标或语言订阅；Task 8 加受控异步用例。
3. 窗口窄于 Material 示例：不能提升最小宽度规避；Community 横向可达、目录工具栏换行；Task 7/9 覆盖。
4. Windows CSD 与 macOS 首次启动不同：标题栏树外承载不能跳过功能断言，headless 不能代替原生动画验证；Task 9 覆盖。
5. 多候选/错误 run/签名包：晋升拒绝来源与哈希不一致，官方签名只允许标准新增项；Task 10 覆盖。

## 任务和依赖

| 任务 | 交付物 | 前置 |
|---|---|---|
| 1 | 工作区基线与参考清单 | 无 |
| 2 | 版本、包及产物验证工具 | 1 |
| 3 | 依赖、输出、Logo、项目引用 | 2 |
| 4 | 纯分类目录、完整外壳与分类路由 | 3 |
| 5 | IconPark Banner 成品与资源接入 | 1；接入需 3 |
| 6 | Overview | 4、5 |
| 7 | Community | 4 |
| 8 | IconCatalog 与生命周期 | 4 |
| 9 | 生成快照和全交互验收 | 6、7、8 |
| 10 | CI 候选晋升 | 2、3、9 |
| 11 | 发布/维护 skill 与维护文档 | 9、10 |
| 12 | 最终集成、风险及交付 | 11 |

每个任务独立审核；若执行期用户授权提交，按任务的明确路径形成提交，不使用 `git add .`。当前计划编写不创建提交。

### Task 1: 固化基线并接续现有成果

**Files:** Create `docs/superpowers/progress/2026-10-20-iconpark-refactor.md`。

**Interfaces:** Consumes 当前工作区、设计及参考提交；Produces 有归属的文件清单、版本/引用/生成文件基线、执行勾选账本。

- [x] 记录 `git status --short`、`git diff --name-status`、当前分支/HEAD/上游和现有未跟踪文件；不把原有改动归为本次新改动。
- [x] 审计现有 Module、ShowCases、IconFilterPanel、启动、测试和 release helper，标注复用/迁移/替换；确认四主题与 Tags 搜索样本。
- [x] 在当前依赖下运行现有 Python 工具测试，以及 Debug 构建和 Gallery 测试；记录实际测试数量和已有失败，不把零用例算通过。
- [x] 记录 Material `714fd729...`、AtomUI 标签和关键资源 SHA；旧临时截图只作证据线索，以可读实际资产/代码为持久依据。

Run: `PYTHONDONTWRITEBYTECODE=1 python3 -m unittest discover -s .agents/skills/version-release/tests -p 'test_*.py' -v`。
Run: `dotnet restore IconPark.slnx -p:Configuration=Debug`，再 `dotnet build IconPark.slnx -c Debug --no-restore -m:1 -nr:false -p:EmitCompilerGeneratedFiles=false`，以及 `dotnet test tests/IconParkGallery.Tests/IconParkGallery.Tests.csproj -c Debug --no-build --no-restore`。
Expected: 基线可复查；已有失败有归属。基线失败不得通过抹掉原测试继续假报绿。

### Task 2: 收敛版本解析和包校验

**Files:** Create `scripts/release/resolve_release_version.py`、`validate_nupkg.py`、`verify_release_artifact.py`、`tests/test_resolve_release_version.py`、`tests/test_validate_nupkg.py`、`tests/test_verify_release_artifact.py`；Modify `.agents/skills/version-release/scripts/resolve_atomui_release.py` 及其现有测试。

**Interfaces:** `resolve_release(...) -> ReleaseDecision`，JSON 字段固定 `status/atomui_version/iconpark_version/target_version/avalonia_version/repository_commit/missing_packages/reason`；status 为 `release-required/aligned/blocked`。`validate_package(path, expected_version, expected_atomui_version, expected_commit) -> PackageReport`；`verify_release_artifact(directory, expected_source, expected_run_id) -> ArtifactReport`。

- [x] 先写 fixtures 测试：最新 Core 候选、其他实际依赖缺该版本、预览过滤、已对齐、领先、无网络/畸形元数据、两 TFM 依赖冲突、源码 commit/tag 不符；运行并确认新用例失败。
- [x] 将现有解析核心迁入公共 scripts 入口，旧入口只转换到新核心/保留兼容 JSON；不保留两套 HTTP/比较算法。实际包族包含 Core、Desktop.Controls、Generator、Icons.Shared、GalleryBase、AntDesign 及两个 PtBR 语言包。
- [x] 包校验要求唯一预期 IconPark nupkg、net8/net10 DLL、Core 依赖、README/LICENSE/logo、源码 SHA；拒绝多包、重复 ZIP 项、穿越路径和非白名单 Gallery/Generator/临时文件。允许 SDK 的 `nuget.psmdcp` 标准元数据名。
- [x] manifest 验证覆盖 run ID/source/version/hash 不符；签名后官方包的比较允许仅增加 `.signature.p7s`，原始 entry 字节必须一致。
- [x] 执行两组 Python 测试，均通过；实时解析只读，不直接改版本。记录执行时真正目标，不能写死 6.2.7 为永远最新。

Run: `PYTHONDONTWRITEBYTECODE=1 python3 -m unittest discover -s scripts/release/tests -p 'test_*.py' -v`；重复原 skill helper 测试。
Expected: fixtures 全部通过；真实服务不可用时明确 blocked，已完成离线测试仍可如实交付。

### Task 3: 对齐依赖、输出与独立品牌资源

**Files:** Modify `build/Version.props`、`build/Output.props`、`build/Output.App.props`、`Directory.Packages.props`、`.gitignore`、`scripts/PublishToLocalSources.ps1`、两个 Gallery csproj、`resources/logo.png`；Create `gallery/IconParkGallery/GalleryVersionInfo.cs`、`GalleryProjectLinks.cs`、`Assets/atomui-oss.svg`、`scripts/release/tests/test_build_output_paths.py`。

**Interfaces:** `GalleryVersionInfo.Version/DisplayVersion : string`；`GalleryProjectLinks` 提供 Website/NuGetPackage/GitHub/Issues/AtomUI；`UsePublishedIconParkPackage` 默认 false。

- [x] 添加实际 MSBuild 属性求值测试，先确认当前输出仍为 output；覆盖库、生成器、Gallery Desktop 的 Debug/Release。
- [x] 根据 Task 2 的完整稳定版本及对应标签对齐 AtomUI/IconPark/Avalonia；版本解析无结果时不猜版本。
- [x] 引入 AntDesign 中央版本；Gallery 默认 ProjectReference，显式 UsePublishedIconParkPackage=true 才切包引用；跨 TFM 引用按 Material 最终模式显式匹配。
- [x] 输出切 `.artifacts`，同步本地脚本、skill 后续使用路径与 ignore；特别为 `scripts/release/**` 添加 ignore 例外，避免 `[Rr]elease/` 隐藏新工具。旧 output 不删除。
- [x] NuGet logo 从目标标签提取并比对哈希；侧栏单独使用官方 SVG；窗口保留有效图标，不把 Banner 用作窗口图标。
- [x] AssemblyMetadata 注入 IconParkVersion；版本帮助类和安装字符串不保留硬编码版本。
- [x] 完成 Debug/Release 属性求值及串行构建，检查新输出路径、包引用选择与资源存在性。

Expected: 输出求值测试全通过；默认 Release 不要求未发布 IconPark 包；所有正式 AtomUI 引用同一版本。

### Task 4: 纯分类元数据、完整外壳与导航

**Files:** Modify `src/AtomUI.Icons.IconPark.Generator/IconParkIconsPackageGenerator.cs`、`gallery/IconParkGallery/Models/IconMetaInfoRepository.g.cs`、`IconParkGalleryModule.cs`、`BaseGalleryApplication.cs`、Desktop `GalleryApplication.cs`、Workspace 两个 ViewModel 与 Views；Create `Models/IconCategoryCatalog.g.cs`、`Workspace/Localization/WorkspaceWindowLangResourceKind.cs` 及四个 xlf；Modify `tests/IconParkGallery.Tests/Toolkits/IconParkGalleryModuleTests.cs`、`Workspace/WorkspaceShellTests.cs`、`Workspace/ApplicationBootstrapTests.cs`；Create `Workspace/StartupConfigurationTests.cs`。

**Interfaces:** `IconCategoryCatalog.Categories : IReadOnlyList<string>`，39 项；`IconParkGalleryModule.Configure(GalleryBaseOptions)` 与 `RegisterViews(DefaultViewLocator)` 继续保留；默认 Overview，注册 Overview、Community 与 39 分类共 41 条页面路由。

- [x] 写测试固定分类列表/顺序、分组非路由、默认展开、逐分类图标工厂、四语言文本、默认 Overview 及新鲜图标实例，观察旧结构失败。
- [x] 生成器同时输出纯分类目录和 Repository，Repository 从目录获得 Categories；不手改生成文件代替修改模板。
- [x] Module 只用纯目录注册路由和 Func 工厂；独立进程在 UI 初始化前只建配置，验证 41 路由全部可描述，工厂未被求值且无 Repository/Control 提前构造。不能用先已初始化的测试进程声称验证了首次启动。
- [x] 恢复品牌 SVG、Footer 三链接/动态版本、折叠/展开按钮及可访问名称；分类逐项配置有语义的图标工厂，与上方菜单统一样式。
- [x] 补全 Settings/Theme/Language：窗口选项、Motion、WaveSpirit、compact、四语言，按目标 GalleryBase 公共 API 适配；保留已有平台检测参数。
- [x] 语言变化重建菜单且不重复节点，卸载解除订阅；窗口尺寸保持设计中的原契约。
- [x] 路由工厂可先连接最小可运行的三类页面，随后 Tasks 6–8 填完；测试以可路由行为和配置验证，不用临时页面充当最终完成。

Run: `dotnet test tests/IconParkGallery.Tests/IconParkGallery.Tests.csproj -c Debug --filter 'FullyQualifiedName~Module|FullyQualifiedName~Workspace|FullyQualifiedName~Startup'`。
Expected: 路由/折叠/本地化测试通过；可启动外壳，默认 Overview；旧单 Icons 导航断言已按新设计更新。

### Task 5: 生成并压缩 IconPark Banner

**Files:** Create `gallery/IconParkGallery/Assets/atomui-iconpark-icons-banner.png`、`.webp`；Modify Gallery csproj 资源排除；制作记录写 Task 1 progress 文档。

**Interfaces:** PNG 为设计母版；运行路径 `/Assets/atomui-iconpark-icons-banner.webp`；1536×512，WebP ≤200,000 字节。

- [x] 读取 imagegen skill，检查最终 Material Banner 和 AtomUI 参考；按设计固定标题/副标题、红黑电路、五个 IconPark 代表符号、无版本。生成时遵循当前工具及供应商授权，密钥只从环境读取且不输出。
- [x] 生成真实候选图，检查英文拼写、图标几何、标题安全区；必要时编辑具体缺陷，保留已选构图，不用占位渐变图交差。
- [x] PNG 母版做无损优化；WebP 做高质量压缩，以 ≤200,000 字节为硬界，文字清晰度为人工验收条件。不要宣称最终有损 WebP 像素无损。
- [x] 检查尺寸、格式和文件大小；在 csproj 排除母版，只打包 WebP；清理确切归属的失败中间文件，保留最终可恢复母版。
- [x] 展示实际 IconPark 图和首页效果供评审；尚未通过评审时标为候选，其他非依赖工作可继续。

Expected: 合格成品和元数据可复查；不能把已接受的 Material Banner 当作 IconPark 成品。

### Task 6: Overview 首页

**Files:** Create `gallery/IconParkGallery/Features/Overview/OverviewPage.axaml`、`.axaml.cs`、`OverviewViewModel.cs`、`Localization/OverviewPageLangResourceKind.cs` 及四个 xlf；Create `tests/IconParkGallery.Tests/Features/OverviewPageTests.cs`。

**Interfaces:** `OverviewViewModel(IScreen)`、`ID="Overview"`、`PackageName`、三个 InstallCommand 属性；`OverviewPage` 使用 GalleryReactiveUserControl；Browse 通过工作区导航到 Abstract。

- [x] 写有意义的首页测试：命令来自编译版本、包 ID 正确、三标签/两框架标签、浏览路由、复制失败/卸载不成功、窄窗口命令换行；先观察失败。
- [x] 按 Material 最终间距、内容宽度和安装卡结构接入 IconPark Banner；保持页面滚动与小宽度可达。
- [x] 实现版本化命令、三个复制按钮及最新成功反馈；浏览图标使用内部路由，外部入口统一从 GalleryProjectLinks 获取。
- [x] 补齐四语言可见文案，验证不会因长英文/葡语挤出按钮或截断命令。
- [x] 运行 Overview 测试并在实际窗口核对 Banner 缩放和安装命令。

Expected: 首页完整可用；版本更新无需改 XAML/Banner；复制内容与显示一致。

### Task 7: Community 严格复现最终参考

**Files:** Create `Features/Community/CommunityPage.axaml`、`.axaml.cs`、`CommunityViewModel.cs`、Localization kind/四个 xlf；Copy 官方 `atom-innovation-logo*.svg`、`TLAIC*.svg`、`qinware-wechatpress.png`、`atomui-telegram.png`、`atomui-wechat.png`、`atomui-qq.png` 到本项目 Assets；Create `tests/IconParkGallery.Tests/Features/CommunityPageTests.cs`。

**Interfaces:** `CommunityViewModel(IScreen)`，`ID="Community"`；`CommunityPage.IsDarkThemeMode` 同步实际主题并正确解除事件。

- [x] 写参考契约测试：三内容区、820 内容宽度、32 边距、18 间距、四张完整二维码且宽 144、参考社区 URL、深浅 SVG；窄内容宽 760 时双向滚动能访问全部区域。
- [x] 复用最终 Material 结构并改本项目命名空间；保留 AtomUI 内容，不退回早期项目链接卡设计。
- [x] 资产直接复用原图；检查原始矢量和二维码完整显示，不裁二维码、不生成替代二维码。
- [x] 实现主题同步与四语言文案；社区链接指向参考上游，页脚仍指向 IconPark。
- [x] 运行测试并与参考截图在相同尺寸比较；实际滚到最后一行，确认没有不可达卡片。

Expected: 视觉上与最终社区参考一致，窄窗口通过滚动保留原布局。

### Task 8: 共享图标目录与生命周期

**Files:** Create `Features/IconCatalog/IconCatalogPage.axaml`、`.axaml.cs`、`IconCatalogPageViewModel.cs`、Localization kind/四个 xlf；Modify `Models/IconMetaInfoRepository.cs`、`Controls/IconGallery/IconGallery.cs` 及相关 Themes、WorkspaceWindowViewModel；Create `tests/IconParkGallery.Tests/Features/IconCatalogPageTests.cs`、`Controls/IconGalleryInteractionTests.cs`。

**Interfaces:** `IconCatalogPageViewModel(IScreen hostScreen, string category) : IRoutableViewModel, IDisposable`；`Category/CategoryTitle/ResultSummary/SelectedThemeIndex/IconInfoRepository`；workspace `IconTheme` 默认沿用当前 Outlined；Repository `MatchedIconCount/HasMatches`、幂等 `Dispose()`；page `RequestCopyAsync(string) -> Task<bool>` 提供内部可测入口。

- [x] 测试四主题、39 分类、名称与 Tags 搜索、96 项批次、结果数、空状态、刷新和滚动归零，先证明新合同尚未满足。
- [x] 顶部分类/数量和四主题 Segmented，下面全宽搜索和独立滚动网格；窄宽下 header 换行，不增加第二分类栏。
- [x] 实现共享主题与页面查询：换分类新会话/清查询，换主题保留查询；离开路由释放上一会话及图标实例。
- [x] 受控异步剪贴板测试覆盖连续点击、先发后到、异常、无剪贴板、卸载和切路由；仅最新且挂载的成功请求可提示。
- [x] 解除语言/数据/滚动订阅，测试反复导航不会重复刷新或访问已释放图标。
- [x] Task 4 的全部路由切到最终页面；通过行为验收后删除过渡 ShowCases/Icons 和 IconFilterPanel 代码/主题；迁移四语言分类资源，更新旧测试，不能仅删掉失败测试。

Run: `dotnet test tests/IconParkGallery.Tests/IconParkGallery.Tests.csproj -c Debug --filter 'FullyQualifiedName~IconCatalog|FullyQualifiedName~IconGallery'`。
Expected: 所有原 IconPark 功能保留；跨页主题保留且搜索/图标实例不泄漏。

### Task 9: 生成快照、几何输入与真实桌面验收

**Files:** Modify Gallery `GeneratedFiles/**`；Create `tests/IconParkGallery.Tests/Controls/IconGalleryGeometryTests.cs`；Modify Workspace shell tests；取证二进制依 scripted-visual-acceptance 放在仓库外登记临时目录，查看后清理；文本摘要记 progress。

**Interfaces:** 已完成三页和外壳；Produces 自动化结果、生成差异清单、实际窗口截图/交互记录、性能对照及明确限制。

- [x] Repository 外备份确切 GeneratedFiles，清空生成目的地后串行 Rebuild Debug net10；第二次从空目录生成并比较。后续验证关闭 EmitCompilerGeneratedFiles，不混入不同 TFM 的末次覆盖。
- [x] 修改过图标生成模板，故需从 `.artifacts/bin/Release/net10.0` 连续运行图标生成器两次并审计差异；生成目录元数据允许变化，公共图标 API/几何不能意外漂移。
- [x] 在 1300×900、1040×720、520×720、520×520 测标题栏/侧栏/内容 bounds、折叠、可见滚动条；社区允许既定横向滚动，其余页面避免不必要横向溢出。
- [x] 对实际可见菜单 header 和图标卡左/中/右测试 InputHitTest、hover 和点击；输入真实 headless wheel，验证内滚动和边界链；临时覆盖层作负对照，证明测试能发现拦截。
- [x] Windows CSD 用测试子类观察真实 NotifyConfigureTitleBar，保留菜单/功能断言及实际附着时几何断言，不修改生产 UI 迎合 client tree 假设。
- [x] 使用 scripted-visual-acceptance skill 在真实 macOS Gallery 验证：四语言、深浅、compact、折叠、首尾分类、搜索清除、四主题、复制和内外滚动；可观察前后状态才计作输入成功。
- [ ] 保留 Motion 和 96 图标，复现连续 hover；独立进程查看首次启动和动画节奏。若异常，单变量 A/B 依赖/配置创建时机并记录，不沿用旧会话未经完整实测的强因果结论。 **部分完成：保留配置且新进程启动检查通过；原生连续 hover 节奏缺乏可靠证据，未声明性能修复。**
- [x] 运行完整 Debug/Release 测试，输出发现数/通过数；当前机器不能做的 Windows 原生验收列为限制，由 Windows CI/headless 支持但不假报原生通过。

Expected: 新生成快照一致；公共图标 API 无意外变化；原场景可用并有真实证据。仅截图、事件投递成功或零测试不满足完成条件。

### Task 10: CI build 与候选产物晋升

**Files:** Rewrite `.github/workflows/release-iconpark.yml`；完善 Task 2 manifest/签名比较工具及测试。

**Interfaces:** workflow_dispatch `SourceRef` 必填完整 40 位 SHA，`PublishToNuget=false` 默认；`CandidateRunId` 字符串，publish 时必填。build 路径输出 `NuGetPackages` artifact；publish 路径只消费指定 run。

- [x] 写 manifest/候选来源失败用例：错误仓库/工作流、未成功 run、SourceRef/version/run/hash 不符、缺 manifest、多包、被替换包、签名额外文件，先确认新功能缺失。
- [x] build 路径校验 checkout SHA/版本一致，运行 Python、Debug/Release 构建与 Gallery 测试，干净目录 pack 一次，检查 nuspec 和来源，写 manifest/SHA256SUMS 上传。
- [x] publish 路径只在 PublishToNuget=true 运行并跳过 build；用最小 contents:read/actions:read 从本仓库 CandidateRunId 下载，检查 API run/manifest 与 SourceRef；禁止 restore/build/pack。
- [x] 在独立缓存用确切候选建立 net8/net10 consumer，编译 IconParkIcon 和代表图标；显式 UsePublishedIconParkPackage=true 验证 Gallery 使用该包。局部开发包不能替代将晋升的 CI 包。
- [x] 推送不使用 skip-duplicate，任何非零退出 fatal；结果不明确时查询而非自动重推；官方签名包按 entry 核验。
- [x] 本地工具测试和工作流校验通过。真实 GitHub 预演需要后续用户授权的远程任务；没有该授权时报告“待真实预演”，不偷偷推送计划或代码。

Expected: 已验候选可被单独晋升，publish 不再打包；候选来源和字节被机器检查。真实预演没跑时不宣称流水线已在线通过。

### Task 11: Skill 与维护文档闭环

**Files:** Modify `.agents/skills/version-release/SKILL.md`、`references/release-checklist.md`、现有 `tests/test_skill_contract.py`；Modify `.agents/skills/update-gallery-maintain-docs/SKILL.md`；Create `docs/Maintain/IconParkGallery/ARCHITECTURE.md`、`VALIDATION.md`；只在确有变更时更新根 README 中失效说明。

**Interfaces:** 发布语义、命令、字段、产物来源与 Tasks 2/3/10 完全一致；维护技能使用本项目 gallery 两项目和真实文档路径。

- [x] 应用 skill-creator/writing-skills，先用实际场景校验：完整发布、仅依赖升级、已对齐、上游部分发布、预演产物不符、未授权远程操作。文本断言只是辅助，不替代场景和脚本验证。
- [x] release skill 采用确定性 resolver、最新稳定候选和配套 Avalonia；“发布新版本”按完整流程执行，不再为已授权常规步骤重复确认；当前“制定计划”不得推断为发布。
- [x] checklist 精确写明先推候选 SHA 供 CI build，验候选后打 annotated tag，再 CandidateRunId 晋升；不能写发布前本地未提交包哈希等于 CI 包。
- [x] 保留源码标签/nuspec commit、公共 API、生成快照、两 TFM、隔离消费、vendor 边界和模糊发布查询规则；路径统一 `.artifacts`。
- [x] 文档维护 skill 加合法 frontmatter，去掉不存在的 controlgallery/AtomUIGallery 路径，引用 `gallery/IconParkGallery`、Desktop、测试和上述维护文档；不为例行代码改动强制制造整套日志。
- [x] 维护文档记录最终三页结构、纯目录、状态/释放边界、生成命令、构建引用开关与实际验收限制。commit-msg、迁移 skill 不改，四个空 skill 不扩展。
- [x] 运行 skill 结构校验及两套发布工具/skill 测试，检查所有命令可从说明的目录执行。

Run: `python3 /Users/chinboy/.codex/skills/.system/skill-creator/scripts/quick_validate.py .agents/skills/version-release`，以及对 update-gallery-maintain-docs 的相同校验。
Expected: 技能可被正确触发、路径可执行、授权范围明确，文档与实际实现一致。

### Task 12: 集成交付与最终完成判断

**Files:** Update progress 与实际变更涉及的维护文档；不为完成计划自动创建远程发布。

**Interfaces:** Consumes 前述任务证据；Produces 可审查的完整改动、候选包、验收报告与明确未做事项。

- [x] 重新执行唯一一轮最终 Debug/Release 构建测试、发布工具测试、skill 校验与 git diff --check；除新失败/新改动外不重复无意义全量构建。
- [x] 干净目录打本地候选并验证 ID/版本/两 TFM/Core 依赖/源码/Logo；隔离缓存编译两个 consumer，核对实际 assets.json 使用候选。
- [x] 对照设计逐项审查 Banner 成品/大小、侧栏官方 Logo、社区最终参考、39 图标与四主题、Tags 搜索、滚动链、复制并发和动态版本。
- [x] 核查生成差异和公共 API、vendor 未动、未混入原用户无关改动；确认旧文档和现行 release skill 不互相矛盾，旧 2026-10-19 文档标记被本设计取代。
- [x] 如实交付测试数量、截图/交互证据、候选包路径/摘要、Windows/原生/远程 CI 的实际覆盖范围；未完成的外部预演不写成通过。
- [x] 当前请求到本地重构交付为止。后续明确“发布新版本”再按新 skill 的完整流程执行，不新增重复固定确认。

Expected: 所有本地任务完成并可评审；发布状态与重构完成状态清楚区分。

## 自检结论

- 设计中每项要求均映射 Tasks 1–12；Banner、最终 Community、Skill 和参考会话中的后续修订没有遗漏。
- 输入几何、异步反馈、初次启动、Windows CSD、错误候选及 NuGet 签名均有负责的测试/验收任务。
- Material 的最终效果作为目标，MinWidth 和 IconPark 专属行为按本项目原合同保留。
- 实施结果、实际通过数量、审核修复和未执行的外部检查以 `docs/superpowers/progress/2026-10-20-iconpark-refactor.md` 为准；下列检查项按实际证据更新。
