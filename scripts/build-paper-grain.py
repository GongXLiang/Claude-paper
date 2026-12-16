"""Generate the optional paper-grain variants: seamless 960x960 tiles + *-paper.json themes.

Maintenance-only; the stdlib checks never run it.
    python -X utf8 build-paper-grain.py               # tiles (needs numpy) + variant JSON
    python -X utf8 build-paper-grain.py --themes-only # stdlib only: refresh variant JSON
    python -X utf8 build-paper-grain.py --out-dir DIR # tiles only, e.g. for previews
Run --themes-only after every edit of themes/light.json or themes/dark.json so
themes/*-paper.json mirror the base themes with tiled backgrounds.
Pillow, when installed, only cross-checks that the written PNG decodes back.

Every component is periodic on the 960 x 960 torus, so the tiles repeat without
seams by construction:
  * light: ~4 px laid ribs, horizontal pulp, chain lines and pale-gold bamboo strokes;
  * dark: silky sumi-washi cotton fibres and antique champagne-gold bamboo strokes;
All values stay inside clean stepped 8-bit RGB ramps and the writer emits only
IHDR/IDAT/IEND (no interlace, no text/time/colour metadata).
"""
from pathlib import Path
import argparse, json, struct, zlib

try:
    import numpy as np
except ImportError:  # --themes-only needs only the standard library
    np = None

N = 960
VARIANTS = {'light': 1.0, 'dark': 1.0}  # Full tile weight for Chat's 20% window (pair with 0.75-0.80 slider)
VARIANT_TOKEN_OVERRIDES = {
    'light': {},
    'dark': {},
}


def find_root():
    here = Path(__file__).resolve()
    for parent in here.parents:
        if (parent / 'orca-plugin.json').is_file() and (parent / 'scripts' / 'check-theme.py').is_file():
            return parent
    raise SystemExit('Run inside the Claude Paper repository')


def hexrgb(value):
    return tuple(int(value[i:i + 2], 16) for i in (1, 3, 5))


def smoothstep(e0, e1, x):
    t = np.clip((x - e0) / (e1 - e0), 0, 1)
    return t * t * (3 - 2 * t)


def spectral_size(rng, size, k_lo, k_hi, slope=0.0, aniso_x=1.0):
    """Zero-mean, unit-std periodic noise with optional horizontal stretching (aniso_x > 1)."""
    spectrum = np.fft.rfft2(rng.standard_normal((size, size)))
    ky = np.fft.fftfreq(size, d=1 / size)[:, None]
    kx = np.fft.rfftfreq(size, d=1 / size)[None, :]
    k = np.hypot(kx * aniso_x, ky)
    k[0, 0] = 1
    gain = k ** (-slope / 2) * smoothstep(k_lo * 0.6, k_lo, k) * (1 - smoothstep(k_hi, k_hi * 1.5, k))
    gain[0, 0] = 0
    out = np.fft.irfft2(spectrum * gain, s=(size, size))
    return (out - out.mean()) / out.std()


def fibres(rng, count, median_len, len_sigma, width, wander, light_share, light_amp, dark_amp, size=N):
    """Signed fibre field: light strands > 0, dark strands < 0, peak ~= chosen amplitude."""
    step = 0.5
    lengths = np.clip(rng.lognormal(np.log(median_len), len_sigma, count), median_len * 0.35, median_len * 3.5)
    steps = int(np.ceil(lengths.max() / step)) + 1
    x0, y0 = rng.uniform(0, size, count), rng.uniform(0, size, count)
    theta = rng.uniform(0, 2 * np.pi, count)
    # Smooth random curvature: integrate low-passed angular noise along each fibre.
    turn = rng.standard_normal((count, steps)) * wander
    kernel = np.hanning(15)
    kernel /= kernel.sum()
    turn = np.apply_along_axis(lambda r: np.convolve(r, kernel, mode='same'), 1, turn)
    angle = theta[:, None] + np.cumsum(turn, axis=1)
    xs = x0[:, None] + np.cumsum(np.cos(angle) * step, axis=1)
    ys = y0[:, None] + np.cumsum(np.sin(angle) * step, axis=1)
    t = np.arange(steps)[None, :] * step
    inside = t < lengths[:, None]
    # Taper both ends and let each fibre sink in and out of the sheet.
    u = np.clip(t / lengths[:, None], 0, 1)
    taper = np.sin(np.pi * u) ** 0.6
    phase = rng.uniform(0, 2 * np.pi, count)[:, None]
    sink = 0.65 + 0.35 * np.sin(phase + t / rng.uniform(9, 30, count)[:, None])
    is_light = rng.random(count) < light_share
    amp = np.where(is_light, rng.uniform(*light_amp, count), -rng.uniform(*dark_amp, count))
    weight = (amp[:, None] * taper * sink * inside)[inside]
    px, py = xs[inside], ys[inside]
    norm = step / (np.sqrt(2 * np.pi) * width)
    field = np.zeros((size, size))
    fx, fy = np.floor(px).astype(int), np.floor(py).astype(int)
    for dy in range(-2, 3):
        for dx in range(-2, 3):
            cx, cy = fx + dx, fy + dy
            d2 = (cx + 0.5 - px) ** 2 + (cy + 0.5 - py) ** 2
            np.add.at(field, (cy % size, cx % size), weight * norm * np.exp(-d2 / (2 * width * width)))
    return field


