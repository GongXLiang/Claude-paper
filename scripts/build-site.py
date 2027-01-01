"""Build the bilingual static pages from shared copy, template and icon catalogue."""
from datetime import datetime
import ast, hashlib, html, json, math, re, unicodedata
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
dark_oled = json.loads((ROOT / 'themes/dark-oled.json').read_text(encoding='utf-8'))
assert copy['en'].keys() == copy['zh'].keys()
assert len(light['tokenColors']) == len(dark['tokenColors']) == len(dark_oled['tokenColors'])
assert len(manifest['contributes']['themes']) == len(manifest['contributes']['terminalThemes']) == 5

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
# Bamboo · the sprigs of the Cloud Paper wallpaper, as vectors. Strokes and brush come from the pinned plugin (bamboo_layers
# in its build-paper-grain.py), so a leaf here has the belly, the needle tip and the wash of a leaf in Orca.
def _smooth(a, b, x):
    t = min(1, max(0, (x - a) / (b - a)))
    return t * t * (3 - 2 * t)
def _num(v, digits=1):
    v = f'{v:.{digits}f}'.rstrip('0').rstrip('.')
    return '0' if v in ('-0', '') else re.sub(r'^(-?)0\.', r'\1.', v)
def _pair(x, y): return _num(x) + (' ' if not _num(y).startswith('-') else '') + _num(y)

def bamboo_strokes():
    """The wallpaper's paint calls: each twig opens a sprig with the leaves around it; the rest drift alone."""
    source = ast.parse((ROOT / 'scripts/build-paper-grain.py').read_text(encoding='utf-8'))
    body = next(n for n in source.body if isinstance(n, ast.FunctionDef) and n.name == 'bamboo_layers').body
    found = []
    for call in (n.value for n in body if isinstance(n, ast.Expr) and isinstance(n.value, ast.Call)):
        ink, (x, y, *shape) = call.args[0].id, [ast.literal_eval(v) for v in call.args[2:]]
        named = {k.arg: ast.literal_eval(k.value) for k in call.keywords}
        stroke = (ink, x, y, *shape, *([named['width'], named['strength'], named['nodes']] if named else [None]))
        if named or math.dist((x, y), found[-1][0][1:3]) > 100: found.append([])
        found[-1].append(stroke)
    assert [len(f) for f in found] == [6, 4, 4, 5, 1, 1, 1, 1], 'The wallpaper has new sprigs'
    return dict(zip(('a', 'b', 'c', 'd', 'leaf-1', 'leaf-2'), found))

