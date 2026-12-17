# Whole Orca, public workspaces / 完整原生工作区

On 2026-12-07 the Chat, editor, diff (`Changes`) and files scenes were recaptured in both modes in the original public `date-kit` workspace, using an isolated Orca 1.4.292 profile and the updated 79-token Claude Paper palette with bundled `WenKai Paper` UI typography, `Maple Mono CN` code typography, borderless inline-code pills and brightened ink-blue links (`#2970AD` / `#6DA9DC`). The Explorer shows the shipped honey-kraft folders in both states. The two dual-agent scenes (`agents-{light,dark}`) and `cover.png` remain from the 2026-11-26 shoot in Orca 1.4.274 and Claude Paper 0.6.4 because those original live Claude Code + Codex terminal tabs were closed after that shoot and are not synthetically recreated.

On 2026-12-15 and 2026-12-16 we recaptured `chat-{light,dark}`, `editor-{light,dark}` and `diff-{light,dark}` consecutively in Orca 1.4.310 in the isolated `D:/paper-demo/date-kit` workspace. The shots show E′ capsule tabs, rounded split panes, the 26-rule syntax palette, calm forest-sage diff highlights (`#283625` in Warm Night) and WenKai Paper (LXGW WenKai GB v1.530). In `chat-{light,dark}` and `editor-{light,dark}`, the left editor opens `src/format.test.js`, right native Orca Chat shows ink-blue file links, borderless terracotta inline code pills and `2 changed files`, and Explorer on the far right shows open and closed honey-kraft folders and Git’s `M` markers. In `diff-{light,dark}`, native `Changes` reviews the `src/format.js` and `src/format.test.js` edits alongside Source Control. No sign-in banner or machine footer is visible.

After a 1 px frame trim and metadata removal, all lossless PNG masters measure 2880 × 1800 and previews measure 1600 × 1000. Across the site’s *Folded Light* 103° crease, light and dark edge/gradient maps correlate at `(0, 0)` as: `chat` `0.985` (master) / `0.987` (preview), `editor` `0.977` / `0.990`, and `diff` `0.968` / `0.982`.

## Capture and exports

- A real Electron window: **1440 × 900 logical pixels, DPR 2**. PNG masters are **2880 × 1800**; previews are **1600 × 1000**. No source crop is enlarged.
- The complete native renderer is preserved, including navigation, title/tab bars, content panes, right sidebar and status bar. No CLI panels are pasted together or redrawn. A public path such as `D:/paper-demo/date-kit` is intentional.
- `chat-{light,dark}`: genuine native Chat beside code, using Orca's native split. This layout also keeps the machine-name footer hidden through Orca's normal responsive UI. UI chrome and prose use `WenKai Paper`; code uses `Maple Mono CN`. The public reply accurately says that it read the files without running tests.
- `agents-{light,dark}`: retained from the 2026-11-26 shoot in Orca 1.4.274, where Claude Code 2.1.332 and Codex CLI 0.172.0 display their original public sessions in Orca's native terminal split. Claude Code shows the bilingual usage notes. Codex's transcript shows the UTC and New York dates and four passing tests. That result was supplied to Claude Code when the notes were written.
- `editor-{light,dark}`: JavaScript date-formatting tests in the native Orca 1.4.310 workspace (recaptured 2026-12-16 alongside Chat and Explorer).
- `diff-{light,dark}`: recaptured on 2026-12-16 in Orca 1.4.310 showing the public input-validation change (`src/format.js`) and added tests (`src/format.test.js`) inline alongside the Source Control panel (`CHANGES 2`).
- `files-{light,dark}`: native Markdown preview and the public repository tree. Office filenames are explicitly icon fixtures, not claims of working Office previews.

`*-large.png` files are lossless native-resolution exports. Preview PNGs only undergo proportional downsampling and metadata-free encoding. No text replacement, recoloring, generative retouching, blur or fake application controls are used.

## Cover and specimen sheets

`cover.png` renders a curated `Folded Light` presentation frame (`scripts/media-cover.html` at 1600 × 1000, bundled `WenKai Paper` & `IBM Plex` typography): the Fold-Light wordmark and public preview URL sit above a 103° diagonal pixel-registered split of `chat-light-large.png` (Warm Paper) and `chat-dark-large.png` (Warm Night), with eight core palette swatches along the bottom. Reproduce it over HTTP by rendering `scripts/media-cover.html` at 1600 × 1000. `cover-scene-large.png` (Warm Night CLI + Chat split) and its matching Warm Paper twin (`cover-scene-light-large.png`, 2880 × 1800) power the interactive close-up lens on the showcase site.

