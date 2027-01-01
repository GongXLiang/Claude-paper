# Changelog

## 0.8.3 — Dark OLED (玄墨) theme, unified 5-theme naming & stricter validation

- **New 5th theme — `Claude Paper · 玄墨 (Dark OLED)`:** Added solid ultra-deep warm charcoal app theme `themes/dark-oled.json` (no `background` wallpaper) and matching terminal palette `themes/terminal-dark-oled.json`. Using a zero-step unified ground ("One Pool" / 一池), `--background #040303` mixes with 5% `#DFDCD4` under Orca's dark `--chat-canvas` formula so the outer frame, `--chat-canvas`, `--editor-surface`, and terminal all land on `#0F0E0D` (with recessed `--chat-code-block #080706`, `--card #151311`, `--popover #191715`, `--tab-active` / `--chat-user-message #1E1C1A`, and `--accent #211F1D`). Dark dividers stay intentionally low-contrast (`--split-divider` / `--border #191715`, `--sidebar-border` / `--worktree-sidebar-section-divider #161412`, `--menu-separator #1E1C1A`) alongside slightly softened OLED syntax hues (`4.95` min UI contrast, `5.83` min syntax, `4.97` min current-line, `4.47` min selection, `4.0` picker focus L* step).
- **Unified 5-theme naming & 1:1 terminal mirror (zero breaking changes):** Updated display `title`s across all 5 app themes and 5 `terminalThemes` in exact matching order (`素宣 (Light)`, `竹笺 (Light Grain)`, `松烟 (Dark)`, `墨竹 (Dark Grain)`, `玄墨 (Dark OLED)`), keeping solid editions first in each mode. All existing theme `id`s, `claude-paper-icons`, and the 4 bundled font `family` names remain unchanged.
- **Stricter offline validation:** Extended `scripts/check-theme.py` to support single-sided solid dark variants (`dark-oled`), assert Orca's `--chat-canvas == --editor-surface` zero-seam alignment across all 5 themes and `--editor-surface == --sidebar` zero-step ground for `dark-oled`, enforce unique ordered 1:1 title/mode mirroring and solid-first defaults, and validate schema, surface alignment, and ANSI contrast across all 3 terminal theme files (`5` manifest entries).

新增第 5 套超深暖炭纯色暗色主题 `Claude Paper · 玄墨 (Dark OLED)`（无壁纸）及配套终端色板 `themes/terminal-dark-oled.json`：采用零台阶「一池」方案，`--background #040303` 经 Orca 暗色 `--chat-canvas` `+5%` 混色公式后，侧栏、标签栏、对话画布、编辑器与终端统一落于 `#0F0E0D`（`--card #151311`、`--popover #191715`、`--chat-code-block #080706`、`--tab-active` / `--chat-user-message #1E1C1A`、`--accent #211F1D`），并保持更暗克制的低对比暗色分割线（`--split-divider` / `--border #191715`、`--sidebar-border` / `--worktree-sidebar-section-divider #161412`、`--menu-separator #1E1C1A`）与微降刺眼度的 OLED 语法色。统一全部 5 套应用主题与 5 套终端主题的展示名称并保持 1:1 严格同名镜像（纯色版排各模式首位；全部既有 `id`、图标与 4 款字体 `family` 原样保留，存量用户零破坏）。扩展 `scripts/check-theme.py` 支持单侧无壁纸暗色变体、新增全部 5 套主题的 `--chat-canvas` 零接缝断言与玄墨零台阶断言，并补齐终端主题 schema、表面对齐与 ANSI 对比度校验。

## 0.8.2 — Slimmer package, paper-theme terminal entries, and syntax, contrast, font & icon fixes

