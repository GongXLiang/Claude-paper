"""Rebuild the CJK plugin faces or the website subsets (fontTools + Brotli)."""

from __future__ import annotations

import os
import argparse
import hashlib
import json
from html.parser import HTMLParser
from io import BytesIO
from pathlib import Path
from urllib.request import urlopen
from zipfile import ZipFile

from fontTools import subset
from fontTools.ttLib import TTFont

ROOT = Path(os.environ.get("PLUGIN_ROOT", Path(__file__).resolve().parents[1])).resolve()
if not os.environ.get("SITE_ROOT"):
    raise SystemExit("Set SITE_ROOT to the separate site checkout.")
SITE_ROOT = Path(os.environ["SITE_ROOT"]).resolve()
if SITE_ROOT == ROOT or not (SITE_ROOT / "scripts/site-copy.json").is_file():
    raise SystemExit("SITE_ROOT must point at the showcase worktree.")
FONTS = ROOT / "fonts"
DOCS = SITE_ROOT / "docs"
GB_RELEASE = "https://github.com/lxgw/LxgwWenkaiGB/releases/download/v1.530/"
SOURCES = {
    "LXGWWenKaiGB-Regular.ttf": (
        GB_RELEASE + "LXGWWenKaiGB-Regular.ttf",
        "5561d48097d92e5ab99fe7b1459d381bbcdff533bfc479207b089c6860c3990e",
    ),
    "LXGWWenKaiGB-Medium.ttf": (
        GB_RELEASE + "LXGWWenKaiGB-Medium.ttf",
        "6d30174e433f33c582f6dc2e221aea0d53ca70f2f6ee12929bb60577bb24cc73",
    ),
    "OFL.txt": (
        "https://raw.githubusercontent.com/lxgw/LxgwWenkaiGB/v1.530/OFL.txt",
        "a8aa32c38a3402ba4e40fb6d39c913300dd4a0336290dce5c14e3a2f9308d092",
    ),
    "MapleMono-CN-unhinted.zip": (
        "https://github.com/subframe7536/maple-font/releases/download/v7.9/MapleMono-CN-unhinted.zip",
        "d41cb72721e99cfe4fbd1a7b0f182a013457de46aa612018f924dd024699d3b9",
    ),
    "characters.txt": (
        "https://raw.githubusercontent.com/jaywcjlove/table-of-general-standard-chinese-characters/"
        "ea539bfb164946a7aa71048954ac2bd4833098e7/data/characters.txt",
        "668f69e856c357157720ab5a6f8644dca8a253b439772f92cd762b186a53b421",
    ),
}
PROSE = "阈值熵诠释啰嗦憧憬骰龃龉橄榄"
BASE = {cp for first, last in (
    (0x0020, 0x017F), (0x2000, 0x206F), (0x2190, 0x22FF), (0x2500, 0x25FF),
    (0x2700, 0x27BF), (0x3000, 0x303F), (0xFF00, 0xFFEF),
) for cp in range(first, last + 1)}
# Symbols that terminal programs print, as in Maple's own italic faces: without them ☐, ⚠ and Braille spinners come
# from a system font at another width.
MAPLE_EXTRA = {cp for first, last in (
    (0x0370, 0x052F),  # Greek and Cyrillic
    (0x2070, 0x218F),  # superscripts, currency, letterlike symbols and number forms
    (0x2300, 0x23FF),  # technical symbols
    (0x2600, 0x26FF),  # ☐ ☑ ⚠
    (0x2800, 0x28FF),  # Braille spinners and charts
) for cp in range(first, last + 1)}
# These look better in a system font. Maple's ⁱ is blank, and its corners are only as tall as a capital, so the ⎿
# beside every Claude Code tool result would read as an L.
MAPLE_EXTRA -= set(map(ord, "ⁱ⎾⎿⏋⏌"))
RESERVED = ("LXGW", "霞鹜", "霞鶩", "落霞孤鹜", "落霞孤鶩", "Klee")
IDENTITY = {1, 2, 3, 4, 6, 16, 17, 18, 20, 21, 22}


