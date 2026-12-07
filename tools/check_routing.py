"""Check hawk-cam return paths, bypass connections and ordinary track escapes."""

import argparse
import heapq
import math
from collections import defaultdict
from pathlib import Path

import pcbnew as pcb

from routing_angles import angle_runs


REFERENCE = {pcb.F_Cu: pcb.In1_Cu, pcb.B_Cu: pcb.In2_Cu}
EDGE_CLASSES = {"CSI_100ohm", "USB_90ohm"}
CONTROLLED = EDGE_CLASSES | {"FSPI_50ohm", "Camera_MCLK", "Crystal"}
PLANE_MARGIN = pcb.FromMM(1.016)  # Rockchip's 40 mil, measured from the track edge
STITCH_RADIUS = pcb.FromMM(1.0)
BYPASS_LIMIT = pcb.FromMM(3.0)
BUCKS = (("U3", "C48"), ("U4", "C51"), ("U6", "C45"), ("U8", "C72"))
POLYGON_ERROR = pcb.FromMM(0.001)


def refill(board):
    if not board.BuildConnectivity() or not pcb.ZONE_FILLER(board).Fill(board.Zones()):
        raise RuntimeError("KiCad could not refill the board")
    if not board.BuildConnectivity():
        raise RuntimeError("KiCad could not rebuild connectivity after refill")


def filled_copper(board, net, layer):
    copper = pcb.SHAPE_POLY_SET()
    for zone in board.Zones():
        if zone.GetIsRuleArea() or zone.GetNetname() != net or not zone.IsOnLayer(layer):
            continue
        fill = pcb.SHAPE_POLY_SET(zone.GetFilledPolysList(layer))
        for index in reversed(range(fill.OutlineCount())):
            if zone.IsIsland(layer, index):
                fill.DeletePolygon(index)
        fill.Unfracture()  # Restore holes from KiCad's linked fill contours.
        copper.BooleanAdd(fill)
    return copper


def shape(item, layer, margin=0):
    polygon = pcb.SHAPE_POLY_SET()
    item.TransformShapeToPolygon(polygon, layer, margin, POLYGON_ERROR, pcb.ERROR_OUTSIDE)
    return polygon


def touches_fill(item, layer, copper):
    land = shape(item, layer)
    land.BooleanIntersection(copper)
    return not land.IsEmpty()


def ground_planes(board):
    header = board.FindFootprintByReference("J2")
    anchor = header.FindPadByNumber("1") if header else None
    planes = {}
    for layer in REFERENCE.values():
        copper = filled_copper(board, "GND", layer)
        if (anchor is None or anchor.GetNetname() != "GND" or not anchor.IsOnLayer(layer)
                or not board.GetConnectivity().IsConnectedOnLayer(anchor, layer)):
            copper = pcb.SHAPE_POLY_SET()
        else:
            for i in reversed(range(copper.OutlineCount())):
                if not touches_fill(anchor, layer, copper.UnitSet(i)):
                    copper.DeletePolygon(i)
        planes[layer] = copper
    return planes


def distance(a, b):
    return math.hypot(a.x - b.x, a.y - b.y)


def location(point):
    return f"({pcb.ToMM(point.x):.3f}, {pcb.ToMM(point.y):.3f}) mm"


def local_copper(board, pad, layer):
    # Only nearby copper can participate in a path of at most BYPASS_LIMIT.
    window = pad.GetBoundingBox()
    window.Inflate(BYPASS_LIMIT)
    copper = filled_copper(board, pad.GetNetname(), layer)
    clip = pcb.SHAPE_POLY_SET()
    clip.NewOutline()
    for point in (window.GetOrigin(), pcb.VECTOR2I(window.GetRight(), window.GetTop()),
                  window.GetEnd(), pcb.VECTOR2I(window.GetLeft(), window.GetBottom())):
        clip.Append(point)
    copper.BooleanIntersection(clip)
    for item in (*board.GetPads(), *board.GetTracks()):
        if item.GetNetCode() != pad.GetNetCode() or not item.IsOnLayer(layer):
            continue
        if window.Intersects(item.GetBoundingBox()):
            copper.BooleanAdd(shape(item, layer))
    return copper