def tooth(rng, formation, density, amp, clumping, size=N):
    """Paper tooth: sparse peaks and pits of fine periodic noise, denser inside flocs."""
    fine = spectral_size(rng, size, 150, 320) * (1 + clumping * np.clip(formation, -1.5, 1.5))
    hi, lo = np.quantile(fine, 1 - density / 2), np.quantile(fine, density / 2)
    return np.where(fine > hi, amp, np.where(fine < lo, -amp, 0.0))


def laid_paper_field(rng, size=N):
    """Periodic horizontal laid-paper ribs (~4 px), stretched pulp and faint chain lines."""
    y = np.arange(size, dtype=float)[:, None]
    x = np.arange(size, dtype=float)[None, :]
    warp = 0.26 * spectral_size(rng, size, 2, 10, slope=1.2)
    phase = 2 * np.pi * (y / 4.0) + warp
    ribs = 0.78 * np.sin(phase) + 0.22 * np.sin(2 * phase + 0.35)
    rib_mod = 0.80 + 0.20 * np.clip(spectral_size(rng, size, 4, 36, aniso_x=3.5), -1.5, 1.5) * 0.45
    ribs = ribs * rib_mod
    pulp = 0.34 * spectral_size(rng, size, 28, 220, slope=0.4, aniso_x=3.2)
    chain = -0.18 * (np.cos(np.pi * x / 120.0) ** 32)
    breath = 0.08 * spectral_size(rng, size, 2, 8, slope=1.4)
    paper = 0.62 * ribs + pulp + chain + breath
    scale = (np.percentile(paper, 95) - np.percentile(paper, 5)) / 2.2
    return paper / max(scale, 1e-6), ribs


def _paint_stroke(mask, size, px, py, s, w_prof, ink_s, strength, edge_soft=0.70):
    """Anti-aliased wrapped signed-distance wash along sampled spine coordinates."""
    pad = int(np.ceil(w_prof.max())) + 3
    ix0, ix1 = int(np.floor(px.min())) - pad, int(np.ceil(px.max())) + pad + 1
    iy0, iy1 = int(np.floor(py.min())) - pad, int(np.ceil(py.max())) + pad + 1
    gx = np.arange(ix0, ix1, dtype=float)[None, :] + 0.5
    gy = np.arange(iy0, iy1, dtype=float)[:, None] + 0.5
    d2 = (gx[..., None] - px[None, None, :]) ** 2 + (gy[..., None] - py[None, None, :]) ** 2
    idx = np.argmin(d2, axis=2)
    dist = np.sqrt(np.take_along_axis(d2, idx[..., None], axis=2)[..., 0])
    w_near = np.maximum(w_prof[idx], 0.25)
    r = dist / w_near
    inside = (idx > 0) & (idx < len(s) - 1)
    ink_r = (1.0 - smoothstep(edge_soft, edge_soft + 0.34, r)) * (0.86 + 0.14 * np.cos(np.pi * np.clip(r, 0.0, 1.0)))
    alpha = strength * ink_s[idx] * ink_r * inside
    yw = (np.arange(iy0, iy1) % size)[:, None]
    xw = (np.arange(ix0, ix1) % size)[None, :]
    mask[yw, xw] = 1.0 - (1.0 - mask[yw, xw]) * (1.0 - np.clip(alpha, 0.0, 1.0) * 0.85)


