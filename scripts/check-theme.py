"""Check shipped theme contrast, syntax/tab rules, optional paper-grain variants and icon assets."""
from pathlib import Path
import ast,json,re,struct,zlib,xml.etree.ElementTree as ET
ROOT=Path(__file__).resolve().parents[1]
HEX6=re.compile(r'#[0-9A-Fa-f]{6}')
FONT_STYLE=re.compile(r'(?:(?:italic|bold|underline|strikethrough)(?: (?:italic|bold|underline|strikethrough))*)?')
PNG_SIGNATURE=b'\x89PNG\r\n\x1a\n'
METADATA_CHUNKS={b'tEXt',b'zTXt',b'iTXt',b'eXIf',b'acTL'}
TERMINAL_KEYS={
    'background','foreground','cursor','cursorAccent','selectionBackground','selectionForeground',
    'black','red','green','yellow','blue','magenta','cyan','white',
    'brightBlack','brightRed','brightGreen','brightYellow','brightBlue','brightMagenta','brightCyan','brightWhite',
}
PAIRED_TEXTURE_VARIANTS={'paper'}
SOLID_DARK_VARIANTS={'oled'}
def load_theme(name):
    data=(ROOT/'themes'/name).read_bytes();assert len(data)<=16384,(name,len(data))
    return json.loads(data.decode('utf-8'))
def check_png(rel):
    """Static, metadata-free PNG inside themes/: valid chunks/CRCs, 640..4096 px, at most 2 MiB."""
    path=(ROOT/rel).resolve()
    assert rel.startswith('themes/') and '..' not in rel and path.is_relative_to(ROOT/'themes') and path.is_file(),rel
    data=path.read_bytes();assert data[:8]==PNG_SIGNATURE and len(data)<=2*1024*1024,(rel,len(data))
    pos,kinds=8,[]
    while pos<len(data):
        length,kind=struct.unpack('>I4s',data[pos:pos+8]);body=data[pos+8:pos+8+length]
        assert len(body)==length and data[pos+8+length:pos+12+length]==struct.pack('>I',zlib.crc32(kind+body)),(rel,kind)
        kinds.append(kind);pos+=12+length
    assert kinds[0]==b'IHDR' and kinds[-1]==b'IEND' and kinds.count(b'IHDR')==kinds.count(b'IEND')==1,(rel,kinds)
    assert not METADATA_CHUNKS.intersection(kinds),(rel,'metadata/animation chunk',kinds)
    width,height=struct.unpack('>II',data[16:24])
    assert 640<=width<=4096 and 640<=height<=4096,(rel,width,height)
    return width,height,len(data)
def parse_color(value):
    value=value.strip()
    if value.startswith('#'):
        rgb=tuple(int(value[i:i+2],16) for i in (1,3,5))
        alpha=int(value[7:9],16)/255 if len(value)==9 else 1.0
        return rgb,alpha
    match=re.fullmatch(r'rgba\(\s*(\d+)\s*,\s*(\d+)\s*,\s*(\d+)\s*,\s*([0-9.]+)\s*\)',value)
    if match:
        return tuple(int(match[i]) for i in (1,2,3)),float(match[4])
    raise ValueError(f'Unsupported color format: {value!r}')
def composite(fg,bg):
    (fr,fg_c,fb),alpha=parse_color(fg)
    (br,bg_c,bb),_=parse_color(bg)
    r=round(fr*alpha+br*(1-alpha));g=round(fg_c*alpha+bg_c*(1-alpha));b=round(fb*alpha+bb*(1-alpha))
    return f'#{r:02X}{g:02X}{b:02X}'
def mix(color,share,base):
    """CSS color-mix(in srgb, color share, base) for two opaque colors."""
    return composite('rgba({},{},{},{})'.format(*parse_color(color)[0],share),base)
def lum(value):
    rgb=[c/255 for c in parse_color(value)[0]]
    return sum(w*(c/12.92 if c<=.04045 else ((c+.055)/1.055)**2.4) for c,w in zip(rgb,(.2126,.7152,.0722)))
def contrast(a,b):
    a,b=sorted((lum(a),lum(b)));return (b+.05)/(a+.05)
def lightness(value):
    """CIE L*, from 0 (black) to 100 (white)."""
    y=lum(value);return 116*y**(1/3)-16 if y>.008856 else 903.3*y
def chat_canvas(tokens,mode):
    """Orca's --chat-canvas: 5 % --foreground over --background in dark mode, --background in light mode, whole 8-bit channels."""
    share=.05 if mode=='dark' else 0
    fg,bg=(parse_color(tokens[k])[0] for k in ('--foreground','--background'))
    return '#'+''.join(f'{int(f*share+b*(1-share)+.49):02X}' for f,b in zip(fg,bg))
