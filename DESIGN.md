# Current direction · 5-theme lineup & Dark OLED (`玄墨`)

## Unified naming & zero-breakage lineup

All five app themes and five `terminalThemes` share identical titles in the exact same order so Orca's **Use theme colors** matches every edition precisely, while all existing contribution `id`s and bundled font `family` names remain unchanged for existing users. The solid everyday editions lead each mode so fresh installs default to solid surfaces:

1. `Claude Paper · 素宣 (Light)` — solid light (`themes/light.json`, `terminal-light.json`)
2. `Claude Paper · 竹笺 (Light Grain)` — light paper grain (`themes/light-paper.json`, `terminal-light.json`)
3. `Claude Paper · 松烟 (Dark)` — solid dark (`themes/dark.json`, `terminal-dark.json`)
4. `Claude Paper · 墨竹 (Dark Grain)` — dark paper grain (`themes/dark-paper.json`, `terminal-dark.json`)
5. `Claude Paper · 玄墨 (Dark OLED)` — solid ultra-deep warm charcoal, no wallpaper (`themes/dark-oled.json`, `terminal-dark-oled.json`)

## E′ capsule tabs and rounded split panes

The outer frame (`--sidebar`, `--worktree-sidebar`, `--tab-bar`, and `--tab-inactive`) uses `#F1F0EC` in Plain Xuan (`素宣`), `#1B1A18` in Pine Ink (`松烟`), and `#0F0E0D` in Dark OLED (`玄墨`) so the left sidebar and tab bar meet cleanly at the top-left corner in Default mode without a color step. In Plain Xuan and Pine Ink, rounded editor and chat panes sit gently lifted at `#F8F7F4` and `#201F1D` (where Pine Ink anchors `--background` at `#161513` so Orca's `+5%` dark `--chat-canvas` mix derives `#201F1D` with zero seam). In **Dark OLED (`玄墨`)**, the workspace uses a zero-step unified ground ("One Pool" / 一池): `--background #040303` mixes with 5% `#DFDCD4` to yield `--chat-canvas #0F0E0D`, matching `--sidebar`, `--worktree-sidebar`, `--tab-bar`, `--tab-inactive`, `--editor-surface`, and terminal `background` with zero step (while settings, tasks, and plugins pages use `--background` directly at `#040303`). The active capsule tab (`--tab-active`) rises to `#FFFFFF`, `#292724`, and `#1E1C1A`. Quiet hairline borders (`#E4E1DB` / `#E7E4DE` in Plain Xuan; `#262522` / `#23221F` in Pine Ink; `#161412` / `#191715` in Dark OLED) keep corners calm.

### Dark OLED (`玄墨`)

`themes/dark-oled.json` is a single-sided, solid dark variant with no `background` image. It pairs a zero-step warm near-black unified ground ("One Pool" / 一池: `--background #040303`, unified frame / `--chat-canvas` / `--editor-surface` / terminal `#0F0E0D`, recessed `--chat-code-block #080706`, `--card #151311`, `--popover #191715`, `--tab-active` / `--chat-user-message #1E1C1A`, `--accent #211F1D` with a `4.0` L* picker focus step above `--popover`) with slightly softened ink hues to avoid halation on OLED panels. Dark dividers are intentionally kept darker and low-contrast (`--split-divider #191715`, `--sidebar-border #161412`, `--worktree-sidebar-section-divider #161412`, `--menu-separator #1E1C1A`) to avoid visual fragmentation between panes. Its matching `themes/terminal-dark-oled.json` aligns background (`#0F0E0D`), foreground (`#DFDCD4`), cursor (`#D97757`), and selection (`#33251E`) with the editor and chat panes.

All five palettes retain all 79 tokens, including `--tab-active-indicator` for older Orca releases.

## Editor code

The 26 `tokenColors` rules distinguish control flow from declarations, custom JSX/TSX components from native tags, and escapes from surrounding strings. Property keys also stand out in JSON. The rules reach the editor, diffs and notebooks. Orca colors code blocks in Chat itself; its light-mode colors are made for a white page, so `--chat-code-block` is white there.

| Syntax role | Plain Xuan / Bamboo Laid | Pine Ink / Ink Bamboo | Dark OLED (`玄墨`) |
| --- | --- | --- | --- |
| Control flow, imports, native tags and decorators | `#A64728` | `#E08B6C` | `#D98668` |
| Declarations and arrows | `#785288` | `#C6AADC` | `#BEA3D4` |
| Custom JSX/TSX components | `#256B6C` | `#84C4BE` | `#7EBDB7` |
| Numbers, constants and primitive types | `#895B11` | `#DFB86C` | `#D8B26B` |
| Functions | `#28699E` | `#8DB8D6` | `#87B1CE` |
| Property keys | `#5E4B3C` | `#D1BEA8` | `#C9B6A0` |
| Booleans and null | `#9B4A62` | `#E49CB2` | `#DC96AC` |
| Escapes | `#226A58` | `#7EC7A8` | `#79C0A2` |
| Comments and `markup.strikethrough` | `#696660` | `#9C9890` | `#918D85` |

Every rule sets a `#RRGGBB` foreground and plain `constant` has a rule, because Orca fills any gap with its own default colors. `scripts/check-theme.py` enforces both, along with all three terminal theme files (`terminal-light.json`, `terminal-dark.json`, `terminal-dark-oled.json`) and their ANSI contrast floors, plus Orca's `--chat-canvas == --editor-surface` zero-seam assertion across all 5 themes and `--editor-surface == --sidebar` for `dark-oled`. It checks each syntax color where Orca shows it: on the editor surface, on the current line (which Orca paints with `--accent`) and inside a selection. `--accent` marks the focused row in select pickers and the command palette (context and dropdown menus use Orca's fixed translucent white overlay rather than `--accent`), so it must stay at least 4 L* away from `--popover` (now `9.4` in light, `4.3` in dark, `4.0` in Dark OLED).