def bamboo_stroke(ink, x, y, length, angle, curve, width, strength, nodes):
    """One brush stroke: nested outlines carry the soft edge, a gradient along the spine the ink running dry, and a glow
    the wet middle. Drawn from the origin along +x at length 100, then moved into place."""
    leaf = nodes is None
    soft = .70 if leaf else .58
    if leaf:
        half = lambda s: width * max(0, math.sin(math.pi * s ** .68)) ** 1.18 * (1 - .16 * s)
        knots, levels = (0, .025, .1, .26, .48, .74, 1), (1, .92, .84, .76)
    else:
        half = lambda s: width * (1.05 - .35 * s) + sum(.62 * width * math.exp(-((s - n) / .025) ** 2) for n in nodes)
        knots, levels = sorted({0, .25, .6, 1} | {n + d for n in nodes for d in (-.06, -.025, 0, .025, .06) if n + d < 1}), (.88, .7)
    count = max(math.ceil(length * 1.6), 64)
    spine = [(0, 0)]
    for i in range(count):
        turn = curve * (i / (count - 1)) ** 2
        spine.append((spine[-1][0] + math.cos(turn) / (count - 1), spine[-1][1] + math.sin(turn) / (count - 1)))
    def at(s, reach):
        i = min(count - 1, int(s * (count - 1))); f = s * (count - 1) - i
        (x0, y0), (x1, y1) = spine[i], spine[i + 1]
        turn, w = curve * s * s, reach * half(s) / length
        return 100 * (x0 + (x1 - x0) * f - math.sin(turn) * w), 100 * (y0 + (y1 - y0) * f + math.cos(turn) * w)
    def outline(level):
        path, pen = '', None
        for side in (level, -level):
            ks = knots if side > 0 else knots[::-1]
            for a, b in zip(ks, ks[1:]):
                third, ends = (b - a) / 3, []
                for s, sign in ((a, 1), (b, -1)):
                    lo, hi = max(0, s - .004), min(1, s + .004)
                    here, (x0, y0), (x1, y1) = at(s, side), at(lo, side), at(hi, side)
                    ends.append((here, (here[0] + sign * third * (x1 - x0) / (hi - lo), here[1] + sign * third * (y1 - y0) / (hi - lo))))
                (start, c0), (stop, c1) = ends
                if pen is None: pen = tuple(round(v, 1) for v in start); path = 'M' + _pair(*pen)
                steps = [_pair(c[0] - pen[0], c[1] - pen[1]) for c in (c0, c1, stop)]
                path += 'c' + ''.join(t if i == 0 or t[0] == '-' else ' ' + t for i, t in enumerate(steps))
                pen = tuple(round(q + round(v - q, 1), 1) for q, v in zip(pen, stop))
        return path + 'z'
    def wash(r): return (1 - _smooth(soft, soft + .34, r)) * (.86 + .14 * math.cos(math.pi * min(r, 1)))
    marks, laid = '', 0
    for level, inner in zip(levels, [*levels[1:], None]):
        want = strength * .85 * wash((level + inner) / 2 if inner else min(level, soft) if leaf else .35)
        marks += f'<path fill-opacity="{_num(1 - (1 - want) / (1 - laid), 3)}" d="{outline(level)}"/>'
        laid = want
    if leaf:
        bow = _num(100 * curve * .42 ** 3 / 3)
        marks += (f'<ellipse cx="42" cy="{bow}" rx="40" ry="{_num(80 * width / length)}" fill="url(#glow-{ink})" fill-opacity="{_num(strength * .3, 3)}"'
                  f' transform="rotate({_num(math.degrees(curve * .42 ** 2))} 42 {bow})"/>')
    size, turn = length / 100, angle
    edge = [at(s, r) for s in (0, .1, .25, .5, .75, 1) for r in (1, -1)]
    box = [(x + size * (u * math.cos(turn) - v * math.sin(turn)), y + size * (u * math.sin(turn) + v * math.cos(turn))) for u, v in edge]
    return (f'<g fill="url(#ink-{ink if leaf else "twig"})" transform="translate({_num(x)} {_num(y)})rotate({_num(math.degrees(angle))})scale({_num(size, 2)})">{marks}</g>', box)