def paint_leaf(mask, size, x0, y0, length, angle, curve, width, strength):
    """Calligraphic bamboo leaf stroke with natural curve, belly and needle tip."""
    n_pts = max(int(np.ceil(length * 1.6)), 64)
    s = np.linspace(0.0, 1.0, n_pts)
    theta = angle + curve * (s * s)
    ds = length / (n_pts - 1)
    px = np.empty(n_pts, float)
    py = np.empty(n_pts, float)
    px[0], py[0] = x0, y0
    px[1:] = x0 + np.cumsum(np.cos(theta[:-1]) * ds)
    py[1:] = y0 + np.cumsum(np.sin(theta[:-1]) * ds)
    w_prof = width * (np.sin(np.pi * (s ** 0.68)) ** 1.18) * (1.0 - 0.16 * s)
    ink_s = smoothstep(0.0, 0.08, s) * (1.0 - 0.52 * (s ** 1.35))
    _paint_stroke(mask, size, px, py, s, w_prof, ink_s, strength)


def paint_twig(mask, size, x0, y0, length, angle, curve, width=0.95, strength=0.42, nodes=(0.38, 0.72)):
    """Slender bamboo sprig stem with subtle nodal swellings."""
    n_pts = max(int(np.ceil(length * 1.4)), 48)
    s = np.linspace(0.0, 1.0, n_pts)
    theta = angle + curve * (s * s)
    ds = length / (n_pts - 1)
    px = np.empty(n_pts, float)
    py = np.empty(n_pts, float)
    px[0], py[0] = x0, y0
    px[1:] = x0 + np.cumsum(np.cos(theta[:-1]) * ds)
    py[1:] = y0 + np.cumsum(np.sin(theta[:-1]) * ds)
    w_prof = width * (1.05 - 0.35 * s)
    for sn in nodes:
        w_prof += 0.62 * width * np.exp(-((s - sn) / 0.025) ** 2)
    ink_s = smoothstep(0.0, 0.14, s) * (1.0 - smoothstep(0.76, 1.0, s)) * (0.90 + 0.10 * (1.0 - s))
    _paint_stroke(mask, size, px, py, s, w_prof, ink_s, strength, edge_soft=0.58)


def bamboo_layers(ribs, size=N):
    """Asymmetric ink-wash bamboo sprigs & floating leaves modulated by substrate texture."""
    primary = np.zeros((size, size), float)
    accent = np.zeros((size, size), float)

    # Cluster A (top-left): arched '个/介' 4-leaf spray + faint ghost shadow leaf
    paint_twig(primary, size, 128.0, 148.0, 86.0, 1.02, -0.38, width=1.0, strength=0.48, nodes=(0.44, 0.80))
    paint_leaf(primary, size, 154.0, 194.0, 112.0, 0.90, 0.30, 10.6, 0.74)
    paint_leaf(primary, size, 152.0, 196.0, 92.0, 1.54, -0.22, 9.0, 0.60)
    paint_leaf(accent, size, 158.0, 190.0, 74.0, 0.26, 0.22, 8.4, 0.62)
    paint_leaf(primary, size, 174.0, 222.0, 58.0, 2.08, -0.26, 7.2, 0.48)
    paint_leaf(accent, size, 142.0, 182.0, 66.0, -0.35, 0.20, 7.4, 0.36)

    # Cluster B (upper-right): airy ascending sprig tilted left
    paint_twig(primary, size, 668.0, 188.0, 78.0, -2.18, 0.32, width=0.92, strength=0.46, nodes=(0.48,))
    paint_leaf(primary, size, 636.0, 128.0, 90.0, -2.72, 0.24, 9.2, 0.68)
    paint_leaf(accent, size, 638.0, 126.0, 70.0, 2.48, -0.22, 7.8, 0.60)
    paint_leaf(primary, size, 634.0, 130.0, 54.0, -1.78, -0.18, 6.8, 0.45)

    # Cluster C (center, softer foreground/background contrast): quiet '人' pair
    paint_twig(primary, size, 418.0, 488.0, 72.0, 0.84, -0.26, width=0.90, strength=0.42, nodes=(0.50,))
    paint_leaf(primary, size, 444.0, 528.0, 94.0, 1.32, -0.28, 9.0, 0.62)
    paint_leaf(accent, size, 442.0, 530.0, 72.0, 0.40, 0.24, 7.8, 0.52)
    paint_leaf(primary, size, 428.0, 512.0, 62.0, 2.16, -0.18, 6.8, 0.38)

    # Cluster D (right open area): drooping left-leaning 3-leaf spray & bud
    paint_twig(primary, size, 848.0, 342.0, 84.0, 2.34, 0.34, width=0.96, strength=0.52, nodes=(0.42, 0.78))
    paint_leaf(primary, size, 810.0, 384.0, 102.0, 2.12, -0.28, 9.8, 0.76)
    paint_leaf(primary, size, 812.0, 382.0, 78.0, 2.84, 0.20, 8.2, 0.58)
    paint_leaf(accent, size, 806.0, 386.0, 58.0, 1.38, -0.22, 7.4, 0.60)
    paint_leaf(primary, size, 830.0, 360.0, 40.0, 1.72, 0.16, 5.4, 0.45)

    # Asymmetric drifting single leaves breaking any tiling grid rhythm
    paint_leaf(accent, size, 308.0, 846.0, 56.0, 0.38, 0.24, 7.0, 0.58)
    paint_leaf(primary, size, 882.0, 688.0, 52.0, 2.58, -0.24, 6.4, 0.48)
    paint_leaf(accent, size, 58.0, 564.0, 48.0, -0.52, 0.22, 6.2, 0.50)
    paint_leaf(primary, size, 536.0, 296.0, 44.0, 0.88, -0.20, 5.8, 0.40)

    absorb = np.clip(0.80 + 0.26 * ribs, 0.55, 1.15)
    return np.clip(primary * absorb, 0.0, 1.0), np.clip(accent * absorb, 0.0, 1.0)


