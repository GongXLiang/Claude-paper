"""Refresh a small, dated snapshot of Orca's public install statistics and GitHub stars."""
from datetime import datetime, timezone, timedelta
from pathlib import Path
import json, os, urllib.request

ROOT = Path(__file__).resolve().parents[1]
SOURCE = 'https://onorca.dev/plugins/stats.json'
PLUGIN = 'gongxliang.claude-paper'
GITHUB_REPO = 'https://api.github.com/repos/GongXLiang/Claude-paper'
MAX_BYTES = 2 * 1024 * 1024

def snapshot(data, now=None):
    now = now or datetime.now(timezone.utc)
    if data.get('schemaVersion') != 1:
        raise ValueError('Unsupported official statistics schema')
    stamp = data['generatedAt']
    date = datetime.fromisoformat(stamp.replace('Z', '+00:00'))
    count = data['plugins'][PLUGIN]['installs']
    if date.tzinfo is None or date > now + timedelta(days=1) or type(count) is not int or count < 0:
        raise ValueError('Invalid official statistics')
    return dict(schemaVersion=1, plugin=PLUGIN, installs=count, generatedAt=stamp, source=SOURCE)

def star_count(data):
    count = data['stargazers_count']
    if type(count) is not int or count < 0:
        raise ValueError('Invalid GitHub star count')
    return count

def fetch_json(url, headers):
    request = urllib.request.Request(url, headers=headers)
    with urllib.request.urlopen(request, timeout=30) as response:
        raw = response.read(MAX_BYTES + 1)
    if len(raw) > MAX_BYTES:
        raise ValueError(f'Response from {url} exceeds size limit')
    return json.loads(raw)

def fetch_github_stars(token=None):
    headers = {'User-Agent': 'Claude-Paper-stats/1.0', 'Accept': 'application/vnd.github+json'}
    if token:
        headers['Authorization'] = f'Bearer {token}'
    return star_count(fetch_json(GITHUB_REPO, headers))

def main():
    path = ROOT / 'docs/install-stats.json'
    previous = json.loads(path.read_text(encoding='utf-8')) if path.exists() else None
    prev_stars = previous.get('githubStars') if previous else None
    if type(prev_stars) is not int or prev_stars < 0:
        prev_stars = None

    installs_data = None
    try:
        candidate = snapshot(fetch_json(SOURCE, {'User-Agent': 'Claude-Paper-stats/1.0'}))
        if previous:
            old = datetime.fromisoformat(previous['generatedAt'].replace('Z', '+00:00'))
            new = datetime.fromisoformat(candidate['generatedAt'].replace('Z', '+00:00'))
            if new < old:
                raise ValueError('Ignoring an older upstream snapshot')
        installs_data = candidate
    except Exception as error:
        if previous is None:
            raise
        print(f'::warning::Install statistics refresh failed; keeping dated snapshot: {error}')

    stars = prev_stars
    try:
        token = os.environ.get('GITHUB_TOKEN') or os.environ.get('GH_TOKEN')
        stars = fetch_github_stars(token)
    except Exception as error:
        print(f'::warning::GitHub stars refresh failed; keeping previous snapshot: {error}')

    base = installs_data if installs_data is not None else previous
    installs_changed = previous is None or (installs_data is not None and previous.get('installs') != installs_data['installs'])
    stars_changed = stars is not None and stars != prev_stars
    if previous is not None and not installs_changed and not stars_changed:
        star_note = f", {stars} GitHub stars" if stars is not None else ''
        print(f"Install count unchanged at {previous['installs']}{star_note}; keeping published snapshot.")
        return

    data = dict(
        schemaVersion=1,
        plugin=PLUGIN,
        installs=base['installs'],
        generatedAt=installs_data['generatedAt'] if installs_changed else previous['generatedAt'],
        source=SOURCE,
    )
    if stars is not None:
        data['githubStars'] = stars
    temporary = path.with_suffix('.json.tmp')
    temporary.write_text(json.dumps(data, indent=2) + '\n', encoding='utf-8', newline='\n')
    temporary.replace(path)
    star_note = f", {stars} GitHub stars" if stars is not None else ''
    print(f"{data['installs']} community installs{star_note}; statistics generated {data['generatedAt']}")

if __name__ == '__main__':
    main()
