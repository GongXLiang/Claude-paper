# Claude Paper — Media & Screenshot provenance

All repository screenshots, specimen strips, textures, and cover art live in [`docs/assets/`](assets/) as metadata-free RGB PNGs (or safe standalone SVGs) suitable for public redistribution under the repository licenses.

## Capture environment (2026-12-17 refresh)

- **Host application**: Orca (`1.4.310+`) launched against a disposable, isolated user-data directory (`D:\paper-demo\orca-profile-ed`, deleted immediately after capture) with isolated `HOME` / `USERPROFILE` (`D:\paper-demo\home`). No private user workspace, account e-mail, quota percentage, or device hostname ever enters the capture environment.
- **Public demo repository**: `date-kit` — a public sandbox project seeded with JavaScript, TypeScript, TSX, Python, JSON, YAML, TOML, Markdown, notebook, C++, Fortran, SVG, and Office fixture files so the Paper Fold icon library and Multi-language syntax tokens can be inspected in realistic worktrees.
- **Visual configuration**:
  - **Light themes**: `Claude Paper · 素宣 (Light)` (solid, default) and `Claude Paper · 竹笺 (Light Grain)` (`themes/light-paper.json` + `themes/paper-grain-light.png`)
  - **Dark themes**: `Claude Paper · 松烟 (Dark)` (solid, default), `Claude Paper · 墨竹 (Dark Grain)` (`themes/dark-paper.json` + `themes/paper-grain-dark.png`), and `Claude Paper · 玄墨 (Dark OLED)` (`themes/dark-oled.json`, solid ultra-deep warm charcoal "One Pool" `#040303` / `#0F0E0D`, no wallpaper)
  - **Editor themes**: `Same as app theme` (light & dark)
  - **Terminal themes**: 1:1 identically named mirror of all 5 app themes (`terminal-light.json`, `terminal-dark.json`, and dedicated `terminal-dark-oled.json`)
  - **Background opacity**: `0.78` for paper-grain editions (`竹笺` / `墨竹`); solid editions (`素宣`, `松烟`, `玄墨`) require no opacity adjustment
  - **Sidebar appearance**: `Default` (`#F1F0EC` light / `#1B1A18` dark / `#0F0E0D` Dark OLED)
  - **Icon theme**: `Claude Paper · 纸折图标` (`180` visual families, `455` file SVGs, `507` mappings)
  - **Typography**: `WenKai Paper` (`6,765` CJK + ASCII glyphs from LXGW WenKai GB v1.530) UI font; `Maple Mono CN` (`3,765` glyphs) editor/terminal font.
- **Collaboration CLI sessions**: Real local public demo transcripts resumed in Orca's native split terminals (`claude --resume` + `codex resume`), operating exclusively on `date-kit`.

## Store exports

The `site` branch keeps all original PNGs. With `PLUGIN_ROOT` pointing at the plugin checkout, run `python scripts/export-store.py` here using Pillow 12.2.0. The cover and six screenshots become static, metadata-free 1600×1000 WebPs (quality 85, method 4) in the plugin. Keep the 256×256 icon PNG unchanged. For the rendering templates, use `python scripts/preview.py` and open `/scripts/media-cover.html` or `/scripts/media-store-shots.html`.

## Asset inventory