def light_tile():
    """960x960 Warm Paper laid-rib texture with pale champagne-gold bamboo leaves."""
    rng = np.random.default_rng(20261217)
    paper, ribs = laid_paper_field(rng, N)
    primary_a, accent_a = bamboo_layers(ribs, N)
    primary_a = np.clip(primary_a * 1.28, 0.0, 0.92)
    accent_a = np.clip(accent_a * 1.28, 0.0, 0.88)
    t = (np.clip((paper + 1.2) / 2.4, 0.0, 1.0) ** 0.56)[..., None]
    low, high = hexrgb('#C6BFB0'), hexrgb('#FEFDFA')
    ink, acc = hexrgb('#A87618'), hexrgb('#C69532')
    rgb = (1.0 - t) * np.array(low, float) + t * np.array(high, float)
    rgb = rgb * (1.0 - primary_a[..., None]) + np.array(ink, float) * primary_a[..., None]
    rgb = rgb * (1.0 - accent_a[..., None]) + np.array(acc, float) * accent_a[..., None]
    return np.clip(np.rint(rgb / 2.0) * 2.0, 0, 255).astype(np.uint8)


def dark_tile():
    """960x960 warm sumi-washi cotton fibres + antique champagne-gold bamboo."""
    rng = np.random.default_rng(20261220)
    formation = spectral_size(rng, N, 10, 72, slope=1.2)
    field = 0.22 * formation
    field += tooth(rng, formation, density=0.030, amp=0.72, clumping=0.26, size=N)
    field += fibres(rng, count=560, median_len=88, len_sigma=0.46, width=0.72, wander=0.030,
                    light_share=0.88, light_amp=(1.65, 2.95), dark_amp=(0.55, 1.00), size=N)
    paper_norm = np.clip(field / 1.65, -1.2, 1.2)
    primary_a, accent_a = bamboo_layers(np.clip(paper_norm * 0.72, -1.0, 1.0), N)
    mod = np.clip(0.84 + 0.16 * paper_norm, 0.65, 1.10)
    primary_a = np.clip(primary_a * mod * 0.90, 0.0, 0.84)
    accent_a = np.clip(accent_a * mod * 0.90, 0.0, 0.80)
    t = np.clip((paper_norm + 1.2) / 2.4 - 0.24, 0.0, 1.0)[..., None]
    low, high = hexrgb('#0C0B09'), hexrgb('#4A443B')
    ink, acc = hexrgb('#CFA95B'), hexrgb('#E3C57E')
    rgb = (1.0 - t) * np.array(low, float) + t * np.array(high, float)
    rgb = rgb * (1.0 - primary_a[..., None]) + np.array(ink, float) * primary_a[..., None]
    rgb = rgb * (1.0 - accent_a[..., None]) + np.array(acc, float) * accent_a[..., None]
    return np.clip(np.rint(rgb / 2.0) * 2.0, 0, 255).astype(np.uint8)


