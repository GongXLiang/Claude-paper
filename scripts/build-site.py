"""Build the bilingual static pages from shared copy, template and icon catalogue."""
from datetime import datetime
import hashlib, html, json, math, re, unicodedata
from pathlib import Path
import os

SITE_ROOT = Path(__file__).resolve().parents[1]
ROOT = Path(os.environ["PLUGIN_ROOT"]).resolve()
copy = json.loads((SITE_ROOT / 'scripts/site-copy.json').read_text(encoding='utf-8'))
template = (SITE_ROOT / 'scripts/site-template.html').read_text(encoding='utf-8')
manifest = json.loads((ROOT / 'orca-plugin.json').read_text(encoding='utf-8'))
catalogue = json.loads((ROOT / 'icons/catalogue.json').read_text(encoding='utf-8'))
icons = json.loads((ROOT / 'icons/theme.json').read_text(encoding='utf-8'))
light = json.loads((ROOT / 'themes/light.json').read_text(encoding='utf-8'))
dark = json.loads((ROOT / 'themes/dark.json').read_text(encoding='utf-8'))
assert copy['en'].keys() == copy['zh'].keys()
assert len(light['tokenColors']) == len(dark['tokenColors'])

PRIORITY_NAMES = ['.gitignore', 'package.json', '.env', 'agents.md', 'readme.md', 'dockerfile', 'license']
REP_ORDER = 'py ipynb c cpp f90 js ts jsx tsx md docx xlsx pptx pdf svg html dockerfile json toml yaml yml rs go java sh ps1 css vue csv parquet png zip'.split() + PRIORITY_NAMES
esc = lambda s: html.escape(s, quote=True)
def glyph(path): return (ROOT / path).read_text(encoding='utf-8').replace('<svg ', '<svg aria-hidden="true" ', 1).strip()
def pattern(row): return ('.' if row['kind'] == 'extension' else '') + row['key']
def pick_representative(rows):
    for key in REP_ORDER:
        # The untagged primary wins when a suffix and a file name share a key (Dockerfile).
        hits = [r for r in rows if r['key'] == key]
        hit = next((r for r in hits if not r.get('mark')), hits[0] if hits else None)
        if hit: return hit
    return next((r for r in rows if r.get('mark', '') == '' and r.get('variant', 0) == 0), rows[0])

groups = {}
for idx, row in enumerate(catalogue):
    groups.setdefault((row['shape'], row['color']), (idx, []))[1].append(row)
style_groups = [rows for _, rows in sorted(groups.values(), key=lambda p: (-len(p[1]), p[0]))]
assert len(style_groups) == 180
# The icon sheet arranges families by purpose (catalogue categories grouped the way readers look for files)
# or by color, in the icon palette's hue order; a family follows its representative file.
PURPOSES = {'lang': ('Languages', 'Shell'), 'web': ('Web',), 'pkg': ('Packages',),
            'build': ('Build', 'Testing', 'CI', 'Containers'), 'config': ('Configuration', 'Tooling', 'Environment', 'Security'),
            'project': ('Project documents', 'Version control', 'Agents'), 'docs': ('Documents', 'Office'),
            'data': ('Data', 'Science', 'Notebooks'), 'images': ('Images', 'Graphics', 'Fonts'), 'media': ('Media', 'Archives')}
PURPOSE_OF = {cat: key for key, cats in PURPOSES.items() for cat in cats}
HUES = 'ink slate steel blue cyan teal green olive amber brown clay rose magenta plum indigo'.split()
PALETTE = dict(re.findall(r"(\w+)='(#[0-9A-F]{6})'", re.search(r'^COLORS=dict\((.*)\)$', (ROOT / 'scripts/build-icons.py').read_text(encoding='utf-8'), re.M)[1]))
assert {r['category'] for r in catalogue} <= PURPOSE_OF.keys() and {r['color'] for r in catalogue} == set(HUES) <= PALETTE.keys()

