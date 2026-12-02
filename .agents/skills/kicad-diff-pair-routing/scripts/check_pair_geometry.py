"""Audit point-to-point track chains and their same-net via exits in KiCad 10."""

import argparse
import cmath
import math
import sys
from collections import defaultdict
from pathlib import Path

try:
    import pcbnew as pcb
except ImportError:
    sys.exit("Use the Python interpreter supplied with KiCad 10 (pcbnew required).")


def xy(point):
    return complex(point.x, point.y)  # All geometry uses KiCad integer units.


def location(point):
    return f"({pcb.ToMM(int(point.real)):.6f}, {pcb.ToMM(int(point.imag)):.6f}) mm"


def pad_name(pad):
    return f"{pad.GetParentFootprint().GetReference()}.{pad.GetNumber()}"


def ordered_chain(board, pads, tracks, vias):
    """Require exact endpoint joins and a single path using every selected item."""
    incident = defaultdict(list)
    layers_at = defaultdict(set)
    edges = []

    def edge(item, start, end):
        if start == end:
            raise ValueError(f"zero-length edge at {location(start[0])}")
        incident[start].append(len(edges))
        incident[end].append(len(edges))
        edges.append((item, start, end))

    for track in tracks:
        layer = track.GetLayer()
        start, end = xy(track.GetStart()), xy(track.GetEnd())
        edge(track, (start, layer), (end, layer))
        layers_at[start].add(layer)
        layers_at[end].add(layer)

    for via in vias:
        center = xy(via.GetPosition())
        layers = sorted(layer for layer in layers_at[center] if via.IsOnLayer(layer))
        if len(layers) != 2:
            raise ValueError(f"via at {location(center)} joins {len(layers)} routed layers "
                             "(requires two track endpoints on distinct layers)")
        edge(via, (center, layers[0]), (center, layers[1]))

    ends = []
    for (point, layer), neighbors in incident.items():
        if len(neighbors) == 1:
            ends.append((point, layer))
        elif len(neighbors) != 2:
            raise ValueError(f"{len(neighbors)} branches at {location(point)} "
                             f"on {board.GetLayerName(layer)}")
    if len(ends) != 2:
        raise ValueError(f"expected two route ends, found {len(ends)}")

    pad_ends = []
    for pad in pads:
        hits = []
        for point, layer in ends:
            pos = pcb.VECTOR2I(int(point.real), int(point.imag))
            if pad.IsOnLayer(layer) and pad.GetEffectiveShape(layer).Collide(pos):
                hits.append((point, layer))
        if len(hits) != 1:
            raise ValueError(f"{pad_name(pad)} contains {len(hits)} route ends, expected one")
        pad_ends.append(hits[0])
    if pad_ends[0] == pad_ends[1]:
        raise ValueError("both pads contain the same route end")

    chain = []
    node = pad_ends[0]
    previous = None
    while node != pad_ends[1]:
        index = next(i for i in incident[node] if i != previous)
        item, start, end = edges[index]
        chain.append((item, node == start))
        node = end if node == start else start
        previous = index
    if len(chain) != len(edges):
        raise ValueError("disconnected copper loop in addition to the pad-to-pad path")
    return chain


def arc_sweep(track, start, end):
    mid = xy(track.GetMid())
    if mid in (start, end):
        raise ValueError(f"degenerate arc at {location(start)}")
    sweep = 2 * cmath.phase((end - mid) / (mid - start))
    if sweep == 0 or abs(sweep) == math.tau:
        raise ValueError(f"collinear arc at {location(start)}")
    return sweep


def check_tangents(board, chain, tolerance):
    issues = []
    previous_heading = None
    for item, forward in chain:
        if isinstance(item, pcb.PCB_VIA):
            previous_heading = None
            continue
        start, end = xy(item.GetStart()), xy(item.GetEnd())
        if not forward:
            start, end = end, start
        chord = cmath.phase(end - start)
        half_sweep = arc_sweep(item, start, end) / 2 if isinstance(item, pcb.PCB_ARC) else 0
        if previous_heading is not None:
            turn = math.remainder(chord - half_sweep - previous_heading, math.tau)
            angle = abs(math.degrees(turn))
            if angle > tolerance:
                issues.append(("FAIL", f"{board.GetLayerName(item.GetLayer())} join "
                               f"{location(start)} changes heading by {angle:.3f} degrees "
                               f"(tolerance {tolerance:g} degrees)"))
        previous_heading = chord + half_sweep
    return issues


def distance_extrema(track, forward, center):
    """Distances in traversal order at endpoints and all radial turning points.

    Contact with a circular via can change only between consecutive extrema.
    This also catches a tangent or a second contact inside one long arc.
    """
    start, end = xy(track.GetStart()), xy(track.GetEnd())
    if not forward:
        start, end = end, start
    yield abs(start - center)
    if track.Type() == pcb.PCB_TRACE_T:
        vector = end - start
        fraction = ((center - start) / vector).real
        if 0 < fraction < 1:
            yield abs(start + fraction * vector - center)
    else:
        # Use all three original points. Reversing the endpoints reverses the
        # signed sweep, including on arcs that traverse more than a semicircle.
        sweep = arc_sweep(track, start, end)
        origin = start + (end - start) / (1 - cmath.exp(1j * sweep))
        radius = abs(start - origin)
        offset = abs(center - origin)
        if offset:
            phase = cmath.phase((center - origin) / (start - origin))
            extrema = []
            for angle, distance in ((phase, abs(offset - radius)),
                                    (phase + math.pi, offset + radius)):
                fraction = (angle % math.copysign(math.tau, sweep)) / sweep
                if 0 < fraction < 1:
                    extrema.append((fraction, distance))
            for _, distance in sorted(extrema):
                yield distance
    yield abs(end - center)


