"""Build the bilingual static pages from shared copy, template and icon catalogue."""
from pathlib import Path
import html,json,re,hashlib
from datetime import datetime
ROOT=Path(__file__).resolve().parents[1]
copy=json.loads((ROOT/'scripts/site-copy.json').read_text(encoding='utf-8'))
template=(ROOT/'scripts/site-template.html').read_text(encoding='utf-8')
manifest=json.loads((ROOT/'orca-plugin.json').read_text(encoding='utf-8'))
catalogue=json.loads((ROOT/'icons/catalogue.json').read_text(encoding='utf-8'))
icons=json.loads((ROOT/'icons/theme.json').read_text())
assert copy['en'].keys()==copy['zh'].keys(),'Translation keys differ'
PRIORITY='py ipynb c cpp f90 js ts jsx tsx md docx xlsx pptx pdf svg html dockerfile json toml yaml yml rs go java sh ps1 css vue csv parquet png zip'.split()
PRIORITY_NAMES=['.gitignore','package.json','.env','agents.md','readme.md','dockerfile','license']
REP_ORDER=[*PRIORITY,*PRIORITY_NAMES]
selected=[next(r for r in catalogue if r['kind']=='extension' and r['key']==k) for k in PRIORITY]
selected += [next(r for r in catalogue if r['kind']=='name' and r['key']==k) for k in ['.gitignore','package.json','.env','AGENTS.md'.lower()]]
def glyph(path):return (ROOT/path).read_text(encoding='utf-8').replace('<svg ','<svg aria-hidden="true" ',1).strip()
def pattern(row):return ('.' if row['kind']=='extension' else '')+row['key']
def pick_representative(rows):
    for key in REP_ORDER:
        hit=next((r for r in rows if r['key']==key),None)
        if hit:return hit
    return next((r for r in rows if r.get('mark','')=='' and r.get('variant',0)==0),rows[0])

groups_by_style={}
for idx,row in enumerate(catalogue):
    style_key=(row['shape'],row['color'])
    if style_key not in groups_by_style:
        groups_by_style[style_key]=(idx,[])
    groups_by_style[style_key][1].append(row)

style_families=sorted(groups_by_style.values(),key=lambda pair:(-len(pair[1]),pair[0]))
style_groups=[rows for _,rows in style_families]
max_group_count=max(len(rows) for rows in style_groups)
assert len(style_groups)==72,f'Expected 72 visual style families, got {len(style_groups)}'

counts=dict(
    icon_count=len(catalogue),
    mapping_count=len(catalogue)+3,
    folder_count=1,
    folder_name_count=0,
    extension_count=len(icons['fileExtensions']),
    filename_count=len(icons['fileNames']),
    featured_count=len(selected),
    style_family_count=len(style_groups),
    shape_count=len({row['shape'] for row in catalogue}),
    multi_style_count=sum(1 for rows in style_groups if len(rows)>1),
    unique_style_count=sum(1 for rows in style_groups if len(rows)==1),
)

style_cards=[]
for rows in style_groups:
    rep=pick_representative(rows)
    n=len(rows)
    bucket='multi' if n>1 else 'unique'
    pct=max(6,round(n/max_group_count*100))
    rep_pat=pattern(rep)
    members_html=''.join('<code>'+html.escape(pattern(r))+'</code>' for r in rows)
    meta_txt=f"{rep['shape']} · {rep['color']}"
    style_cards.append(
        f'<details class="style-card" data-group-size="{n}" data-bucket="{bucket}">'
        f'<summary>'
        f'<span class="style-row">{glyph(rep["path"])}'
        f'<span class="style-info"><code>{html.escape(rep_pat)}</code>'
        f'<span class="style-label">{html.escape(rep["label"])}</span></span>'
        f'<span class="style-count">×{n}</span></span>'
        f'<span class="style-bar" aria-hidden="true"><i style="width:{pct}%"></i></span>'
        f'</summary>'
        f'<div class="style-members"><span class="style-meta">{html.escape(meta_txt)}</span>'
        f'<div class="style-pills">{members_html}</div></div>'
        f'</details>'
    )