charset = (ROOT / 'fonts/charset-wenkai.txt').read_text(encoding='utf-8')
cjk = sum(1 for ch in set(charset) if unicodedata.name(ch, '').startswith('CJK UNIFIED IDEOGRAPH'))
# Names outside the catalogue are aliases: they share the mark of a catalogued file ("*." marks a suffix).
catalogued = {(r['kind'], r['key']) for r in catalogue}
aliases = {}
for kind, table, prefix in (('name', 'fileNames', ''), ('extension', 'fileExtensions', '*.')):
    for key, path in icons[table].items():
        if (kind, key) not in catalogued: aliases.setdefault(path, []).append(prefix + key)
assert aliases.keys() <= {r['path'] for r in catalogue}
counts = dict(
    icon_count=len(catalogue), mapping_count=sum(len(icons[k]) for k in ('icons', 'fileNames', 'fileExtensions')), folder_count=1, folder_name_count=0,
    extension_count=len(icons['fileExtensions']), filename_count=len(icons['fileNames']),
    style_family_count=len(style_groups), shape_count=len({r['shape'] for r in catalogue}),
    color_count=len(HUES),
    syntax_rule_count=len(light['tokenColors']), cjk_count=f'{cjk:,}',
)

class Keep(dict):
    """Leave runtime placeholders such as {n} {p} {label} untouched for app.js."""
    def __missing__(self, key): return '{' + key + '}'
def fmt(value): return value.format_map(Keep(counts))

def inline_svg(path):
    raw=(SITE_ROOT/path).read_text(encoding='utf-8').strip()
    return re.sub(r'^<svg\b[^>]*?>',lambda m:m.group(0).replace(' xmlns="http://www.w3.org/2000/svg"',''),raw,count=1)
def _bamboo_blade(nx, ny, deg, length, half_w, arch, opacity):
    rad = math.radians(deg)
    ux, uy = math.cos(rad), math.sin(rad)
    # Normal oriented gently downward for natural gravitational arch.
    px, py = -uy, ux
    if py < 0:
        px, py = -px, -py
    def pt(t, across, droop_k=1.0):
        droop = arch * (t ** 1.7) * droop_k
        return (nx + ux * length * t + px * (across + droop),
                ny + uy * length * t + py * (across + droop))
    tx, ty = pt(1.0, 0.0)
    u1, u2 = pt(0.24, half_w, 0.35), pt(0.58, half_w * 0.52, 0.85)
    l1, l2 = pt(0.56, -half_w * 0.44, 0.85), pt(0.25, -half_w * 0.96, 0.35)
    v0, vm, v1 = pt(0.06, 0.0, 0.1), pt(0.46, 0.0, 0.65), pt(0.86, 0.0, 0.95)
    op = f' opacity="{opacity:.2f}"' if opacity < 0.995 else ''
    blade = (f'<path d="M {nx:.1f} {ny:.1f} C {u1[0]:.1f} {u1[1]:.1f}, {u2[0]:.1f} {u2[1]:.1f}, {tx:.1f} {ty:.1f} '
             f'C {l1[0]:.1f} {l1[1]:.1f}, {l2[0]:.1f} {l2[1]:.1f}, {nx:.1f} {ny:.1f} Z" stroke="none"{op}/>')
    vein = (f'<path class="bamboo-vein" d="M {v0[0]:.1f} {v0[1]:.1f} Q {vm[0]:.1f} {vm[1]:.1f}, {v1[0]:.1f} {v1[1]:.1f}"/>')
    return blade + vein
def _bamboo_node(x, y, tang_deg, tick=2.9):
    rad = math.radians(tang_deg + 90)
    dx, dy = math.cos(rad) * tick, math.sin(rad) * tick
    return f'<path d="M {x - dx:.1f} {y - dy:.1f} L {x + dx:.1f} {y + dy:.1f}" fill="none" stroke-width="1.35" opacity=".72"/>'
def bamboo_sprig_svg(role, side, viewbox, stems, nodes, blades):
    stem_svg = ''.join(f'<path d="{d}" fill="none" stroke-width="{w}" opacity=".62"/>' for d, w in stems)
    node_svg = ''.join(_bamboo_node(*n) for n in nodes)
    blade_svg = ''.join(_bamboo_blade(*b) for b in blades)
    return (f'<svg class="bamboo-sprig bamboo-sprig--{role}" data-side="{side}" viewBox="{viewbox}" aria-hidden="true">'
            f'<g class="bamboo-dodge"><g class="bamboo-sway" fill="currentColor" stroke="currentColor" stroke-linecap="round">'
            f'{stem_svg}{node_svg}{blade_svg}</g></g></svg>')