def encode_png(rgb):
    """Smallest of several filter strategies; only IHDR, IDAT and IEND chunks."""
    h, w, _ = rgb.shape
    cur = rgb.reshape(h, w * 3).astype(np.int16)
    prev = np.vstack([np.zeros((1, w * 3), np.int16), cur[:-1]])
    left = np.hstack([np.zeros((h, 3), np.int16), cur[:, :-3]])
    upleft = np.hstack([np.zeros((h, 3), np.int16), prev[:, :-3]])
    p = left + prev - upleft
    pa, pb, pc = np.abs(p - left), np.abs(p - prev), np.abs(p - upleft)
    paeth = np.where((pa <= pb) & (pa <= pc), left, np.where(pb <= pc, prev, upleft))
    filtered = [cur, cur - left, cur - prev, cur - (left + prev) // 2, cur - paeth]
    filtered = [(f % 256).astype(np.uint8) for f in filtered]
    signed = [np.where(f > 127, 256 - f.astype(np.int16), f).sum(1) for f in filtered]
    adaptive = np.argmin(np.stack(signed), axis=0)
    plans = [np.full(h, k) for k in range(5)] + [adaptive]
    best = None
    for plan in plans:
        raw = b''.join(bytes([k]) + filtered[k][y].tobytes() for y, k in enumerate(plan))
        for strategy in (zlib.Z_DEFAULT_STRATEGY, zlib.Z_FILTERED):
            c = zlib.compressobj(9, zlib.DEFLATED, 15, 9, strategy)
            data = c.compress(raw) + c.flush()
            if best is None or len(data) < len(best):
                best = data

    def chunk(kind, data):
        return struct.pack('>I', len(data)) + kind + data + struct.pack('>I', zlib.crc32(kind + data) & 0xFFFFFFFF)

    return (b'\x89PNG\r\n\x1a\n' + chunk(b'IHDR', struct.pack('>IIBBBBB', w, h, 8, 2, 0, 0, 0))
            + chunk(b'IDAT', best) + chunk(b'IEND', b''))


def seam_z(rgb):
    """z-scores of the wrap-around steps against all interior neighbour steps."""
    lum = rgb.astype(float) @ np.array([0.2126, 0.7152, 0.0722])
    out = []
    for axis in (1, 0):
        steps = np.abs(np.diff(lum, axis=axis)).mean(axis=1 - axis)
        seam = np.abs(np.take(lum, 0, axis=axis) - np.take(lum, -1, axis=axis)).mean()
        out.append(round(float((seam - steps.mean()) / steps.std()), 2))
    return out


def write_variants(root):
    """themes/<mode>-paper.json = themes/<mode>.json + overrides + tiled background."""
    for mode, opacity in VARIANTS.items():
        theme = json.loads((root / f'themes/{mode}.json').read_text(encoding='utf-8'))
        assert 'background' not in theme, f'themes/{mode}.json must stay solid colour'
        theme['tokens'].update(VARIANT_TOKEN_OVERRIDES[mode])
        theme['background'] = {'path': f'themes/paper-grain-{mode}.png', 'size': 'tile', 'opacity': opacity}
        path = root / f'themes/{mode}-paper.json'
        path.write_bytes((json.dumps(theme, indent=2, ensure_ascii=False) + '\n').encode('utf-8'))
        print(f'{path.name}: {path.stat().st_size} bytes')


def main():
    root = find_root()
    parser = argparse.ArgumentParser()
    parser.add_argument('--out-dir', type=Path, default=root / 'themes')
    parser.add_argument('--themes-only', action='store_true', help='only refresh themes/*-paper.json')
    args = parser.parse_args()
    if args.themes_only:
        write_variants(root)
        return
    if np is None:
        raise SystemExit('Tile generation needs numpy; use --themes-only to refresh the variant JSON')
    args.out_dir.mkdir(parents=True, exist_ok=True)
    if args.out_dir.resolve() == (root / 'themes').resolve():
        write_variants(root)
    for mode, build in (('light', light_tile), ('dark', dark_tile)):
        rgb = build()
        png = encode_png(rgb)
        path = args.out_dir / f'paper-grain-{mode}.png'
        path.write_bytes(png)
        try:
            from PIL import Image
            back = np.asarray(Image.open(path).convert('RGB'))
            assert back.shape == (N, N, 3) and np.array_equal(back, rgb), 'PNG round-trip mismatch'
        except ImportError:
            pass
        flat = rgb.reshape(-1, 3)
        mean = '#' + ''.join(f'{round(c):02X}' for c in flat.mean(0))
        print(f'{path.name}: {len(png)} bytes, mean {mean}, min {flat.min(0).tolist()}, max {flat.max(0).tolist()}, '
              f'colours {len(np.unique(flat, axis=0))}, seam z (col,row) {seam_z(rgb)}')


if __name__ == '__main__':
    main()