Lowest WCAG contrast per group. The solid and paper variants score the same.

| Group | Light | Dark | Dark OLED (`玄墨`) | Floor |
| --- | ---: | ---: | ---: | ---: |
| Syntax on the editor surface | 5.25 | 5.73 | 5.83 | 4.5 |
| Syntax on the current line | 4.50 | 4.50 | 4.97 | 4.5 |
| Underlined links on the current line | 4.42 | 5.15 | 6.24 | 4.4 |
| Syntax inside a selection | 4.19 | 3.99 | 4.47 | 3.9 |
| Tab text | 5.67 | 8.05 | 6.88 | 4.5 |
| Diff text | 4.68 | 5.12 | 5.82 | 4.5 |
| Other text: chat, buttons, labels, badges, cursor | 4.62 | 4.85 | 4.95 | 4.5 |
| Git colors on the sidebar | 3.81 | 4.85 | 4.08 | 3 |
| Git colors on hovered and selected rows, without ignored files | 4.05 | 5.32 | 6.25 | 4 |
| File icons on every sidebar and tab surface | 3.06 | 3.68 | 4.19 | 3 |

A selection is brief and has to stay visible itself, so its floor is lower. Ignored files are dimmed on purpose.

### Host-controlled colors (outside theme tokens)

The following surfaces are fixed or derived by the Orca host and cannot be set directly by a theme:

- **Monaco bracket-pair colors:** fixed to Monaco's defaults (`#FFD700`, `#DA70D6`, `#179FFF`).
- **Chat code-block syntax highlighting:** rendered by Orca's built-in VS Code Light+ / Dark+ highlighter, separate from `tokenColors`.
- **Context & dropdown menu focused row:** uses a fixed translucent white overlay (`14%` white in dark mode) instead of `--accent` (only select pickers and the command palette still read `--accent`).
- **Chat composer surface:** computed by Orca from `--foreground` mixed over the canvas (`8%`, or `11%` under Unified sidebar), not directly settable via a theme token.

