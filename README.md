<div align="center">

<img src="docs/assets/readme-logo.png" width="112" height="112" alt="Claude Paper Theme origami orca logo" />

# Claude Paper Theme

**Bamboo Laid & Ink Bamboo (Paper-Grain) + Plain Xuan & Pine Ink Themes, 455 Original File Icons & Bundled CJK Fonts for Orca**

[![Check](https://img.shields.io/github/actions/workflow/status/GongXLiang/Claude-paper/check.yml?branch=main&label=check)](https://github.com/GongXLiang/Claude-paper/actions/workflows/check.yml)
[![License](https://img.shields.io/github/license/GongXLiang/Claude-paper?label=license)](LICENSE)
[![Release](https://img.shields.io/github/v/release/GongXLiang/Claude-paper?label=release&color=D97757)](https://github.com/GongXLiang/Claude-paper/releases)
[![Orca](https://img.shields.io/badge/Orca-%3E%3D1.4.255-2970AD)](https://www.onorca.dev/plugins/gongxliang/claude-paper)

[Orca Community Store](https://www.onorca.dev/plugins/gongxliang/claude-paper) · [Live Preview](https://gongxliang.github.io/Claude-paper/) · [Installation](#installation) · [Changelog](CHANGELOG.md)

**English** | [简体中文](README.zh-CN.md)

</div>

![Claude Paper Theme in Orca](docs/assets/cover.png)

## Installation

Requires Orca 1.4.255 or later. You can install directly from the [Orca community store](https://www.onorca.dev/plugins/gongxliang/claude-paper), or via the CLI:

```sh
orca plugin install GongXLiang/Claude-paper --json
```

After installing, open **Settings → Appearance** and select:

- Light theme & light terminal theme: `Claude Paper · 竹笺` (*Bamboo Laid*, paper grain; or solid `Claude Paper · 素宣` / *Plain Xuan*; light terminal: `Claude Paper · 素宣`)
- Dark theme & dark terminal theme: `Claude Paper · 墨竹` (*Ink Bamboo*, paper grain; or solid `Claude Paper · 松烟` / *Pine Ink*; dark terminal: `Claude Paper · 松烟`)
- Icon theme: `Claude Paper · 纸折图标`
- Interface font: `WenKai Paper` (or `IBM Plex Sans`)
- Terminal & editor font: `Maple Mono CN` (or `IBM Plex Mono`)

`竹笺` (*Bamboo Laid*) and `墨竹` (*Ink Bamboo*) pair seamless `960 × 960` handmade paper grain and champagne-gold bamboo strokes (`opacity: 1.0`) with the quiet warm surfaces of `素宣` (*Plain Xuan*) and `松烟` (*Pine Ink*). Keep **Left sidebar appearance** on **Default** so Orca's sidebar tint stays aligned, and set **Background opacity** to `0.75–0.80` so Native Chat (capped at `0.80` by Orca) and Terminal show balanced grain. Switch to `素宣` / `松烟` whenever you prefer pure solid colors. Sidebars, editors, cards and composers stay opaque.

Orca never overwrites your existing font choices automatically, so fonts need to be picked once manually. If you want Chat to use its own dedicated warm paper surface rather than mirroring your terminal background, keep **Match Terminal Appearance** turned off.

## Preview

Click any screenshot below to view the full 2880 × 1800 capture.

### Chat & split workspace

[![Bamboo Laid paper-grain native Chat beside TSX code and file tree](docs/assets/chat-light.png)](docs/assets/chat-light-large.png)

Also available in [Ink Bamboo (dark paper grain)](docs/assets/chat-dark-large.png).

### Dual-agent terminal split

[![Claude Code and Codex running side by side in Ink Bamboo](docs/assets/agents-dark.png)](docs/assets/agents-dark-large.png)

Also available in [Bamboo Laid (light paper grain)](docs/assets/agents-light-large.png).

### Files & diff review

| Files · Bamboo Laid | Diff · Ink Bamboo |
| --- | --- |
| [![Rendered Markdown preview and expanded file tree in Bamboo Laid](docs/assets/files-light.png)](docs/assets/files-light-large.png) | [![Native Orca side-by-side diff review in Ink Bamboo](docs/assets/diff-dark.png)](docs/assets/diff-dark-large.png) |

More views: [Light diff](docs/assets/diff-light-large.png) · [Ink Bamboo files](docs/assets/files-dark-large.png)

## File icons

Every folder uses the same muted honey-kraft icon with distinct closed and open states, keeping directory names quiet so the files inside stand out.

![Paper Fold file icons and honey-kraft folders in light and dark modes](docs/assets/icons.png)

The icon pack includes 340 file extensions and 115 exact filenames (`package.json`, `Dockerfile`, `.gitignore`, `.env`, `Cargo.toml`, `pyproject.toml`, and more), each drawn as a dedicated SVG. Orca matches exact filenames before the longest extension, so `format.test.js` and `types.d.ts` receive dedicated marks while regular `.js` and `.ts` files keep their language icons. Unmapped types fall back to a neutral page icon.

[All 455 icon mappings](icons/COVERAGE.md) · [JSON catalogue](icons/catalogue.json)

## Fonts & CLI companions

- **Bundled fonts:** `WenKai Paper` is a WOFF2 subset of LXGW WenKai GB v1.530. Its 6,765 Simplified Chinese characters cover GB2312 levels 1–2, Level 1 of the Table of General Standard Chinese Characters and the characters used in this project. `IBM Plex Sans` is the sans-serif alternative. For code and terminals, `Maple Mono CN` (v7.9, 3,764 CJK characters) provides 2:1 CJK/Latin alignment and programming ligatures alongside `IBM Plex Mono`. Rare characters fall back cleanly to system fonts. See [fonts/README.md](fonts/README.md) for subset details, checksums, and OFL notices.
- **Claude Code:** You can optionally enable **Match Claude Code to Terminal Theme** in Orca's Appearance settings so Claude Code follows the terminal palette (picking another theme inside Claude Code stops the sync).
- **Codex CLI:** Optional syntax themes (`claude-paper-light` and `claude-paper-dark`) are included under [extras/codex](extras/codex/README.md) for code blocks and diffs via `/theme`.

## What the plugin styles

| Area | Included |
| --- | --- |
| App, Chat, editor & diffs | 79 Orca color tokens, including colors for E′ capsule tabs and rounded split cards in Orca 1.4.310+, plus optional cotton-paper grain |
| Code highlighting | 26 editor syntax highlight rules with finer JS, TS, JSX, TSX and JSON scopes |
| File icons | 455 file icons, neutral fallback, and closed/open honey-kraft folders (458 mappings) |
| Terminal | Background, foreground, cursor, selection, and 16 ANSI colors |
| Bundled fonts | `WenKai Paper`, `IBM Plex Sans`, `Maple Mono CN`, and `IBM Plex Mono` |
| Out of scope | Explicit 24-bit CLI truecolor, window layout, and Orca host behaviors |

## Docs & credits

[Changelog](CHANGELOG.md) · [Development](DEVELOPMENT.md) · [Design notes](DESIGN.md) · [Screenshot notes](docs/MEDIA.md) · [Releases](https://github.com/GongXLiang/Claude-paper/releases)

- **Fonts (SIL OFL 1.1):** `WenKai Paper` is subsetted from [LXGW WenKai GB](https://github.com/lxgw/LxgwWenkaiGB) by LXGW (落霞孤鹜), based on [Klee](https://github.com/fontworks-fonts/Klee); `Maple Mono CN` is derived from [maple-font](https://github.com/subframe7536/maple-font) by subframe7536; `IBM Plex Sans` and `IBM Plex Mono` come from [IBM Plex](https://github.com/IBM/plex).
- **Palette reference:** Early surface and contrast token hierarchy took inspiration from [open-claude-ui](https://github.com/Caho1/open-claude-ui).
- **Showcase site:** Uses GSAP and ScrollTrigger under their [separate notice](docs/vendor/NOTICE.txt). The app icon provenance is noted in [docs/IDENTITY.md](docs/IDENTITY.md).

Plugin code and original SVGs are released under the MIT License. Bundled fonts retain their SIL OFL 1.1 licenses. This is an independent community theme, not affiliated with Anthropic or Stably.
