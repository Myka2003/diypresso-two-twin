"""FreeCAD / OCCT solids. Units: mm. Reference geometry, not vendor drawings."""
import math
from dataclasses import dataclass
from itertools import combinations
import FreeCAD as App
import Part

V = App.Vector


@dataclass
class Item:
    label: str
    shape: object
    role: str
    step: int = 1
    moving: bool = False


def box(size, center):
    return Part.makeBox(*size, V(*(c - d/2 for d, c in zip(size, center))))


def cylinder(d, length, center, axis=(0, 0, 1)):
    n = V(*axis)
    return Part.makeCylinder(d/2, length, V(*center)-n*(length/2), n)


def shaft(d, length, center):
    return cylinder(d, length, center, (1, 0, 0))


def prism(points, delta):
    loop = Part.makePolygon([V(*p) for p in [*points, points[0]]])
    return Part.Face(loop).extrude(V(*delta))


def profile20(start, end):
    """Approximate four-slot 2020. T-slot mouth 6; NOT for threading/fit decisions."""
    a, b = V(*start), V(*end)
    L = (b-a).Length
    # One continuous outline avoids false solid intersections at the slot lips.
    side = [(-10, -10), (-3, -10), (-3, -8), (-6, -8), (-6, -7),
            (-3, -4), (3, -4), (6, -7), (6, -8), (3, -8), (3, -10)]
    pts = []
    for _ in range(4):
        pts.extend((x, y, 0) for x, y in side)
        side = [(-y, x) for x, y in side]
    s = prism(pts, (0, 0, L)).cut(Part.makeCylinder(2.5, L+2, V(0, 0, -1)))
    s.Placement = App.Placement(a, App.Rotation(V(0, 0, 1), b-a))
    return s


def interference(items, offset=0):
    """Positive common volume (mm³) only: mating/touching faces are allowed."""
    bodies = []
    for obj in items:
        shape = obj.shape.copy()
        if obj.moving:
            shape.translate(V(offset, 0, 0))
        bodies.append((obj.label, shape, shape.BoundBox))
    hits = []
    for (na, a, u), (nb, b, v) in combinations(bodies, 2):
        if any(min(getattr(u, k+'Max'), getattr(v, k+'Max')) -
               max(getattr(u, k+'Min'), getattr(v, k+'Min')) <= 1e-6 for k in 'XYZ'):
            continue
        volume = a.common(b).Volume
        if not math.isfinite(volume):
            raise ValueError(f'Invalid common volume: {na}, {nb}')
        if volume > 1e-4:
            hits.append((na, nb, round(volume, 4)))
    return hits
