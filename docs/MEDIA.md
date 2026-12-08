# Whole Orca, public workspaces / 完整原生工作区

On 2026-12-07 the Chat, editor, diff (`Changes`) and files scenes were recaptured in both modes in the original public `date-kit` workspace, using an isolated Orca 1.4.292 profile and the updated 79-token Claude Paper palette with bundled `WenKai Paper` UI typography, `Maple Mono CN` code typography, borderless inline-code pills and brightened ink-blue links (`#2970AD` / `#6DA9DC`). The Explorer shows the shipped honey-kraft folders in both states. The two dual-agent scenes (`agents-{light,dark}`) and `cover.png` remain from the 2026-11-26 shoot in Orca 1.4.274 and Claude Paper 0.6.4 because those original live Claude Code + Codex terminal tabs were closed after that shoot and are not synthetically recreated.

## Capture and exports

- A real Electron window: **1440 × 900 logical pixels, DPR 2**. PNG masters are **2880 × 1800**; previews are **1600 × 1000**. No source crop is enlarged.
- The complete native renderer is preserved, including navigation, title/tab bars, content panes, right sidebar and status bar. No CLI panels are pasted together or redrawn. A public path such as `D:/paper-demo/date-kit` is intentional.
- `chat-{light,dark}`: genuine native Chat beside code, using Orca's native split. This layout also keeps the machine-name footer hidden through Orca's normal responsive UI. UI chrome and prose use `WenKai Paper`; code uses `Maple Mono CN`. The public reply accurately says that it read the files without running tests.
- `agents-{light,dark}`: retained from the 2026-11-26 shoot in Orca 1.4.274, where Claude Code 2.1.332 and Codex CLI 0.172.0 display their original public sessions in Orca's native terminal split. Claude Code shows the bilingual usage notes. Codex's transcript shows the UTC and New York dates and four passing tests. That result was supplied to Claude Code when the notes were written.
- `editor-{light,dark}`: JavaScript date-formatting tests in the native editor.
- `diff-{light,dark}`: recaptured on 2026-12-07 showing the public input-validation example (`src/format.js`) and two added tests (`src/format.test.js`) inline alongside the Source Control panel. All six tests passed after that change; it is not the unchanged four-test state shown in the earlier agent transcript.
- `files-{light,dark}`: native Markdown preview and the public repository tree. Office filenames are explicitly icon fixtures, not claims of working Office previews.

`*-large.png` files are lossless native-resolution exports. Preview PNGs only undergo proportional downsampling and metadata-free encoding. No text replacement, recoloring, generative retouching, blur or fake application controls are used.

## Cover and specimen sheets

`cover.png` places one intact native agent-workspace image (`cover-scene-large.png`, captured at 2880 × 1800 in Warm Night with Claude Code CLI on the left split, Antigravity native Orca Chat with file links, inline code pills and changed-files review on the right split, and Explorer on the far right) inside a branded paper frame with an 8-swatch core theme palette bar below. Only the outside header, palette strip, frame and shadow are presentation design. Reproduce it with `scripts/media-cover.html` at 1600 × 1000.

`icons.png` and `icons-zh.png` are clearly labeled SVG specimen sheets, not Orca screenshots. `scripts/build-gallery.py` uses the shipped SVGs; render `docs/icons-gallery.svg` and `docs/icons-gallery-zh.svg` at 1600 × 1000. The website additionally displays true 16/20 px specimens.

The store uses five full-window scenes plus one clearly labeled icon specimen sheet: light Chat, dark agents, light/dark icon specimens, dark diff, light editor, dark files. The specimen sheet reuses `icons.png`; it is not a native window capture. The website offers all five scenes in both modes. Older terminal/individual-CLI image files and old composition scripts remain historical assets and are no longer linked from the current website or READMEs.

## Privacy and honest presentation

Never publish personal chats, real project names, account information, email addresses, device names, quota data or private filesystem paths. Use a disposable public workspace and review the final pixels before copying assets into Git. Public fixture paths are allowed. Do not publish a private screenshot and rely on CSS to hide part of it.

2026-12-07 在同一公开 `date-kit` 演示环境中基于 Orca 1.4.292 重拍了 Chat、编辑器、差异视图（Changes）与文件浏览四组亮/暗共 8 张截图，呈现更新后的 79 项配色令牌、无边框行内代码药丸、提亮后的书卷墨蓝链接（`#2970AD` / `#6DA9DC`）、霞鹜文楷（`WenKai Paper`）界面字体与 `Maple Mono CN` 代码字体，以及右侧文件树展开/收起的蜂蜜牛皮纸色文件夹。双智能体实时终端分屏图（`agents-{light,dark}`）与封面（`cover.png`）继续保留 2026-11-26 Orca 1.4.274 的实拍原图（原 Claude Code + Codex 终端标签页在当时拍摄后已关闭，不人工伪造或合成补拍）。禁止公开个人聊天、真实项目、设备名、账户和额度；演示路径属于专门创建的公开内容。网页里的纸张动效不会改变插件本身的应用布局。

The identity asset, `cover-scene-large.png` and `cover.png` (header icon plus 8-card palette bar) were updated on 2026-12-08; see [IDENTITY.md](IDENTITY.md). Existing `agents-dark-large.png` / `agents-dark.png` captures remain intact for multi-agent showcase views. App palette, ANSI palette, CLI syntax theme and each program's explicit truecolor are separate layers. A screenshot is evidence of its pictured configuration, not universal control over every CLI.

## Verification

Check actual image dimensions and PNG metadata with `node scripts/check-site.mjs`, validate the plugin, review light/dark captures, and exercise desktop/mobile, all scenes, keyboard paging, lightbox zoom, fast/slow image switching, no-JS and reduced-motion fallbacks. Store cover ≤1 MiB; each of up to six screenshots ≤1.5 MiB; gallery total ≤8 MiB.
