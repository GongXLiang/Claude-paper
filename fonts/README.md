# Bundled Open-Source Fonts / 配套开源字体

Four optional font families distributed under **SIL Open Font License 1.1** (not the repository's MIT license). All copyright and reserved font name notices are preserved in [OFL.txt](OFL.txt), [OFL-LXGWWenKai.txt](OFL-LXGWWenKai.txt), and [OFL-MapleMono.txt](OFL-MapleMono.txt).

## Families & Credits / 字体族与作者致谢

- **WenKai Paper** (Recommended interface font / 推荐界面字体):
  - Derived by subsetting **LXGW WenKai Lite** (`v1.530`, `LXGWWenKaiLite-Regular.ttf` & `LXGWWenKaiLite-Medium.ttf`) by **LXGW (落霞孤鹜)** ([lxgw/LxgwWenKai-Lite](https://github.com/lxgw/LxgwWenKai-Lite)), based on **Klee** by **The Klee Project Authors** ([fontworks-fonts/Klee](https://github.com/fontworks-fonts/Klee)).
  - To respect the SIL OFL 1.1 Reserved Font Name (`霞鹜` / `落霞孤鹜` / `LXGW`) for subsetted distributions and fit Orca's 2 MiB per-file WOFF2 limit (`924,620 B` Regular / `941,632 B` Bold), the OpenType name table uses the non-reserved name **WenKai Paper**, retaining all **3,759 Simplified Chinese characters** (100% of GB2312 Level-1 + repository chars), full Latin/punctuation/symbols, and full attribution in [OFL-LXGWWenKai.txt](OFL-LXGWWenKai.txt). Rare glyphs fall back smoothly to the system font.
- **IBM Plex Sans** (Optional clean sans-serif UI alternative / 可选现代无衬线界面字体):
  - Unmodified WOFF2 faces from [IBM/plex](https://github.com/IBM/plex/tree/48e8676114c04f29033b4b53da4ec579f8846297/packages/plex-sans), commit `48e8676114c04f29033b4b53da4ec579f8846297`, [OFL.txt](OFL.txt). Latin/Greek/Cyrillic; Chinese uses system fallback.
- **Maple Mono CN** (Recommended terminal & editor font / 推荐终端与代码字体):
  - Derived from **Maple Mono** (`v7.9`) by **subframe7536** ([subframe7536/maple-font](https://github.com/subframe7536/maple-font)), [OFL-MapleMono.txt](OFL-MapleMono.txt).
  - `MapleMonoCN-Regular.woff2` (`970,844 B`) and `MapleMonoCN-Bold.woff2` (`994,260 B`) retain all **3,759 Simplified Chinese characters** (2:1 CJK/Latin width alignment), rounded corners, and programming ligatures (`*` OpenType features). `MapleMono-Italic.woff2` and `MapleMono-BoldItalic.woff2` are unmodified upstream italic faces.
- **IBM Plex Mono** (Optional monospace alternative / 可选等宽字体):
  - Unmodified WOFF2 faces from [IBM/plex](https://github.com/IBM/plex/tree/48e8676114c04f29033b4b53da4ec579f8846297/packages/plex-mono), commit `48e8676114c04f29033b4b53da4ec579f8846297`, [OFL.txt](OFL.txt).

## Usage in Orca / 在 Orca 中使用

Orca does not allow plugins to overwrite existing user font settings automatically. In **Settings → Appearance**, select:
- **Interface font / 界面字体**: **WenKai Paper** (or **IBM Plex Sans**)
- **Terminal & Editor font / 终端与编辑器字体**: **Maple Mono CN** (or **IBM Plex Mono**)

Total bundled size across all 16 WOFF2 files: `4,603,020` bytes (`4.39 MiB`).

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
| `MapleMonoCN-Bold.woff2` | `38127a84f0da35b73f5b8c36bae7ea290b8df2040884e32ad8a920c11dc0d69d` | 994,260 |
| `MapleMonoCN-Regular.woff2` | `6e16cfcdf3fefe20b37f3b4f1aa61b127af1cd89175bf6d31462529ce84482fa` | 970,844 |
| `WenKaiPaper-Bold.woff2` | `e3d0ce59ed2f7500637b58cda597fdc311d7d47b27f8906fee9958aac0a1e5e8` | 941,632 |
| `WenKaiPaper-Regular.woff2` | `3e194873c8555cd923912f97b59765ed30c0442fc8a9ad996083772a7617db6a` | 924,620 |