`icons.png` and `icons-zh.png` are clearly labeled SVG specimen sheets, not Orca screenshots. `scripts/build-gallery.py` uses the shipped SVGs and Round 3 surfaces (`Paper Fold`, 180 visual families / 455 SVGs); render `docs/icons-gallery.svg` and `docs/icons-gallery-zh.svg` with bundled `WenKai Paper` and `Maple Mono CN` faces at 1600 × 1000. The website additionally displays true 16/20 px specimens.

The store gallery uses six distinct views (`chat-light`, `chat-dark`, `icons`, `diff-dark`, `files-dark`, `agents-dark`), and `description` includes the live preview URL alongside `homepage`. The specimen sheet reuses `icons.png`; it is not a native window capture. The website offers all five scenes in both modes. Older terminal/individual-CLI image files and old composition scripts remain historical assets and are no longer linked from the current website or READMEs.

## Privacy and honest presentation

Never publish personal chats, real project names, account information, email addresses, device names, quota data or private filesystem paths. Use a disposable public workspace and review the final pixels before copying assets into Git. Public fixture paths are allowed. Do not publish a private screenshot and rely on CSS to hide part of it.

2026-12-15 至 2026-12-16 在独立演示工作区 `D:/paper-demo/date-kit` 中保持 Orca 1.4.310 窗口布局不变，连续重拍了 `chat-{light,dark}`、`editor-{light,dark}` 与 `diff-{light,dark}`。三组图均呈现 E′ 胶囊标签、圆角分屏、26 组语法配色、暖夜深松林绿 Diff（`#283625`）与基于霞鹜文楷 GB v1.530 的 `WenKai Paper`。同时重绘了以 103° 折痕对拼 `chat-light-large.png` / `chat-dark-large.png` 并带预览网址的新版封面 `cover.png`，并更新双语图标图鉴 `icons.png` / `icons-zh.png`。

裁去 1 px 窗框并移除元数据后，无损 PNG 原图均为 2880 × 1800，预览图等比缩小至 1600 × 1000。在 `(0, 0)` 零偏移下，明暗边缘/梯度相关系数分别为：`chat` `0.985`（原图）/ `0.987`（预览），`editor` `0.977` / `0.990`，`diff` `0.968` / `0.982`。商店 `screenshots` 同步精简为对话暖纸、对话暖夜、纸折图标、差异暖夜、文档与文件树暖夜、双智能体同屏共 6 张互补视图。

2026-12-07 在同一公开 `date-kit` 演示环境中基于 Orca 1.4.292 重拍了 Chat、编辑器、差异视图（Changes）与文件浏览四组亮/暗共 8 张截图，呈现更新后的 79 项配色令牌、无边框行内代码药丸、提亮后的书卷墨蓝链接（`#2970AD` / `#6DA9DC`）、霞鹜文楷（`WenKai Paper`）界面字体与 `Maple Mono CN` 代码字体，以及右侧文件树展开/收起的蜂蜜牛皮纸色文件夹。双智能体实时终端分屏图（`agents-{light,dark}`）与封面（`cover.png`）继续保留 2026-11-26 Orca 1.4.274 的实拍原图（原 Claude Code + Codex 终端标签页在当时拍摄后已关闭，不人工伪造或合成补拍）。禁止公开个人聊天、真实项目、设备名、账户和额度；演示路径属于专门创建的公开内容。网页里的纸张动效不会改变插件本身的应用布局。

The identity asset, `cover-scene-large.png` and `cover.png` (header icon plus 8-card palette bar) were updated on 2026-12-08; see [IDENTITY.md](IDENTITY.md). Existing `agents-dark-large.png` / `agents-dark.png` captures remain intact for multi-agent showcase views. App palette, ANSI palette, CLI syntax theme and each program's explicit truecolor are separate layers. A screenshot is evidence of its pictured configuration, not universal control over every CLI.

## Verification

Check actual image dimensions and PNG metadata with `node scripts/check-site.mjs`, validate the plugin, review light/dark captures, and exercise desktop/mobile, all scenes, keyboard paging, lightbox zoom, fast/slow image switching, no-JS and reduced-motion fallbacks. Store cover ≤1 MiB; each of up to six screenshots ≤1.5 MiB; gallery total ≤8 MiB.