BAMBOO_SVGS = {
    'bamboo_hero': bamboo_sprig_svg(
        'hero', 'right', '0 0 260 250',
        [('M 254 8 Q 214 58 170 112 Q 134 156 96 196', 1.45),
         ('M 206 68 Q 178 60 146 66', 0.95),
         ('M 164 120 Q 158 148 144 176', 0.90)],
        [(206, 68, 130, 3.2), (164, 120, 132, 2.9), (124, 166, 134, 2.6)],
        [
            # Upper branchlet: 3 narrow arching blades fanning inward-left
            (206, 68, 178, 86, 3.8, 11, 0.88),
            (206, 68, 152, 74, 3.4, 9, 0.72),
            (176, 63, 198, 76, 3.5, 10, 0.96),
            # Mid node: classic 4-blade 个/介 bamboo fan
            (164, 120, 146, 98, 4.3, 13, 0.94),
            (164, 120, 172, 92, 4.0, 12, 0.80),
            (164, 120, 118, 78, 3.5, 9, 0.70),
            (164, 120, 206, 66, 3.1, 8, 0.66),
            # Lower tip cluster: 3 slender drooping blades
            (124, 166, 148, 84, 3.8, 12, 0.90),
            (124, 166, 172, 68, 3.3, 9, 0.74),
            (150, 156, 112, 72, 3.2, 8, 0.68),
        ],
    ),
    'bamboo_gate_1': bamboo_sprig_svg(
        'gate', 'right', '0 0 220 170',
        [('M 212 162 Q 178 122 142 84 Q 118 58 92 38', 1.35),
         ('M 164 108 Q 142 98 118 96', 0.90)],
        [(164, 108, -135, 3.0), (122, 64, -138, 2.7)],
        [
            (164, 108, -166, 78, 3.6, 10, 0.90),
            (164, 108, -136, 72, 3.3, 8, 0.72),
            (164, 108, 168, 64, 3.1, 9, 0.68),
            (122, 64, -172, 82, 3.7, 11, 0.96),
            (122, 64, -142, 62, 3.1, 8, 0.78),
            (122, 64, -110, 56, 2.9, 6, 0.66),
        ],
    ),
    'bamboo_gate_2': bamboo_sprig_svg(
        'gate', 'left', '0 0 220 170',
        [('M 8 162 Q 44 120 82 80 Q 108 54 134 36', 1.35),
         ('M 58 104 Q 82 96 108 98', 0.90)],
        [(58, 104, -44, 3.0), (100, 62, -40, 2.7)],
        [
            (58, 104, -14, 80, 3.6, 10, 0.92),
            (58, 104, -42, 70, 3.2, 8, 0.74),
            (58, 104, 14, 62, 3.0, 9, 0.68),
            (100, 62, -8, 84, 3.7, 11, 0.96),
            (100, 62, -34, 66, 3.2, 8, 0.76),
            (100, 62, -62, 56, 2.9, 6, 0.66),
        ],
    ),
    'bamboo_gate_3': bamboo_sprig_svg(
        'gate', 'right', '0 0 220 170',
        [('M 212 158 Q 186 112 152 72 Q 126 42 98 22', 1.30),
         ('M 176 98 Q 152 88 128 84', 0.85)],
        [(176, 98, -126, 2.9), (138, 56, -132, 2.6)],
        [
            (176, 98, -172, 76, 3.5, 10, 0.88),
            (176, 98, -148, 66, 3.2, 8, 0.72),
            (176, 98, 160, 60, 3.0, 8, 0.68),
            (138, 56, 178, 82, 3.7, 12, 0.96),
            (138, 56, -154, 70, 3.2, 9, 0.76),
            (138, 56, -122, 58, 2.9, 6, 0.64),
        ],
    ),
    'bamboo_gate_4': bamboo_sprig_svg(
        'gate', 'left', '0 0 220 170',
        [('M 8 158 Q 36 114 70 74 Q 96 44 126 24', 1.30),
         ('M 48 100 Q 72 86 98 84', 0.85)],
        [(48, 100, -52, 2.9), (86, 56, -46, 2.6)],
        [
            (48, 100, -6, 78, 3.6, 11, 0.90),
            (48, 100, -30, 66, 3.1, 8, 0.74),
            (48, 100, 22, 60, 3.0, 8, 0.68),
            (86, 56, 8, 82, 3.7, 11, 0.96),
            (86, 56, -24, 68, 3.2, 9, 0.78),
            (86, 56, -54, 54, 2.9, 6, 0.66),
        ],
    ),
    'bamboo_gate_5': bamboo_sprig_svg(
        'gate', 'right', '0 0 210 155',
        [('M 202 146 Q 170 108 134 72 Q 108 46 84 28', 1.25)],
        [(154, 92, -135, 2.8), (118, 56, -138, 2.5)],
        [
            (154, 92, -168, 72, 3.5, 10, 0.88),
            (154, 92, -138, 62, 3.1, 7, 0.70),
            (118, 56, 174, 76, 3.6, 11, 0.94),
            (118, 56, -148, 64, 3.1, 8, 0.76),
            (118, 56, -118, 54, 2.8, 6, 0.64),
        ],
    ),
    'bamboo_files_top': bamboo_sprig_svg(
        'flank bamboo-sprig--flank-right', 'right', '0 0 190 150',
        [('M 184 14 Q 154 48 122 86 Q 104 108 86 126', 1.20)],
        [(148, 54, 132, 2.7), (114, 94, 134, 2.4)],
        [
            (148, 54, 166, 74, 3.4, 10, 0.90),
            (148, 54, 140, 62, 3.0, 8, 0.72),
            (114, 94, 154, 68, 3.3, 9, 0.86),
            (114, 94, 180, 56, 2.9, 8, 0.68),
            (114, 94, 124, 58, 2.9, 6, 0.66),
        ],
    ),
    'bamboo_files_bot': bamboo_sprig_svg(
        'flank bamboo-sprig--flank-left', 'left', '0 0 185 145',
        [('M 6 136 Q 38 100 72 64 Q 90 44 108 28', 1.20)],
        [(46, 92, -45, 2.6), (80, 56, -42, 2.4)],
        [
            (46, 92, -12, 70, 3.3, 10, 0.90),
            (46, 92, 16, 58, 2.9, 8, 0.68),
            (80, 56, -4, 74, 3.4, 10, 0.94),
            (80, 56, -34, 58, 3.0, 7, 0.72),
        ],
    ),
    'bamboo_craft_flank': bamboo_sprig_svg(
        'flank bamboo-sprig--flank-left', 'left', '0 0 190 150',
        [('M 6 140 Q 42 104 78 66 Q 98 46 116 28', 1.20)],
        [(52, 94, -46, 2.7), (88, 56, -42, 2.5)],
        [
            (52, 94, -18, 72, 3.3, 9, 0.88),
            (52, 94, 12, 60, 2.9, 8, 0.70),
            (88, 56, -6, 76, 3.4, 10, 0.94),
            (88, 56, -36, 60, 3.0, 7, 0.74),
            (88, 56, 18, 54, 2.8, 6, 0.64),
        ],
    ),
    'bamboo_install_flank': bamboo_sprig_svg(
        'flank bamboo-sprig--flank-left', 'left', '0 0 180 140',
        [('M 6 132 Q 38 96 72 60 Q 90 42 106 28', 1.15)],
        [(46, 88, -46, 2.6), (78, 54, -44, 2.4)],
        [
            (46, 88, -14, 68, 3.2, 9, 0.86),
            (46, 88, 16, 56, 2.8, 7, 0.68),
            (78, 54, -4, 70, 3.3, 9, 0.92),
            (78, 54, -34, 56, 2.9, 7, 0.72),
        ],
    ),
}
craft_boundary_svg=inline_svg('docs/assets/craft-boundary.svg')
craft_layer_visuals = (
    '<span class="cl-swatches"><i style="background:#F8F7F4"></i><i style="background:#E6CFA1"></i><i style="background:#AC4B2B"></i><i style="background:#1B1A18"></i></span>',
    '<span class="cl-diff"><span class="cl-diff-add">+24</span><span class="cl-diff-del">-12</span></span><span class="cl-bars"><i></i><i></i><i></i></span>',
    '<span class="cl-icons">' + ''.join(f'<span class="cl-icon">{glyph(p)}</span>' for p in ('icons/folder.svg', 'icons/files/extension-ts.svg', 'icons/files/extension-md.svg')) + '</span>',
    '<span class="cl-type"><span class="cl-han">纸</span><code class="cl-fn">fn()</code></span>',
)

