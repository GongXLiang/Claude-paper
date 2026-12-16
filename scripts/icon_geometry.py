"""Geometry helpers for scripts/build-icons.py; standard library only.

Orca's icon checks allow only svg/path/rect/circle elements, without masks,
clip paths or transforms. These helpers therefore bake every cut and every
scale directly into path data:

* ``knockout`` removes a glyph from the bottom-right variant tag plus a thin gap.
  Stroke centre lines are split where they enter the gap; fills are clipped as
  polygons.
* ``cut_strokes`` removes stroke parts that pass behind a foreground letter.
* ``transform`` applies an axis-aligned scale and offset.
* ``inset`` offsets a convex polygon, so outlined and solid shapes share one extent.
* ``ink`` estimates the painted area so the generator can limit how much of a
  glyph a tag may hide.
"""
from __future__ import annotations

import math
import re

NUM = r"[-+]?(?:\d*\.\d+|\d+\.?)(?:[eE][-+]?\d+)?"
TOKEN = re.compile(r"[MmLlHhVvCcSsQqTtAaZz]|" + NUM)
ELEMENT = re.compile(r"<(path|rect|circle)\s+([^>]*?)/>")
ATTRIBUTE = re.compile(r'([\w-]+)="([^"]*)"')
KEEP_ATTRS = ("fill-opacity", "stroke-opacity", "opacity")


def fmt(value):
    text = f"{value:.3f}".rstrip("0").rstrip(".")
    return "0" if text in ("", "-0") else text


# ------------------------------------------------------------------ parsing
def arc_to_cubics(p0, rx, ry, angle, large, sweep, p1):
    """Convert one SVG elliptical arc to cubic Bézier segments."""
    if math.dist(p0, p1) < 1e-9:
        return []
    if rx == 0 or ry == 0:
        return [(p0, p1)]
    rx, ry = abs(rx), abs(ry)
    phi = math.radians(angle)
    cos, sin = math.cos(phi), math.sin(phi)
    hx, hy = (p0[0] - p1[0]) / 2, (p0[1] - p1[1]) / 2
    x1, y1 = cos * hx + sin * hy, -sin * hx + cos * hy
    scale = x1 * x1 / (rx * rx) + y1 * y1 / (ry * ry)
    if scale > 1:
        rx, ry = rx * math.sqrt(scale), ry * math.sqrt(scale)
    num = rx * rx * ry * ry - rx * rx * y1 * y1 - ry * ry * x1 * x1
    den = rx * rx * y1 * y1 + ry * ry * x1 * x1
    co = math.sqrt(max(0.0, num / den)) * (-1 if large == sweep else 1)
    cxp, cyp = co * rx * y1 / ry, -co * ry * x1 / rx
    cx = cos * cxp - sin * cyp + (p0[0] + p1[0]) / 2
    cy = sin * cxp + cos * cyp + (p0[1] + p1[1]) / 2
    turn = lambda ux, uy, vx, vy: math.atan2(ux * vy - uy * vx, ux * vx + uy * vy)
    start = turn(1, 0, (x1 - cxp) / rx, (y1 - cyp) / ry)
    delta = turn((x1 - cxp) / rx, (y1 - cyp) / ry, (-x1 - cxp) / rx, (-y1 - cyp) / ry)
    if not sweep and delta > 0:
        delta -= 2 * math.pi
    elif sweep and delta < 0:
        delta += 2 * math.pi
    count = max(1, math.ceil(abs(delta) / (math.pi / 2) - 1e-9))
    step = delta / count
    alpha = 4 / 3 * math.tan(step / 4)
    point = lambda u, v: (cx + rx * u * cos - ry * v * sin, cy + rx * u * sin + ry * v * cos)
    out = []
    for i in range(count):
        a, b = start + i * step, start + (i + 1) * step
        ea, eb = (math.cos(a), math.sin(a)), (math.cos(b), math.sin(b))
        out.append((point(*ea), point(ea[0] - alpha * ea[1], ea[1] + alpha * ea[0]),
                    point(eb[0] + alpha * eb[1], eb[1] - alpha * eb[0]), point(*eb)))
    out[0] = (p0,) + out[0][1:]
    out[-1] = out[-1][:3] + (p1,)
    return out


