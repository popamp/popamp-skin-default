"""The skin's own pictures of its windows: only the pieces its elements show, packed into one file per window.

The art is drawn once, in memory, on sheets in the classic layout. The windows are written in two passes: the
first records every area of a sheet that an element names, `pack` lays those pieces out in the window's own file, and the second
writes each area where it went there. A piece is the shapes of its sheet that reach into it, moved to its new
place and cut to its edges, so it looks as it did on the sheet.
"""
from kit import document

# The classic sheets whose pieces the skin shows, and the file of its own each one's pieces go to
OWN = {
    "main": "main", "cbuttons": "main", "titlebar": "main", "shufrep": "main", "volume": "main", "balance": "main",
    "monoster": "main", "playpaus": "main", "posbar": "main",
    "eqmain": "equalizer", "eq_ex": "equalizer",
    "pledit": "playlist",
}  # fmt: skip
GAP = 2  # between pieces, so that none bleeds into the next at any scale


def inside(a, b):
    """Whether area `a` lies within area `b` (x, y, w, h)."""
    return b[0] <= a[0] and b[1] <= a[1] and a[0] + a[2] <= b[0] + b[2] and a[1] + a[3] <= b[1] + b[3]


class Atlas:
    def __init__(self):
        self.pieces = {}  # (sheet, area): what shows it, in the order they were named
        self.pending = []  # pieces named since the last element
        self.places = None  # (sheet, area): (file, x, y), once packed

    def area(self, sheet, x, y, w, h):
        """An area of a classic sheet as an element's picture: where it is in the window's own file once packed."""
        a = (x, y, w, h)
        if sheet not in OWN:
            return {"file": f"{sheet}.svg", "area": list(a)}
        if self.places is None:
            self.pieces.setdefault((sheet, a), None)
            self.pending.append((sheet, a))
            return {"file": f"{sheet}.svg", "area": list(a)}
        file, nx, ny = self.where(sheet, a)
        return {"file": f"{file}.svg", "area": [nx, ny, w, h]}

    def frames(self, sheet, first, step=(0, 0), count=1, per_row=1, **more):
        """A slider's track: `count` frames from `first`, `step` apart, `per_row` to a row, kept together as one piece."""
        x, y, w, h = first
        cols, rows = min(per_row, count), -(-count // per_row)
        block = self.area(sheet, x, y, w + (cols - 1) * step[0], h + (rows - 1) * step[1])
        track = {"file": block["file"], "first": [*block["area"][:2], w, h]}
        track |= {"step": list(step)} if step != (0, 0) else {}
        track |= {"count": count} if count != 1 else {}
        track |= {"per_row": per_row} if per_row != 1 else {}
        return track | more

    def label(self, what):
        """Names the pieces since the last element after the element that shows them."""
        for key in self.pending:
            if self.pieces[key] is None:
                self.pieces[key] = what
        self.pending = []

    def where(self, sheet, a):
        if (sheet, a) in self.places:
            return self.places[(sheet, a)]
        for (s, b), (file, x, y) in self.places.items():
            if s == sheet and inside(a, b):
                return file, x + a[0] - b[0], y + a[1] - b[1]
        raise KeyError(f"{sheet} {a} was not named in the first pass")

    def pack(self):
        """Lays the pieces out, each file's tallest first, leaving out those inside another of the same sheet."""
        keys = list(self.pieces)
        kept = [k for k in keys if not any(o != k and o[0] == k[0] and inside(k[1], o[1]) for o in keys)]
        self.places, self.files = {}, {}
        for file in dict.fromkeys(OWN.values()):
            mine = sorted((k for k in kept if OWN[k[0]] == file), key=lambda k: (-k[1][3], -k[1][2], keys.index(k)))
            if not mine:
                continue
            width = max(275, *(k[1][2] for k in mine)) + GAP
            sky = [0] * width
            for sheet, a in mine:
                w, h = a[2] + GAP, a[3] + GAP
                top, x = min((max(sky[x : x + w]), x) for x in range(width - w + 1))
                sky[x : x + w] = [top + h] * w
                self.places[(sheet, a)] = (file, x, top)
            self.files[file] = (width - GAP, max(sky) - GAP)

    def svgs(self, sheets):
        """Each window's file: its pieces cut from the drawn classic sheets (`sheets`: name to Picture)."""
        out = {}
        for file, (w, h) in self.files.items():
            defs, body, used = [], [], set()
            mine = sorted(((k, p) for k, p in self.places.items() if p[0] == file), key=lambda kp: (kp[1][2], kp[1][1]))
            for (sheet, (x, y, pw, ph)), (_, nx, ny) in mine:
                pic = sheets[sheet]
                used.add(sheet)
                body.append(f"<!-- {self.pieces[(sheet, (x, y, pw, ph))]} -->")
                shapes = pic.inside(x, y, pw, ph)
                clip = f"c{len(defs)}"
                defs.append(f'<clipPath id="{clip}"><rect x="{x}" y="{y}" width="{pw}" height="{ph}"/></clipPath>')
                body.append(f'<g transform="translate({nx - x} {ny - y})" clip-path="url(#{clip})">')
                body += shapes
                body.append("</g>")
            gradients = [d for s in sorted(used) for d in sheets[s].defs]
            out[file] = document(w, h, gradients + defs, body)
        return out
