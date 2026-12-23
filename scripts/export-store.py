"""Export full-resolution store WebPs with Pillow 12.2.0."""
import json
import os
from pathlib import Path
from PIL import Image

site = Path(__file__).resolve().parents[1]
plugin = Path(os.environ["PLUGIN_ROOT"]).resolve()
manifest = json.loads((plugin / "orca-plugin.json").read_text(encoding="utf8"))
for item in [manifest["cover"], *manifest["screenshots"]]:
    path = Path(item["path"])
    assert path.parent == Path("docs/assets") and path.suffix == ".webp"
    with Image.open((site / path).with_suffix(".png")) as image:
        assert image.size == (1600, 1000) and image.n_frames == 1
        image.info.clear()
        image.save(plugin / path, quality=85, method=4)