def parse_d(d):
    """Return [(segments, closed)]; a segment is a tuple of 2, 3 or 4 absolute points."""
    tokens = TOKEN.findall(d)
    i, cmd = 0, None
    cur = start = (0.0, 0.0)
    subpaths, segs, last_c, last_q = [], None, None, None

    def take(n):
        nonlocal i
        values = [float(t) for t in tokens[i:i + n]]
        i += n
        return values

    def flush():
        nonlocal segs
        if segs is not None:
            subpaths.append((segs, False))
            segs = None

    while i < len(tokens):
        if tokens[i].isalpha():
            cmd = tokens[i]
            i += 1
            if cmd in "Zz":
                if segs is not None:
                    if math.dist(cur, start) > 1e-9:
                        segs.append((cur, start))
                    subpaths.append((segs, True))
                    segs = None
                cur, last_c, last_q = start, None, None
                continue
        rel, kind = cmd.islower(), cmd.upper()
        ox, oy = cur if rel else (0.0, 0.0)
        if kind == "M":
            x, y = take(2)
            flush()
            cur = start = (ox + x, oy + y)
            segs, last_c, last_q = [], None, None
            cmd = "l" if rel else "L"
            continue
        if segs is None:
            segs, start = [], cur
        if kind == "L":
            x, y = take(2)
            nxt = (ox + x, oy + y)
            segs.append((cur, nxt))
            last_c = last_q = None
        elif kind == "H":
            (x,) = take(1)
            nxt = (ox + x if rel else x, cur[1])
            segs.append((cur, nxt))
            last_c = last_q = None
        elif kind == "V":
            (y,) = take(1)
            nxt = (cur[0], oy + y if rel else y)
            segs.append((cur, nxt))
            last_c = last_q = None
        elif kind in "QT":
            if kind == "Q":
                qx, qy, x, y = take(4)
                q = (ox + qx, oy + qy)
            else:
                x, y = take(2)
                q = (2 * cur[0] - last_q[0], 2 * cur[1] - last_q[1]) if last_q else cur
            nxt = (ox + x, oy + y)
            segs.append((cur, q, nxt))
            last_q, last_c = q, None
        elif kind in "CS":
            if kind == "C":
                ax, ay, bx, by, x, y = take(6)
                c1 = (ox + ax, oy + ay)
            else:
                bx, by, x, y = take(4)
                c1 = (2 * cur[0] - last_c[0], 2 * cur[1] - last_c[1]) if last_c else cur
            c2, nxt = (ox + bx, oy + by), (ox + x, oy + y)
            segs.append((cur, c1, c2, nxt))
            last_c, last_q = c2, None
        elif kind == "A":
            rx, ry, angle, large, sweep, x, y = take(7)
            nxt = (ox + x, oy + y)
            segs.extend(arc_to_cubics(cur, rx, ry, angle, int(large), int(sweep), nxt))
            last_c = last_q = None
        else:
            raise ValueError(f"unsupported path command {cmd!r}")
        cur = nxt
    flush()
    return subpaths


def rect_d(x, y, w, h, r=0.0):
    r = min(r, w / 2, h / 2)
    if r <= 0:
        return f"M{fmt(x)} {fmt(y)}h{fmt(w)}v{fmt(h)}h{fmt(-w)}Z"
    a = f"A{fmt(r)} {fmt(r)} 0 0 1 "
    return (f"M{fmt(x + r)} {fmt(y)}H{fmt(x + w - r)}{a}{fmt(x + w)} {fmt(y + r)}V{fmt(y + h - r)}"
            f"{a}{fmt(x + w - r)} {fmt(y + h)}H{fmt(x + r)}{a}{fmt(x)} {fmt(y + h - r)}V{fmt(y + r)}{a}{fmt(x + r)} {fmt(y)}Z")


def circle_d(cx, cy, r):
    a = f"A{fmt(r)} {fmt(r)} 0 1 0 "
    return f"M{fmt(cx - r)} {fmt(cy)}{a}{fmt(cx + r)} {fmt(cy)}{a}{fmt(cx - r)} {fmt(cy)}Z"


def elements(markup):
    """Parse the generator's flat markup into path-like dictionaries."""
    out = []
    for tag, body in ELEMENT.findall(markup):
        attrs = dict(ATTRIBUTE.findall(body))
        if tag == "path":
            d = attrs["d"]
        elif tag == "rect":
            d = rect_d(*(float(attrs[k]) for k in ("x", "y", "width", "height")), float(attrs.get("rx", 0)))
        else:
            d = circle_d(float(attrs["cx"]), float(attrs["cy"]), float(attrs["r"]))
        fill = attrs.get("fill") if attrs.get("fill", "none") != "none" else None
        out.append(dict(raw=f"<{tag} {body}/>", d=d, fill=fill, stroke=attrs.get("stroke"),
                        width=float(attrs.get("stroke-width", 1)), extra="".join(f' {k}="{attrs[k]}"' for k in KEEP_ATTRS if k in attrs)))
    return out