def short_copper_path(copper, start, end):
    """Prove a same-layer 0.10 mm corridor of at most 3 mm, including turns."""
    step = pcb.FromMM(0.05)
    diagonal = math.sqrt(2) * step
    # Two neighboring samples can be joined anywhere between their centers.
    # The extra half diagonal keeps the entire connecting strip inside copper.
    copper = pcb.SHAPE_POLY_SET(copper)
    copper.Deflate(pcb.FromMM(0.05) + math.ceil(diagonal / 2) + POLYGON_ERROR,
                   pcb.CORNER_STRATEGY_ROUND_ALL_CORNERS, POLYGON_ERROR)
    if not copper.Contains(start) or not copper.Contains(end):
        return False
    costs = {(0, 0): 0}
    queue = [(distance(start, end), 0, 0, 0)]
    while queue:
        estimate, cost, i, j = heapq.heappop(queue)
        if estimate > BYPASS_LIMIT:
            break
        if cost > costs[i, j]:
            continue
        if estimate - cost <= diagonal:
            return True
        for dx, dy in ((-1, -1), (-1, 0), (-1, 1), (0, -1),
                       (0, 1), (1, -1), (1, 0), (1, 1)):
            key = i + dx, j + dy
            new_cost = cost + (diagonal if dx and dy else step)
            if new_cost >= costs.get(key, math.inf):
                continue
            p = pcb.VECTOR2I(start.x + key[0] * step, start.y + key[1] * step)
            estimate = new_cost + distance(p, end)
            if estimate <= BYPASS_LIMIT and copper.Contains(p):
                costs[key] = new_cost
                heapq.heappush(queue, (estimate, new_cost, *key))
    return False


def check_bypasses(board, issues):
    connectivity = board.GetConnectivity()
    pending = 0
    for regulator, capacitor in BUCKS:
        reg = board.FindFootprintByReference(regulator)
        cap = board.FindFootprintByReference(capacitor)
        if reg is None or cap is None:
            issues.append(f"Missing footprint for {regulator} to {capacitor} bypass check")
            continue
        for pin, terminal, net in (("6", "1", "VSYS_5V"), ("4", "2", "GND")):
            a, b = reg.FindPadByNumber(pin), cap.FindPadByNumber(terminal)
            endpoints = f"{regulator}-{pin} to {capacitor}-{terminal}"
            if (a is None or b is None or a.GetNetname() != net or b.GetNetname() != net
                    or reg.GetLayer() != cap.GetLayer()):
                issues.append(f"{endpoints} must be on {net} and on the same component side")
                continue
            if not any(p.m_Uuid == b.m_Uuid for p in connectivity.GetConnectedItems(a)):
                pending += 1  # The native DRC reports this airwire.
                continue
            explicit = connectivity.GetConnectedItems(a, pcb.EXCLUDE_ZONES)
            if any(p.m_Uuid == b.m_Uuid for p in explicit):
                continue  # KiCad measures routed length and via count for this pin pair.
            copper = local_copper(board, a, reg.GetLayer())
            if not short_copper_path(copper, a.GetPosition(), b.GetPosition()):
                issues.append(f"{endpoints} lacks a verified same-side pour path within 3 mm")
    return pending


def check_d1(board, gnd_vias, grounded, issues):
    footprint = board.FindFootprintByReference("D1")
    if footprint is None:
        issues.append("Missing D1 ESD footprint")
        return 0
    side = footprint.GetLayer()
    populated = 0
    for number in ("3", "8"):
        name = f"D1 pad {number} GND return"
        area = next((z for z in footprint.Zones() if z.GetZoneName() == name), None)
        pad = footprint.FindPadByNumber(number)
        if area is None or pad is None or pad.GetNetname() != "GND":
            issues.append(f"D1-{number} needs its GND pad and footprint rule area '{name}'")
            continue
        candidates = []
        for via in gnd_vias:
            outside = shape(via, side)
            outside.BooleanSubtract(area.Outline())
            if outside.IsEmpty():
                candidates.append(via)
        if not candidates:
            continue  # The native pad-anchored via count reports this.
        populated += 1
        copper = local_copper(board, pad, side)
        if not any(via.m_Uuid.AsString() in grounded and
                   short_copper_path(copper, pad.GetPosition(), via.GetPosition())
                   for via in candidates):
            issues.append(f"D1-{number} needs a local GND connection to a via bonded to both planes")
    return populated


def missing_reference(track, plane, margin):
    outside = shape(track, track.GetLayer(), margin)
    outside.BooleanSubtract(plane)
    if not outside.IsEmpty():
        point = outside.COutline(0).CPoint(0)
        return pcb.VECTOR2I(point.x, point.y)
    return None


