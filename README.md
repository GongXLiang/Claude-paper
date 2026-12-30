<div align="center">

<img src="https://gongxliang.github.io/Claude-paper/assets/readme-logo.png" width="112" height="112" alt="Claude Paper Theme origami orca logo" />

# Claude Paper Theme

**5 Warm Orca Themes — Solid (`素宣` / `松烟`), Paper-Grain (`竹笺` / `墨竹`), & Ultra-Deep `玄墨` (Dark OLED) — plus 455 Original File Icons & Bundled CJK Fonts**

[![Check](https://img.shields.io/github/actions/workflow/status/GongXLiang/Claude-paper/check.yml?branch=main&label=check)](https://github.com/GongXLiang/Claude-paper/actions/workflows/check.yml)
[![License](https://img.shields.io/github/license/GongXLiang/Claude-paper?label=license)](LICENSE)
[![Release](https://img.shields.io/github/v/release/GongXLiang/Claude-paper?label=release&color=D97757)](https://github.com/GongXLiang/Claude-paper/releases)
[![Orca](https://img.shields.io/badge/Orca-%3E%3D1.4.255-266BA6)](https://orca.dev/plugins/gongxliang/claude-paper)

[Orca Community Store](https://orca.dev/plugins/gongxliang/claude-paper) · [Live Preview](https://gongxliang.github.io/Claude-paper/) · [Installation](#installation) · [Changelog](CHANGELOG.md)

**English** | [简体中文](README.zh-CN.md)

</div>

![Claude Paper Theme in Orca](https://gongxliang.github.io/Claude-paper/assets/cover.png)

> [!IMPORTANT]
> **Using the paper-grain themes (`竹笺 (Light Grain)` / `墨竹 (Dark Grain)`)? Set `Background opacity` to `0.78` (`0.75–0.80`).**
>
> Orca defaults to **`1.0` (100% opaque)**, which completely hides the `960 × 960` tiled paper grain and pale-gold bamboo strokes so `竹笺` / `墨竹` look indistinguishable from solid `素宣` / `松烟`. Open **Settings → Appearance → Terminal → Advanced** (or search the settings for `opacity`), set **Background opacity** to **`0.78` (`0.75–0.80`)**, and keep **Sidebar appearance** under **Window & sidebar** on **Default**. Because Orca caps Native Chat translucency near `0.80`, **`0.75–0.80`** reveals balanced 1:1 grain across both Terminal and Chat while sidebars, code editors, diffs, cards, and composers stay opaque. Solid editions — **`素宣 (Light)`**, **`松烟 (Dark)`**, and **`玄墨 (Dark OLED)`** — have no wallpaper and need no opacity adjustment.

## Installation

Requires Orca 1.4.255 or later. You can install directly from the [Orca community store](https://orca.dev/plugins/gongxliang/claude-paper), or via the CLI:

```sh
orca plugin install GongXLiang/Claude-paper --json
```

After installing, open **Settings → Appearance** and select:

- **Interface → Light theme:** `Claude Paper · 素宣 (Light)` (solid, default) or `Claude Paper · 竹笺 (Light Grain)` (paper grain)
- **Interface → Dark theme:** `Claude Paper · 松烟 (Dark)` (solid, default), `Claude Paper · 墨竹 (Dark Grain)` (paper grain), or `Claude Paper · 玄墨 (Dark OLED)` (ultra-deep warm charcoal, no wallpaper)
- **Terminal colors:** if **Use theme colors** appears below a theme, click it to pick the 1:1 identically named terminal theme
- **Interface → Icon theme:** `Claude Paper · 纸折图标`
- **Interface → Interface font:** `WenKai Paper` (or `IBM Plex Sans`)
- **Terminal → Font family:** `Maple Mono CN` (or `IBM Plex Mono`); the editor follows the terminal font by default
- **Terminal → Advanced → Background opacity** (`竹笺` / `墨竹` only): `0.78` (`0.75–0.80`), with **Window & sidebar → Sidebar appearance** on **Default**

### Theme lineup & 1:1 terminal mirror

Solid editions lead each mode so a fresh install selects calm solid surfaces first. All five terminal themes mirror their app theme titles verbatim so Orca's **Use theme colors** matches every edition precisely (existing theme IDs and font families remain unchanged).

| Theme title | Mode | Style | Core surfaces (`bg` / `frame` / `pane` / `card`) | Terminal palette |
| --- | --- | --- | --- | --- |
| `Claude Paper · 素宣 (Light)` | Light | Solid (default) | `#F8F7F4` / `#F1F0EC` / `#F8F7F4` / `#FFFFFF` | `terminal-light.json` |
| `Claude Paper · 竹笺 (Light Grain)` | Light | Paper grain (`0.78`) | `#F8F7F4` / `#F1F0EC` / `#F8F7F4` / `#FFFFFF` | `terminal-light.json` |
| `Claude Paper · 松烟 (Dark)` | Dark | Solid (default) | `#161513` / `#1B1A18` / `#201F1D` / `#242320` | `terminal-dark.json` |
| `Claude Paper · 墨竹 (Dark Grain)` | Dark | Paper grain (`0.78`) | `#161513` / `#1B1A18` / `#201F1D` / `#242320` | `terminal-dark.json` |
| `Claude Paper · 玄墨 (Dark OLED)` | Dark | Ultra-deep solid | `#040303` / `#0F0E0D` / `#0F0E0D` / `#151311` | `terminal-dark-oled.json` |

Leave **Editor theme** on **Same as app theme**; any other choice brings its own code colors. Orca never overwrites your existing font choices automatically, so fonts need to be picked once manually.

If you want Chat to use its own dedicated warm paper surface rather than mirroring your terminal background, keep **Match terminal interface** turned off under **Settings → Chat UI**.

## Preview

Click any preview below to open the unannotated 2880 × 1800 native capture.

### Terminal & Chat paper-grain workspace

[![Bamboo Laid paper grain across Claude Code CLI and Native Chat with 0.78 opacity tip](https://gongxliang.github.io/Claude-paper/assets/store-paper-light.png)](https://gongxliang.github.io/Claude-paper/assets/cover-scene-light-large.png)

Also available in [Ink Bamboo (dark paper grain)](https://gongxliang.github.io/Claude-paper/assets/store-paper-dark.png) ([full 2880 × 1800 capture](https://gongxliang.github.io/Claude-paper/assets/cover-scene-large.png)), plus [TSX & Chat split](https://gongxliang.github.io/Claude-paper/assets/chat-light-large.png).

### Dual-agent terminal split

[![Claude Code and Codex running side by side in Ink Bamboo](https://gongxliang.github.io/Claude-paper/assets/agents-dark.png)](https://gongxliang.github.io/Claude-paper/assets/agents-dark-large.png)

Also available in [Bamboo Laid (light paper grain)](https://gongxliang.github.io/Claude-paper/assets/agents-light-large.png).

### Files, TSX code & diff review

| Files · Bamboo Laid | TSX Code & Diff · Ink Bamboo |
| --- | --- |
| [![Rendered Markdown preview and expanded file tree in Bamboo Laid](https://gongxliang.github.io/Claude-paper/assets/files-light.png)](https://gongxliang.github.io/Claude-paper/assets/files-light-large.png) | [![DateBadge.tsx TSX syntax highlighting beside analyze.py diff and Source Control in Ink Bamboo](https://gongxliang.github.io/Claude-paper/assets/store-code-diff-dark.png)](https://gongxliang.github.io/Claude-paper/assets/store-code-diff-dark-large.png) |

More views: [Side-by-side light diff](https://gongxliang.github.io/Claude-paper/assets/diff-light-large.png) · [Side-by-side dark diff](https://gongxliang.github.io/Claude-paper/assets/diff-dark-large.png) · [Ink Bamboo files](https://gongxliang.github.io/Claude-paper/assets/files-dark-large.png)

## File icons

Every folder uses the same muted honey-kraft icon with distinct closed and open states, keeping directory names quiet so the files inside stand out.

![Paper Fold file icons and honey-kraft folders in light and dark modes](https://gongxliang.github.io/Claude-paper/assets/icons.png)

The icon pack covers 340 file extensions and 115 exact filenames (`package.json`, `Dockerfile`, `.gitignore`, `.env`, `Cargo.toml`, `pyproject.toml`, and more), each drawn as a dedicated SVG. Another 49 related files share the mark of their tool or language, such as `SKILL.md`, `.mcp.json`, `eslint.config.ts`, `Podfile` and `.zshrc`. Orca matches exact filenames before the longest extension, so `format.test.js` and `types.d.ts` receive dedicated marks while regular `.js` and `.ts` files keep their language icons. Unmapped types fall back to a neutral page icon.

[All icon mappings](icons/COVERAGE.md) · [JSON catalogue](icons/catalogue.json)

## Fonts & CLI companions

- **Bundled fonts:** `WenKai Paper` is a WOFF2 subset of LXGW WenKai GB v1.530. Its 6,765 Simplified Chinese characters cover GB2312 levels 1–2, Level 1 of the Table of General Standard Chinese Characters and the characters used in this project. `IBM Plex Sans` is the sans-serif alternative. For code and terminals, `Maple Mono CN` (v7.9, 3,765 CJK characters) provides 2:1 CJK/Latin alignment and programming ligatures alongside `IBM Plex Mono`. Rare characters fall back cleanly to system fonts. See [fonts/README.md](fonts/README.md) for subset details, checksums, and OFL notices.
- **Claude Code:** You can optionally enable **Match Claude Code to terminal theme** under **Settings → Appearance → Terminal** so Claude Code follows the terminal palette (picking another theme inside Claude Code stops the sync).
- **Codex CLI:** Optional syntax themes (`claude-paper-light` and `claude-paper-dark`) are included under [extras/codex](extras/codex/README.md) for code blocks and diffs via `/theme`.

## What the plugin styles

| Area | Included |
| --- | --- |
| App, Chat, editor & diffs | 5 themes (solid Light/Dark, Paper-Grain Light/Dark, and solid Dark OLED), each with 79 Orca color tokens for E′ capsule tabs and rounded split cards in Orca 1.4.310+ |
| Code highlighting | 26 editor syntax highlight rules with finer JS, TS, JSX, TSX and JSON scopes |
| File icons | 455 file icons, neutral fallback, and closed/open honey-kraft folders (507 mappings) |
| Terminal | 5 identically named terminal themes (`terminal-light`, `terminal-dark`, `terminal-dark-oled`) covering background, foreground, cursor, selection, and 16 ANSI colors |
| Bundled fonts | `WenKai Paper`, `IBM Plex Sans`, `Maple Mono CN`, and `IBM Plex Mono` |
| Out of scope | Explicit 24-bit CLI truecolor, window layout, and Orca host behaviors |

## Docs & credits

[Changelog](CHANGELOG.md) · [Development](DEVELOPMENT.md) · [Design notes](DESIGN.md) · [Screenshot notes](https://github.com/GongXLiang/Claude-paper/blob/site/docs/MEDIA.md) · [Releases](https://github.com/GongXLiang/Claude-paper/releases)

- **Fonts (SIL OFL 1.1):** `WenKai Paper` is subsetted from [LXGW WenKai GB](https://github.com/lxgw/LxgwWenkaiGB) by LXGW (落霞孤鹜), based on [Klee](https://github.com/fontworks-fonts/Klee); `Maple Mono CN` is derived from [maple-font](https://github.com/subframe7536/maple-font) by subframe7536; `IBM Plex Sans` and `IBM Plex Mono` come from [IBM Plex](https://github.com/IBM/plex).
- **Palette reference:** Early surface and contrast token hierarchy took inspiration from [open-claude-ui](https://github.com/Caho1/open-claude-ui).
- **Showcase site:** Uses GSAP and ScrollTrigger under their [separate notice](https://github.com/GongXLiang/Claude-paper/blob/site/docs/vendor/NOTICE.txt). The app icon provenance is noted in [docs/IDENTITY.md](https://github.com/GongXLiang/Claude-paper/blob/site/docs/IDENTITY.md).

Plugin code and original SVGs are released under the MIT License. Bundled fonts retain their SIL OFL 1.1 licenses. This is an independent community theme, not affiliated with Anthropic or Stably.
