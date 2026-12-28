#!/usr/bin/env python3
"""Pixel art as text: draw, check and convert. Requires Pillow.

  python3 pixelart.py check   item.txt [...]          problems, with coordinates
  python3 pixelart.py render  item.txt [...] --out D  1x PNG, enlarged PNG and preview
  python3 pixelart.py sheet   a.txt b.txt --out D     spritesheet + preview of the set
  python3 pixelart.py animate f1.txt f2.txt --out D --ms 120   GIF + frame strip
Common options: --legend path (default: the skill's assets/legend.txt)
                --no-outline  for tiles and effects drawn without an outline
Coordinates: x = column, y = row, both start at 0 in the top-left corner.
"""
import argparse, math, sys
from pathlib import Path

LEGEND = Path(__file__).resolve().parent.parent / "assets" / "legend.txt"
EMPTY, OUTLINE = ".", "k"
LIGHT = (-0.50, -0.62, 0.60)  # from above, from the left and from the front


def read_legend(path=LEGEND):
    colors, ramps = {}, {}
    for n, line in enumerate(Path(path).read_text(encoding="utf-8").splitlines(), 1):
        line = line.strip()
        if line.startswith("# ramp "):
            name, chars = line[7:].split(":")
            ramps[name.strip()] = chars.strip()
        elif line and not line.startswith("# "):
            c, v = line.split()
            if len(c) != 1 or c in colors:
                sys.exit(f"legend line {n}: invalid or repeated character: {c!r}")
            colors[c] = (0, 0, 0, 0) if v == "transparent" else tuple(bytes.fromhex(v[1:])) + (255,)
    return colors, ramps


def read_grid(path):
    return [l.rstrip() for l in Path(path).read_text(encoding="utf-8").splitlines() if l.strip()]