def sha256(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def source(cache: Path, name: str) -> Path:
    url, expected = SOURCES[name]
    path = cache / name
    if path.exists():
        data = path.read_bytes()
    else:
        print(f"Downloading {url}")
        with urlopen(url, timeout=180) as response:
            data = response.read()
    if sha256(data) != expected:
        raise ValueError(f"Unexpected SHA-256 for {path}: {sha256(data)}")
    if not path.exists():
        cache.mkdir(parents=True, exist_ok=True)
        path.write_bytes(data)
    return path


def han(points) -> set[int]:
    return {cp for cp in points if 0x3400 <= cp <= 0x4DBF or 0x4E00 <= cp <= 0x9FFF
            or 0xF900 <= cp <= 0xFAFF or 0x20000 <= cp <= 0x323AF}


def charsets(table: Path) -> tuple[set[int], set[int]]:
    gb = [ord(bytes([hi, lo]).decode("gb2312"))
          for hi in range(0xB0, 0xF8) for lo in range(0xA1, 0xFF)
          if hi != 0xD7 or lo < 0xFA]
    standard = table.read_text(encoding="utf-8").splitlines()
    level_one = set(map(ord, standard[:3500]))
    if len(set(gb)) != 6763 or len(standard) != 8105 or len(han(level_one)) != 3500:
        raise ValueError("Unexpected GB2312 or General Standard Chinese Characters table")

    paths = [ROOT / name for name in (
        "README.md", "README.zh-CN.md", "CHANGELOG.md", "DEVELOPMENT.md", "DESIGN.md",
        "orca-plugin.json",
    )]
    paths.extend([SITE_ROOT / "scripts/site-copy.json", DOCS / "MEDIA.md"])
    paths.extend(p for p in (ROOT / "examples").rglob("*") if p.is_file())
    repo = han(ord(c) for path in paths for c in path.read_text(encoding="utf-8"))
    wenkai = set(gb) | level_one | repo
    if not wenkai.issuperset(map(ord, PROSE)):
        raise ValueError(f"Missing required prose characters from {PROSE}")
    # Retain Maple's original Level 1 and curated glyphs even if the copy changes.
    maple = set(gb[:3755]) | repo | set(map(ord, "楮浏渲鹜橄榄阈琥珀"))
    return wenkai, maple


def rename_wenkai(font: TTFont, style: str) -> None:
    bold = style == "Bold"
    names = font["name"]
    names.names = [
        r for r in names.names if r.nameID not in IDENTITY and
        (r.nameID in (0, 5, 13, 14) or not any(s in r.toUnicode() for s in RESERVED))
    ]
    family = "WenKai Paper"
    ps = f"WenKaiPaper-{style}"
    for key, value in {
        1: family, 2: style, 3: f"1.530;PAPER;{ps}",
        4: f"{family} Bold" if bold else family, 6: ps, 16: family, 17: style,
    }.items():
        names.setName(value, key, 3, 1, 0x0409)
        names.setName(value, key, 1, 0, 0)
    os2 = font["OS/2"]
    os2.usWeightClass = 700 if bold else 400
    os2.fsSelection = (os2.fsSelection & ~0x61) | (0x20 if bold else 0x40)
    font["head"].macStyle = (font["head"].macStyle & ~3) | int(bold)
    for record in names.names:
        if record.nameID in IDENTITY and any(s in record.toUnicode() for s in RESERVED):
            raise ValueError(f"Reserved font name in nameID {record.nameID}")


def make_subset(font: TTFont, points: set[int], style: str | None = None) -> bytes:
    options = subset.Options(
        layout_features=["*"], name_IDs=["*"], name_languages=["*"], name_legacy=True,
        hinting=False, notdef_outline=True,
    )
    # Maple's full-font script metadata does not describe these smaller subsets.
    options.drop_tables.append("meta")
    builder = subset.Subsetter(options)
    builder.populate(unicodes=points)
    builder.subset(font)
    if style:
        rename_wenkai(font, style)
    font.flavor = "woff2"
    output = BytesIO()
    font.save(output)
    return output.getvalue()


def cmap(data: bytes) -> set[int]:
    with TTFont(BytesIO(data)) as font:
        return set(font.getBestCmap())


def build_plugin(cache: Path) -> None:
    wenkai, maple = charsets(source(cache, "characters.txt"))
    license_data = source(cache, "OFL.txt").read_bytes()
    faces = {}
    with ZipFile(source(cache, "MapleMono-CN-unhinted.zip")) as archive:
        for style, upstream in (("Regular", "Regular"), ("Bold", "Medium")):
            with TTFont(source(cache, f"LXGWWenKaiGB-{upstream}.ttf"), recalcTimestamp=False) as font:
                data = make_subset(font, BASE | wenkai, style)
            if han(cmap(data)) != wenkai or len(data) > 1_920_000:
                raise ValueError(f"WenKai {style}: check coverage and size ({len(data)} B)")
            faces[f"WenKaiPaper-{style}.woff2"] = data
            raw = archive.read(f"MapleMono-CN-{style}.ttf")
            with TTFont(BytesIO(raw), recalcTimestamp=False) as font:
                data = make_subset(font, BASE | maple | MAPLE_EXTRA | {0x27DC})
            if han(cmap(data)) != maple or len(data) >= 1_640_000:
                raise ValueError(f"Maple {style}: check coverage and size ({len(data)} B)")
            faces[f"MapleMonoCN-{style}.woff2"] = data

    bundle = {p.name: p.read_bytes() for p in FONTS.glob("*.woff2")} | faces
    total = sum(map(len, bundle.values()))
    if len(bundle) != 16 or total >= 8_000_000 or any(
        not data.startswith(b"wOF2") or len(data) >= 2_000_000 for data in bundle.values()
    ):
        raise ValueError(f"Invalid plugin bundle: {len(bundle)} files, {total} B")
    for name, data in faces.items():
        (FONTS / name).write_bytes(data)
    (FONTS / "OFL-LXGWWenKai.txt").write_bytes(license_data)
    charset = "".join(map(chr, sorted(wenkai))) + "\n"
    (FONTS / "charset-wenkai.txt").write_text(charset, encoding="utf-8", newline="\n")
    print(f"WenKai cjk_count={len(wenkai)}, Maple cjk_count={len(maple)}, total={total:,} B")
    for name, data in sorted(bundle.items()):
        print(f"| `{name}` | `{sha256(data)}` | {len(data):,} |")


class SiteText(HTMLParser):
    """Collect text (including SVG labels) and decoded attribute values."""

    def __init__(self):
        super().__init__()
        self.points = set(range(32, 127)) | set(map(ord, "—–‘’“”·…×→↗↓←‹›•°※纸"))
        self.skip = False

    def handle_starttag(self, tag, attrs):
        if tag in ("script", "style"):
            self.skip = True
        for _, value in attrs:
            if value:
                self.handle_data(value)

    def handle_endtag(self, tag):
        if tag in ("script", "style"):
            self.skip = False

    def handle_data(self, data):
        if not self.skip:
            self.points.update(map(ord, data))


def ranges(points: set[int]) -> list[list[int]]:
    result = []
    for cp in sorted(points):
        if result and cp == result[-1][1] + 1:
            result[-1][1] = cp
        else:
            result.append([cp, cp])
    return result


def build_site(out: Path) -> None:
    text = SiteText()
    for name in ("index.html", "zh-CN.html", "assets/craft-layers.svg", "assets/craft-boundary.svg"):
        text.feed((DOCS / name).read_text(encoding="utf-8"))
    text.close()

    out.mkdir(parents=True, exist_ok=True)
    files = {}
    for family, weight in (("WenKaiPaper", "Regular"), ("WenKaiPaper", "Bold"), ("MapleMonoCN", "Regular")):
        src = FONTS / f"{family}-{weight}.woff2"
        name = f"{family}-Site-{weight}.woff2"
        raw = src.read_bytes()
        with TTFont(BytesIO(raw), recalcTimestamp=False) as font:
            available = set(font.getBestCmap())
            data = make_subset(font, text.points)
        actual = cmap(data)
        if actual != text.points & available:
            raise ValueError(f"Unexpected subset coverage for {name}")
        (out / name).write_bytes(data)
        files[name] = {
            "source": src.relative_to(ROOT).as_posix(),
            "sourceSha256": sha256(raw),
            "sha256": sha256(data),
            "bytes": len(data),
            "cjkCount": len(han(actual)),
            "ranges": ranges(actual),
            "sourceRanges": ranges(available),
        }
        print(f"{name}: {len(data):,} B, {len(han(actual))} Han characters")
    manifest = json.dumps({"schemaVersion": 1, "files": files}, separators=(",", ":"))
    (out / "site-subsets.json").write_text(manifest + "\n", encoding="utf-8", newline="\n")


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--site-only", action="store_true", help="subset bundled fonts offline")
    parser.add_argument("--out-dir", type=Path, help="website output (default: docs/assets/fonts)")
    parser.add_argument("--source-dir", type=Path, help="plugin input cache (default: tmp/font-src)")
    args = parser.parse_args()
    if args.site_only:
        if args.source_dir:
            parser.error("--source-dir is only for plugin builds")
        build_site(args.out_dir or DOCS / "assets/fonts")
    else:
        if args.out_dir:
            parser.error("--out-dir requires --site-only")
        build_plugin(args.source_dir or ROOT / "tmp/font-src")


if __name__ == "__main__":
    main()