def check_terminal_theme(rel,expected_mode,app_theme):
    """Validate terminal theme schema, app-surface alignment and ANSI contrast."""
    data=load_theme(rel.removeprefix('themes/'))
    assert set(data)=={'schemaVersion','mode','terminal'},(rel,set(data))
    assert data['schemaVersion']==1 and data['mode']==expected_mode,(rel,data['schemaVersion'],data['mode'])
    term=data['terminal']
    assert isinstance(term,dict) and set(term)==TERMINAL_KEYS,(rel,set(term) if isinstance(term,dict) else type(term))
    for key,value in term.items():
        assert isinstance(value,str) and HEX6.fullmatch(value),(rel,key,value)
    tokens=app_theme['tokens']
    for tk,ak in (('background','--editor-surface'),('foreground','--foreground'),('cursor','--primary'),
                  ('selectionBackground','--chat-selection'),('selectionForeground','--chat-selection-foreground')):
        assert term[tk]==tokens[ak],(rel,tk,term[tk],ak,tokens[ak])
    assert contrast(term['foreground'],term['background'])>=4.5,(rel,'foreground',term['foreground'],term['background'])
    assert contrast(term['cursorAccent'],term['cursor'])>=4.5,(rel,'cursorAccent',term['cursorAccent'],term['cursor'])
    assert contrast(term['selectionForeground'],term['selectionBackground'])>=4.5,(rel,'selection',term['selectionForeground'],term['selectionBackground'])
    for key in ('red','green','yellow','blue','magenta','cyan','brightBlack'):
        assert contrast(term[key],term['background'])>=4.5,(rel,key,term[key],term['background'],contrast(term[key],term['background']))
    for key in ('brightRed','brightGreen','brightYellow','brightBlue','brightMagenta','brightCyan'):
        assert contrast(term[key],term['background'])>=3.0,(rel,key,term[key],term['background'],contrast(term[key],term['background']))
    return term