- **Slimmer package:** `678` files / `36.38 MiB` → `528` files / `8.53 MiB`. The showcase website, its media and the `2880 × 1800` capture masters moved to the `site` branch (GitHub Pages now serves `site:/docs`). The plugin keeps the PNG store icon and seven full-size `1600 × 1000` static WebP store images, and the unused v0.4 root icons are gone.
- **Terminal themes for all four editions:** `竹笺` and `墨竹` now have their own `terminalThemes` entries (same colors as `素宣` / `松烟`), so Orca's **Use theme colors** picks the one with the matching name.
- **Syntax:** plain `constant` and `markup.italic` no longer fall back to Orca's own red, blue and purple; object-literal keys, list markers and other constants are now colored, TypeScript type colons and `${ }` stay quiet in the operator grey, and dark decorators now use the control-flow color, as light ones already did. The rule count stays `26`.
- **Contrast:** light links move to `#266BA6`, light Chat code blocks to `#FFFFFF`, and the light Git "modified" color is darker; light comments, numbers, constants, primitive types and functions reach `4.5:1` on the current line. Dark `--accent` becomes `#34312D` so the focused menu row stands off the popover, while menu and divider hairlines keep their previous values.
- **Fonts:** Chinese italic comments stay in `Maple Mono CN` on its 2:1 grid, `WenKai Paper` Bold now covers weights `500–700`, and each `Maple Mono CN` weight regains `540` symbols, including `☐ ☑ ⚠`, Braille spinners, Greek and Cyrillic.
- **Icons:** `49` related files such as `SKILL.md`, `.mcp.json`, `eslint.config.ts`, `Podfile` and `.zshrc` now share the mark of their tool or language (`507 / 512` mappings, no new artwork); `.v` is labelled Verilog.
- **Orca 1.4.321 and tooling:** the READMEs and store screenshots use the current setting names (`Background opacity` / `背景不透明度`, `Use theme colors` / `使用主题配色`), store links point to the canonical `orca.dev`, the Codex theme installer upgrades files from earlier releases with a `.bak` backup, and the offline checks are stricter.

安装包大幅瘦身：`678` 个文件 / `36.38 MiB` 减至 `528` 个 / `8.53 MiB`，展示网页、网页素材与 `2880 × 1800` 原图移至 `site` 分支（GitHub Pages 改由 `site:/docs` 提供），插件内只保留商店图标与 7 张 `1600 × 1000` 静态 WebP。「竹笺」「墨竹」新增同名终端主题（配色与「素宣」「松烟」相同），「使用主题配色」可直接选中同名项。语法与对比度：补齐 `constant` 与 `markup.italic` 的颜色，TypeScript 类型冒号保持灰色，深色装饰器与控制流同色；浅色链接改为 `#266BA6`、对话代码块改为纯白，深色 `--accent` 调为 `#34312D`，菜单与分隔细线保持原值。字体：中文斜体注释继续使用 Maple Mono CN 并保持 2:1 对齐，文楷 Bold 覆盖 500–700 字重，每个字重补回 540 个终端符号（含 ☐ ☑ ⚠ 与盲文转轮）。新增 49 个图标别名（共 `507 / 512` 项映射）。说明文字与商店截图改用 Orca 1.4.321 的设置名称（背景不透明度、使用主题配色），Codex 主题安装脚本升级旧版文件前自动留存 `.bak` 备份。插件仍为纯数据类型（`execution: "data"`）。

## 0.8.1 — Paper-grain 0.78 opacity guidance, redesigned store/README cover & refreshed gallery

- **Paper-grain `0.78` (`0.75–0.80`) Background Opacity guidance:** Added clear reminders across Orca Community Store metadata (`orca-plugin.json`), annotated `store-paper-{light,dark}.png` Terminal + Chat screenshots, both GitHub READMEs (pinned directly beneath the cover art), and the bilingual showcase site (`docs/index.html`, `docs/zh-CN.html`) explaining that Orca defaults to `1.0` opacity and must be set to **`0.78`** (`0.75–0.80`, with **Left sidebar = Default**) to reveal `竹笺` / `墨竹` laid ribs, *kōzo* fibres, and pale-gold bamboo strokes.
- **Redesigned `1600 × 1000` store & GitHub README cover (`docs/assets/cover.png`, `scripts/media-cover.html`):** Twin unclipped `16:10` captures (**Bamboo Laid** CLI + Chat and **Ink Bamboo** Dual Chat + Files) staged over a dark sumi-bamboo studio desk with a continuous `103°` fold, brushed-brass `grain 0.78` macro loupe, stepped four-color core palette (`Bamboo Laid`, `Ink Bamboo`, dual-mode `Cinnabar`, dual-mode `Link Blue #2970AD/#6DA9DC`), fanned `455 Paper Fold` icon pocket, and lower-right vertical colophon with vermilion chop (`纸`).
- **Refreshed Orca Store gallery (`screenshots[0,1,3]`):** Replaced Screenshots #1 & #2 with continuous Terminal + Chat paper-grain comparisons (`store-paper-{light,dark}.png`, annotated with bilingual `0.78` opacity callouts) and replaced Screenshot #4 with a combined TSX editor (`DateBadge.tsx`) + native diff (`analyze.py`) + Source Control split (`store-code-diff-dark.png`). Theme palettes, icons, bundled fonts, and data-only execution (`execution: "data"`) are unchanged from `0.8.0`.

