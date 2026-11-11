from rect import RectShape
from line import LineShape


class CubeShape(RectShape, LineShape):
    NAME = "Куб"
    ICON = "cube"
    COLOR = "#0050a0"

    def show(self, canvas, rubber=False):
        x1, y1, x2, y2 = self.coords()
        d = min(abs(x2 - x1), abs(y2 - y1)) // 3
        front = (x1, y1, x2, y2)
        back = (x1 + d, y1 - d, x2 + d, y2 - d)

        for rect in (front, back):
            self.set(*rect)
            RectShape.show(self, canvas, rubber)

        for (ax, ay), (bx, by) in zip(self._corners(front), self._corners(back)):
            self.set(ax, ay, bx, by)
            LineShape.show(self, canvas, rubber)

        self.set(x1, y1, x2, y2)

    @staticmethod
    def _corners(rect):
        x1, y1, x2, y2 = rect
        return (x1, y1), (x2, y1), (x2, y2), (x1, y2)