## Paper grain

素宣 (`Plain Xuan`) and 松烟 (`Pine Ink`) remain solid by default. The optional `themes/light-paper.json` (`竹笺` / *Bamboo Laid*) and `themes/dark-paper.json` (`墨竹` / *Ink Bamboo*) variants mirror their base palettes (`#F1F0EC` / `#F8F7F4` in light; `#1B1A18` frame / `#201F1D` pane in dark) and set `background.size = "tile"` on `960 × 960` toroidal seamless artwork at `opacity: 1.0`: `light-paper.json` pairs `#C6BFB0..#FEFDFA` (`gamma 0.56`) ~4 px laid ribs with antique champagne-gold bamboo strokes (`#A87618` / `#C69532`), while `dark-paper.json` pairs denser silky *kōzo* cotton fibres (`#0C0B09..#4A443B`) with antique champagne-gold bamboo strokes (`#CFA95B` / `#E3C57E`, `max [154, 128, 78]`). Note that Orca 1.4.310 clamps Native Chat translucency at `max(user_bg_opacity, 0.80)`, whereas Terminal follows **Background opacity** directly (`0.75–0.80` recommended sweet spot).

## Fonts and showcase

WenKai Paper now uses LXGW WenKai GB v1.530 with 6,765 Han characters. Maple Mono CN v7.9 covers 3,765. The site uses dedicated `WenKaiPaper-Site` and `MapleMonoCN-Site` subsets.

Each of the 455 file marks belongs to one name or suffix. Another 49 names, such as `SKILL.md`, `mcp.json` and `eslint.config.ts`, share the mark of their tool or language through the `ALIASES` table in `scripts/build-icons.py`.

The icon sheet arranges all 180 families by purpose (ten sections) or by color (the fifteen palette hues, each with its swatch and hex). A file search matches names, suffixes and labels and resolves a full file name the way Orca does (exact name first, then the longest suffix); a brass optical loupe inspects small marks. Outlines are not a grouping axis: 175 outlines across 180 families would leave almost every group with one card. *Folded Light* compares pixel-aligned Chat captures along a 103° crease. Bookmark Hop restores the reader’s place, lens and search when switching between English and Chinese.

---

# Current direction · 0.6.0

The whole real Orca workspace is the top sheet of a paper stack. Chat leads; native Claude Code + Codex split panes, diff, editor and files follow. Screenshots remain transform/filter-free at rest. The page retains the warm-paper and charcoal palette, with stronger entrances and a short desktop scroll sequence; manual input, reduced motion, mobile and no-JS take precedence.