重点补充 **纸纹主题 `0.78`（推荐 `0.75–0.80`）背景透明度设置引导**：同步写入 Orca 社区商店简介与前两张终端+对话带标注实拍截图（`store-paper-{light,dark}.png`）、中英文 GitHub README（置顶于封面图下方）以及双语展示网页，明确说明 Orca 默认 `1.0` 不透明度会遮住「竹笺 / 墨竹」纸纹与淡金竹叶，需在 **设置 → 外观 → 高级** 调整为 `0.78` 并保持左侧边栏为 **默认**。同步重绘 `1600 × 1000` 社区商店及 README 封面首图（`docs/assets/cover.png`：双实机 `16:10` 无裁切界面叠放于 103° 墨竹折纸桌面、黄铜 `0.78` 纸纹放大镜、含双态朱砂与链接蓝 `#2970AD/#6DA9DC` 的四阶梯色卡、455 枚纸折图标卡袋及右下竖排题款朱砂印），并将商店第 4 张截图更新为 TSX 语法高亮与 Diff + Git 变更审阅同屏视图（`store-code-diff-dark.png`）。主题配色、图标库、随包字体与纯数据权限边界（`execution: "data"`）与 `0.8.0` 保持一致。

## 0.8.0 — Paper-grain themes, Orca 1.4.310+ palette, WenKai GB & 180-family icons

- Expanded the theme family into four paired palettes: renamed the solid editions to **Plain Xuan (`素宣`)** and **Pine Ink (`松烟`)**, and introduced two seamless `960 × 960` tiled paper-grain variants — **Bamboo Laid (`竹笺`)** with laid paper ribs and pale-gold bamboo strokes, and **Ink Bamboo (`墨竹`)** with sumi-washi cotton fibres and antique champagne-gold bamboo tuned around `#1B1A18` / `#201F1D` surfaces.
- Adapted both app themes to Orca 1.4.310+ E′ capsule tabs and rounded split cards (`PR #57460`), and expanded `tokenColors` from 19 to **26** semantic syntax rules covering fine-grained JS/TS/JSX/TSX scopes (`PR #65093`), synchronized with the Codex CLI `.tmTheme` companions.
- Rebuilt **`WenKai Paper`** from LXGW WenKai GB v1.530 (`6,765` CJK + ASCII characters) and updated **`Maple Mono CN`** v7.9 (`3,764` glyphs) via reproducible `scripts/build-fonts.py` with offline site font subsets (`docs/assets/fonts/*-Site-*.woff2`) and SIL OFL 1.1 notices.
- Redrew the `455` original file SVGs (`458` manifest mappings alongside uniform honey-kraft folders) into **180 distinct visual families** using baked path geometry (`scripts/icon_geometry.py`, no masks or clip paths; minimum icon contrast `3.06`), giving package manifests, lockfiles, configs, ML/assembly, archives, and media formats dedicated motifs.
- Redesigned the bilingual showcase website (`docs/index.html`, `docs/zh-CN.html`) with Folded Light (`103°` develop sweep), a 6-stop Focus Lens (including `1:1` Paper Grain macro inspection), a searchable 180-family icon sheet filterable by purpose or color with an optical loupe, Bookmark Hop language switching, and centered logo README headers.
- Recaptured all paired paper-grain workspace scenes (`chat`, `diff`, `agents`, `files` at `2880 × 1800` & `1600 × 1000`), refreshed the bilingual icon specimens (`docs/assets/icons{,-zh}.png`), and rebuilt the Orca store cover (`docs/assets/cover.png` using unclipped `16:10` Dual Native Chat plates `cover-chat-{light,dark}-large.png`, 4 tactile swatches, and a 103°-creased 10-slip Paper Fold origami fan) along with updated store metadata and 6-image gallery. Data-only execution (`execution: "data"`) and WCAG `≥ 4.5:1` contrast (`4.55` light / `5.12` dark) remain preserved.

