from shape import Shape
import point
import line
import rect
import ellipse
import line_oo
import cube


def shape_types():
    return list(Shape.registry.values())
