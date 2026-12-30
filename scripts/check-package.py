"""Offline checks for the plugin and its store assets."""
import json
import re
import struct
import zlib
from pathlib import Path
from urllib.parse import unquote, urlsplit

root = Path(__file__).resolve().parents[1]
manifest = json.loads((root / "orca-plugin.json").read_text(encoding="utf8"))
assert not manifest.get("source", {}).get("path")
assert manifest["execution"] == "data" and not manifest.get("main") and not manifest.get("capabilities")
assert manifest["homepage"].startswith("https://")
names = "cover store-paper-light store-paper-dark agents-light store-code-diff-dark store-dark-oled icons".split()
paths = [f"docs/assets/{name}.webp" for name in names]
items = [manifest["cover"], *manifest["screenshots"]]
assert [item["path"] for item in items] == paths
assert all(item["alt"].strip() for item in items)
assert all(item["caption"].strip() for item in items[1:])
icon = manifest["icon"]
assert icon == "docs/assets/icon.png"
expected = {icon, *paths}
actual = {p.relative_to(root).as_posix() for p in (root / "docs").rglob("*") if not p.is_dir() or p.is_symlink()}
assert actual == expected, actual ^ expected
assert all(not (root / p).is_symlink() for p in expected)

png = (root / icon).read_bytes()
assert len(png) <= 256 * 1024 and png.startswith(b"\x89PNG\r\n\x1a\n")
assert struct.unpack_from(">II", png, 16) == (256, 256)
at, chunks = 8, []
while at < len(png):
    size, kind = struct.unpack_from(">I4s", png, at)
    end = at + 8 + size
    assert zlib.crc32(png[at+4:end]) == struct.unpack_from(">I", png, end)[0]
    chunks.append(kind)
    at = end + 4
assert re.fullmatch(b"IHDR(?:IDAT)+IEND", b"".join(chunks))

total = 0
for index, path in enumerate(paths):
    data = (root / path).read_bytes()
    assert len(data) <= (1536 if index else 1024) * 1024, path
    if index:
        total += len(data)
    # One lossy keyframe only. Reject VP8X, animation and metadata chunks.
    riff, length, form, chunk, size = struct.unpack_from("<4sI4s4sI", data)
    assert (riff, form, chunk) == (b"RIFF", b"WEBP", b"VP8 "), path
    assert len(data) == length + 8 == 20 + size + size % 2 and size > 10, path
    assert not data[20] & 1 and data[23:26] == b"\x9d\x01\x2a", path
    assert struct.unpack_from("<HH", data, 26) == (1600, 1000), path
assert total <= 8 * 1024**2

for page in [root / "README.md", root / "README.zh-CN.md", root / "examples/README.md", root / "examples/README.zh-CN.md"]:
    for link in re.findall(r"""(?:\]\(|(?:src|href)=["'])([^"')\s]+)""", page.read_text(encoding="utf8")):
        url = urlsplit(link)
        if not url.scheme and url.path:
            target = (page.parent / unquote(url.path)).resolve()
            assert target.is_relative_to(root) and target.exists(), (page, link)

files = []
for entry in root.iterdir():
    if entry.name != ".git":
        if entry.is_dir():
            files.extend(p for p in entry.rglob("*") if p.is_file())
        else:
            files.append(entry)
size = sum(p.stat().st_size for p in files)
assert size < 9 * 1024**2, f"Plugin must stay under 9 MiB: {size} bytes"
print(f"Passed: store assets, README links, {len(files)} files, {size} bytes.")