将主题拓展为两套四款配色：原有纯色双主题更名为「素宣」（Plain Xuan）与「松烟」（Pine Ink），并新增两款无缝 `960 × 960` 平铺纸纹主题——浅色「竹笺」（Bamboo Laid，横向帘纹配淡金竹影）与深色「墨竹」（Ink Bamboo，面向 OLED 的 `#1B1A18` / `#201F1D` 乌纸棉纤维配香槟金竹影）。同步适配 Orca 1.4.310+ 胶囊标签与圆角分屏卡片层次（`PR #57460`），并将 `tokenColors` 从 19 条扩展至 26 条精细 JS/TS/JSX/TSX 语法规则（`PR #65093`），同步更新 Codex 配套 `.tmTheme`。基于霞鹜文楷 GB v1.530 与 Maple Mono CN v7.9 重建随包字体（分别覆盖 6,765 与 3,764 个字符）并新增站点子集构建流程与 SIL OFL 1.1 说明。将 455 枚原创文件图标（含统一牛皮纸文件夹共 458 项映射）重绘归纳为 180 个视觉家族并烘焙纯路径几何数据。重构中英文展示网页与实拍截图阵容（引入 103° 明暗同纸光扫对照、6 档局部放大镜头含 1:1 纸纹微距、支持用途/色系筛选与光学放大镜的 180 族图标图鉴及原地书签语言切换），同步更新社区商店首图（完整 16:10 无裁剪双端原生对话实拍、4 枚质感色卡与 103° 折纸书签扇面）及 6 张商店展示截图，继续保持纯数据插件权限边界（`execution: "data"`）与 ≥ 4.5:1 文本对比度。

## 0.7.1 — Origami orca logo and refreshed store cover

- Replaced the plugin icon (`docs/assets/icon.png` and `docs/assets/identity-master.png`) with a terracotta-ground origami orca featuring a 6-petal botanical eye motif, with provenance documented in `docs/IDENTITY.md`.
- Refreshed the store cover (`docs/assets/cover.png` via `scripts/media-cover.html`) with a new 2880 × 1800 native Warm Night split capture (`docs/assets/cover-scene-large.png`: Claude Code CLI on the left, Antigravity native Orca Chat with `#6DA9DC` file links, borderless inline-code pills and expanded changed-files review card on the right, Explorer far right) plus an 8-card core theme color swatch strip at the bottom.
- Kept application/terminal palettes, fonts, `458` icon mappings, and the data-only execution boundary unchanged.

替换为陶土色底面的折纸虎鲸图标（眼部保留六瓣植物星芒徽记，来源说明写入 `docs/IDENTITY.md`）；重构商店首图 `docs/assets/cover.png`（来自 `2880 × 1800` 暖夜模式原生实拍 `docs/assets/cover-scene-large.png`，左侧为 Claude Code CLI、右侧为展示墨蓝文件链接与「2 changed files」卡片的 Antigravity 原生 Orca Chat、最右侧为资源管理器），并在底部新增 8 张核心配色色卡条。应用/终端配色、内置字体、`458` 项文件图标映射及纯数据权限边界保持不变。

## 0.7.0 — Full 79-token palette, CJK fonts and refreshed screenshots

- Upgraded both Warm Paper and Warm Night to full 79-token Orca coverage with brightened ink-blue links (`#2970AD` / `#6DA9DC`), softened borderless inline-code pills, recessed dark chat code blocks (`#1F1E1C`), warm terracotta active worktree borders and a 19-rule Cinnabar Seal syntax hierarchy (synced with Codex `.tmTheme` companions).
- Bundled CJK-ready interface and code typography: `WenKai Paper` (a GB2312 Level-1 + repo WOFF2 subset of LXGW WenKai) alongside `IBM Plex Sans`, and `Maple Mono CN` alongside `IBM Plex Mono`, with OFL licenses and author credits in `fonts/README.md`.
- Normalized the plugin name to `Claude Paper Theme`; plugin and contribution IDs remain unchanged.
- Recaptured Chat, editor, diff (`Changes`) and Markdown/files scenes in both light and dark modes in Orca 1.4.292 (retaining the 2026-11-26 dual-agent split captures and cover) and rebuilt the bilingual showcase site.