def bamboo_ink():
    fade = lambda color, stops: ''.join(f'<stop offset="{o}" stop-color="var({color})" stop-opacity="{a}"/>' for o, a in stops)
    dry = ((0, 0), (.04, .5), (.08, 1), (.3, .9), (.6, .74), (1, .48))
    wet = ((0, 1), (.35, .72), (.7, .24), (1, 0))
    along = lambda name, color, stops: f'<linearGradient id="ink-{name}" gradientUnits="userSpaceOnUse" x2="100">{fade(color, stops)}</linearGradient>'
    defs = along('primary', '--leaf', dry) + along('accent', '--leaf-pale', dry)
    defs += along('twig', '--leaf', ((0, 0), (.07, .5), (.14, 1), (.76, .92), (.88, .46), (1, 0)))
    defs += ''.join(f'<radialGradient id="glow-{n}">{fade(c, wet)}</radialGradient>' for n, c in (('primary', '--leaf'), ('accent', '--leaf-pale')))
    defs += (
        '<linearGradient id="lb-rim" x1="14%" y1="10%" x2="86%" y2="90%">'
        '<stop offset="0%" stop-color="var(--lb-hi)"/><stop offset="24%" stop-color="var(--lb-rim-b)"/>'
        '<stop offset="52%" stop-color="var(--lb-rim-c)"/><stop offset="78%" stop-color="var(--lb-rim-d)"/>'
        '<stop offset="100%" stop-color="var(--lb-rim-e)"/></linearGradient>'
        '<linearGradient id="lb-rim-on" x1="12%" y1="8%" x2="88%" y2="92%">'
        '<stop offset="0%" stop-color="#FFFBE8"/><stop offset="24%" stop-color="var(--lb-on-b)"/>'
        '<stop offset="54%" stop-color="var(--lb-on-c)"/><stop offset="80%" stop-color="var(--lb-on-d)"/>'
        '<stop offset="100%" stop-color="var(--lb-on-b)"/></linearGradient>'
        '<linearGradient id="lb-ferrule" gradientUnits="userSpaceOnUse" x1="33.5" y1="28.5" x2="28.5" y2="33.5">'
        '<stop offset="0%" stop-color="var(--lb-hi)"/><stop offset="32%" stop-color="var(--lb-rim-b)"/>'
        '<stop offset="68%" stop-color="var(--lb-rim-c)"/><stop offset="100%" stop-color="var(--lb-rim-d)"/></linearGradient>'
        '<linearGradient id="lb-ferrule-on" gradientUnits="userSpaceOnUse" x1="33.5" y1="28.5" x2="28.5" y2="33.5">'
        '<stop offset="0%" stop-color="#FFFBE8"/><stop offset="34%" stop-color="var(--lb-on-b)"/>'
        '<stop offset="70%" stop-color="var(--lb-on-c)"/><stop offset="100%" stop-color="var(--lb-on-d)"/></linearGradient>'
        '<linearGradient id="lb-wood" gradientUnits="userSpaceOnUse" x1="39.0" y1="34.76" x2="34.76" y2="39.0">'
        '<stop offset="0%" stop-color="var(--lb-wood-hi)"/><stop offset="34%" stop-color="var(--lb-wood-mid)"/>'
        '<stop offset="78%" stop-color="var(--lb-wood-sh)"/><stop offset="100%" stop-color="var(--lb-wood-rim)"/></linearGradient>'
        '<radialGradient id="lb-lens" cx="34%" cy="28%" r="74%">'
        '<stop offset="0%" stop-color="var(--lb-lens-hi)"/><stop offset="60%" stop-color="var(--lb-lens-mid)"/>'
        '<stop offset="100%" stop-color="var(--lb-lens-edge)"/></radialGradient>'
        '<radialGradient id="lb-lens-on" cx="34%" cy="28%" r="74%">'
        '<stop offset="0%" stop-color="var(--lb-on-lens-hi)"/><stop offset="58%" stop-color="var(--lb-on-lens-mid)"/>'
        '<stop offset="100%" stop-color="var(--lb-on-lens-edge)"/></radialGradient>'
    )
    boxes = {}
    for name, strokes in bamboo_strokes().items():
        marks, points = zip(*(bamboo_stroke(*stroke) for stroke in strokes))
        xs, ys = zip(*(p for box in points for p in box))
        x, y = math.floor(min(xs)) - 1, math.floor(min(ys)) - 1
        boxes[name] = (x, y, math.ceil(max(xs)) + 1 - x, math.ceil(max(ys)) + 1 - y, strokes[0][1:3])
        defs += f'<g id="sprig-{name}">{"".join(marks)}</g>'
    return f'<svg class="bamboo-ink" width="0" height="0" aria-hidden="true"><defs>{defs}</defs></svg>', boxes
BAMBOO_INK, SPRIGS = bamboo_ink()
LOUPE_SVG = (
    '<svg class="loupe-glyph" viewBox="0 0 48 48" width="44" height="44" aria-hidden="true">'
    '<path class="lb-handle" d="M33.73 30.69 L43.7 39.95 A2.65 2.65 0 0 1 39.95 43.7 L30.69 33.73 Z"/>'
    '<path class="lb-handle-hi" d="M33.87 32.25 L42.71 40.66"/>'
    '<path class="lb-ferrule" d="M30.55 26.94 L33.66 30.76 L30.76 33.66 L26.94 30.55 Z"/>'
    '<path class="lb-ferrule-hi" d="M30.2 28.71 L32.32 31.11"/>'
    '<path class="lb-collar" d="M33.8 30.34 L30.34 33.8"/>'
    '<circle class="lb-glass" cx="19.2" cy="19.2" r="11.5"/>'
    '<path class="lb-glare-soft" d="M11.08 17.47 A8.3 8.3 0 0 1 18.91 10.91"/>'
    '<path class="lb-glare" d="M11.4 16.36 A8.3 8.3 0 0 1 17.76 11.03"/>'
    '<path class="lb-caustic" d="M27.85 22.01 A9.1 9.1 0 0 1 21.4 28.03"/>'
    '<path class="lb-inner-sh" d="M7.64 20.21 A11.6 11.6 0 0 1 24.1 8.69"/>'
    '<path class="lb-inner-hi" d="M30.62 21.21 A11.6 11.6 0 0 1 18.19 30.76"/>'
    '<circle class="lb-ring-edge" cx="19.2" cy="19.2" r="14.7"/>'
    '<circle class="lb-ring" cx="19.2" cy="19.2" r="13.2"/>'
    '<path class="lb-bezel-hi" d="M5.34 17.25 A14.0 14.0 0 0 1 23.06 5.74"/>'
    '<path class="lb-bezel-bounce" d="M32.51 23.53 A14.0 14.0 0 0 1 24.44 32.18"/>'
    '<g class="lb-pip"><circle cx="37.4" cy="26.8" r="3.1"/><circle class="lb-pip-hi" cx="36.5" cy="25.9" r=".85"/></g>'
    '</svg>'
)

