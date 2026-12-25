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
assert stats.star_count({'stargazers_count': 11}) == 11
for count in (-1, True, '31', 2.5):
    bad=json.loads(json.dumps(valid));bad['plugins'][stats.PLUGIN]['installs']=count
    try:stats.snapshot(bad,now)
    except ValueError:pass
    else:raise AssertionError(f'accepted bad count {count!r}')
    try:stats.star_count({'stargazers_count': count})
    except ValueError:pass
    else:raise AssertionError(f'accepted bad star count {count!r}')
for stamp in ('bad-date','2026-11-15T00:00:00Z','2026-11-10T00:00:00'):
    bad=json.loads(json.dumps(valid));bad['generatedAt']=stamp
    try:stats.snapshot(bad,now)
    except ValueError:pass
    else:raise AssertionError('accepted invalid date')
with tempfile.TemporaryDirectory() as temp, patch.object(stats, 'ROOT', Path(temp)):
    path = Path(temp) / 'docs/install-stats.json'
    path.parent.mkdir()
    upstream = {**valid, 'generatedAt': '2020-01-02T00:00:00Z'}
    previous = {**stats.snapshot(upstream), 'generatedAt': '2020-01-01T00:00:00Z', 'githubStars': 9}
    published = json.dumps(previous).encode()
    path.write_bytes(published)

    def fake_urlopen(req, timeout=30):
        if req.full_url == stats.GITHUB_REPO:
            return BytesIO(json.dumps({'stargazers_count': current_stars}).encode())
        return BytesIO(json.dumps(upstream).encode())

    # Neither installs nor stars changed -> file untouched.
    current_stars = 9
    upstream['plugins'] = {stats.PLUGIN: {'installs': 31}}
    with patch.object(stats.urllib.request, 'urlopen', side_effect=fake_urlopen):
        stats.main()
    assert path.read_bytes() == published, 'Timestamp-only refresh rewrote published snapshot'

    # Only stars changed -> update githubStars, preserve installs and generatedAt.
    current_stars = 11
    with patch.object(stats.urllib.request, 'urlopen', side_effect=fake_urlopen):
        stats.main()
    updated = json.loads(path.read_bytes())
    assert updated == {**previous, 'githubStars': 11}, f'Unexpected star-only update: {updated}'

    # Only installs changed -> update installs and generatedAt, preserve githubStars.
    upstream['plugins'] = {stats.PLUGIN: {'installs': 32}}
    with patch.object(stats.urllib.request, 'urlopen', side_effect=fake_urlopen):
        stats.main()
    updated = json.loads(path.read_bytes())
    assert updated == {**stats.snapshot(upstream), 'githubStars': 11}, f'New install count was not saved: {updated}'

    # GitHub API failure during install refresh -> keep previous githubStars.
    upstream['plugins'] = {stats.PLUGIN: {'installs': 33}}
    upstream['generatedAt'] = '2020-01-03T00:00:00Z'
    def fail_github(req, timeout=30):
        if req.full_url == stats.GITHUB_REPO:
            raise OSError('rate limited')
        return BytesIO(json.dumps(upstream).encode())
    with patch.object(stats.urllib.request, 'urlopen', side_effect=fail_github):
        stats.main()
    updated = json.loads(path.read_bytes())
    assert updated == {**stats.snapshot(upstream), 'githubStars': 11}, f'Lost previous githubStars on API failure: {updated}'

    # Orca API failure during star refresh -> keep previous installs and generatedAt.
    current_stars = 12
    def fail_orca(req, timeout=30):
        if req.full_url == stats.SOURCE:
            raise OSError('upstream unavailable')
        return BytesIO(json.dumps({'stargazers_count': current_stars}).encode())
    with patch.object(stats.urllib.request, 'urlopen', side_effect=fail_orca):
        stats.main()
    updated = json.loads(path.read_bytes())
    assert updated == {**stats.snapshot(upstream), 'githubStars': 12}, f'Failed star-only refresh when Orca failed: {updated}'
print('Passed: statistics validation and snapshot updates.')