暖纸与暖夜双主题升级至完整 79 项 Orca 配色令牌，提亮书卷墨蓝链接（`#2970AD` / `#6DA9DC`）、改为无边框柔和行内代码药丸、加深暗色聊天代码块底色并建立 19 组「朱砂印章」语法分层（同步更新 Codex `.tmTheme`）。内置霞鹜文楷子集（`WenKai Paper`）与 `IBM Plex Sans` 界面字体，以及 `Maple Mono CN` 与 `IBM Plex Mono` 代码/终端字体，并补齐 OFL 许可与作者致谢。插件名称规范化为 `Claude Paper Theme`，在 Orca 1.4.292 中重拍了 Chat、编辑器、差异视图与文件浏览共 8 张明暗原生截图并同步更新双语网站。

## 0.6.5 — Community store screenshots

- Updated the store cover and four native Orca screenshots. Chat, the side-by-side Claude Code and Codex sessions, the editor and Markdown preview now show the honey-kraft folders in the file tree.

社区商店封面和四张 Orca 实拍图已换新。暖纸和暖夜场景的文件树都能看到金棕色文件夹的展开和收起状态。

## 0.6.4 — Honey-kraft folder pair

- Replaced the folder pair with rounded 1.5-unit outlines and translucent honey-kraft fills. The open state has a distinct inclined front flap; both states share the same tab and baseline.
- Updated bilingual pages, documentation and store specimen sheets. File icons and application palettes are unchanged.

采用已确认的牛皮纸金棕色文件夹方案：圆角描边、半透明填色，开合状态清晰区分。

## 0.6.3 — Warm clay folders

- Redrew closed and open folders with a shared baseline and centered geometry. The open state has a visibly lowered front cover and exposed paper insert.
- Replaced slate with muted warm clay; all folder names still share one consistent pair. Updated the website and both store specimen sheets from the shipped SVGs.

重新绘制文件夹开合图标：统一底边、展开前盖、露出纸张，并改用贴近主题的柔和陶土色。

## 0.6.2 — Icon specimens in the store gallery

- Added the existing light/dark Paper Fold specimen sheet as the third store gallery image, replacing the second agent-workspace color variant within the six-image limit.
- Shows 36 representative file types and both folder states directly from the shipped SVGs. Theme palettes and icon artwork are unchanged.

商店画廊新增图标明暗并排对照图，直接复用已有素材；主题配色和图标本身不变。

## 0.6.1 — Store name and visible installation count

- Renamed the plugin to Claude Paper theme; plugin and contribution IDs remain stable.
- Added dated official installation counts beside the first-screen install button in both languages, retaining the installation-section count and offline snapshot.
- Refresh both count locations together without replacing a newer snapshot with older data.

插件名称改为 Claude Paper theme；中英文首页首屏显示官方安装次数和统计日期。

## 0.6.0 — Whole Orca, Paper Fold 2

- Replaced folder-name colors with one slate folder design, including closed/open states for every name.
- Redrew file icons around distinct silhouettes and format marks: 340 suffixes and 115 exact filenames, each with a dedicated original SVG; 458 mappings including defaults. Added a generated full coverage catalogue.
- Recaptured five whole native Orca scenes in both modes at 2880 × 1800. Claude Code and Codex share one real left/right workspace; Chat remains the website default. Refreshed the cover, six store screenshots and bilingual READMEs.
- Rebuilt the website around a paper stack, a short desktop scroll sequence, stronger entrance motion and restrained page/mode crossfades. Manual choices pause automatic scene changes. Mobile, reduced-motion and no-JS fallbacks remain ordinary document flow.
- Kept application and terminal color palettes, optional Codex syntax themes and IBM Plex Mono unchanged. Data-only plugin; no new application permissions.

文件夹统一灰蓝，文件类型以不同轮廓和颜色区分；455 枚独立文件 SVG。宣传图改为完整 Orca 原生工作区，双 Agent 同屏协作；网页升级纸叠展示与滚动动效，保留暖纸/暖夜色调、中英文、键盘操作和官方安装量。

## 0.5.0 — Agent CLI companions and smoother presentation