# --------------------------------------------------------------- curve maths
def point_at(seg, t):
    pts = list(seg)
    while len(pts) > 1:
        pts = [((1 - t) * a[0] + t * b[0], (1 - t) * a[1] + t * b[1]) for a, b in zip(pts, pts[1:])]
    return pts[0]


def split(seg, t):
    left, right, pts = [seg[0]], [seg[-1]], list(seg)
    while len(pts) > 1:
        pts = [((1 - t) * a[0] + t * b[0], (1 - t) * a[1] + t * b[1]) for a, b in zip(pts, pts[1:])]
        left.append(pts[0])
        right.append(pts[-1])
    return tuple(left), tuple(reversed(right))


def crossings(seg, axis, value, steps=64):
    f = lambda t: point_at(seg, t)[axis] - value
    out, prev = [], f(0.0)
    for j in range(1, steps + 1):
        t = j / steps
        cur = f(t)
        if (prev < 0) != (cur < 0):
            lo, hi = (j - 1) / steps, t
            for _ in range(48):
                mid = (lo + hi) / 2
                if (f(lo) < 0) == (f(mid) < 0):
                    lo = mid
                else:
                    hi = mid
            out.append((lo + hi) / 2)
        prev = cur
    return out


def seg_d(seg):
    return {2: "L", 3: "Q", 4: "C"}[len(seg)] + " ".join(f"{fmt(x)} {fmt(y)}" for x, y in seg[1:])


def flatten(segs, steps=16):
    pts = [segs[0][0]]
    for seg in segs:
        pts.extend([seg[1]] if len(seg) == 2 else [point_at(seg, j / steps) for j in range(1, steps + 1)])
    return pts


def area(poly):
    return sum(a[0] * b[1] - b[0] * a[1] for a, b in zip(poly, poly[1:] + poly[:1])) / 2


def length(segs):
    pts = flatten(segs)
    return sum(math.dist(a, b) for a, b in zip(pts, pts[1:]))


def bbox(subpaths, pad=0.0):
    pts = [p for segs, _ in subpaths for p in flatten(segs, 8)]
    if not pts:
        return None
    xs, ys = [p[0] for p in pts], [p[1] for p in pts]
    return min(xs) - pad, min(ys) - pad, max(xs) + pad, max(ys) + pad


def inset(poly, d):
    """Offset a convex polygon inward by d (an outline stroked at 2d keeps the fill's extent)."""
    n = len(poly)
    cx, cy = sum(x for x, _ in poly) / n, sum(y for _, y in poly) / n
    lines = []
    for i in range(n):
        (x1, y1), (x2, y2) = poly[i], poly[(i + 1) % n]
        dx, dy = x2 - x1, y2 - y1
        nx, ny = -dy / math.hypot(dx, dy), dx / math.hypot(dx, dy)
        if (cx - (x1 + x2) / 2) * nx + (cy - (y1 + y2) / 2) * ny < 0:
            nx, ny = -nx, -ny
        lines.append(((x1 + nx * d, y1 + ny * d), (dx, dy)))
    out = []
    for i in range(n):
        (p1, d1), (p2, d2) = lines[i - 1], lines[i]
        t = ((p2[0] - p1[0]) * -d2[1] + (p2[1] - p1[1]) * d2[0]) / (d1[0] * -d2[1] + d1[1] * d2[0])
        out.append((p1[0] + t * d1[0], p1[1] + t * d1[1]))
    return out


# ------------------------------------------------------------------ clipping
def clip_stroke(subpaths, rects):
    """Drop centre-line parts inside any (x0, y0, x1, y1) rectangle."""
    inside = lambda p: any(x0 < p[0] < x1 and y0 < p[1] < y1 for x0, y0, x1, y1 in rects)
    lines = [(0, v) for r in rects for v in (r[0], r[2])] + [(1, v) for r in rects for v in (r[1], r[3])]
    pieces = []
    for segs, _ in subpaths:
        run = []
        for seg in segs:
            ts = sorted({t for axis, v in lines for t in crossings(seg, axis, v) if 1e-5 < t < 1 - 1e-5})
            parts, rest, prev = [], seg, 0.0
            for t in ts:
                head, rest = split(rest, (t - prev) / (1 - prev))
                parts.append(head)
                prev = t
            parts.append(rest)
            for part in parts:
                if inside(point_at(part, 0.5)):
                    if run:
                        pieces.append(run)
                        run = []
                else:
                    run.append(part)
        if run:
            pieces.append(run)
    return [p for p in pieces if length(p) > 0.15]