style_cards_html='\n'.join(style_cards)

for lang,strings in copy.items():
    data={k:html.escape(v.format(**counts),quote=True) for k,v in strings.items() if isinstance(v,str)}
    data['version']=manifest['version']
    data['asset_version']=hashlib.sha256(((ROOT/'docs/style.css').read_text(encoding='utf-8')+(ROOT/'docs/app.js').read_text(encoding='utf-8')).encode('utf-8')).hexdigest()[:12]
    stats=json.loads((ROOT/'docs/install-stats.json').read_text(encoding='utf-8')) if (ROOT/'docs/install-stats.json').exists() else None
    count=str(stats['installs']) if stats else '';stamp=stats['generatedAt'] if stats else ''
    date=datetime.fromisoformat(stamp.replace('Z','+00:00')).date().isoformat() if stats else ''
    data['store_url']='https://orca.dev/plugins/gongxliang/claude-paper'
    data['stats_html']='<p class="install-stats" data-install-stats'+('' if stats else ' hidden')+'><a href="'+data['store_url']+'">'+data['installs_prefix']+'<span data-install-count>'+count+'</span>'+data['installs_unit']+'</a> <span class="stats-date">'+data['installs_asof'].strip()+' <time datetime="'+html.escape(stamp,quote=True)+'">'+date+'</time></span></p>'
    tabs=[];links=[]
    for scene,(label,caption) in strings['scenes'].items():
        tabs.append(f'<button id="tab-{scene}" role="tab" aria-controls="scene-panel" aria-selected="{str(scene=="chat").lower()}" tabindex="{0 if scene=="chat" else -1}" data-scene="{scene}" data-large="true" data-file="{scene}" data-paired="false" data-caption="{html.escape(caption,quote=True)}">{html.escape(label)}</button>')
        links.append(f'<a href="assets/{scene}-light-large.png">{html.escape(label)} · {data["light"]}</a><a href="assets/{scene}-dark-large.png">{html.escape(label)} · {data["dark"]}</a>')
    data['tabs_html']='\n'.join(tabs);data['static_links_html']='\n'.join(links)
    data['chat_alt']=html.escape(strings['scenes']['chat'][1],quote=True)
    data['chat_caption']=html.escape(strings['light']+' · '+strings['scenes']['chat'][1])
    data['scope_rows_html']=''.join('<tr>'+''.join('<td>'+html.escape(v)+'</td>' for v in row)+'</tr>' for row in strings['scope_rows'])
    data['folder_summary_html']=''.join('<span>'+glyph('icons/'+name+'.svg')+data[label]+'</span>' for name,label in [('folder','folder_closed'),('folder-open','folder_open')])
    data['specimen_html']=''.join('<div class="specimen" title="'+html.escape(r['label'],quote=True)+'"><span class="actual16">'+glyph(r['path'])+'</span>'+glyph(r['path'])+'<code>'+html.escape(pattern(r))+'</code></div>' for r in selected)
    data['style_stats_html']=(
        f'<div class="style-stats-head">'
        f'<p>{data["style_stats_summary"]}</p>'
        f'<div class="style-filters" role="group" aria-label="{data["style_filter_label"]}">'
        f'<button type="button" data-style-filter="all" aria-pressed="true">{data["style_filter_all"]}</button>'
        f'<button type="button" data-style-filter="multi" aria-pressed="false">{data["style_filter_group"]}</button>'
        f'<button type="button" data-style-filter="unique" aria-pressed="false">{data["style_filter_unique"]}</button>'
        f'</div></div><div class="style-grid">{style_cards_html}</div>'
    )
    keys=set(re.findall(r'\{\{(\w+)\}\}',template));assert keys<=data.keys(),keys-data.keys()
    result=re.sub(r'\{\{(\w+)\}\}',lambda m:data[m[1]],template)
    (ROOT/'docs'/strings['filename']).write_text(result,encoding='utf-8')
print(f'Built both languages: {len(copy["en"]["scenes"])} full-window scenes, {len(selected)} actual-size specimens, and {len(style_groups)} icon style families')