def check_exit(board, via, outward):
    center = xy(via.GetPosition())
    exited = False
    issues = []
    for item, forward in outward:
        if isinstance(item, pcb.PCB_VIA) or not via.IsOnLayer(item.GetLayer()):
            exited = True
            continue
        layer = item.GetLayer()
        shape = via.GetEffectiveShape(layer)
        if shape.Type() != pcb.SH_CIRCLE:
            raise ValueError(f"unsupported noncircular via on {board.GetLayerName(layer)}")
        circle = pcb.Cast_to_SHAPE_CIRCLE(shape)
        if xy(circle.GetCenter()) != center:
            raise ValueError(f"unsupported offset via land at {location(center)}")
        limit = circle.GetRadius() + item.GetWidth() / 2
        contact = False
        reentry = False
        for distance in distance_extrema(item, forward, center):
            if distance <= limit:
                contact = True
                reentry |= exited
            else:
                exited = True
        group = item.GetParentGroup()
        reason = []
        if reentry:
            reason.append("re-enters via copper after exit")
        if contact and group and group.AsEdaItem().Type() == pcb.PCB_GENERATOR_T:
            if reentry:
                reason.append(f"via touches generated member ({group.GetName()})")
            else:
                reason.append(f"continuous via contact extends into generated lead-in "
                              f"({group.GetName()})")
        if reason:
            detail = (f"{board.GetLayerName(layer)} via {location(center)}, "
                      f"{item.GetClass()} {item.m_Uuid.AsString()} " + ", ".join(reason))
            issues.append(("FAIL" if reentry else "REVIEW", detail))
    return issues


def other_copper_items(board):
    yield from board.Zones()
    yield from board.GetDrawings()
    for footprint in board.GetFootprints():
        yield from footprint.Zones()
        yield from footprint.GraphicalItems()


def audit(board, net, tangent_tolerance=None):
    pads = sorted((p for p in board.GetPads() if p.GetNetname() == net), key=pad_name)
    if not net or len(pads) != 2:
        raise ValueError(f"requires exactly two physical pads, found {len(pads)}")
    for item in other_copper_items(board):
        if getattr(item, "GetNetname", lambda: None)() == net:
            raise ValueError(f"unsupported net-bearing {item.GetClass()} {item.m_Uuid.AsString()}")
    tracks, vias = [], []
    for item in board.GetTracks():
        if item.GetNetname() != net:
            continue
        if isinstance(item, pcb.PCB_VIA):
            vias.append(item)
        elif item.Type() in (pcb.PCB_TRACE_T, pcb.PCB_ARC_T):
            tracks.append(item)
        else:
            raise ValueError(f"unsupported routed item {item.GetClass()}")
    chain = ordered_chain(board, pads, tracks, vias)
    connected = {i.m_Uuid.AsString() for i in board.GetConnectivity().GetConnectedItems(
        pads[0], pcb.EXCLUDE_ZONES)}
    if any(i.m_Uuid.AsString() not in connected for i in [pads[1], *tracks, *vias]):
        raise ValueError("KiCad connectivity does not reach every item and the second pad")

    issues = check_tangents(board, chain, tangent_tolerance) if tangent_tolerance is not None else []
    for index, (item, _) in enumerate(chain):
        if isinstance(item, pcb.PCB_VIA):
            backward = ((t, not forward) for t, forward in reversed(chain[:index]))
            issues.extend(check_exit(board, item, backward))
            issues.extend(check_exit(board, item, chain[index + 1:]))
    print(f"{net}  {pad_name(pads[0])} -> {pad_name(pads[1])}  "
          f"tracks/arcs={len(tracks)}  vias={len(vias)}")
    return issues


def main():
    parser = argparse.ArgumentParser(description=__doc__, epilog=(
        "Supports two-pad nets routed as a single chain of endpoint-joined lines, "
        "circular arcs and centered circular vias. Each via must connect exactly "
        "two routed layers. A route end must lie inside each pad. REVIEW marks "
        "continuous terminal contact with generated copper, which can be intentional. "
        "FAIL marks an abrupt track join, via re-entry, invalid topology or unsupported routing. "
        "Exit 1 for either severity, 0 when all selected nets pass."))
    parser.add_argument("board", type=Path)
    parser.add_argument("--net", action="append", required=True,
                        help="exact name of a two-pad net (repeat for both polarities)")
    parser.add_argument("--tangent-tolerance-deg", type=float, default=1.0,
                        help="largest permitted centerline heading change at a join (default: 1 degree)")
    args = parser.parse_args()
    if not 0 <= args.tangent_tolerance_deg <= 180:
        parser.error("angle tolerance must be between 0 and 180 degrees")
    if not args.board.is_file():
        parser.error(f"board file does not exist: {args.board}")
    try:
        board = pcb.LoadBoard(str(args.board.resolve()))
        if not board.BuildConnectivity():
            raise ValueError("KiCad could not build connectivity")
    except (OSError, RuntimeError, ValueError) as exc:
        parser.exit(2, f"Cannot load board: {exc}\n")
    needs_attention = False
    for net in dict.fromkeys(args.net):
        try:
            issues = audit(board, net, args.tangent_tolerance_deg)
        except (ValueError, RuntimeError) as exc:
            issues = [("FAIL", str(exc))]
        for severity, issue in issues:
            print(f"{severity} {net}: {issue}")
        needs_attention |= bool(issues)
    return int(needs_attention)


if __name__ == "__main__":
    sys.exit(main())
