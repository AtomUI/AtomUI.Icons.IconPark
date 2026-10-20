# IconPark 按 Material 最终方案重构设计

状态：用户已确认并要求开始实施；范围为本地重构与验证，不含远程发布。

## 目的与依据

让 IconPark Gallery、品牌资源、构建产物及发布 skill 采用 Material 项目最终被用户接受的模式，同时保留 IconPark 的图标语义、公共 API 和现有工作区成果。

证据优先级：当前用户要求 → 参考会话后续明确要求 → 最终代码及验证记录 → 早期设计。参考会话为 `codex://threads/01a15324-3f83-7b82-986c-73f735f5eda9`，标题为“更新 AtomUI 的依赖到 AtomUI 6.2.6”。旧会话的发布授权仅说明期望的 skill 语义，不构成本次直接发布 IconPark 的指令。

本次调研固定的代码基线：

- Material：`714fd729bdd4b3655060f02adec66bc4ebe2cdde`。
- AtomUI 参考标签：`v6.2.7`，提交 `4021b4ed7ab49e12fa047fa8ad8cc42870937222`。实施时通过 NuGet 解析器确定真正目标；若目标变化，重新审查对应标签，不能套用旧版 API。
- IconPark HEAD：`8378939`，另有未提交的 GalleryBase、IconFilterPanel、测试及 release skill 改动。实施基于完整工作区做增量审计，不能用 HEAD 覆盖这些文件。

## 从会话确认的最终要求

| 范围 | 最终要求 | 取代的旧方案 |
|---|---|---|
| 导航 | Overview、Community 顶部一级；Categories 默认展开，分类作为子项，每个分类配语义图标 | 平铺分类；单一 Icons 页加内部分类栏 |
| Categories | 只展开/折叠，不进入内容路由 | 为分组建立空页面 |
| 侧栏品牌 | 使用 AtomUI 的 `atomui-oss.svg`，品牌区右侧是折叠按钮 | 自定义 Gallery Logo；用风格选择器占据折叠入口 |
| 社区页 | 严格对齐最终 AtomUI 参考：About、Vision/Mission、孵化卡、四个社区二维码 | 只有 Issues、贡献和 NuGet 的项目链接卡片 |
| Banner | 参考最终红黑电路风格，1536×512、3:1、不带版本；运行时 WebP ≤200 KB | 带版本徽章；直接使用较大的无损 WebP |
| 版本 | 发布时跟随完整 AtomUI 稳定包族；Avalonia 从包依赖解析 | 固定旧计划里的 6.2.6；独立选择 Avalonia 最新版 |
| 输出与包图标 | `.artifacts` 布局，NuGet Logo 与 AtomUI 原文件一致 | `output`；透明圆形旧 Logo |
| 发布技能 | “发布新版本”驱动完整流程；失败停止、已对齐不重复发布 | 每次常规流程再加一次固定确认 |

Material Banner 最终文件为 `gallery/MaterialGallery/Assets/atomui-material-icons-banner.webp`，149,916 字节，约 146.40 KiB。会话先要求无损压缩，之后明确要求压到 200 KB，最终接受高质量有损 WebP；不能再把“WebP 必须像素无损”写成要求。

## 范围与不变量

- 包 ID 与命名空间保持 `AtomUI.Icons.IconPark`；图标公共类型、名称、几何、颜色语义不因 Gallery 改造而变。
- 保留 39 个分类及其生成顺序，四主题顺序沿用现状：Outlined、Filled、TwoTone、MultiColor。
- 名称和 Tags 均参与搜索，保持不区分大小写；首次和增量加载均为 96 项。
- 保留四语言：`en-US`、`zh-CN`、`zh-TW`、`pt-BR`。
- Debug 为 `net10.0`；发布库为 `net10.0;net8.0`。
- 默认窗口 1300×900，保留当前 `MinWidth=520`；不能因为 Material 的验收尺寸是 1040×720，就把本项目最小宽度擅自提高到 1040。也不新增 720 最小高度限制。
- 保留可见滚动条、分类滚动、内容滚动及必要的滚动链；不得通过取消约束或关闭动画隐藏问题。
- 不同步或修改 `iconpark/` 上游数据，不重做整个图标库，不为空 skill 填入无关工作流。
- 当前任务不含提交、推送、标签和 NuGet 发布；实施与正式发布是后续明确任务。

## 方案选择

推荐“在现有迁移上增量对齐最终方案”：复用已完成的 GalleryBase 接入，替换过渡页结构，补齐品牌、交互、工具和 CI。

“只套界面”会留下版本、生命周期和发布缺口；“整库复制 Material”会覆盖 IconPark 的四主题、Tags 搜索和现有改动。二者不采用。