class Grid:
    """Builds the grid from pre-shaded shapes. The result is text, ready for hand retouching."""

    def __init__(self, width=32, height=32, legend=LEGEND):
        self.w, self.h = width, height
        self.g = [[EMPTY] * width for _ in range(height)]
        self.ramps = read_legend(legend)[1]

    def _tone(self, ramp, v):
        r = self.ramps.get(ramp, ramp)  # a ramp name, or the characters themselves
        return r[max(0, min(len(r) - 1, int(v * len(r))))]

    def dot(self, x, y, c):
        if 0 <= x < self.w and 0 <= y < self.h:
            self.g[y][x] = c

    def ellipse(self, cx, cy, rx, ry, ramp, form="sphere", tone=0.5):
        """form: 'sphere' (volume) or 'flat' (a single color at tone, 0 to 1)."""
        for y in range(self.h):
            for x in range(self.w):
                a, b = (x - cx) / rx, (y - cy) / ry
                d = a * a + b * b
                if d <= 1:
                    v = tone
                    if form == "sphere":
                        v = a * LIGHT[0] + b * LIGHT[1] + math.sqrt(1 - d) * LIGHT[2]
                        v = 0.12 + 0.88 * max(0, v)
                    self.dot(x, y, self._tone(ramp, v))

    def _inside(self, pts, x, y):
        ok, j = False, len(pts) - 1
        for i in range(len(pts)):
            (xi, yi), (xj, yj) = pts[i], pts[j]
            # A pixel on the edge counts as inside, so the shape comes out symmetrical.
            cross = (xj - xi) * (y - yi) - (yj - yi) * (x - xi)
            if (abs(cross) < 1e-9 and min(xi, xj) <= x <= max(xi, xj)
                    and min(yi, yj) <= y <= max(yi, yj)):
                return True
            if (yi > y) != (yj > y) and x < (xj - xi) * (y - yi) / (yj - yi) + xi:
                ok = not ok
            j = i
        return ok

    def polygon(self, pts, ramp, form="flat", tone=0.5):
        """form: 'flat', 'cylinder' (upright), 'diagonal' (plate) or 'bevel' (raised edge)."""
        m = {(x, y) for y in range(self.h) for x in range(self.w) if self._inside(pts, x, y)}
        if not m:
            return
        diag = [x + y for x, y in m]
        lo, hi = min(diag), max(diag)
        for x, y in m:
            v = tone
            if form == "cylinder":
                xs = [a for a, b in m if b == y]
                p = (x - min(xs) + 0.5) / (max(xs) - min(xs) + 1)
                v = 0.95 - abs(p - 0.28) * 1.25
            elif form == "diagonal":
                v = 0.92 - 0.8 * (x + y - lo) / max(1, hi - lo)
            elif form == "bevel":
                if (x - 1, y) not in m or (x, y - 1) not in m:
                    v = 0.95
                elif (x + 1, y) not in m or (x, y + 1) not in m:
                    v = 0.05
            self.dot(x, y, self._tone(ramp, v))

    def line(self, x0, y0, x1, y1, c):
        n = max(abs(x1 - x0), abs(y1 - y0), 1)
        for i in range(n + 1):
            self.dot(round(x0 + (x1 - x0) * i / n), round(y0 + (y1 - y0) * i / n), c)

    def stamp(self, x, y, rows):
        """Pastes a hand-drawn piece. Space = leave as is; '.' = erase."""
        for j, l in enumerate(rows):
            for i, c in enumerate(l):
                if c != " ":
                    self.dot(x + i, y + j, c)

    def mirror(self):
        """Copies the left half to the right. Use BEFORE shading."""
        for l in self.g:
            for x in range(self.w // 2):
                l[self.w - 1 - x] = l[x]

    def outline(self, c=OUTLINE):
        """1-pixel outer outline, connected diagonally (no doubled corners)."""
        s = [l[:] for l in self.g]
        for y in range(self.h):
            for x in range(self.w):
                if s[y][x] == EMPTY and any(
                    0 <= x + a < self.w and 0 <= y + b < self.h and s[y + b][x + a] not in (EMPTY, c)
                    for a, b in ((1, 0), (-1, 0), (0, 1), (0, -1))
                ):
                    self.g[y][x] = c

    def save(self, path):
        Path(path).write_text("\n".join(map("".join, self.g)) + "\n", encoding="utf-8")


def check(rows, colors, ramps, outline=True):
    """Returns (errors, warnings). Errors must be fixed; warnings must be looked at."""
    errors, warnings = [], []
    if not rows:
        return ["empty file"], []
    w, h = len(rows[0]), len(rows)
    for y, l in enumerate(rows):
        if len(l) != w:
            errors.append(f"row {y}: {len(l)} characters, expected {w}")
        for x, c in enumerate(l):
            if c not in colors:
                errors.append(f"({x},{y}): {c!r} is not in the legend")
    if errors:
        return errors, warnings
    filled = {(x, y): c for y, l in enumerate(rows) for x, c in enumerate(l) if c != EMPTY}
    if not filled:
        return ["no pixels drawn"], []
    near4 = ((1, 0), (-1, 0), (0, 1), (0, -1))
    near8 = near4 + ((1, 1), (1, -1), (-1, 1), (-1, -1))
    gaps = [p for p, c in filled.items() if c != OUTLINE
            and any((p[0] + a, p[1] + b) not in filled for a, b in near4)]
    if gaps and outline:
        errors.append(f"open outline at {len(gaps)} pixel(s): {gaps[:12]}")
    glints = {r[-1] for r in ramps.values()}  # a 1-pixel highlight is intentional
    stray = [(p, c) for p, c in filled.items() if c not in glints
             and all(filled.get((p[0] + a, p[1] + b)) != c for a, b in near8)]
    if stray:
        warnings.append(f"{len(stray)} pixel(s) with no neighbor of the same color: {stray[:12]}")
    left, parts = set(filled), 0
    while left:
        parts, stack = parts + 1, [left.pop()]
        while stack:
            x, y = stack.pop()
            for a, b in near8:
                q = (x + a, y + b)
                if q in left:
                    left.remove(q)
                    stack.append(q)
    if parts > 1:
        warnings.append(f"drawing is in {parts} separate parts")
    xs, ys = [p[0] for p in filled], [p[1] for p in filled]
    ml, mr, mt, mb = min(xs), w - 1 - max(xs), min(ys), h - 1 - max(ys)
    if abs(ml - mr) > 1 or abs(mt - mb) > 1:
        warnings.append(f"off-center: margins left {ml}, right {mr}, top {mt}, bottom {mb}")
    if max(w - ml - mr, h - mt - mb) < 0.75 * max(w, h):
        warnings.append("too small: fills less than 75% of the grid")
    n = len(set(filled.values()))
    limit = 20 if max(w, h) <= 32 else 28
    if n > limit:
        warnings.append(f"{n} colors; try to stay within {limit}")
    for name, r in ramps.items():
        if len(r) < 3:
            continue
        mid = len(r) / 2
        dark = [x + y for (x, y), c in filled.items() if c in r and r.index(c) < mid - 0.5]
        lite = [x + y for (x, y), c in filled.items() if c in r and r.index(c) >= mid]
        if len(dark) > 3 and len(lite) > 3 and sum(lite) / len(lite) > sum(dark) / len(dark) + 1:
            warnings.append(f"inverted light in '{name}': light tones are at the bottom/right")
    return errors, warnings


def image(rows, colors):
    from PIL import Image
    im = Image.new("RGBA", (len(rows[0]), len(rows)))
    im.putdata([colors[c] for l in rows for c in l])
    return im


def enlarge(im, k):
    return im.resize((im.width * k, im.height * k), 0)


def preview(im):
    """Enlarged with rulers, three backgrounds at 1x/2x/4x, and the silhouette."""
    from PIL import Image, ImageDraw
    k = max(4, 640 // max(im.size))
    W, H, m = im.width * k, im.height * k, 22
    out = Image.new("RGBA", (m + W + 20 + 3 * (im.width * 4 + 12), max(m + H, im.height * 11 + 60)), "#3a3a46")
    out.alpha_composite(enlarge(im, k), (m, m))
    d = ImageDraw.Draw(out)
    for i in range(0, im.width + 1, 4):
        d.line((m + i * k, m, m + i * k, m + H), fill="#5a5a68" if i % 8 else "#8a8a9a")
        if i < im.width: d.text((m + i * k + 2, 6), str(i), fill="white")
    for i in range(0, im.height + 1, 4):
        d.line((m, m + i * k, m + W, m + i * k), fill="#5a5a68" if i % 8 else "#8a8a9a")
        if i < im.height: d.text((3, m + i * k + 2), str(i), fill="white")
    sil = Image.new("RGBA", im.size, "#000000")
    sil.putalpha(im.getchannel("A"))
    x = m + W + 20
    for bg in ("#14131c", "#6f8f5a", "#efe9dc"):
        y = m
        for z in (4, 2, 1):
            q = Image.new("RGBA", (im.width * z, im.height * z), bg)
            q.alpha_composite(enlarge(im, z))
            out.paste(q, (x, y))
            y += q.height + 8
        x += im.width * 4 + 12
    q = Image.new("RGBA", (im.width * 4, im.height * 4), "white")
    q.alpha_composite(enlarge(sil, 4))
    out.paste(q, (m + W + 20, y))
    return out


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("cmd", choices=["check", "render", "sheet", "animate"])
    ap.add_argument("files", nargs="+")
    ap.add_argument("--legend", default=LEGEND)
    ap.add_argument("--out", default=".")
    ap.add_argument("--ms", type=int, default=120)
    ap.add_argument("--no-outline", action="store_true")
    a = ap.parse_args()
    colors, ramps = read_legend(a.legend)
    grids, failed = [], False
    for f in a.files:
        g = read_grid(f)
        errors, warnings = check(g, colors, ramps, not a.no_outline)
        print(f"{f}: {len(errors)} error(s), {len(warnings)} warning(s)")
        for e in errors: print("  ERROR  ", e)
        for e in warnings: print("  warning", e)
        failed |= bool(errors)
        grids.append((Path(f).stem, g))
    if a.cmd == "check" or failed:
        sys.exit(1 if failed else 0)
    from PIL import Image
    out = Path(a.out)
    out.mkdir(parents=True, exist_ok=True)
    ims = [(n, image(g, colors)) for n, g in grids]
    if a.cmd == "render":
        for n, im in ims:
            im.save(out / f"{n}.png")
            enlarge(im, max(1, 1024 // max(im.size))).save(out / f"{n}_large.png")
            preview(im).save(out / f"{n}_preview.png")
        return
    w, h = ims[0][1].size
    if any(im.size != (w, h) for _, im in ims):
        sys.exit("ERROR: all files must have the same size")
    name = "sheet" if a.cmd == "sheet" else "animation"
    strip = Image.new("RGBA", (w * len(ims), h))
    for i, (_, im) in enumerate(ims):
        strip.paste(im, (i * w, 0))
    strip.save(out / f"{name}.png")
    k = max(1, min(8, 1600 // strip.width))
    bg = Image.new("RGBA", (strip.width * k, h * k), "#2a2935")
    bg.alpha_composite(enlarge(strip, k))
    bg.save(out / f"{name}_preview.png")
    if a.cmd == "animate":
        q = [enlarge(im, 8) for _, im in ims]
        q[0].save(out / "animation.gif", save_all=True, append_images=q[1:], duration=a.ms, loop=0, disposal=2)


if __name__ == "__main__":
    main()
