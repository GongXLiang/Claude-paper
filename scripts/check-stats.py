"""Test upstream statistics offline."""
from pathlib import Path
from datetime import datetime, timezone
from io import BytesIO
from unittest.mock import patch
import importlib.util, json, tempfile

ROOT=Path(__file__).resolve().parents[1]
spec=importlib.util.spec_from_file_location('stats', ROOT/'scripts/refresh-stats.py')
stats=importlib.util.module_from_spec(spec);spec.loader.exec_module(stats)
valid={'schemaVersion':1,'generatedAt':'2026-11-10T03:00:00Z','plugins':{stats.PLUGIN:{'installs':31}}}
now=datetime(2026,11,10,4,tzinfo=timezone.utc)
assert stats.snapshot(valid,now)['installs']==31
for count in (-1, True, '31', 2.5):
    bad=json.loads(json.dumps(valid));bad['plugins'][stats.PLUGIN]['installs']=count
    try:stats.snapshot(bad,now)
    except ValueError:pass
    else:raise AssertionError(f'accepted bad count {count!r}')
for stamp in ('bad-date','2026-11-15T00:00:00Z','2026-11-10T00:00:00'):
    bad=json.loads(json.dumps(valid));bad['generatedAt']=stamp
    try:stats.snapshot(bad,now)
    except ValueError:pass
    else:raise AssertionError('accepted invalid date')
with tempfile.TemporaryDirectory() as temp, patch.object(stats, 'ROOT', Path(temp)):
    path = Path(temp) / 'docs/install-stats.json'
    path.parent.mkdir()
    upstream = {**valid, 'generatedAt': '2020-01-02T00:00:00Z'}
    previous = {**stats.snapshot(upstream), 'generatedAt': '2020-01-01T00:00:00Z'}
    published = json.dumps(previous).encode()
    path.write_bytes(published)
    for count in (31, 32):
        upstream['plugins'] = {stats.PLUGIN: {'installs': count}}
        with patch.object(stats.urllib.request, 'urlopen', return_value=BytesIO(json.dumps(upstream).encode())):
            stats.main()
        if count == 31:
            assert path.read_bytes() == published, 'Timestamp-only refresh rewrote published snapshot'
        else:
            assert json.loads(path.read_bytes()) == stats.snapshot(upstream), 'New count was not saved'
print('Passed: statistics validation and snapshot updates.')
