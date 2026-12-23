"""Check companion colors, fonts and installer."""
from pathlib import Path
import json, plistlib, tempfile, subprocess
ROOT=Path(__file__).resolve().parents[1]

for mode in ('light','dark'):
    theme=plistlib.loads((ROOT/f'extras/codex/claude-paper-{mode}.tmTheme').read_bytes())
    app=json.loads((ROOT/f'themes/{mode}.json').read_text(encoding='utf-8'))
    assert theme['settings'][0]['settings']['background']==app['tokens']['--editor-surface']
    for original, exported in zip(app['tokenColors'],theme['settings'][1:]):
        assert exported['settings']==original['settings']
manifest=json.loads((ROOT/'orca-plugin.json').read_text(encoding='utf-8'))
fonts=manifest['contributes']['fonts']
assert 1<=len(fonts)<=8
all_faces=[face for font in fonts for face in font['faces']]
for font in fonts:
    assert 1<=len(font['faces'])<=8
assert sum((ROOT/f['path']).stat().st_size for f in all_faces)<8*1024*1024
for face in all_faces:
    data=(ROOT/face['path']).read_bytes();assert data[:4]==b'wOF2' and len(data)<2*1024*1024
for license_name in ('OFL.txt', 'OFL-LXGWWenKai.txt', 'OFL-MapleMono.txt'):
    assert 'SIL OPEN FONT LICENSE' in (ROOT/'fonts'/license_name).read_text(encoding='utf-8')
with tempfile.TemporaryDirectory(prefix='claude-paper-installer-') as temp:
    destination=Path(temp)/'themes'
    base=['node',str(ROOT/'scripts/install-codex.mjs'),'--destination',str(destination)]
    subprocess.run(base+['--dry-run'],check=True,capture_output=True);assert not destination.exists()
    subprocess.run(base,check=True,capture_output=True)
    subprocess.run(base,check=True,capture_output=True)
    assert not (Path(temp)/'config.toml').exists()
    path=destination/'claude-paper-light.tmTheme';path.write_text('user custom content')
    assert subprocess.run(base,capture_output=True).returncode!=0
    assert path.read_text()=='user custom content'
print('Passed: companion palette parity, font signatures/license, installer dry-run/idempotence/conflict preservation.')
