from line import LineShape
from ellipse import EllipseShape


class LineOOShape(LineShape, EllipseShape):
    NAME = "Лінія з кружечками"
    ICON = "lineoo"
    COLOR = "#a00000"
    FILL = "#ffd700"
    RADIUS = 7

    def show(self, canvas, rubber=False):
        x1, y1, x2, y2 = self.coords()
        LineShape.show(self, canvas, rubber)
        for x, y in ((x1, y1), (x2, y2)):
            self.set(x, y, x + self.RADIUS, y + self.RADIUS)
            EllipseShape.show(self, canvas, rubber)
        self.set(x1, y1, x2, y2)
