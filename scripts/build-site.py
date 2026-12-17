"""Build the bilingual static pages from shared copy, template and icon catalogue."""
from datetime import datetime
import hashlib, html, json, re, unicodedata
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
copy = json.loads((ROOT / 'scripts/site-copy.json').read_text(encoding='utf-8'))
template = (ROOT / 'scripts/site-template.html').read_text(encoding='utf-8')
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

charset = (ROOT / 'fonts/charset-wenkai.txt').read_text(encoding='utf-8')
cjk = sum(1 for ch in set(charset) if unicodedata.name(ch, '').startswith('CJK UNIFIED IDEOGRAPH'))
counts = dict(
    icon_count=len(catalogue), mapping_count=len(catalogue) + 3, folder_count=1, folder_name_count=0,
    extension_count=len(icons['fileExtensions']), filename_count=len(icons['fileNames']),
    style_family_count=len(style_groups), shape_count=len({r['shape'] for r in catalogue}),
    multi_count=sum(1 for g in style_groups if len(g) > 1), unique_count=sum(1 for g in style_groups if len(g) == 1),
    syntax_rule_count=len(light['tokenColors']), cjk_count=f'{cjk:,}',
)

class Keep(dict):
    """Leave runtime placeholders such as {n} {p} {label} untouched for app.js."""
    def __missing__(self, key): return '{' + key + '}'
def fmt(value): return value.format_map(Keep(counts))

def inline_svg(path):
    raw=(ROOT/path).read_text(encoding='utf-8').strip()
    return re.sub(r'^<svg\b[^>]*?>',lambda m:m.group(0).replace(' xmlns="http://www.w3.org/2000/svg"',''),raw,count=1)
craft_layers_svg=inline_svg('docs/assets/craft-layers.svg')
craft_boundary_svg=inline_svg('docs/assets/craft-boundary.svg')

FACES={
    'IBMPlexSans':('Regular','Medium','SemiBold','Bold'),
    'IBMPlexMono':('Regular','Bold'),
}
font_out=ROOT/'docs/assets/fonts'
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
    data['craft_layers_svg']=craft_layers_svg
    data['craft_boundary_svg']=craft_boundary_svg
    data['gh_stars_snapshot']='9'
    data['version']=manifest['version']
    data['asset_version']=hashlib.sha256(((ROOT/'docs/style.css').read_text(encoding='utf-8')+(ROOT/'docs/app.js').read_text(encoding='utf-8')).encode('utf-8')).hexdigest()[:12]
    stats=json.loads((ROOT/'docs/install-stats.json').read_text(encoding='utf-8')) if (ROOT/'docs/install-stats.json').exists() else None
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
    data['folder_summary_html'] = ''.join(
        f'<span data-k="{key}" data-l="{data[label]}">{glyph("icons/" + key + ".svg")}{data[label]}</span>'
        for key, label in [('folder', 'folder_closed'), ('folder-open', 'folder_open')])
    data['style_filters_html'] = (
        f'<div class="style-filters" role="group" aria-label="{data["style_filter_label"]}">'
        f'<button type="button" data-style-filter="all" aria-pressed="true">{data["style_filter_all"]}</button>'
        f'<button type="button" data-style-filter="multi" aria-pressed="false">{data["style_filter_group"]}</button>'
        f'<button type="button" data-style-filter="unique" aria-pressed="false">{data["style_filter_unique"]}</button></div>')
    cards = []
    for ci, rows in enumerate(style_groups):
        rep, n = pick_representative(rows), len(rows)
        bucket = 'multi' if n > 1 else 'unique'
        span = ' data-span="full"' if n >= 8 else (' data-span="wide"' if n >= 4 else '')
        fam = f"{rep['shape']} · {rep['color']}"
        pills = ''.join(
            f'<span class="style-pill" role="option" id="sp-{ci}-{mi}" aria-selected="false" title="{esc(r["label"])}" '
            f'data-k="{esc(pattern(r))}" data-l="{esc(r["label"])}" data-c="{esc(cats[r["category"]])}">{glyph(r["path"])}<code>{esc(pattern(r))}</code></span>'
            for mi, r in enumerate(rows))
        cards.append(
            f'<details class="style-card" data-group-size="{n}" data-bucket="{bucket}"{span} data-f="{esc(fam)}" data-n="{n}">'
            f'<summary><span class="style-row" data-k="{esc(pattern(rep))}" data-l="{esc(rep["label"])}" data-c="{esc(cats[rep["category"]])}">{glyph(rep["path"])}'
            f'<span class="style-info"><code>{esc(pattern(rep))}</code><span class="style-label">{esc(rep["label"])}</span></span>'
            f'<span class="style-count">×{n}</span></span></summary>'
            f'<div class="style-members"><span class="style-meta">{esc(fam)}</span>'
            f'<div class="style-pills" role="listbox" tabindex="0" aria-label="{esc(fam)}">{pills}</div></div></details>')
    data['style_stats_grid_html'] = '<div class="style-grid">' + '\n'.join(cards) + '</div>'
    keys = set(re.findall(r'\{\{(\w+)\}\}', template))
    missing = keys - data.keys()
    assert not missing, missing
    out = re.sub(r'\{\{(\w+)\}\}', lambda m: data[m[1]], template)
    assert '{{' not in out, 'Unresolved template placeholder'
    markup = re.sub(r'<script\b[^>]*>.*?</script>', '', out, flags=re.S)
    fields = set(re.findall(r'\{(\w+)\}', markup))
    assert fields == {'i', 'label', 'n', 'p', 'pattern', 'q'}, fields
    (ROOT / 'docs' / strings['filename']).write_text(out, encoding='utf-8', newline='\n')
print(f'Built both languages: {len(copy["en"]["scenes"])} paired scenes, {len(style_groups)} icon families and {len(catalogue)} file patterns')
