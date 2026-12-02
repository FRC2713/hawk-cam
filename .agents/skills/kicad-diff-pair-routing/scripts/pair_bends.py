"""Fillet a chosen centerline and return two rails as native line/arc point sets.

All lengths and coordinates are in mm. Looking along the supplied point order,
plus lies along (-dy, dx), i.e. left in Y-up coordinates and right on KiCad's
Y-down board. The names denote geometry, so assign P/N using the actual pads.

Example: python pair_bends.py --points "0,0 4,0 4,4" --radius 1 --width .15 --gap .15
The output is JSON. Arc start, mid and end are points on the circle.
"""

import argparse
import json
from math import atan2, cos, dist, isfinite, sin, tan


def shift(point, direction, amount):
    return (point[0] + direction[0] * amount, point[1] + direction[1] * amount)


def normal(direction):
    return (-direction[1], direction[0])


def pair_bends(points, radius, width, gap):
    """Construct concentric constant-gap fillets. Board clearance is caller-checked."""
    points = [tuple(point) for point in points]
    if len(points) < 2 or any(len(p) != 2 or not all(map(isfinite, p)) for p in points):
        raise ValueError("supply at least two finite (x, y) points")
    if not all(isfinite(v) and v > 0 for v in (radius, width, gap)):
        raise ValueError("centerline radius, track width and edge gap must be positive")

    offset = (width + gap) / 2
    tolerance = 1e-9  # mm, below KiCad coordinate resolution
    directions = []
    lengths = []
    for a, b in zip(points, points[1:]):
        length = dist(a, b)
        if length <= tolerance:
            raise ValueError("consecutive points coincide")
        lengths.append(length)
        directions.append(((b[0] - a[0]) / length, (b[1] - a[1]) / length))

    trims = [0.0] * len(points)
    turns = {}
    for i, (u, v) in enumerate(zip(directions, directions[1:]), 1):
        cross = u[0] * v[1] - u[1] * v[0]
        dot = u[0] * v[0] + u[1] * v[1]
        if abs(cross) <= 1e-12:
            if dot < 0:
                raise ValueError(f"centerline reverses at point {i}")
            continue
        if radius <= offset + width / 2:
            raise ValueError("inner copper edge needs a positive bend radius")
        angle = atan2(cross, dot)
        trims[i] = radius * tan(abs(angle) / 2)
        turns[i] = angle

    for i, length in enumerate(lengths):
        if trims[i] + trims[i + 1] > length + tolerance:
            raise ValueError(f"fillets need more room on segment {i}")

    def rail(lateral):
        geometry = []
        for i, direction in enumerate(directions):
            n = normal(direction)
            a = shift(points[i], direction, trims[i])
            b = shift(points[i + 1], direction, -trims[i + 1])
            start = shift(a, n, lateral)
            end = shift(b, n, lateral)
            if dist(start, end) > tolerance:
                geometry.append(dict(kind="line", start=start, end=end))
            angle = turns.get(i + 1)
            if angle is None:
                continue

            sign = 1 if angle > 0 else -1
            center = shift(b, n, sign * radius)
            rail_radius = radius - sign * lateral
            # Rotate the start radius through half the signed sweep for KiCad's mid.
            half = angle / 2
            mid_normal = (n[0] * cos(half) - n[1] * sin(half),
                          n[0] * sin(half) + n[1] * cos(half))
            mid = shift(center, mid_normal, -sign * rail_radius)
            next_direction = directions[i + 1]
            exit_point = shift(points[i + 1], next_direction, trims[i + 1])
            arc_end = shift(exit_point, normal(next_direction), lateral)
            geometry.append(dict(kind="arc", start=end, mid=mid, end=arc_end,
                                 radius=rail_radius))
        return geometry

    return {"plus": rail(offset), "minus": rail(-offset)}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--points", required=True, help='quoted list of "x,y x,y ..." in mm')
    parser.add_argument("--radius", required=True, type=float, help="centerline radius in mm")
    parser.add_argument("--width", required=True, type=float, help="width of each rail in mm")
    parser.add_argument("--gap", required=True, type=float, help="copper edge gap in mm")
    args = parser.parse_args()
    try:
        vertices = [tuple(map(float, point.split(","))) for point in args.points.split()]
        result = pair_bends(vertices, args.radius, args.width, args.gap)
    except ValueError as error:
        parser.error(str(error))
    print(json.dumps(result, indent=2))
