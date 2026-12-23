"""Rebuild and serve the showcase and its media templates on loopback."""
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
import os
from pathlib import Path
import subprocess
import sys
from urllib.parse import unquote, urlsplit

site = Path(__file__).resolve().parents[1]
plugin = Path(os.environ.get("PLUGIN_ROOT", site.parent / "Claude-paper")).resolve()
if plugin == site or not (plugin / "orca-plugin.json").is_file():
    sys.exit("Set PLUGIN_ROOT to the separate plugin checkout.")
os.environ["PLUGIN_ROOT"] = str(plugin)
for script in ("build-gallery.py", "build-site.py"):
    subprocess.run([sys.executable, "-B", site / "scripts" / script], check=True)
subprocess.run(["node", "scripts/check-site.mjs"], cwd=site, check=True)


class Preview(SimpleHTTPRequestHandler):
    def translate_path(self, path):
        route = unquote(urlsplit(path).path).lstrip("/")
        prefix = route.split("/")[0]
        if prefix in ("icons", "fonts"):
            base = plugin / prefix
        elif prefix in ("docs", "scripts"):
            base = site / prefix
        else:
            base = site / "docs"
            route = "docs/" + route
        target = (base / route.partition("/")[2]).resolve()
        return str(target if target.is_relative_to(base) else site / "404.invalid")


with ThreadingHTTPServer(("127.0.0.1", 8767), Preview) as server:
    print("Preview http://127.0.0.1:8767/  (Ctrl+C to stop)", flush=True)
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        pass