def reference_at_transitions(board, vias, original):
    # The pair's own barrels make unavoidable antipads. Restore copper only
    # within the stitching radius, and only where it really fills without them.
    near_vias = pcb.SHAPE_POLY_SET()
    for via in vias:
        radius = via.GetWidth(pcb.F_Cu) // 2
        near_vias.BooleanAdd(shape(via, pcb.F_Cu, max(0, STITCH_RADIUS - radius)))
    for via in vias:
        board.Remove(via)
    try:
        refill(board)
        reference = ground_planes(board)
        for layer, copper in reference.items():
            copper.BooleanIntersection(near_vias)
            copper.BooleanAdd(original[layer])
        return reference
    finally:
        for via in vias:
            board.Add(via)


def check_signals(board, tracks, planes, stitches, issues):
    routes = defaultdict(list)
    transitions = defaultdict(list)
    for item in tracks:
        classes = set(item.GetNetClassName().split(","))
        if not classes.intersection(CONTROLLED):
            continue
        mate = board.DpCoupledNet(item.GetNet())
        group = tuple(sorted({item.GetNetname(), mate.GetNetname()})) if mate else (item.GetNetname(),)
        if isinstance(item, pcb.PCB_VIA):
            transitions[group].append(item)
            pos = item.GetPosition()
            nearest = min((distance(pos, via.GetPosition()) for via in stitches), default=math.inf)
            if nearest > STITCH_RADIUS:
                detail = (f"nearest {nearest / 1e6:.3f} mm" if math.isfinite(nearest)
                          else "no GND via bonded to both planes")
                issues.append(f"{item.GetNetname()} via at {location(pos)} needs a GND stitch within 1 mm ({detail})")
        elif item.GetLayer() in REFERENCE:
            routes[group].append((item, PLANE_MARGIN if classes.intersection(EDGE_CLASSES) else 0))
    for group, segments in routes.items():
        affected = []
        for track, margin in segments:
            layer = REFERENCE[track.GetLayer()]
            point = missing_reference(track, planes[layer], margin)
            if point is not None:
                affected.append((track, layer, margin, point))
        if affected and transitions[group]:
            reference = reference_at_transitions(board, transitions[group], planes)
            checked = []
            for track, layer, margin, _ in affected:
                point = missing_reference(track, reference[layer], margin)
                if point is not None:
                    checked.append((track, layer, margin, point))
            affected = checked
        for track, layer, margin, point in affected:
            need = "40 mil of GND margin" if margin else "continuous GND under the trace"
            issues.append(f"{track.GetNetname()} on {board.GetLayerName(track.GetLayer())} needs "
                          f"{need} on {board.GetLayerName(layer)} near {location(point)}")
    return sum(map(len, routes.values())), sum(map(len, transitions.values()))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("board", nargs="?", type=Path,
                        default=Path(__file__).resolve().parents[1] / "hawk-cam.kicad_pcb")
    path = parser.parse_args().board.resolve()
    if path.suffix != ".kicad_pcb" or not all(
            path.with_suffix(ext).is_file() for ext in (".kicad_pcb", ".kicad_pro", ".kicad_dru")):
        parser.error("supply the project board with its adjacent .kicad_pro and .kicad_dru files")
    board = pcb.LoadBoard(str(path))
    refill(board)
    planes = ground_planes(board)
    issues = [f"No GND fill connected to J2-1 on {board.GetLayerName(l)}"
              for l, p in planes.items() if p.IsEmpty()]
    tracks = list(board.GetTracks())
    gnd_vias = [t for t in tracks if isinstance(t, pcb.PCB_VIA) and t.GetNetname() == "GND"]
    stitches = [via for via in gnd_vias if all(
        via.FlashLayer(layer) and board.GetConnectivity().IsConnectedOnLayer(via, layer)
        and touches_fill(via, layer, copper) for layer, copper in planes.items())]
    pending = check_bypasses(board, issues)
    d1_vias = check_d1(board, gnd_vias, {v.m_Uuid.AsString() for v in stitches}, issues)
    segments, vias = check_signals(board, tracks, planes, stitches, issues)
    escapes = list(angle_runs(board, CONTROLLED))
    angle_issues = [escape.describe() for escape in escapes if not escape.allowed]
    for message in sorted(issues):
        print(message)
    print(f"{len(issues)} return-path findings, {segments} controlled track segments/arcs, "
          f"{vias} controlled vias, {d1_vias}/2 D1 via areas populated, {pending}/8 bypass paths still open.")
    for message in sorted(angle_issues):
        print(message)
    print(f"{len(angle_issues)} ordinary routing angle findings, "
          f"{len(escapes) - len(angle_issues)} off-angle pad/via escapes within 1 mm.")
    return int(bool(issues or angle_issues))


if __name__ == "__main__":
    raise SystemExit(main())