def check_palette(name,theme,mode,base_rules,base_tokens,terminal_path):
    """Validate structural parity and contrast (WCAG 4.5:1 unless noted) for one theme (base or variant)."""
    assert theme.get('schemaVersion')==1 and theme.get('base')==mode,(name,theme.get('schemaVersion'),theme.get('base'))
    t=theme['tokens'];assert len(t)==79 and t.keys()==base_tokens.keys(),(name,len(t))
    assert t['--sidebar']==t['--worktree-sidebar']==t['--tab-bar']==t['--tab-inactive'],(name,'sidebar/tab-bar frame mismatch')
    chat=t['--editor-surface']
    assert chat_canvas(t,mode)==chat.upper(),(name,'chat canvas',chat_canvas(t,mode),'is not --editor-surface',chat)
    if name=='dark-oled': assert chat==t['--sidebar'],(name,'pane and frame must share one ground',chat,t['--sidebar'])
    pairs=[(t['--chat-bold-foreground'],b) for b in (chat,t['--chat-user-message'],t['--chat-code-block'])]
    pairs += [(t['--chat-muted-foreground'],b) for b in (chat,t['--chat-code-block'],t['--chat-inline-code'])]
    pairs += [(t['--chat-inline-code-foreground'],t['--chat-inline-code']),(t['--text-link'],t['--chat-inline-code']),(t['--chat-selection-foreground'],t['--chat-selection'])]
    pairs += [(t['--theme-accent-foreground'],t['--text-link']),(t['--text-link'],t['--editor-surface']),(t['--text-link'],t['--chat-user-message']),(t['--foreground'],t['--chat-code-block']),(t['--foreground'],composite(t['--editor-selection'],t['--editor-surface']))]
    # App chrome: primary buttons (solid and 90% hover over the app background), muted labels and host badges.
    hover=mix(t['--primary'],.9,t['--background'])
    pairs += [(t['--primary-foreground'],b) for b in (t['--primary'],hover)]
    pairs += [(t['--muted-foreground'],t[b]) for b in ('--background','--card','--popover','--muted')]
    pairs += [(t['--host-badge-foreground'],t['--host-badge'])]
    # --accent is the focused row of select pickers and the command palette (context/dropdown menus use Orca's fixed white overlay): keep it distinct from --popover.
    step=abs(lightness(t['--accent'])-lightness(t['--popover']))
    assert step>=4,(name,'focused picker row is too close to --popover: L* step',round(step,2))
    assert t['--chat-inline-code-border']=='transparent' or parse_color(t['--chat-inline-code-border'])
    theme_rules=theme['tokenColors']
    assert len(theme_rules)==len(base_rules)==26,(name,len(theme_rules))
    # Where a theme leaves a gap, Orca falls back to its own colors: every rule needs a foreground, and plain
    # `constant` needs a rule.
    assert any('constant' in rule['scope'] for rule in theme_rules),(name,'no rule for plain constant')
    # Code is read on the pane, on the current line (Orca paints it with --accent) and inside a selection.
    # Underlined links may drop to 4.4 on the current line. A selection is brief and must stay visible itself,
    # so it has a lower floor.
    line,selection=t['--accent'],composite(t['--editor-selection'],t['--editor-surface'])
    syntax,on_line,on_selection=[],[],[]
    for rule,base_rule in zip(theme_rules,base_rules):
        assert rule['scope']==base_rule['scope'],(name,rule['scope'],base_rule['scope'])
        assert rule['settings'].keys()==base_rule['settings'].keys(),(name,rule['scope'])
        assert rule['settings'].get('fontStyle')==base_rule['settings'].get('fontStyle'),(name,rule['scope'])
        scope,settings=rule['scope'],rule['settings']
        assert isinstance(scope,list) and 1<=len(scope)<=64 and all(isinstance(s,str) and 1<=len(s)<=512 for s in scope),scope
        assert settings and set(settings)<={'foreground','fontStyle'} and FONT_STYLE.fullmatch(settings.get('fontStyle','')),scope
        fg=settings.get('foreground')
        assert fg and HEX6.fullmatch(fg),(name,scope,'needs a #RRGGBB foreground, not',fg)
        syntax.append((fg,t['--editor-surface']));on_line.append((fg,line));on_selection.append((fg,selection))
        line_floor=4.4 if 'underline' in settings.get('fontStyle','') else 4.5
        assert contrast(fg,line)>=line_floor,(name,scope,'on the current line',contrast(fg,line))
        assert contrast(fg,selection)>=3.9,(name,scope,'inside a selection',contrast(fg,selection))
    # Orca 1.4.310 capsule tabs: sidebar, worktree-sidebar, tab-bar and tab-inactive form one continuous frame.
    tabs=[(t['--tab-inactive-foreground'],t['--tab-bar']),(t['--tab-inactive-foreground'],t['--tab-inactive']),
          (t['--tab-active-foreground'],t['--tab-active']),(t['--foreground'],t['--tab-bar'])]
    diff_pairs=[(t['--diff-added'],b) for b in (t['--diff-added-background'],t['--diff-added-gutter'],t['--diff-added-emphasis'])]
    diff_pairs += [(t['--diff-removed'],b) for b in (t['--diff-removed-background'],t['--diff-removed-gutter'],t['--diff-removed-emphasis'])]
    diff_pairs += [(t['--foreground'],t['--diff-added-background']),(t['--foreground'],t['--diff-removed-background'])]
    terminal=check_terminal_theme(terminal_path,mode,theme)
    all_pairs=pairs+syntax+tabs+diff_pairs+[(terminal['cursorAccent'],terminal['cursor'])]
    for fg,bg in all_pairs: assert contrast(fg,bg)>=4.5,(name,fg,bg,contrast(fg,bg))
    # Git file-state colours mark sidebar entries: WCAG 3:1 floor.
    states={key:value for key,value in t.items() if key.startswith('--git-decoration-')}
    git=[(value,t['--sidebar']) for value in states.values()]
    for fg,bg in git: assert contrast(fg,bg)>=3,(name,fg,bg,contrast(fg,bg))
    # File names keep those colours on hovered and selected rows, which are the darkest sidebar surfaces in light mode.
    # Orca 1.4.321 mixes the selected file row itself. Ignored files are dimmed on purpose and are left out.
    selected=mix(t['--foreground'],.08,t['--accent']) if mode=='light' else mix(t['--accent'],.7,t['--sidebar'])
    git_rows=[(value,row) for key,value in states.items() if key!='--git-decoration-ignored'
              for row in (selected,t['--accent'],t['--worktree-sidebar-active'])]
    for fg,bg in git_rows: assert contrast(fg,bg)>=4,(name,'git color on a selected row',fg,bg,contrast(fg,bg))
    low=lambda group:round(min(contrast(*p) for p in group),2)
    print(name,'minimum contrast: all',low(all_pairs),'| syntax',low(syntax),'| on current line',low(on_line),'| in selection',low(on_selection),
          '| tabs',low(tabs),'| diff',low(diff_pairs),'| git on sidebar',low(git),'| git on selected rows',low(git_rows),'| picker focus L* step',round(step,1))
    return [t['--sidebar'],t['--sidebar-accent'],t['--worktree-sidebar-active'],t['--editor-surface'],t['--tab-bar']]