# Where they grow: (sprig, side, inset, top, width, turn°, mirrored, ink, from which window size). L and R measure from the
# window, l and r from the text column (a negative inset reaches into the margin), c from the middle. Sizes: s everywhere,
# p only in the one-column layouts, m only in the two-column ones, x only where the margins are wide.
GROVE = {
    'hero': (('d', 'R', -8, '62px', 300, -6, 0, 1, 'm'), ('b', 'R', -14, '166px', 146, 0, 0, 1, 'p'), ('c', 'L', -22, '64px', 142, 12, 0, .8, 'm'), ('leaf-1', 'c', -34, '128px', 66, -14, 0, .85, 'm'),
             ('b', 'c', -52, 'calc(100% - 176px)', 166, 4, 0, .9, 'm'), ('a', 'R', 76, 'calc(100% - 142px)', 138, -16, 0, .85, 'm')),
    'gate_1': (('d', 'R', 96, '-14px', 164, 8, 0, 1, 's'), ('c', 'c', 66, '34px', 112, -10, 0, .8, 'm')),
    'focus': (('d', 'L', -10, '44%', 164, 0, 0, .95, 'm'), ('a', 'R', -8, '27%', 160, 4, 0, .95, 'm'), ('leaf-2', 'c', -96, '58px', 62, 8, 0, .8, 'm')),
    'gate_2': (('a', 'L', 54, '-22px', 160, 0, 0, 1, 's'), ('leaf-1', 'c', 60, '96px', 64, 18, 0, .8, 'm')),
    'files': (('c', 'c', -22, '34px', 116, 6, 0, .9, 'm'), ('c', 'R', -14, '-64px', 130, 6, 0, .9, 'p'),
              *(('dbadcbad'[i], 'l', -112 - 6 * (i % 3), f'{7 + 11.6 * i:.1f}%', (150, 132, 144, 160)[i % 4], (0, 6, -10, 14)[i % 4], 'dbadcbad'[i] in 'ac', .95, 's' if i % 2 else 'm') for i in range(8)),
              *(('adbcabdc'[i], 'r', -112 - 6 * (i % 3), f'{12.4 + 11.6 * i:.1f}%', (144, 156, 134, 150)[i % 4], (4, -6, 0, 10)[i % 4], 'adbcabdc'[i] in 'bd', .95, 'm' if i % 2 else 's') for i in range(8)),
              *(('cadbca'[i], 'L', 18 + 14 * (i % 2), f'{4 + 16.4 * i:.1f}%', (190, 168, 206)[i % 3], (-8, 10, 4)[i % 3], i % 2, .8, 'x') for i in range(6)),
              *(('bcadcd'[i], 'R', 22 + 12 * (i % 2), f'{9 + 16.4 * i:.1f}%', (184, 200, 172)[i % 3], (6, -12, 8)[i % 3], i % 2 == 0, .8, 'x') for i in range(6))),
    'gate_3': (('d', 'R', 60, '-20px', 178, -4, 0, 1, 's'), ('leaf-2', 'c', 130, '78px', 66, -12, 0, .8, 'm')),
    'craft': (('d', 'l', -114, '9%', 158, 4, 0, .95, 's'), ('a', 'r', -116, '31%', 152, 0, 0, .95, 'm'), ('b', 'l', -108, '56%', 146, -4, 0, .95, 'm'), ('c', 'r', -96, '79%', 150, -8, 0, .95, 's'),
              ('a', 'L', 26, '30%', 196, 8, 1, .8, 'x'), ('b', 'R', 30, '55%', 190, 0, 1, .8, 'x')),
    'gate_4': (('a', 'L', 78, '-16px', 158, 6, 0, 1, 's'), ('c', 'c', -44, '30px', 108, -12, 1, .8, 'm')),
    'gallery': (('leaf-1', 'c', 44, '62px', 64, 4, 0, .8, 'm'), ('a', 'l', 14, '56%', 196, 6, 0, 1, 'm'), ('b', 'r', -110, '34%', 146, 0, 1, .95, 'm'), ('d', 'l', -142, '30%', 150, 0, 0, .9, 'm'),
                ('c', 'R', 24, '64%', 196, 10, 1, .8, 'x')),
    'gate_5': (('d', 'R', 84, '-34px', 158, 6, 0, 1, 's'), ('leaf-2', 'c', 96, '56px', 60, 14, 0, .8, 'm')),
    'install': (('c', 'l', 210, '64%', 190, -6, 0, 1, 'm'), ('b', 'l', -64, '78%', 150, 0, 0, .9, 'm'), ('a', 'r', -114, '20%', 150, 4, 0, .95, 's'), ('d', 'L', 20, '12%', 188, -8, 0, .8, 'x')),
    'appendix': (('d', 'R', 34, '-6px', 160, 0, 0, .9, 'm'), ('d', 'R', -10, '-70px', 150, 0, 0, .9, 'p'), ('a', 'c', -110, '34%', 140, -8, 0, .75, 'm'), ('leaf-1', 'r', 210, '70%', 62, 10, 0, .8, 'm'), ('b', 'l', -118, '56%', 150, 6, 0, .9, 'm')),
}
def grove(name):
    out = ''
    for i, (kind, side, inset, top, width, turn, mirrored, ink, size) in enumerate(GROVE[name]):
        x, y, w, h, (fx, fy) = SPRIGS[kind]
        cx, cy, lean = x + w / 2, y + h / 2, math.radians(turn)
        dx, dy = (cx - fx if mirrored else fx - cx), fy - cy
        root = (cx + dx * math.cos(lean) - dy * math.sin(lean) - x) / w, (cy + dx * math.sin(lean) + dy * math.cos(lean) - y) / h
        edge = f'min({inset}px,7vw)' if inset > 0 else f'{inset}px'
        place = {'L': f'left:{edge}', 'R': f'right:{edge}', 'c': f'left:calc(50% + {inset}px)',
                 'l': f'left:calc(50% - var(--wrap) + {inset}px)', 'r': f'right:calc(50% - var(--wrap) + {inset}px)'}[side].replace('+ -', '- ')
        pose = f'rotate({turn} {_num(cx)} {_num(cy)})' * bool(turn) + f'matrix(-1 0 0 1 {_num(2 * cx)} 0)' * bool(mirrored)
        out += (f'<span class="bamboo-sprig" data-size="{size}" style="{place};top:{top};--w:{width}px;--ink:{_num(ink, 2)};--i:{i};--root:{root[0]:.0%} {root[1]:.0%}">'
                f'<svg viewBox="{x} {y} {w} {h}"><use href="#sprig-{kind}"{f""" transform="{pose}" """.rstrip() if pose else ""}/></svg></span>')
    return f'<div class="bamboo{" bamboo--gate" if name.startswith("gate") else ""}" aria-hidden="true">{out}</div>'
