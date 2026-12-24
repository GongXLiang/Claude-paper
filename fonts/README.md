# Bundled Open-Source Fonts / 配套开源字体

Four optional font families distributed under **SIL Open Font License 1.1** (not the repository's MIT license). All copyright and reserved font name notices are preserved in [OFL.txt](OFL.txt), [OFL-LXGWWenKai.txt](OFL-LXGWWenKai.txt), and [OFL-MapleMono.txt](OFL-MapleMono.txt).

## Families & Credits / 字体族与作者致谢

- **WenKai Paper** (Recommended interface font / 推荐界面字体):
  - [LXGW WenKai GB v1.530](https://github.com/lxgw/LxgwWenkaiGB/releases/tag/v1.530) by **LXGW (落霞孤鹜)** adapts [Klee](https://github.com/fontworks-fonts/Klee) by **The Klee Project Authors** toward mainland China's G-source glyph forms. WenKai Paper uses `LXGWWenKaiGB-Regular.ttf` for Regular (400, `1,632,980 B`) and `LXGWWenKaiGB-Medium.ttf` for Bold (700, `1,661,168 B`). The subsets use a new family name to respect the [reserved font names](OFL-LXGWWenKai.txt).
  - Both faces cover the same [6,765 Han characters](charset-wenkai.txt). They include all 6,763 GB2312 characters from levels 1 and 2, all 3,500 entries in [《通用规范汉字表》一级字表](https://github.com/jaywcjlove/table-of-general-standard-chinese-characters/blob/ea539bfb164946a7aa71048954ac2bd4833098e7/data/characters.txt), and the Han characters in the project documentation, manifest, site copy and examples. The two characters beyond GB2312 are 啰 and 瞭.
- **IBM Plex Sans** (Optional clean sans-serif UI alternative / 可选现代无衬线界面字体):
  - Unmodified WOFF2 faces from [IBM/plex](https://github.com/IBM/plex/tree/48e8676114c04f29033b4b53da4ec579f8846297/packages/plex-sans), commit `48e8676114c04f29033b4b53da4ec579f8846297`, [OFL.txt](OFL.txt). Latin/Greek/Cyrillic; Chinese uses system fallback.
- **Maple Mono CN** (Recommended terminal & editor font / 推荐终端与代码字体):
  - Derived from **Maple Mono** (`v7.9`) by **subframe7536** ([subframe7536/maple-font](https://github.com/subframe7536/maple-font)), [OFL-MapleMono.txt](OFL-MapleMono.txt).
  - `MapleMonoCN-Regular.woff2` (`984,420 B`) and `MapleMonoCN-Bold.woff2` (`1,008,984 B`) cover **3,765 Han characters** (2:1 CJK/Latin width alignment) and retain rounded corners and programming ligatures. They also include the symbols that terminal programs print, such as `☐ ☑ ⚠` and Braille spinners, plus Greek and Cyrillic, all on the same character grid. `⎿` still comes from a system font, because Maple draws it like a capital L. `MapleMono-Italic.woff2` and `MapleMono-BoldItalic.woff2` are unmodified upstream italic faces.
- **IBM Plex Mono** (Optional monospace alternative / 可选等宽字体):
  - Unmodified WOFF2 faces from [IBM/plex](https://github.com/IBM/plex/tree/48e8676114c04f29033b4b53da4ec579f8846297/packages/plex-mono), commit `48e8676114c04f29033b4b53da4ec579f8846297`, [OFL.txt](OFL.txt).

## Usage in Orca / 在 Orca 中使用

Orca does not allow plugins to overwrite existing user font settings automatically. In **Settings → Appearance**, select:
- **Interface → Interface font / 界面 → 界面字体**: **WenKai Paper** (or **IBM Plex Sans**)
- **Terminal → Font family / 终端 → 字体家族**: **Maple Mono CN** (or **IBM Plex Mono**). The editor follows it by default. / 编辑器默认跟随终端字体。

The 16 bundled WOFF2 files total **6,059,216 bytes** (5.78 MiB).

## Rebuilding / 重新生成

Run [the font builder](../scripts/build-fonts.py) from the repository root with Python, fontTools and Brotli (this build used Python 3.13.13, fontTools 4.63.0 and Brotli 1.2.0).

- `python scripts/build-fonts.py` verifies SHA-256 hashes of upstream inputs cached in `tmp/font-src/`, downloads missing inputs and rebuilds the four upright CJK faces, the WenKai character list and its OFL notice. Compare the printed checksums with the table below after rebuilding.
- Set `SITE_ROOT` to the absolute path of the separate `site` checkout for both font builds. The plugin character list includes its `scripts/site-copy.json` and `docs/MEDIA.md`. After regenerating both HTML pages, run `python scripts/build-fonts.py --site-only` to create three web subsets and `site-subsets.json` in `SITE_ROOT/docs/assets/fonts/`. This offline step uses the bundled fonts, both pages and the two craft SVGs. The manifest records each file's actual Unicode coverage and its source coverage as inclusive ranges.

## SHA-256 Checksums

| File | SHA-256 | Bytes |
| --- | --- | ---: |
| `IBMPlexMono-Bold.woff2` | `ea576f38d05cc44cca48c45314984beb8cc1d2b886f58e1dce99f15dc344eb1d` | 50,380 |
| `IBMPlexMono-BoldItalic.woff2` | `03e97fe28d44cc2bdf18d77284046bc9019ee626bdab1f06e7ea64837680824b` | 54,028 |
| `IBMPlexMono-Italic.woff2` | `2024bf2b08027dcd6d09091385756e327744bbe26b782c411381dffc40ffc622` | 53,408 |
| `IBMPlexMono-Regular.woff2` | `ba204497f16b6d334cee9d1e963a831b73e3a56e1d6300a8489d18df7214b350` | 49,248 |
| `IBMPlexSans-Bold.woff2` | `fa7130d854a660b39a7fc9e6e0f2dc23dba5f1346e2adea3e1fe37b6d884133d` | 63,012 |
| `IBMPlexSans-BoldItalic.woff2` | `73d57000ee0fa7d6e1dd3a9fe5901c2d7c71904af9a935dbbc1d44abc9574c1f` | 66,632 |
| `IBMPlexSans-Italic.woff2` | `13284fab1821ba6e3652c1580fcf2bbfd8c9309520c69b3d1224dab40b37c597` | 67,220 |
| `IBMPlexSans-Medium.woff2` | `5660f8a658f8bb50dbc005232f885eadffd2bc1c235c4f6fbb63469d1f9cde6d` | 66,740 |
| `IBMPlexSans-Regular.woff2` | `ba711a3085ff9f27440b6b9c4550cfc47c97bf36591d5da958b975bb3add8c1a` | 63,020 |
| `IBMPlexSans-SemiBold.woff2` | `f78048030eab62e860efa39a0df79e2e5581bf122eb95b9bc42c0b8a4988d205` | 67,060 |
| `MapleMono-BoldItalic.woff2` | `7e6fab54d7a34886745e387ff8cc0f05c5a7c658883ba1954314dd5488ed7553` | 86,820 |
| `MapleMono-Italic.woff2` | `6017607745733b64b023105ea593b5d0b9f7a98743694e79b6ab674210634e6d` | 84,096 |
| `MapleMonoCN-Bold.woff2` | `f400c12347e7b2700531f7e5e25c4af1e4302c320927cf35de220aff3fa70f25` | 1,008,984 |
| `MapleMonoCN-Regular.woff2` | `c91c8bd9e58fcc67a3c3a84896b505089f832507964b9900ad0a129aa6072866` | 984,420 |
| `WenKaiPaper-Bold.woff2` | `6e33a878b99c91d4ace6df87435b78e243c16de0ec5bd459e14960cfc7796567` | 1,661,168 |
| `WenKaiPaper-Regular.woff2` | `5dee4246c9065ac54bff5ef1347a85de4365a6121438dcf5d047e469c0afc8ea` | 1,632,980 |