themes={mode:load_theme(f'{mode}.json') for mode in ('light','dark')}
rules={mode:theme['tokenColors'] for mode,theme in themes.items()}
assert len(rules['light'])==len(rules['dark'])==26,{mode:len(r) for mode,r in rules.items()}
for light_rule,dark_rule in zip(rules['light'],rules['dark']):
    assert light_rule['scope']==dark_rule['scope'],(light_rule['scope'],dark_rule['scope'])
    assert light_rule['settings'].keys()==dark_rule['settings'].keys(),light_rule['scope']
    assert light_rule['settings'].get('fontStyle')==dark_rule['settings'].get('fontStyle'),light_rule['scope']
manifest=json.loads((ROOT/'orca-plugin.json').read_text(encoding='utf-8'))
app_entries=manifest['contributes']['themes']
term_entries=manifest['contributes']['terminalThemes']
assert len({e['id'] for e in app_entries})==len(app_entries) and len({e['title'] for e in app_entries})==len(app_entries),'Duplicate theme id or title'
assert len({e['id'] for e in term_entries})==len(term_entries) and len({e['title'] for e in term_entries})==len(term_entries),'Duplicate terminalTheme id or title'
# Orca's "Use theme colors" picks the terminal palette titled like the selected app theme, within its mode.
app_titled=[(e['title'],load_theme(e['path'].removeprefix('themes/'))['base']) for e in app_entries]
term_titled=[(e['title'],load_theme(e['path'].removeprefix('themes/'))['mode']) for e in term_entries]
assert app_titled==term_titled,(app_titled,term_titled)
first_light=next(e['path'] for e in app_entries if load_theme(e['path'].removeprefix('themes/'))['base']=='light')
first_dark=next(e['path'] for e in app_entries if load_theme(e['path'].removeprefix('themes/'))['base']=='dark')
assert first_light=='themes/light.json' and first_dark=='themes/dark.json',(first_light,first_dark)
term_by_title={e['title']:e['path'] for e in term_entries}
term_by_app_path={e['path']:term_by_title[e['title']] for e in app_entries}
manifest_theme_paths={e['path'] for e in app_entries}
manifest_term_paths={e['path'] for e in term_entries}
assert manifest_term_paths=={f'themes/{p.name}' for p in (ROOT/'themes').glob('terminal-*.json')},manifest_term_paths
assert {'themes/light.json','themes/dark.json'}<=manifest_theme_paths,manifest_theme_paths
icon_surfaces=[]
for mode,theme in themes.items():
    assert 'background' not in theme,'Base themes stay solid colour; textures live in *-paper.json'
    icon_surfaces += check_palette(mode,theme,mode,rules[mode],theme['tokens'],term_by_app_path[f'themes/{mode}.json'])
variant_slugs=sorted({p.stem.split('-',1)[1] for p in (ROOT/'themes').glob('light-*.json')}|{p.stem.split('-',1)[1] for p in (ROOT/'themes').glob('dark-*.json')})
checked_themes={'themes/light.json','themes/dark.json'}
for slug in variant_slugs:
    pair=[mode for mode in ('light','dark') if (ROOT/f'themes/{mode}-{slug}.json').exists()]
    if slug in SOLID_DARK_VARIANTS:
        assert pair==['dark'],(slug,'solid dark variants must only exist for dark mode')
        rel=f'themes/dark-{slug}.json'
        checked_themes.add(rel)
        variant=load_theme(f'dark-{slug}.json')
        assert 'background' not in variant,(slug,'solid dark variant must not include background')
        assert set(variant)==set(themes['dark']),('dark',slug,'unexpected keys',set(variant)-set(themes['dark']))
        icon_surfaces += check_palette(f'dark-{slug}',variant,'dark',rules['dark'],themes['dark']['tokens'],term_by_app_path[rel])
        continue
    assert pair==['light','dark'],(slug,'variants must ship as a light/dark pair')
    for mode in pair:
        rel=f'themes/{mode}-{slug}.json'
        checked_themes.add(rel)
        variant=load_theme(f'{mode}-{slug}.json');background=variant.get('background')
        assert set(variant)<=set(themes[mode])|{'background'},(mode,slug,'unexpected keys',set(variant)-set(themes[mode]))
        icon_surfaces += check_palette(f'{mode}-{slug}',variant,mode,rules[mode],themes[mode]['tokens'],term_by_app_path[rel])
        assert isinstance(background,dict) and set(background)<={'path','size','opacity','position'},background
        opacity=background.get('opacity')
        assert background.get('size') in ('cover','contain','tile') and type(opacity) in (int,float) and 0<opacity<=1,background
        assert background.get('position','center') in ('center','top','bottom','left','right'),background
        width,height,size=check_png(background['path'])
        print(f'{mode}-{slug}:',background['path'],f'{width}x{height},',size,'bytes,',background['size'],'at opacity',opacity)
