"""Use the font builder from the selected plugin, with this site as output."""
import os
from pathlib import Path
import runpy

site = Path(__file__).resolve().parents[1]
plugin = Path(os.environ["PLUGIN_ROOT"]).resolve()
if plugin == site:
    raise SystemExit("Select the separate plugin worktree.")
os.environ["SITE_ROOT"] = str(site)
runpy.run_path(str(plugin / "scripts/build-fonts.py"), run_name="__main__")