## 目标结构

```text
GalleryBase Shell
├── Settings / Theme / Language
├── Sidebar
│   ├── atomui-oss.svg + collapse/expand
│   ├── Overview                     默认路由
│   ├── Community
│   ├── Categories                   默认展开，仅分组
│   │   └── 39 个分类 + 对应图标
│   └── Website / NuGet / GitHub + v<IconParkVersion>
└── Routed Content
    ├── Features/Overview
    ├── Features/Community
    └── Features/IconCatalog          同一页面实现，按分类建会话
```

`IconParkGalleryModule` 负责不可变品牌、导航和延迟路由工厂。`WorkspaceWindowViewModel` 继承 GalleryBase，额外只拥有 IconPark 主题偏好及产品路由释放。`IconParkNavigation` 仅适配 NavMenu、折叠和语言变化。

新增纯生成目录 `Models/IconCategoryCatalog.g.cs`，暴露 `IconCategoryCatalog.Categories : IReadOnlyList<string>`。生成器和 Repository 共用这一来源。模块配置不得为了获取分类创建 Repository；配置期间也不创建图标控件，图标使用延迟工厂，每次建菜单得到新的实例。

## 页面与资源

### Overview 与 Banner

标题固定为 `ATOMUI ICONPARK ICONS`，副标题为 `ByteDance IconPark Icons for Avalonia`。延续最终 Material 的红黑电路背景、白色标题和底部五图标构图，图标取自 IconPark 的代表性符号；不在图中写版本或安装命令。

产物为 `Assets/atomui-iconpark-icons-banner.png` 和 `.webp`；PNG 保留为设计母版并排除 AvaloniaResource，运行时只加载 WebP。WebP 最多 200,000 字节，尺寸精确为 1536×512；文字、图标和裁切需人工视觉检查，不能仅看文件大小。

参考会话使用 Routin 的 `gpt-image-2-all` / `gpt-image-2`，后来成功生成；供应商是制作过程信息，不是产品运行依赖。执行生成任务时读 imagegen skill，使用当前授权可用工具。若要沿用历史自定义 API，先确认当前请求与工具约束是否支持；不复制凭据，不静默切换指定供应商，也不把历史多次 504 重试写成固定流程。

本次方案定义 IconPark 文案与风格，尚未生成或获用户接受新的 IconPark Banner。实施后应提供实际成品及首页截图评审；Material 已接受的图不能冒充 IconPark 已接受的成品。

首页提供 .NET CLI、PackageReference、Package Manager 三标签、.NET 8/10 标签、复制按钮和浏览图标入口。版本来自 `AssemblyMetadata("IconParkVersion")`，由 `GalleryVersionInfo` 统一提供，禁止 XAML 硬编码。浏览入口直接导航到 Abstract 分类；外部链接集中在 `GalleryProjectLinks`。

### Community

以 Material 最终 CommunityPage 和会话“图一严格按照图二实现”的原参考截图为基准：About AtomUI、Vision/Mission、Home/Gitee/GitHub、TLAIC 孵化介绍、公众号/Telegram/微信群/QQ群四卡。

保留参考内容宽 820、外边距 32、间距 18、二维码 144 的布局契约，窄视口通过横向和纵向滚动访问完整内容，不能擅自缩小二维码或重新排成另一套卡片设计。Logo 使用官方 SVG 及白色变体，二维码直接复用原资产，不用生成模型重画。社区链接保持参考的 AtomUI 社区地址；项目页脚则指向 IconPark 仓库和 NuGet，两者用途不同。

### IconCatalog

顶部左侧分类标题与匹配数量，右侧四主题 Segmented；窄时换行。下面是全宽搜索框，再下面为独立滚动图标网格。去掉第二套页面内分类导航。

分类为路由状态；主题在工作区共享；搜索、滚动、Repository 属于当前页面。切分类建立新会话并清空查询，主题变化保留查询但重置滚动；搜索、分类、主题变化都回到顶部。离开路由后销毁旧页面会话，返回不复用已释放的图标实例。

Repository 增加 `MatchedIconCount`、`HasMatches` 和幂等 Dispose；重置时释放已创建图标及引用。复制请求使用序号与取消标记：只有当前已挂载页面的最新成功请求可提示成功；无剪贴板、异常、卸载和旧请求均不提示成功。

## 启动、版本与构建

保留 Native 平台检测、ReactiveUI ViewLocator、四语言和用户主题目录；补齐完整 Settings/Theme/Language 菜单及其功能。不能用关闭 Motion、降低图标批量或改变原 hover 场景来规避卡顿。

