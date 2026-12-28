"""Build the bilingual static pages from shared copy, template and icon catalogue."""
from datetime import datetime
import hashlib, html, json, re, unicodedata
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