def _keep(poly, keep, cut):
    out = []
    for i, cur in enumerate(poly):
        prev = poly[i - 1]
        if keep(cur):
            if not keep(prev):
                out.append(cut(prev, cur))
            out.append(cur)
        elif keep(prev):
            out.append(cut(prev, cur))
    return out


def clip_fill_corner(subpaths, X, Y, eps=0.04):
    """Keep the parts of a fill outside the corner {x > X and y > Y}."""
    cut_x = lambda v: lambda a, b: (v, a[1] + (b[1] - a[1]) * (v - a[0]) / (b[0] - a[0]))
    cut_y = lambda v: lambda a, b: (a[0] + (b[0] - a[0]) * (v - a[1]) / (b[1] - a[1]), v)
    polys = []
    for segs, _ in subpaths:
        poly = flatten(segs)
        if math.dist(poly[0], poly[-1]) < 1e-9:
            poly = poly[:-1]
        left = _keep(poly, lambda q: q[0] <= X, cut_x(X))
        above = _keep(_keep(poly, lambda q: q[0] >= X - eps, cut_x(X - eps)), lambda q: q[1] <= Y, cut_y(Y))
        polys += [q for q in (left, above) if len(q) >= 3 and abs(area(q)) > 1e-3]
    return polys


def _stroke_markup(el, pieces):
    d = "".join(f"M{fmt(run[0][0][0])} {fmt(run[0][0][1])}" + "".join(seg_d(s) for s in run) for run in pieces)
    return f'<path d="{d}" stroke="{el["stroke"]}" stroke-width="{fmt(el["width"])}"{el["extra"]}/>'


def knockout(markup, lx, ly, gap):
    """Cut `markup` back from a tag spanning (lx, ly) to the bottom-right corner."""
    out = []
    for el in elements(markup):
        subpaths = parse_d(el["d"])
        half = el["width"] / 2 if el["stroke"] else 0.0
        box = bbox(subpaths, half)
        if box is None or box[2] <= lx - gap or box[3] <= ly - gap:
            out.append(el["raw"])
            continue
        X, Y = lx - gap - half, ly - gap - half
        if el["fill"]:
            polys = clip_fill_corner(subpaths, X, Y)
            if polys:
                d = "".join("M" + "L".join(f"{fmt(x)} {fmt(y)}" for x, y in q) + "Z" for q in polys)
                out.append(f'<path d="{d}" fill="{el["fill"]}"{el["extra"]}/>')
        else:
            pieces = clip_stroke(subpaths, [(X, Y, 99, 99)])
            if pieces:
                out.append(_stroke_markup(el, pieces))
    return "".join(out)


def cut_strokes(markup, rects, gap):
    """Remove stroke parts that pass under foreground rectangles (plus gap)."""
    out = []
    for el in elements(markup):
        assert el["stroke"], "cut_strokes only handles strokes"
        pad = gap + el["width"] / 2
        grown = [(x0 - pad, y0 - pad, x1 + pad, y1 + pad) for x0, y0, x1, y1 in rects]
        pieces = clip_stroke(parse_d(el["d"]), grown)
        if pieces:
            out.append(_stroke_markup(el, pieces))
    return "".join(out)


def transform(markup, sx, sy, ox, oy, stroke_scale=1.0):
    """Bake x' = ox + sx*x, y' = oy + sy*y into every element."""
    out = []
    move = lambda p: (ox + sx * p[0], oy + sy * p[1])
    for el in elements(markup):
        d = "".join(f"M{fmt(move(segs[0][0])[0])} {fmt(move(segs[0][0])[1])}"
                    + "".join(seg_d(tuple(move(p) for p in seg)) for seg in segs) + ("Z" if closed else "")
                    for segs, closed in parse_d(el["d"]) if segs)
        if el["fill"]:
            out.append(f'<path d="{d}" fill="{el["fill"]}"{el["extra"]}/>')
        else:
            out.append(f'<path d="{d}" stroke="{el["stroke"]}" stroke-width="{fmt(el["width"] * stroke_scale)}"{el["extra"]}/>')
    return "".join(out)


def ink(markup, ignore=("#FAF9F6",)):
    """Approximate painted area: stroke length × width plus |fill area|."""
    total = 0.0
    for el in elements(markup):
        colour = el["fill"] or el["stroke"]
        if colour in ignore:
            continue
        subpaths = parse_d(el["d"])
        if el["fill"]:
            total += abs(sum(area(flatten(segs)) for segs, _ in subpaths))
        else:
            total += sum(length(segs) for segs, _ in subpaths) * el["width"]
    return total