- **`cover-scene-light-large.png` & `cover-scene-large.png`** (`2880×1800`, light & dark): Hero & Fold I Focus Lens composition combining Claude Code CLI (left), Native Chat with a 6-file public extension turn & translucent paper grain (middle), and expanded Explorer (right). Originals stay intact for PNG master verification.
- **`cover-scene-light-hero.webp` & `cover-scene-dark-hero.webp`** (`1440×900`, quality 86, static metadata-free WebP): First-screen Hero CardSwap derivatives of `cover-scene-light-large.png` and `cover-scene-large.png` for fast initial load.
- **`cover-scene-light-large.webp` & `cover-scene-large.webp`** (`2880×1800`, quality 88, static metadata-free WebP): Full-resolution Fold I Focus Lens derivatives of `cover-scene-light-large.png` and `cover-scene-large.png` (lazy-loaded at low priority so magnification stays razor-sharp).
- **`cover-chat-light-large.png` & `cover-chat-dark-large.png`** (`2880×1800`, light & dark): Dual Native Chat split composition (left read-only explanation turn + JavaScript code block over open Bamboo Laid paper, right 6-file public turn + expanded Explorer over Ink Bamboo paper).
- **Fold IV 4-plate showcase (`{chat,diff,agents,files}-{light,dark}.png` at `1600×1000`, `-large.png` at `2880×1800`)**:
  - `chat`: `examples/DateBadge.tsx` TSX editor (left, PR #65093 semantic TSX coloring) + Native Chat with `6 changed files` card (middle) + expanded `date-kit` Explorer (right). Redundant standalone editor scene was retired in favor of this richer unified plate.
  - `diff`: Full-width native side-by-side diff (`examples/analyze.py`) paired with `Source Control` (`CHANGES 8` across `.yaml`, `.json`, `.md`, `.py`, `.tsx`, `.js`, `.test.js`, `.ts`).
  - `agents`: Native split terminals showing `Claude Code` (left) and `OpenAI Codex CLI` (right) over translucent `竹笺` / `墨竹` paper grain and champagne-gold bamboo strokes.
  - `files`: Full-width rendered `README.md` Markdown preview (`WenKai Paper` display typography) beside the expanded 180-family Explorer with honey-kraft folders.
- **`store-paper-light.png` & `store-paper-dark.png`** (`1600×1000`): Rendered from [`scripts/media-store-shots.html`](../scripts/media-store-shots.html) over `cover-scene-light-large.png` and `cover-scene-large.png` (Claude Code CLI terminal + Native Chat + Explorer), framing the pale-gold bamboo cluster with a connected bilingual callout explaining why **Background opacity** (**背景不透明度**, under **Settings → Appearance → Terminal → Advanced**) must be set to `0.78` (`0.75–0.80`) instead of Orca's default `1.0`.
- **`store-code-diff-dark.png` & `store-code-diff-dark-large.png`** (`1600×1000` & `2880×1800`): Ink Bamboo code & diff split capture showing `examples/DateBadge.tsx` (`26`-rule TSX highlighting) on the left beside inline `examples/analyze.py (diff)` and `Source Control` (`CHANGES 6`) on the right.
- **`store-dark-oled.png`, `store-dark-oled-large.png` & `store-dark-oled.webp`** (`1600×1000` PNG, `2880×1800` PNG master & `1600×1000` `v0.8.3` store WebP): `Claude Paper · 玄墨 (Dark OLED)` full native workspace capture showing the solid zero-step warm charcoal ground (`#0F0E0D` frame, chat canvas, editor, and terminal from `#040303` base) uniting sidebar, Claude Code CLI, Native Chat, and the 180-family file tree without wallpaper.
- **`cover.png`** (`1600×1000`, `<= 1 MiB`): Rendered from [`scripts/media-cover.html`](../scripts/media-cover.html) over a dark sumi-bamboo desk split by a `103°` paper fold and double registration rule, layering unclipped `16:10` captures (`cover-scene-light-large.png` for Bamboo Laid CLI + Chat and `cover-chat-dark-large.png` for Ink Bamboo Dual Chat + Files), a brass `grain 0.78` macro loupe, a stepped four-strip palette (`Bamboo Laid #F8F7F4`, `Ink Bamboo #1B1A18`, dual-mode `Cinnabar #AC4B2B/#D97757`, and dual-mode `Ink Blue #2970AD/#6DA9DC`), a fanned `455 Paper Fold` icon pocket, and a vertical colophon with vermilion seal (`纸`).
- **`site-paper-{light,dark}.png`** (`320×320`): Seamless pure laid-rib / *kōzo* fibre substrate tiles (zero bamboo leaf repetition, `|seam_z| < 2`) used for the website paper ground. The bamboo on the site is not part of these tiles: `scripts/build-site.py` redraws the wallpaper's own strokes (`bamboo_layers()` in the plugin's `scripts/build-paper-grain.py`) as inline vectors and places them with its `GROVE` table.
- **`grain-macro-{light,dark}.png`** (`640×400`): 1:1 native-resolution crops from [`themes/paper-grain-light.png`](https://github.com/GongXLiang/Claude-paper/blob/a4a14bed6040cd7954048598a4bf58c8ea7c7ad0/themes/paper-grain-light.png) and [`themes/paper-grain-dark.png`](https://github.com/GongXLiang/Claude-paper/blob/a4a14bed6040cd7954048598a4bf58c8ea7c7ad0/themes/paper-grain-dark.png) inspected in Fold I Stop 4 (`Paper Grain` / `纸纹`).
- **`icons.png` & `icons-zh.png`** (`1600×1000`): Bilingual specimen sheets (`Plain Xuan · Bamboo Laid` / `素宣 · 竹笺` and `Pine Ink · Ink Bamboo` / `松烟 · 墨竹` `#1B1A18`) rendered with bundled `WenKai Paper` and `Maple Mono CN` from `scripts/build-gallery.py` (`36` representative marks across `180` families).

## Privacy & licensing verification

- Every PNG is stripped of non-essential PNG text/time/ICC chunks (`IHDR`/`IDAT`/`IEND` cleanly optimized).
- Automated DOM and OCR/text checks confirm zero personal filesystem paths, device hostnames, private workspace names, or personal account identifiers appear in any published frame.
- `Claude Paper` theme, icons, and documentation are MIT licensed; bundled `WenKai Paper`, `IBM Plex Sans`, `Maple Mono CN`, and `IBM Plex Mono` fonts are redistributed under SIL Open Font License 1.1 (`fonts/OFL.txt`, `docs/vendor/NOTICE.txt`).
