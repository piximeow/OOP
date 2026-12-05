from PIL import Image, ImageDraw, ImageTk

BASE = 24
SCALE = 4
BLACK = "#000000"
WHITE = "#FFFFFF"
RED = "#D32F2F"


class IconPainter:
    def __init__(self, size):
        self.size = size
        self.k = size * SCALE / BASE
        self.image = Image.new("RGBA", (size * SCALE, size * SCALE), (0, 0, 0, 0))
        self.draw = ImageDraw.Draw(self.image)

    def _xy(self, coords):
        return [c * self.k for c in coords]

    def _w(self, width):
        return max(1, round(width * self.k))

    def line(self, *coords, width=2, color=BLACK):
        self.draw.line(self._xy(coords), fill=color, width=self._w(width), joint="curve")

    def rect(self, x1, y1, x2, y2, width=2, fill=None, radius=0, color=BLACK):
        self.draw.rounded_rectangle(self._xy((x1, y1, x2, y2)), radius * self.k, fill=fill,
                                    outline=color if width else None, width=self._w(width))

    def ellipse(self, cx, cy, a, b, width=2, fill=None, color=BLACK):
        self.draw.ellipse(self._xy((cx - a, cy - b, cx + a, cy + b)),
                          fill=fill, outline=color, width=self._w(width))

    def circle(self, cx, cy, r, width=2, fill=None, color=BLACK):
        self.ellipse(cx, cy, r, r, width, fill, color)

    def polygon(self, *coords, width=1.5, fill=BLACK, color=BLACK):
        self.draw.polygon(self._xy(coords), fill=fill, outline=color, width=self._w(width))

    def arc(self, cx, cy, r, start, end, width=2):
        self.draw.arc(self._xy((cx - r, cy - r, cx + r, cy + r)), start, end,
                      fill=BLACK, width=self._w(width))

    def photo(self, master):
        small = self.image.resize((self.size, self.size), Image.LANCZOS)
        return ImageTk.PhotoImage(small, master=master)


def draw_pencil(p):
    p.polygon(4, 20, 6.1, 13.6, 16, 3.7, 20.3, 8, 10.4, 17.9, width=1.4, fill=WHITE)
    p.line(6.1, 13.6, 10.4, 17.9, width=1.4)
    p.line(14, 5.7, 18.3, 10, width=1.4)
    p.polygon(4, 20, 4.9, 17.3, 6.7, 19.1)


def draw_line(p):
    p.line(4.5, 19.5, 19.5, 4.5, width=2.2)


def draw_rect(p):
    p.rect(3.5, 6, 20.5, 18)


def draw_ellipse(p):
    p.ellipse(12, 12, 8.8, 6.2)


def draw_fill(p):
    p.polygon(4.5, 10.5, 12, 4, 18.5, 11.5, 11, 18, width=1.6, fill=WHITE)
    p.polygon(4.5, 10.5, 12, 4, 13.6, 5.9, 6.1, 12.3)
    p.line(4.5, 10.5, 4.5, 16, width=2.2)
    p.circle(20, 18.5, 2.2, fill=BLACK)
    p.polygon(18, 17.5, 22, 17.5, 20, 13.5)


def draw_move(p):
    p.line(12, 5, 12, 19)
    p.line(5, 12, 19, 12)
    p.polygon(12, 2, 8.8, 6, 15.2, 6)
    p.polygon(12, 22, 8.8, 18, 15.2, 18)
    p.polygon(2, 12, 6, 8.8, 6, 15.2)
    p.polygon(22, 12, 18, 8.8, 18, 15.2)


def draw_eraser(p):
    p.polygon(2, 15, 7, 10.1, 12.9, 16, 8, 21)
    p.polygon(7, 10.1, 14, 3, 20, 9, 12.9, 16, width=1.4, fill=WHITE)
    p.line(3.5, 22, 20.5, 22, width=1.2)


def draw_hand(p):
    fingers = ((8.6, 5.5), (12, 4), (15.4, 5.5))
    for x, top in fingers:
        p.rect(x - 2.1, top - 0.8, x + 2.1, 13, width=0, fill=BLACK, radius=2.1)
    p.line(8, 16.5, 4.5, 12, width=4.4)
    p.rect(5.9, 10.2, 18.3, 21.3, width=0, fill=BLACK, radius=3.8)
    for x, top in fingers:
        p.rect(x - 1.3, top, x + 1.3, 13, width=0, fill=WHITE, radius=1.3)
    p.line(8, 16.5, 4.5, 12, width=2.6, color=WHITE)
    p.rect(6.7, 11, 17.5, 20.5, width=0, fill=WHITE, radius=3)


def draw_magnifier(p):
    p.line(14.8, 14.8, 20.5, 20.5, width=3.4)
    p.circle(10, 10, 6.4, fill=WHITE)


def draw_zoom_in(p):
    draw_magnifier(p)
    p.line(7, 10, 13, 10, width=1.8)
    p.line(10, 7, 10, 13, width=1.8)


def draw_zoom_out(p):
    draw_magnifier(p)
    p.line(7, 10, 13, 10, width=1.8)


def draw_color(p):
    p.ellipse(12, 12, 9.8, 8.4, width=1.5, fill=WHITE)
    p.circle(15.6, 16.2, 1.9, width=1.2, fill=WHITE)
    for x, y, color in ((7.4, 10.4, "#E53935"), (10.6, 6.6, "#43A047"), (15.2, 7, "#1E88E5"),
                        (18, 11.2, "#FDD835"), (8, 15.2, "#8E24AA")):
        p.circle(x, y, 2, width=0.5, fill=color, color=color)


def draw_width(p):
    p.line(5, 5.5, 19, 5.5, width=1)
    p.line(5, 11, 19, 11, width=2)
    p.line(5, 18, 19, 18, width=3.6)


def draw_undo(p):
    p.line(7, 8.5, 14.5, 8.5, width=2.4)
    p.arc(14.5, 13.75, 5.25, 270, 450, width=2.4)
    p.line(14.5, 19, 7.5, 19, width=2.4)
    p.polygon(2.5, 8.5, 8.5, 4, 8.5, 13)


def draw_clear(p):
    p.rect(9.5, 3, 14.5, 6.5, width=1.5, radius=1, color=RED)
    p.line(4.5, 6.5, 19.5, 6.5, color=RED)
    p.polygon(6.3, 8.5, 17.7, 8.5, 16.4, 21, 7.6, 21, width=1.6, fill=WHITE, color=RED)
    p.line(10, 11, 10.3, 18.3, width=1.3, color=RED)
    p.line(14, 11, 13.7, 18.3, width=1.3, color=RED)


ICONS = {
    "pencil": draw_pencil,
    "line": draw_line,
    "rect": draw_rect,
    "ellipse": draw_ellipse,
    "fill": draw_fill,
    "move": draw_move,
    "eraser": draw_eraser,
    "hand": draw_hand,
    "zoom_in": draw_zoom_in,
    "zoom_out": draw_zoom_out,
    "color": draw_color,
    "width": draw_width,
    "undo": draw_undo,
    "clear": draw_clear,
}


def create_icons(master, keys, size):
    images = []
    for key in keys:
        painter = IconPainter(size)
        ICONS[key](painter)
        images.append(painter.photo(master))
    return images