assert manifest_theme_paths==checked_themes,(manifest_theme_paths,checked_themes)
print(f'{len(term_entries)} terminalThemes ({len(manifest_term_paths)} files) schema & ANSI contrast checked')
icons=json.loads((ROOT/'icons/theme.json').read_text())
catalogue=json.loads((ROOT/'icons/catalogue.json').read_text())
maps=[icons[k] for k in ('icons','fileNames','fileExtensions','folderNames','folderNamesExpanded')]
assert sum(map(len,maps))<=512
assert icons['folderNames']==icons['folderNamesExpanded']=={},'Every folder must use the same neutral fallback'
for mapping in maps:
    assert len({k.lower() for k in mapping})==len(mapping)
    assert all(value.startswith('icons/') and '..' not in value for value in mapping.values())
# Only names in the generator's ALIASES table may share an asset; "*." marks a suffix there.
generator=ast.parse((ROOT/'scripts/build-icons.py').read_text(encoding='utf-8'))
table=next(ast.literal_eval(node.value) for node in generator.body if isinstance(node,ast.Assign) and getattr(node.targets[0],'id','')=='ALIASES')
aliases={key:target for target,keys in table.items() for key in keys.split()}
files={**icons['fileNames'],**{f'*.{key}':path for key,path in icons['fileExtensions'].items()}}
own={key:path for key,path in files.items() if key not in aliases}
for key,target in aliases.items(): assert files.get(key)==own[target],('Alias must share the mark of',target,key)
paths=[*icons['icons'].values(),*own.values()]
assert len(paths)==len(set(paths)), 'Each mapping outside ALIASES requires a distinct asset'
assert len(catalogue)==len(own)
shape_signatures=set()
for value in paths:
    data=(ROOT/value).read_text();assert len(data.encode())<=65536
    doc=ET.fromstring(data);assert doc.attrib['viewBox']=='0 0 16 16'
    for el in doc.iter():
        assert el.tag.split('}')[-1] in ('svg','path','rect','circle')
        assert not any(k.lower().startswith('on') or k in ('href','style','transform','filter') for k in el.attrib)
    assert not re.search(r'url\(|https?://(?!www.w3.org/2000/svg)',data)
    signature=re.sub(r'#[a-fA-F0-9]{6}','COLOR',data)
    assert signature not in shape_signatures, ('Only color distinguishes this asset',value)
    shape_signatures.add(signature)
for row in catalogue:
    mapping=icons['fileNames' if row['kind']=='name' else 'fileExtensions']
    assert mapping[row['key']]==row['path']
    assert row['label'] and row['category'] and row['shape']
for key in ('d.ts','test.ts','config.ts'):assert icons['fileExtensions'][key]!=icons['fileExtensions']['ts']
for key in ('py','ipynb','cpp','f90','js','json','yaml','yml','toml','docx','xlsx','pptx','md','nix','proto','tf'):
    assert key in icons['fileExtensions'],key
for key in ('.gitignore','.env','package.json','cargo.lock','uv.lock'):
    assert key in icons['fileNames'],key
backgrounds=list(dict.fromkeys(['#F1F0EC','#E6E4DF','#E3E1DB','#F8F7F4','#201F1D','#31302D','#353330','#2A2927']+icon_surfaces))
colors=['#A3763A','#817E77','#6D8190','#4D83B5','#6083A0','#2E88A7','#A97416','#578B46','#3C8B87','#996FA9','#C6605D','#C26540','#7F8332','#A07650','#BE5F8F','#7677C4']
minimum=min(contrast(c,b) for c in colors for b in backgrounds)
assert minimum>=3,(minimum)
print(len(paths),'active SVGs,',sum(map(len,maps)),'mappings,',len(aliases),'of them aliases; unique geometry, catalogue, neutral folders and SVG safety checked; minimum icon contrast',round(minimum,2))