Paper Fold 2 uses one honey-kraft folder, independent of its name. Files use family silhouettes, luminance-balanced color and individual suffix/name marks. The most common file of a family carries no tag; its variants carry a bottom-right letter tag, cut back from the glyph by a 0.6 px gap baked into the path data, and glyphs whose identity sits near that corner (waveform, camera, cube, …) first shrink toward the top-left. Families follow purpose, not syntax: solid C-family hexagons are sources and outlined ones headers; tooling uses sliders for plain settings, a wrench for tool configs, a broom for lint/format rules and a pin for pinned versions; Office variants keep the full document composite. Languages, well-known tools, template engines and agent instruction files take the motif most open-source icon sets already share (Nim's crown, OCaml's camel, Vite's bolt, Terraform's blocks, Jinja's torii, Claude's spark), redrawn in the paper palette rather than copied from logos; generic purpose families (archives, keys, plain lockfiles) keep one picture with letter tags. Images split by purpose: JPEG-like photos keep the picture, PNG gets a checkerboard sky, GIF a play corner, BMP block pixels, ICO the favicon star, TIFF a page behind the picture and PSD stacked layers. Tests use lab glass per runtime (TypeScript flask, JavaScript round flask, Python tube) beside Cucumber's dotted bubble; community files take a shield, heart, people, user and quote marks; logs add a clock and bibliographies a leaning book; science saves join MATLAB/R or take a globe (NetCDF), hierarchy (HDF), jar (pickle), telescope (FITS), boxes (Zarr) or a data grid (Stata/SPSS); Lisps use Clojure's split circle and a λ, GitLab CI a fox, Protobuf/IDL chevrons and binaries a window, cog or 0/1 bits. Project roots and build systems follow the same rule: tsconfig/jsconfig add the library cog to the TS/JS seal, Yarn takes a sitting cat, pnpm amber and grey tiles, Bun a bun and Deno a dinosaur; Visual Studio solutions and projects share its ribbon, Maven a feather, Meson a seeded triangle and Ninja a masked head; EPUB/MOBI become an e-reader, MIDI piano keys, Parquet woven planks, Figma its five pieces and Org a unicorn, while JAR/WAR join the Java cup. Manifests and lockfiles keep their ecosystem's mark with a corner badge (a box for manifests, a padlock for lockfiles, a cog, hammer or list for `setup.cfg`, `setup.py` and `requirements.txt`), and Poetry and uv take their own fan and squared U. The last letters on solid shapes became pictures with corner tags: an outlined TS seal for declarations, a chip carrying the snakes for compiled Python, PHP's oval word, Elixir's plain drop, Git's diamond with its branch, a robot head for agent files and the whole zipper box for archives; `.env` files take a tuning panel, keys keep the key and Blender its ring and eye. Markdown fuses the M and ↓ of its mark into one solid arrow that stays calm on dark sidebars. JSON uses round braces left open, HTML a shield carrying `<>`, and `.mjs`/`.cjs` (like `.mts`/`.cts`) keep the JS (TS) seal with a corner tag instead of new letters. Common formats are visually checked at 16/20 px. The active source is `scripts/build-icons.py`; old colored-folder aliases below are historical.

