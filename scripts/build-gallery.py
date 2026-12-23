"""Render a bilingual specimen sheet from the shipped SVGs; not an app screenshot."""
from html import escape
from pathlib import Path
import json
import os

SITE_ROOT = Path(__file__).resolve().parents[1]
ROOT = Path(os.environ["PLUGIN_ROOT"]).resolve()
rows = json.loads((ROOT / "icons/catalogue.json").read_text(encoding="utf-8"))
keys = (
    "py ipynb c cpp f90 js ts jsx tsx md docx xlsx pptx pdf svg html "
    "dockerfile json toml yaml yml rs go java sh ps1 css vue csv parquet png zip"
).split()
def pick(key):
    # Prefer the untagged primary, e.g. the file name Dockerfile over the .dockerfile suffix.
    hits = [r for r in rows if r["key"] == key]
    return next((r for r in hits if not r["mark"]), next(r for r in hits if r["kind"] == "extension"))


selected = [pick(k) for k in keys]
family_count = len({(r["shape"], r["color"]) for r in rows})
selected += [
    next(r for r in rows if r["kind"] == "name" and r["key"] == k)
    for k in [".gitignore", "package.json", ".env", "agents.md"]
]

SANS = "WenKai Paper, IBM Plex Sans, Segoe UI, Microsoft YaHei, sans-serif"
MONO = "Maple Mono CN, IBM Plex Mono, Consolas, monospace"

for lang in ["en", "zh"]:
    p = [
        '<svg xmlns="http://www.w3.org/2000/svg" width="1600" height="1000" viewBox="0 0 1600 1000">',
        '<rect width="1600" height="1000" fill="#F1EFEA"/>',
    ]

    def text(x, y, content, color="#262522", size=18, family=SANS, weight=400):
        attr = f' font-weight="{weight}"' if weight != 400 else ""
        p.append(
            f'<text x="{x}" y="{y}" fill="{color}" font-family="{family}" font-size="{size}"{attr}>{escape(content)}</text>'
        )

    def glyph(file, x, y):
        p.append((ROOT / file).read_text(encoding="utf-8").replace("<svg ", f'<svg x="{x}" y="{y}" width="32" height="32" ', 1))

    text(
        48,
        62,
        "Paper Fold" if lang == "en" else "Paper Fold · 纸折图标",
        "#23211E",
        34,
        SANS,
        700,
    )
    text(
        48,
        98,
        f"{family_count} visual families · {len(rows)} original SVGs · uniform honey-kraft folders."
        if lang == "en"
        else f"{family_count} 种视觉样式族 · {len(rows)} 枚原创 SVG · 统一牛皮纸文件夹。",
        "#5E5A53",
        18,
    )
    panels = [
        (32, "#F8F7F4", "#E3DFD6", "#262522", "#615E58", "Plain Xuan · Bamboo Laid" if lang == "en" else "素宣 · 竹笺"),
        (816, "#1B1A18", "#2F2E2A", "#E6E3DC", "#B4B0A8", "Pine Ink · Ink Bamboo" if lang == "en" else "松烟 · 墨竹"),
    ]
    for x, bg, border, fg, muted, title in panels:
        p.append(f'<rect x="{x}" y="128" width="752" height="824" rx="14" fill="{bg}" stroke="{border}" stroke-width="1"/>')
        text(x + 30, 170, title, fg, 22, SANS, 700)
        glyph("icons/folder.svg", x + 30, 192)
        glyph("icons/folder-open.svg", x + 76, 192)
        text(
            x + 126,
            215,
            "All folder names / closed & open" if lang == "en" else "所有文件夹统一牛皮纸色 / 收起与展开",
            muted,
            15.5,
        )
        for i, r in enumerate(selected):
            cx = x + 30 + (i % 3) * 238
            cy = 252 + (i // 3) * 54
            glyph(r["path"], cx, cy)
            text(cx + 43, cy + 22, ("." if r["kind"] == "extension" else "") + r["key"], fg, 16.5, MONO, 400)
        text(
            x + 30,
            926,
            "Original vector marks shown at 2× (32 px); 36 representative patterns."
            if lang == "en"
            else "原创矢量图标按 2×（32 px）呈现；精选 36 项代表样式。",
            muted,
            14,
        )
    text(
        48,
        980,
        "Rendered SVG specimen sheet — not an Orca window capture."
        if lang == "en"
        else "此为离线 SVG 图标图鉴，并非 Orca 窗口截图。",
        "#615E58",
        14.5,
    )
    p.append("</svg>")
    out = "icons-gallery.svg" if lang == "en" else "icons-gallery-zh.svg"
    (SITE_ROOT / "docs" / out).write_text("".join(p), encoding="utf-8", newline="\n")

print(f"Built two specimen sheets from {len(selected)} actual file SVGs and two folder states")
