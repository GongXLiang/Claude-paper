"""Check companion colors and scopes, fonts and installer."""
from itertools import zip_longest
from pathlib import Path
import hashlib, json, plistlib, shutil, subprocess, tempfile
ROOT=Path(__file__).resolve().parents[1]

for mode in ('light','dark'):
    theme=plistlib.loads((ROOT/f'extras/codex/claude-paper-{mode}.tmTheme').read_bytes())
    app=json.loads((ROOT/f'themes/{mode}.json').read_text(encoding='utf-8'))
    assert theme['settings'][0]['settings']['background']==app['tokens']['--editor-surface']
    # Every app rule in order, scopes included, then the two diff colors. A changed scope alone also counts as stale.
    expected=[(', '.join(rule['scope']),rule['settings']) for rule in app['tokenColors']]
    expected+=[(scope,{'foreground':app['tokens'][token]}) for scope,token in (('markup.inserted','--diff-added'),('markup.deleted','--diff-removed'))]
    exported=[(rule['scope'],rule['settings']) for rule in theme['settings'][1:]]
    for wanted,found in zip_longest(expected,exported):
        assert wanted==found,(mode,'run scripts/build-codex.py; expected',wanted,'found',found)
manifest=json.loads((ROOT/'orca-plugin.json').read_text(encoding='utf-8'))
fonts=manifest['contributes']['fonts']
assert 1<=len(fonts)<=8
for font in fonts:
    assert 1<=len(font['faces'])<=8
# Like Orca, count a file once even when it serves both the upright and the italic face.
font_paths={face['path'] for font in fonts for face in font['faces']}
assert sum((ROOT/path).stat().st_size for path in font_paths)<8*1024*1024
for path in font_paths:
    data=(ROOT/path).read_bytes();assert data[:4]==b'wOF2' and len(data)<2*1024*1024
for license_name in ('OFL.txt', 'OFL-LXGWWenKai.txt', 'OFL-MapleMono.txt'):
    assert 'SIL OPEN FONT LICENSE' in (ROOT/'fonts'/license_name).read_text(encoding='utf-8')

def run(script,destination,*options):
    """Run the installer; failures must be readable messages, never stack traces."""
    result=subprocess.run(['node',str(script),'--destination',str(destination),*options],capture_output=True,text=True,encoding='utf-8')
    assert result.returncode in (0,1) and bool(result.stderr)==bool(result.returncode),result
    assert '\n    at ' not in result.stderr and 'Node.js v' not in result.stderr,result.stderr
    return result

script=ROOT/'scripts/install-codex.mjs'
light,dark=(f'claude-paper-{mode}.tmTheme' for mode in ('light','dark'))
today={name:(ROOT/'extras/codex'/name).read_bytes() for name in (light,dark)}
with tempfile.TemporaryDirectory(prefix='claude-paper-installer-') as temp:
    temp=Path(temp);destination=temp/'themes'
    contents=lambda:{path.name:path.read_bytes() for path in destination.iterdir()}
    assert run(script,destination,'--dry-run').returncode==0 and not destination.exists()
    for _ in range(2):
        assert run(script,destination).returncode==0 and contents()==today
    # Upgrade: the next release has different themes. Today's files, here one with CRLF line endings
    # and one beside an older backup, must be recognized, backed up and replaced.
    upgrade=temp/'next/scripts/install-codex.mjs';upgrade.parent.mkdir(parents=True);shutil.copyfile(script,upgrade)
    later={name:data.replace(b'Claude Paper',b'Claude Paper Next') for name,data in today.items()}
    (temp/'next/extras/codex').mkdir(parents=True)
    for name,data in later.items():(temp/'next/extras/codex'/name).write_bytes(data)
    crlf=today[light].replace(b'\n',b'\r\n')
    (destination/light).write_bytes(crlf);(destination/f'{dark}.bak').write_bytes(b'older backup')
    before=contents()
    preview=run(upgrade,destination,'--dry-run')
    assert preview.returncode==0,('List today\'s files under RELEASED in scripts/install-codex.mjs',{name:hashlib.sha256(data).hexdigest() for name,data in today.items()},preview.stderr)
    assert contents()==before
    assert run(upgrade,destination).returncode==0
    assert contents()=={**later,f'{light}.bak':crlf,f'{dark}.bak':b'older backup',f'{dark}.2.bak':today[dark]}
    # Unknown content is refused by name, and the replaceable file beside it stays untouched too.
    (destination/light).write_bytes(b'user custom content');(destination/dark).write_bytes(today[dark])
    before=contents()
    refused=run(upgrade,destination)
    assert refused.returncode==1 and str(destination/light) in refused.stderr and str(destination/dark) not in refused.stderr,refused
    assert contents()==before
    assert run(script,destination,'--unknown-option').returncode==1 and contents()==before
    (temp/'folders'/light).mkdir(parents=True)
    assert run(script,temp/'folders').returncode==1 and not (temp/'folders'/dark).exists()
    assert not list(temp.rglob('config.toml'))
print('Passed: companion palette and scope parity, font signatures/licenses, installer dry run, idempotence, upgrade with backups and refusal of unknown files.')