This version uses one bounded Opus 5.5 Medium consultation for visual direction and an independent implementation review. All product screenshots are genuine public native app captures. See [MEDIA.md](https://github.com/GongXLiang/Claude-paper/blob/site/docs/MEDIA.md) for exact provenance and limits.

---

The sections below document previous versions, not current folder matching or page composition.

# 0.4.2 · Small-file recognizers / 小尺寸文件标记

15 个常用文件类型由角落叠加符号改为完整彩色纸页，纸页保留折角，识别符号居中。Python 使用清楚的 Py 与琥珀色折角，C++ 保留双加号；Word / Excel / PowerPoint 使用 W / X / P，PDF 使用字样，Notebook 使用叠放单元格，Docker 使用集装箱与船身。所有字形为原创路径，不依赖字体。文件夹和配色不变。

视觉验收查看 16 / 20 / 32 px 的明暗对照，而不只看放大的图鉴。SVG 仅含安全矢量形状。

# 0.4.1 · 通用目录与双语展示

用户确认保留纯主题方案：扩展通用名称，明确宿主边界，未知目录维持灰蓝图标。目录元数据统一存于 `icons/folders.json`，生成器、网页规则表共用同一份来源。现在为 16 类、118 个精确名称；图鉴按用途分类，不把 `raw` 和 `data` 写成路径。

Python、C、C++、Fortran、JavaScript、TypeScript 使用原创矢量字母标记；Notebook 保留笔记本和代码单元特征。全部 77 个 SVG 不依赖图标字体；512 条映射已到当前宿主上限，后续扩展应先合并无行为差异的重复项。

English and Chinese pages are generated from one template and parallel translation dictionaries. Both are complete static documents; the language link works without JavaScript. With enhancement, it carries the current scene and color mode. Public native screenshots remain in their original language; the SVG galleries, captions and runnable example guides are localized.

# 0.4.0：折纸虎鲸与文件分类

保留原有应用与终端颜色。69 个 SVG（39 个文件图标、30 个文件夹图标），423 条映射，14 类语义目录。未知目录改用灰蓝色；Word、Excel、PPT、PDF、SVG、HTML、Docker 等各有独立符号。新标识由 Opus 5.5 / medium 提供设计方向、GPT 生图工具生成。已检查 16px 文件图标及 32/64px 标识。下面保留此前版本的设计记录。

# Claude Paper 设计说明

## 0.3.0：完整工作场景与纸折图标

本版保持 0.2.1 的 66 个应用颜色令牌及既有语法配色。新增 Orca 1.4.255 支持的 7 个聊天细节令牌：粗体、次要文字、行内代码背景／文字、代码块背景、聊天选区背景／文字。终端增加 `cursorAccent`，原有背景、前景与 ANSI 颜色不变。

原创 Paper Fold 图标由纸页轮廓、折角与语义记号组成。51 个 SVG 包括 29 个文件图标和 22 个文件夹图标；后者包含通用目录与 10 类语义目录的关闭／展开态。355 条映射包括默认项、扩展名、具体文件名和目录名。使用单套图形适配浅深色，避免复制语言或厂商标志。

`scripts/build-icons.py` 生成图标和映射；`scripts/check-theme.py` 检查 SVG 元素、路径、数量、映射完整性与指定颜色组合。新增聊天文字／光标组合的最低对比度：暖纸 5.21:1、暖夜 4.56:1；图标主色在 8 种侧栏、内容、悬停和选中底色上的最低值 3.03:1。这些是指定组合的计算结果，不是所有语言与界面的无障碍认证。

宣传采用一张暖纸上的实际工作场景：聊天和输入框占封面主体，旁边是深色文件树与终端。其余六个展示场景通过网页标签访问；封面不再将同一段回复切成明暗两半。原生截图按区域裁切、等比缩小并拼版，具体处理见 [MEDIA](https://github.com/GongXLiang/Claude-paper/blob/site/docs/MEDIA.md)。

设计方向经 Claude Opus 5.5 / medium 咨询；实现与验收独立进行。采用场景优先信息层级，图标、页面与图像素材均独立制作。

### 当前宿主能力的选择

使用 [1.4.255 公开接口](https://github.com/stablyai/orca/blob/v1.4.255/docs/reference/plugin-themes.md)：应用主题、终端主题和文件图标，无执行入口与额外权限。当前宿主也支持可分发字体与背景资产；本版保留本机字体，围绕暖纸／暖夜完成统一，不附带字体或动态背景。布局、圆角、动效和工具栏按钮图标仍属于宿主。

Orca 的 **Match Claude Code to Terminal Theme** 是宿主可选功能，可根据终端色板生成 Claude Code 自身的颜色覆盖。本主题提供色板，不自动打开该开关。普通终端程序直接输出的 24 位真彩色不会由 ANSI 色板重新解释；演示中保留一行固定 `#D97757` 供对照。

以下保留第二版的配色决策与当时的验证记录；其中 1.4.253 的接口限制不代表当前 0.3.0 的能力。

---

## 历史版本 0.2.0：一张纸，两种光

第二版同时重做浅色与深色。目标是让长时间阅读、聊天与写代码更舒适：用明度区分区域，降低大面积填充的色度，把强调色留给有意义的动作。

## 配色结构

| 角色 | 暖纸 | 暖夜 |
| --- | --- | --- |
| 侧栏与标签栏 | `#F3F2EF` | `#201F1D` |
| 内容、编辑器、终端、活动标签 | `#F9F8F5` | `#2A2927` |
| 卡片 | `#FCFCFA` | `#2E2D2B` |
| 浮层 | `#FFFFFF` | `#33322F` |
| 正文 | `#1F1E1C` | `#EDEBE6` |
| 次要文字 | `#65625C` | `#B5B2AB` |
| 动作与焦点 | `#AC4B2B` | `#D97757` |
| 链接 | `#295E90` | `#8DB5E0` |

暖夜的应用背景是 `#201F1D`。Orca 1.4.253 把原生聊天画布抬亮，约为 `#2A2927`；因此编辑器、活动标签和终端明确设为该值。宿主以后若更改派生公式，应重新检查接缝。

侧栏 hover、选中项和分组条使用暖灰，替代初版的米棕与锈棕。细分隔线保留可见性；主按钮与焦点用陶土色，链接用蓝色，删除用玫红。Markdown 语法标题回归正文色加粗。关键字用紫、类型用青、常量用陶土，标点比变量安静一级。

终端 normal 与 bright 分开，选择区域用蓝色浅染。黑白 ANSI 色仍保留其语义，终端程序自行指定真彩色、低透明度或特殊背景时可能覆盖主题；不能据此声称所有终端程序均符合对比度标准。

## 设计咨询与执行

本版使用一次 Claude Opus 5.5 / medium 设计咨询，GPT-6 Astra 负责实现和独立验收。咨询提供配色方向与四套 JSON 建议；实施时依据未四舍五入的对比度数值，进一步调整了浅色陶土、浅色注释、两套删除字符强调底色和深色终端提示文字。

设计原则参考 [open-claude-ui](https://github.com/Caho1/open-claude-ui) 的[设计令牌研究](https://github.com/Caho1/open-claude-ui/blob/main/code-examples/cds-theme.css)。这是社区逆向研究，不能作为 Anthropic 官方规范。颜色针对 Orca 独立设计，未复制该项目组件、CSS、字体或二进制资产。

## 验证范围

在 Orca 1.4.253 上通过原生 `plugin validate` 与 `plugin check`，每套保留 66 个受支持的应用颜色令牌。

独立 sRGB / WCAG 计算通过 190 项检查。下表是被检查组合的最低值，非所有界面状态的无障碍认证；聊天和半透明控件仍会由宿主混合颜色。

| 检查组 | 暖纸最低 | 暖夜最低 |
| --- | --- | --- |
| 正文 / 所检查表面 | 12.59:1 | 9.84:1 |
| 次要文字 / 所检查表面 | 4.59:1 | 5.53:1 |
| 主按钮文字 / 90% hover 填充 | 4.57:1 | 4.90:1 |
| 语法文字 / 编辑器 | 4.51:1 | 4.93:1 |
| 增删文字 / 对应行、槽、字符强调底色 | 4.67:1 | 4.59:1 |

对比度数值向下截取两位小数。焦点检查阈值为 3:1；Git 文件状态为 3:1；终端 normal 彩色为 4.5:1，bright 彩色为 3:1。真实界面检查包括两种模式的聊天、设置、diff 与 ANSI 色样；普通 JSON 编辑器另在浅色模式检查。深色普通编辑页的截图被窗口切换打断，未将该截图作为验收证据；深色代码颜色已在 diff 中查看。没有穷举所有语言、弹窗、终端应用和显示器。

## 能力边界

使用 [Orca 1.4.253 主题接口](https://github.com/stablyai/orca/blob/v1.4.253/docs/reference/plugin-themes.md)，保持纯数据、无脚本、无额外能力权限。

- 通过颜色弱化分隔线，不改变边框的实际像素宽度。
- 字体、深色字重补偿、圆角、阴影、动效与启动防白闪由 Orca 宿主实现。
- 不写入当前版本不支持的新版聊天令牌。主题不能单独控制当前宿主的所有聊天标题、代码块或工具卡片颜色。
- 默认聊天跟随应用主题；若启用匹配终端外观，实际派生颜色可能不同。

后续调整先查看真实宿主效果，再改小范围颜色；发布新版本标签，不覆盖已发布标签。
