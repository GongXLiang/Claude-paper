# Claude Paper showcase

GitHub Pages serves `site:/docs`. The plugin sources inherited from the initial snapshot are archival. Edit the plugin on [main](https://github.com/GongXLiang/Claude-paper/tree/main). Builds and checks use that separate checkout.

From the site worktree in PowerShell, use a sibling plugin checkout or set its absolute path:

```powershell
$env:PLUGIN_ROOT = (Resolve-Path ../Claude-paper).Path
$env:SITE_ROOT = "$PWD"
python scripts/preview.py
```

Open http://127.0.0.1:8767/ or /zh-CN.html. The preview maps /fonts/ and /icons/ to the plugin for [media templates](docs/MEDIA.md). Stop with Ctrl+C. Export store images with `python scripts/export-store.py` (Pillow 12.2.0).

CI and the scheduled main workflow read the full plugin commit ID from `plugin.sha`. To reproduce that revision locally use `git worktree add --detach ../Claude-paper-input (Get-Content plugin.sha)` and set PLUGIN_ROOT to that directory. To update it, pin a reachable, reviewed plugin commit, run the following and commit the regenerated site together with the pin:

```powershell
python scripts/build-gallery.py
python scripts/build-site.py
# When changing text or fonts, refresh subsets with fontTools and Brotli
python "$env:PLUGIN_ROOT/scripts/build-fonts.py" --site-only
node scripts/check-site.mjs
node --check docs/app.js
python -B scripts/check-stats.py
```

See [plugin development](https://github.com/GongXLiang/Claude-paper/blob/main/DEVELOPMENT.md) and [vendor licensing](docs/vendor/NOTICE.txt).