- Added optional Codex CLI light/dark syntax themes generated from the editor palette, with a dependency-free, conflict-safe installer and bilingual instructions.
- Added optional IBM Plex Mono regular/italic/bold/bold-italic font contributions with the original OFL license and pinned source hashes. Existing font selections remain user-controlled.
- Preserved the website palette and layout; added decode-gated scene/mode crossfades, sliding active indicators, restrained scroll reveals, inline copy feedback and keyboard-accessible lightbox paging. Reduced-motion and no-JS fallbacks remain available.
- Added dated official store installation counts, a same-origin snapshot and scheduled refresh. Failures retain the last valid count.
- Refined the store summary, refreshed the cover and added genuine Claude Code/Codex CLI captures from the public date-kit demo. No private chats, paths, accounts or usage are published.
- Plugin execution remains data-only with no extra capability permissions. Folder matching remains exact-name based; the slate fallback is unchanged.

新增 Codex 配套语法主题与可选 IBM Plex Mono 字体；改进网页切换、按钮和滚动动效；展示带来源日期的官方安装量；宣传图加入真实 Agent CLI。保留现有主题色调、网页布局与纯数据权限边界。

## 0.4.2

- Redesigned 15 file-type icons with colored folded-paper silhouettes and larger centered recognizers, including Python, Notebook, C/C++, Fortran, JS/TS, Office, PDF, SVG, HTML, Docker and Markdown.
- Grouped each palette swatch with its label and hex value on both language pages.
- Added 2560×1600 chat previews from the existing native captures; responsive sources and the lightbox retain more native pixels without enlarging source crops.
- Kept app/terminal colors, folder icons and all 512 matching entries unchanged. Updated both rendered icon galleries.

## 0.4.1

- English and Chinese READMEs, static website pages, SVG galleries and runnable public examples. Language links preserve the current scene and color mode.
- 16 folder categories cover 118 exact names, including plugins and output; unlisted names retain the slate fallback. The website explains Orca's matching boundary.
- Distinct Python, Notebook, C, C++, Fortran, JavaScript and TypeScript marks. 77 SVGs and 512 mappings; redundant `.lock` filename entries now use the identical suffix fallback.
- 应用与终端配色不变。新增完整双语展示、通用目录规则和独立语言图标；保留未知目录的灰蓝色兜底。

## 0.4.0

- New GPT-generated origami orca identity, following Opus 5.5 design consultation.
- Slate default folders; skills, references, graph and data folder families.
- Distinct Word, Excel, PowerPoint, PDF, vector, HTML, notebook, Docker and LaTeX glyphs.
- Original SVG gallery; app and terminal colors unchanged.

## 0.3.0

- Added original Paper Fold file/folder icons: 51 SVGs, 355 mappings and expanded states for 10 semantic folder categories.
- Added an original plugin identity icon for the store and website.
- Preserved the existing app/syntax/ANSI palettes; added seven supported chat detail tokens and terminal cursorAccent.
- Replaced the split-reply cover with native chat, file tree and terminal scenes. Added six store screenshots and ten website scene images from a public demo.
- Rebuilt the README and showcase around scene tabs, light/dark switching and a keyboard-accessible lightbox. Removed the comparison slider.
- Documented terminal truecolor boundaries and Orca's optional Claude Code theme sync.
- Requires Orca 1.4.255 or newer; remains a data-only plugin without extra permissions.

## 0.2.1

- Added a split light/dark cover and six store gallery images from public native Orca demos.
- Rebuilt the README around real chat, editor, diff and terminal previews; added a seventh scene on the website and README.
- Added a dependency-free GitHub Pages showcase with theme switching, a keyboard-accessible comparison slider, image lightbox and copy controls.
- Added descriptive media metadata, a homepage link and a repeatable asset/link check.
- Preserved the 0.2.0 theme palettes and data-only permission profile.

## 0.2.0

- Redesigned both light and dark palettes with neutral warm surface layers and quieter separators.
- Replaced tan/rust selection fills with warm neutrals; reserved terracotta for actions and focus, with blue links and rose deletion colors.
- Aligned editor, active-tab and terminal backgrounds with the native chat canvas on Orca 1.4.253.
- Revised syntax highlighting, separated punctuation from variables, and added distinct bright ANSI colors.
- Checked primary hover, text, syntax and diff contrast; retained the same 66 supported app tokens and data-only permissions.
- Added design rationale and reference attribution in DESIGN.md.

## 0.1.1

First public release. Packages the existing warm light/dark app and terminal palettes with an MIT license, public installation instructions, and maintenance guidance. Theme colors are unchanged from the local 0.1.0 prototype.
