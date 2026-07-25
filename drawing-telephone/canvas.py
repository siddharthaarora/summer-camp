"""The canvas and the scoring. You don't need to edit this file."""

WIDTH = 16
HEIGHT = 16


class Canvas:
    def __init__(self, width=WIDTH, height=HEIGHT):
        self.w, self.h = width, height
        self.cells = [[False] * width for _ in range(height)]

    # -- drawing ------------------------------------------------------------

    def _set(self, x, y):
        if 0 <= x < self.w and 0 <= y < self.h:
            self.cells[y][x] = True

    def point(self, x, y):
        self._set(int(x), int(y))

    def line(self, x1, y1, x2, y2):
        """Bresenham, so diagonals don't have gaps."""
        x1, y1, x2, y2 = int(x1), int(y1), int(x2), int(y2)
        dx, dy = abs(x2 - x1), abs(y2 - y1)
        sx = 1 if x1 < x2 else -1
        sy = 1 if y1 < y2 else -1
        err = dx - dy
        while True:
            self._set(x1, y1)
            if x1 == x2 and y1 == y2:
                return
            e2 = 2 * err
            if e2 > -dy:
                err -= dy
                x1 += sx
            if e2 < dx:
                err += dx
                y1 += sy

    def rect(self, x1, y1, x2, y2, filled=False):
        x1, y1, x2, y2 = int(x1), int(y1), int(x2), int(y2)
        lo_x, hi_x = min(x1, x2), max(x1, x2)
        lo_y, hi_y = min(y1, y2), max(y1, y2)
        if filled:
            for y in range(lo_y, hi_y + 1):
                for x in range(lo_x, hi_x + 1):
                    self._set(x, y)
        else:
            self.line(lo_x, lo_y, hi_x, lo_y)
            self.line(lo_x, hi_y, hi_x, hi_y)
            self.line(lo_x, lo_y, lo_x, hi_y)
            self.line(hi_x, lo_y, hi_x, hi_y)

    def clear(self):
        self.cells = [[False] * self.w for _ in range(self.h)]

    # -- viewing ------------------------------------------------------------

    def to_art(self):
        """Plain text, one char per cell. This is what the agents read."""
        return "\n".join(
            "".join("#" if c else "." for c in row) for row in self.cells
        )

    def to_art_numbered(self):
        """With x/y rulers, so an agent can see which column is which."""
        tens = "   " + "".join(str(x // 10) if x % 5 == 0 else " " for x in range(self.w))
        ones = "   " + "".join(str(x % 10) if x % 5 == 0 else " " for x in range(self.w))
        rows = [
            f"{y:2} " + "".join("#" if c else "." for c in row)
            for y, row in enumerate(self.cells)
        ]
        return "\n".join([tens, ones] + rows)

    def render(self):
        """Chunky version for humans — two chars per cell so it isn't squashed."""
        return "\n".join(
            "".join("██" if c else "· " for c in row) for row in self.cells
        )

    @classmethod
    def from_art(cls, art):
        lines = [ln for ln in art.strip("\n").split("\n") if ln.strip()]
        c = cls(max(len(ln) for ln in lines), len(lines))
        for y, line in enumerate(lines):
            for x, ch in enumerate(line):
                if ch not in ".  ":
                    c._set(x, y)
        return c


def score(target, drawn):
    """Intersection over union on the filled cells, as a percentage.

    Why not "how many cells match"? A blank canvas would score ~85% on a
    sparse target, which would be a useless number. IoU gives a blank canvas
    a 0 and a perfect copy a 100.
    """
    t = {(x, y) for y in range(target.h) for x in range(target.w) if target.cells[y][x]}
    d = {(x, y) for y in range(drawn.h) for x in range(drawn.w) if drawn.cells[y][x]}
    if not t and not d:
        return 100.0
    union = t | d
    return 100.0 * len(t & d) / len(union) if union else 0.0


def side_by_side(target, drawn, gap="    "):
    """Print the target and the attempt next to each other."""
    left = target.render().split("\n")
    right = drawn.render().split("\n")
    width = max(len(ln) for ln in left)
    head = "TARGET".ljust(width) + gap + "WHAT THE AGENTS DREW"
    body = [
        left[i].ljust(width) + gap + (right[i] if i < len(right) else "")
        for i in range(max(len(left), len(right)))
    ]
    return "\n".join([head, ""] + body)