craft_boundary_svg=inline_svg('docs/assets/craft-boundary.svg')
craft_layer_visuals = (
    '<span class="cl-swatches"><i style="background:#F8F7F4"></i><i style="background:#E6CFA1"></i><i style="background:#1B1A18"></i><i style="background:#0F0E0D"></i><i style="background:#AC4B2B"></i></span>',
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

# The language switch happens in place. Each page carries the other language's words in a <template>, one entry for every
# element that reads differently: [slot, words, …], where a number is the n-th written text node and a name is an attribute.
# Both pages mark those elements with the same data-i, in document order.
TOKEN = re.compile(r'<(script|style|noscript)\b.*?</\1>|<!--.*?-->|<[^>]+>|[^<]+', re.S)
VOID = set('area base br col embed hr img input link meta source track wbr'.split())
def pair_languages(pages):
    a, b = ([m[0] for m in TOKEN.finditer(pages[lang])] for lang in ('en', 'zh'))
    assert ''.join(a) == pages['en'] and ''.join(b) == pages['zh'] and len(a) == len(b)
    words, texts, open_tags = {}, {}, []
    def note(at, slot, x, y):
        if x != y: words.setdefault(at, ([], []))[0].extend((slot, html.unescape(x))); words[at][1].extend((slot, html.unescape(y)))
    for n, (x, y) in enumerate(zip(a, b)):
        if x.startswith('</'):
            assert x == y; open_tags.pop()
        elif x.startswith('<'):
            tag = re.match(r'<[\w!-]+', x)[0][1:].lower()
            assert y.lower().startswith('<' + tag)
            if tag in ('script', 'style', 'noscript') or tag.startswith('!'): continue
            # <html lang>, the font preload and the family terms (categories and colors) have their own handling.
            if not (tag == 'html' or 'rel="preload"' in x or 'class="style-pills"' in x):
                for (name, v), (other, w) in zip(*(re.findall(r'([\w:-]+)="([^"]*)"', t) for t in (x, y)), strict=True):
                    assert name == other
                    if name not in ('data-c', 'data-f'): note(n, name, v, w)
            if tag not in VOID and not x.endswith('/>'): open_tags.append(n)
        elif x.strip():
            at = open_tags[-1]
            texts[at] = texts.get(at, -1) + 1
            if 'class="style-meta"' not in a[at]: note(at, texts[at], x, y)
    for k, at in enumerate(sorted(words)):
        for page in (a, b): page[at] = re.sub(r'\s*/?>$', lambda m: f' data-i="{k}"{m[0]}', page[at])
    def terms(name, own, other):
        pairs = {fmt(copy[own][name][key]): fmt(copy[other][name][key]) for key in copy[own][name]}
        assert len(set(pairs.values())) == len(pairs) == len(copy[own][name]), name
        return pairs
    for page, own, other, side in ((a, 'en', 'zh', 1), (b, 'zh', 'en', 0)):
        pack = {'lang': copy[other]['lang'], 'here': copy[own]['filename'], 'page': copy[other]['filename'],
                'words': [words[at][side] for at in sorted(words)], 'c': terms('categories', own, other), 'f': terms('colors', own, other)}
        body = html.escape(json.dumps(pack, ensure_ascii=False, separators=(',', ':')), quote=False)
        yield own, ''.join(page).replace('</body>', f'<template id="other-language">{body}</template>\n</body>')
    print(f'Paired {len(words)} bilingual elements')

pages = {}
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
    data['loupe_svg']=LOUPE_SVG
    data.update({'bamboo_ink': BAMBOO_INK, **{'bamboo_' + name: grove(name) for name in GROVE}})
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
    links.append(f'<a href="assets/store-dark-oled-large.png">{esc(strings["editions"][-1]["name"])}</a>')
    data['static_links_html'] = '\n'.join(links)
    data['editions_grid_html'] = (
        '<ol class="edition-grid">'
        + ''.join(
            f'<li class="edition-card" data-edition="{esc(item["id"])}">'
            f'<div class="ed-head"><span class="ed-swatch ed-swatch--{esc(item["id"])}" aria-hidden="true"></span>'
            f'<span class="ed-tag">{esc(fmt(item["badge"]))}</span></div>'
            f'<strong class="ed-name">{esc(fmt(item["name"]))}</strong>'
            f'<p class="ed-note">{esc(fmt(item["note"]))}</p>'
            f'<div class="ed-meta"><code>{esc(item["hex"])}</code><span>{esc(fmt(item["terminal"]))}</span></div>'
            f'</li>'
            for item in strings['editions']
        )
        + '</ol>'
    )
    data['oled_specs_html'] = ''.join(
        f'<div><dt>{esc(fmt(label))}</dt><dd>{esc(fmt(value))}</dd></div>'
        for label, value in strings['oled_specs']
    )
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
        f'<button type="button" class="loupe-toggle style-index-loupe" data-loupe-toggle data-label-on="{data["loupe_enable"]}" data-label-off="{data["loupe_disable"]}" aria-pressed="false" aria-controls="loupe" aria-label="{data["loupe_enable"]}" title="{data["loupe_enable"]}">'
        f'{LOUPE_SVG}</button>'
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
    pages[lang] = out
for lang, out in pair_languages(pages):
    (SITE_ROOT / 'docs' / copy[lang]['filename']).write_text(out, encoding='utf-8', newline='\n')
print(f'Built both languages: {len(copy["en"]["scenes"])} paired scenes, {len(style_groups)} icon families and {len(catalogue)} file patterns')