FACES={
    'IBMPlexSans':('Regular','Medium','SemiBold','Bold'),
    'IBMPlexMono':('Regular','Bold'),
}
font_out=SITE_ROOT/'docs/assets/fonts'
font_out.mkdir(parents=True,exist_ok=True)
font_files=[f'{family}-{weight}.woff2' for family,weights in FACES.items() for weight in weights]
for fname in font_files+['OFL.txt','OFL-LXGWWenKai.txt','OFL-MapleMono.txt']:
    payload=(ROOT/'fonts'/fname).read_bytes()
    if fname.endswith('.txt'):payload=payload.replace(b'\r\n',b'\n')
    dest=font_out/fname
    if not dest.exists() or dest.read_bytes()!=payload:dest.write_bytes(payload)

for lang, strings in copy.items():
    data = {k: esc(fmt(v)) for k, v in strings.items() if isinstance(v, str)}
    cats = strings['categories']
    data['mapping_count'] = str(counts['mapping_count'])
    data['hero_font_1'] = 'WenKaiPaper-Site-Bold.woff2'
    data['hero_font_2'] = 'WenKaiPaper-Site-Regular.woff2' if lang == 'zh' else 'IBMPlexSans-Regular.woff2'
    data['craft_layers_html'] = (
        f'<ol class="craft-stack" aria-label="{data["craft_layers_label"]}">'
        + ''.join(
            f'<li class="craft-layer craft-layer-{i}">'
            f'<div class="craft-layer-copy">'
            f'<span class="craft-layer-kicker">{esc(fmt(item["kicker"]))}</span>'
            f'<strong class="craft-layer-title">{esc(fmt(item["title"]))}</strong>'
            f'<span class="craft-layer-detail">{esc(fmt(item["detail"]))}</span>'
            f'</div>'
            f'<div class="craft-layer-visual" aria-hidden="true">{craft_layer_visuals[i - 1]}</div>'
            f'</li>'
            for i, item in enumerate(strings['craft_layers'], 1)
        )
        + '</ol>'
    )
    data['craft_boundary_svg']=craft_boundary_svg
    data.update(BAMBOO_SVGS)
    stats=json.loads((SITE_ROOT/'docs/install-stats.json').read_text(encoding='utf-8')) if (SITE_ROOT/'docs/install-stats.json').exists() else None
    stars=stats.get('githubStars') if stats else None
    data['gh_stars_snapshot']=str(stars) if type(stars) is int and stars >= 0 else ''
    data['version']=manifest['version']
    data['asset_version']=hashlib.sha256(((SITE_ROOT/'docs/style.css').read_text(encoding='utf-8')+(SITE_ROOT/'docs/app.js').read_text(encoding='utf-8')).encode('utf-8')).hexdigest()[:12]
    count=str(stats['installs']) if stats else '';stamp=stats['generatedAt'] if stats else ''
    date=datetime.fromisoformat(stamp.replace('Z','+00:00')).date().isoformat() if stats else ''
    data['store_url']='https://orca.dev/plugins/gongxliang/claude-paper'
    data['stats_html']='<p class="install-stats" data-install-stats'+('' if stats else ' hidden')+'><a href="'+data['store_url']+'">'+data['installs_prefix']+'<span data-install-count>'+count+'</span>'+data['installs_unit']+'</a> <span class="stats-date">'+data['installs_asof'].strip()+' <time datetime="'+html.escape(stamp,quote=True)+'">'+date+'</time></span></p>'
    # Folded Light: five folio entries (the tablist)
    tabs, links = [], []
    for i, (scene, (label, caption)) in enumerate(strings['scenes'].items(), 1):
        label, caption = fmt(label), fmt(caption)
        sel = scene == 'chat'
        tabs.append(f'<button id="tab-{scene}" role="tab" aria-controls="scene-panel" aria-selected="{str(sel).lower()}" tabindex="{0 if sel else -1}" data-scene="{scene}" data-file="{scene}" data-caption="{esc(caption)}"><span class="plate-no">{i:02d}</span><span class="plate-label">{esc(label)}</span></button>')
        links.append(f'<a href="assets/{scene}-light-large.png">{esc(label)} · {data["light"]}</a><a href="assets/{scene}-dark-large.png">{esc(label)} · {data["dark"]}</a>')
    data['tabs_html'] = '\n'.join(tabs)
    data['static_links_html'] = '\n'.join(links)
    chat_caption = fmt(strings['scenes']['chat'][1])
    data['chat_alt'] = esc(chat_caption)
    data['chat_caption'] = esc(chat_caption)
    data['crease_init_valuetext'] = esc(fmt(strings['crease_valuetext']).replace('{p}', '56').replace('{q}', '44'))
    data['scope_rows_html'] = ''.join('<tr>' + ''.join('<td>' + esc(fmt(v)) + '</td>' for v in row) + '</tr>' for row in strings['scope_rows'])
    data['step_two_list_html'] = '<ul class="install-checklist">' + ''.join(
        f'<li><strong>{esc(fmt(label))}</strong><span>{esc(fmt(detail))}</span></li>'
        for label, detail in strings['step_two_items']
    ) + '</ul>'
    data['folder_summary_html'] = ''.join(
        f'<span data-k="{key}" data-l="{data[label]}">{glyph("icons/" + key + ".svg")}{data[label]}</span>'
        for key, label in [('folder', 'folder_closed'), ('folder-open', 'folder_open')])
    purposes, hues = strings['purposes'], strings['colors']
    assert purposes.keys() == PURPOSES.keys() and hues.keys() == set(HUES)
    data['style_controls_html'] = (
        f'<div class="style-lenses" role="group" aria-label="{data["style_lens_label"]}" hidden>'
        f'<button type="button" data-style-lens="purpose" aria-pressed="true">{data["style_lens_purpose"]}</button>'
        f'<button type="button" data-style-lens="color" aria-pressed="false">{data["style_lens_color"]}</button></div>'
        f'<div class="style-search" hidden><svg viewBox="0 0 18 18" width="16" height="16" aria-hidden="true"><circle cx="7.5" cy="7.5" r="5.25"/><path d="M11.4 11.4 16 16"/></svg>'
        f'<input type="search" id="style-search" aria-label="{data["style_search_label"]}" placeholder="{data["style_search_placeholder"]}" '
        f'autocomplete="off" spellcheck="false" enterkeyhint="search"></div>')
    reps = [pick_representative(rows) for rows in style_groups]
    lenses = {'purpose': {k: [i for i, r in enumerate(reps) if PURPOSE_OF[r['category']] == k] for k in PURPOSES},
              'color': {h: [i for i, rows in enumerate(style_groups) if rows[0]['color'] == h] for h in HUES}}
    order = {}
    for lens, sections in lenses.items():
        pos = 0
        for key, members in sections.items():
            order[lens, key] = pos; pos += 1
            for i in members: order[lens, i] = pos; pos += 1
    count = lambda members: esc(strings['style_section_count'].replace('{n}', str(len(members))))
    def heading(lens, key, members):
        name = purposes[key] if lens == 'purpose' else hues[key]
        chip = '' if lens == 'purpose' else f'<i style="background:{PALETTE[key]}"></i>'
        code = '' if lens == 'purpose' else f'<code>{PALETTE[key]}</code>'
        attr = 'op' if lens == 'purpose' else 'oc'
        return (f'<h3 class="style-sec" id="fam-{key}" data-lens-for="{lens}" data-key="{key}" data-{attr}="{order[lens, key]}"{"" if lens == "purpose" else " hidden"}>'
                f'{chip}<span>{esc(name)}</span><small>{count(members)}</small>{code}</h3>')
    data['style_index_html'] = ''.join(
        f'<nav class="style-index" data-lens-for="{lens}" aria-label="{data["style_index_label"]}"{"" if lens == "purpose" else " hidden"}>'
        '<div class="style-index-pills">'
        + ''.join(f'<a href="#fam-{key}">{"" if lens == "purpose" else f"<i style=\"background:{PALETTE[key]}\"></i>"}'
                  f'<span>{esc(purposes[key] if lens == "purpose" else hues[key])}</span><b>{len(members)}</b></a>' for key, members in sections.items())
        + '</div>'
        f'<button type="button" class="loupe-toggle style-index-loupe" data-loupe-toggle aria-pressed="false" aria-controls="loupe" aria-label="{data["loupe_label"]}">'
        f'<svg class="loupe-glyph" viewBox="0 0 18 18" width="16" height="16" aria-hidden="true"><circle cx="7.5" cy="7.5" r="5.25"/><path d="M11.4 11.4 16 16"/></svg>'
        f'<span>{data["loupe_label"]}</span></button>'
        '</nav>' for lens, sections in lenses.items())
    data['style_empty_html'] = (f'<p class="style-result" role="status" data-text="{data["style_search_result"]}" hidden></p>'
                                f'<p class="style-empty" hidden>{glyph("icons/file.svg")}<span data-text="{data["style_search_empty"]}"></span></p>')
    cards = {}
    for ci, rows in enumerate(style_groups):
        rep, n = reps[ci], len(rows)
        span = ' data-span="full"' if n >= 8 else (' data-span="wide"' if n >= 4 else '')
        hue_name = hues[rep['color']]
        fam = f"{cats[rep['category']]} · {hue_name}"
        pills = ''.join(
            f'<span class="style-pill" role="option" id="sp-{ci}-{mi}" aria-selected="false" title="{esc(r["label"])}" '
            f'data-k="{esc(pattern(r))}" data-t="{r["kind"][0]}" data-l="{esc(r["label"])}" data-c="{esc(cats[r["category"]])}"'
            + (f' data-a="{esc(" ".join(aliases[r["path"]]))}"' if r['path'] in aliases else '')
            + f'>{glyph(r["path"])}<code>{esc(pattern(r))}</code></span>'
            for mi, r in enumerate(rows))
        cards[ci] = (
            f'<details class="style-card" data-group-size="{n}"{span} data-f="{esc(hue_name)}" data-n="{n}" '
            f'data-purpose="{PURPOSE_OF[rep["category"]]}" data-hue="{rep["color"]}" data-op="{order["purpose", ci]}" data-oc="{order["color", ci]}">'
            f'<summary><span class="style-row" data-k="{esc(pattern(rep))}" data-l="{esc(rep["label"])}" data-c="{esc(cats[rep["category"]])}">{glyph(rep["path"])}'
            f'<span class="style-info"><code>{esc(pattern(rep))}</code><span class="style-label">{esc(rep["label"])}</span></span>'
            f'<span class="style-count">×{n}</span></span></summary>'
            f'<div class="style-members"><span class="style-meta">{esc(fam)}</span>'
            f'<div class="style-pills" role="listbox" tabindex="0" aria-label="{esc(fam)}">{pills}</div></div></details>')
    # Purpose order is the document order (and the no-JS view); color headings wait, hidden, at the end.
    body = [heading('purpose', key, members) + ''.join(cards[i] for i in members) for key, members in lenses['purpose'].items()]
    body += [heading('color', key, members) for key, members in lenses['color'].items()]
    data['style_stats_grid_html'] = '<div class="style-grid" data-lens="purpose">' + '\n'.join(body) + '</div>'
    keys = set(re.findall(r'\{\{(\w+)\}\}', template))
    missing = keys - data.keys()
    assert not missing, missing
    out = re.sub(r'\{\{(\w+)\}\}', lambda m: data[m[1]], template)
    assert '{{' not in out, 'Unresolved template placeholder'
    markup = re.sub(r'<script\b[^>]*>.*?</script>', '', out, flags=re.S)
    fields = set(re.findall(r'\{(\w+)\}', markup))
    assert fields == {'f', 'i', 'label', 'n', 'p', 'pattern', 'q'}, fields
    (SITE_ROOT / 'docs' / strings['filename']).write_text(out, encoding='utf-8', newline='\n')
print(f'Built both languages: {len(copy["en"]["scenes"])} paired scenes, {len(style_groups)} icon families and {len(catalogue)} file patterns')