会话中的 Dispatcher 时序是有源码证据的候选原因，后续 6.2.7 用户反馈“好像修复了”；原会话也纠正过因果结论过强。计划同时使用修复后的正式依赖、纯分类元数据和独立进程检查，性能归因仍需单变量实测。

版本解析以最新稳定 AtomUI.Core 候选为准，要求实际使用的 AtomUI 包都存在该候选，包括新增的 AntDesign 和现有语言包；候选缺失即 blocked，不回退旧交集。保留 IconPark 解析器已有的 nuspec repository commit、本地标签及两 TFM 的 Avalonia 一致性校验。

输出统一 `.artifacts/bin/<Configuration>/<TFM>`、`.artifacts/<Project>/obj`、`.artifacts/Nuget/<Configuration>`。NuGet Logo 字节匹配目标 AtomUI 标签的原文件；侧栏 SVG、窗口图标和 Banner 各自独立。旧 output 目录保留。

Gallery 默认 Debug/Release 均用 ProjectReference；`UsePublishedIconParkPackage=true` 才用 PackageReference，便于用隔离本地源验证确切候选包。

## 发布工具与 skill

发布脚本统一放 `scripts/release/`，旧 skill 内解析器保留薄包装以兼容入口，不能维护两套算法。主要工具是 `resolve_release_version.py`、`validate_nupkg.py`、`verify_release_artifact.py`，配 fixture 测试。

发布 skill 明确区分：

- “发布新版本”：查询、依赖和 Gallery 兼容改造、验证、提交、推送、预演、标签、晋升、NuGet 核验的完整流程，已有授权范围内不重复加固定确认。
- “仅升级依赖”或“生成计划”：完成对应本地任务，不升级为发布请求。
- 版本已对齐且无独立发布授权：停止重复发布；领先、包族不完整、标签占用、验证失败：报告并停止相关动作。

移除 IconPark 当前 skill 中与最终模式冲突的“所有常规发布必须再确认一次”规则，并保留保护无关改动、禁止强推/重用标签、公共 API 审计和 vendored source 边界。不要从参考会话推断本次已经获发布授权。

`update-gallery-maintain-docs` 改用本项目真实 gallery 和 `docs/Maintain/IconParkGallery` 路径，补齐 frontmatter；根据真实差异维护文档，不凭空补大套文档。`commit-msg`、Avalonia 迁移 skill 本次不重写。四个空 skill 不填充为新功能。

## 真正的候选产物晋升

修正参考项目跨两次 workflow 会重新打包的缺口。工作流分 build 候选与 publish 晋升两条路径：

1. build：输入完整 SourceRef，检查源码及版本，Debug/Release 构建测试，干净目录 pack 一次，验证包，上传包、SHA256SUMS、release-manifest.json。
2. manifest 记录 package/version/AtomUI/Avalonia/source SHA/run ID/package SHA256。
3. publish：输入同一 SourceRef 与 CandidateRunId，从本仓库指定成功候选 run 下载产物；验证 run/workflow 来源、manifest、版本、SHA、单包数量及全部 ZIP 内容规则。
4. publish 路径不执行 restore/build/pack；不能通过再次运行 build 来“复用”预演结果。
5. 候选通过且完成审阅后创建 annotated tag；核验远程分支和 tag peeled SHA，再晋升该候选。
6. NuGet 推送失败或结果不明确时先查询；不使用 skip-duplicate 掩盖占用。
7. NuGet 签名会改变整个包哈希；核验官方包时逐 ZIP entry 比较原始内容，只允许新增标准 `.signature.p7s`，同时核验 nuspec、TFM 和依赖。

## 验收与完成定义

自动化覆盖纯配置、41 条页面路由、39 分类图标/四主题/标签搜索/96 项批次、复制并发与卸载、语言订阅释放、两 TFM 消费、包检查、输出路径及产物晋升。

视觉与交互至少覆盖 1300×900、1040×720、当前最小宽度 520 的紧凑窗口；社区页保留参考宽度及横向可达性。检查深浅、compact、四语言、侧栏折叠、滚动链、首尾分类、标题栏与全卡片命中。在 macOS 真实桌面验证连续 hover 和菜单/轮滚动，不把“注入事件成功”当成状态改变证据。Windows CSD 标题栏可位于 client visual tree 外，测试观察真实 NotifyConfigureTitleBar 回调，不能修改生产布局迎合测试。

完整重构完成意味着：页面和品牌符合最终方案、IconPark 原功能保留、脚本/skill/CI 约定一致、生成快照可复现、两框架候选包可消费、真实交互证据成立。正式发布作为后续明确发布任务；本计划完成不要求制造 NuGet 新版本。
