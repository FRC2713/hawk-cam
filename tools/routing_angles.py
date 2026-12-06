"""Check complete non-octilinear escapes on ordinary copper in a KiCad board."""

from bisect import bisect_left
from collections import defaultdict, namedtuple
from dataclasses import dataclass
from itertools import chain
import heapq
import math

import pcbnew as pcb


@dataclass(frozen=True)
class AngleRun:
    net: str
    layer: str
    at: tuple
    tracks: tuple
    length_nm: float
    terminal: str | None
    ambiguous_split: bool
    unresolved_arc: bool = False

    @property
    def allowed(self):
        return not self.unresolved_arc and self.length_nm <= pcb.FromMM(1.0) + 1e-6  # Roundoff only.

    def describe(self):
        location = f"({self.at[0] / 1e6:.3f}, {self.at[1] / 1e6:.3f}) mm"
        if self.unresolved_arc:
            detail = "has a non-endpoint copper contact on an arc that requires review"
        elif self.terminal is None:
            detail = "has no explicit same-layer track path to a pad or via"
        else:
            detail = f"measures {self.length_nm / 1e6:.4f} mm from {self.terminal} (limit 1 mm)"
        review = " (review the connected branches or short intervening ordinary copper)" if self.ambiguous_split else ""
        return f"Off-angle escape on {self.net}, {self.layer}, at {location} {detail}{review}"


Section = namedtuple("Section", ("source", "ends", "length", "off_angle", "radius"))


def is_off_angle(track):
    if isinstance(track, pcb.PCB_ARC):
        return True
    delta = track.GetEnd() - track.GetStart()
    return delta.x != 0 and delta.y != 0 and abs(delta.x) != abs(delta.y)


def copper_contacts(board, tracks):
    # Two same-net traces can meet through rounded ends or intersect mid-span.
    # KiCad identifies the direct electrical contact; SEG locates its centerlines.
    items = {t.m_Uuid.AsString(): t for t in tracks}
    extra, gaps, unresolved = defaultdict(set), set(), set()
    for uid, track in items.items():
        ends = {tuple(track.GetStart()), tuple(track.GetEnd())}
        for contact in board.GetConnectivity().GetConnectedTracks(track):
            oid = contact.m_Uuid.AsString()
            if oid <= uid or oid not in items:
                continue
            other = items[oid]  # The connectivity API may return a base-class proxy for an arc.
            if ends.intersection((tuple(other.GetStart()), tuple(other.GetEnd()))):
                continue
            if isinstance(track, pcb.PCB_ARC) or isinstance(other, pcb.PCB_ARC):
                unresolved.update((uid, oid))
                continue
            first = pcb.SEG(track.GetStart(), track.GetEnd())
            second = pcb.SEG(other.GetStart(), other.GetEnd())
            foot = first.NearestPoint(second)
            u, v = tuple(foot), tuple(second.NearestPoint(foot))
            extra[uid].add(u)
            extra[oid].add(v)
            if u != v:
                gaps.add(tuple(sorted((u, v))))
    return extra, gaps, unresolved


def section_graph(tracks, terminals, extra, off_angle_ids):
    # Split at exact tee and terminal centers inside a segment as well as at its ends.
    sites = {tuple(p) for t in tracks for p in (t.GetStart(), t.GetEnd())}
    sites.update(tuple(t.GetPosition()) for t in terminals)
    edges, at = [], defaultdict(list)
    for t in tracks:
        a, b = tuple(t.GetStart()), tuple(t.GetEnd())
        dx, dy = b[0] - a[0], b[1] - a[1]
        curved = isinstance(t, pcb.PCB_ARC)
        if a == b and not curved:
            continue
        uid = t.m_Uuid.AsString()
        splits = [a, b]
        if not curved:
            end = dx * dx + dy * dy
            interior = set(extra[uid]) - {a, b}
            for v in sites:
                x, y = v[0] - a[0], v[1] - a[1]
                if x * dy == y * dx and 0 < x * dx + y * dy < end:
                    interior.add(v)
            splits.extend(interior)
            splits.sort(key=lambda p: (p[0] - a[0]) * dx + (p[1] - a[1]) * dy)
        for u, v in zip(splits, splits[1:]):
            idx = len(edges)
            length = t.GetLength() if curved else math.dist(u, v)
            edges.append(Section(uid, (u, v), length, uid in off_angle_ids, t.GetWidth() // 2))
            at[u].append(idx)
            at[v].append(idx)
    return edges, at


def terminal_nodes(terminals, at, edges, layer):
    # Accept explicit terminal centers and track ends landing off-center. A vertex
    # merely inside the same pad cannot repeatedly restart the escape budget.
    nodes = {}
    for item in terminals:
        center = tuple(item.GetPosition())
        via = isinstance(item, pcb.PCB_VIA)
        label = (f"via ({center[0] / 1e6:.3f}, {center[1] / 1e6:.3f}) mm" if via
                 else f"{item.GetParentFootprint().GetReference()}-{item.GetNumber()}")
        shape, box = item.GetEffectiveShape(layer), item.GetBoundingBox()
        picks, inside = [], []
        for point, incident in at.items():
            radius = max(edges[i].radius for i in incident)
            x, y = point
            if not (box.GetLeft() - radius <= x <= box.GetRight() + radius and
                    box.GetTop() - radius <= y <= box.GetBottom() + radius):
                continue
            p = pcb.VECTOR2I(x, y)
            if not shape.Collide(p, radius + 1):
                continue
            distance = math.dist(point, center)
            on_land = shape.Collide(p)
            # Find the tip-to-land gap in integer nanometres. Via entries start at the barrel center.
            offset = distance if via else bisect_left(range(radius + 2), True,
                                                      key=lambda gap: shape.Collide(p, gap))
            if point == center or len(incident) == 1:
                picks.append((point, offset))
            elif on_land:
                inside.append((distance, point, offset))
        if not picks and inside:
            _, point, offset = min(inside)
            picks.append((point, offset))
        for point, offset in picks:
            if point not in nodes or offset < nodes[point][0]:
                nodes[point] = (offset, label)
    return nodes


def distances_to_terminals(edges, at, terminals):
    # Every connected piece, including horizontal/vertical/45-degree approaches,
    # consumes part of the same allowance. Zone contact supplies no such evidence.
    result = dict(terminals)
    queue = [(distance, vertex) for vertex, (distance, _) in result.items()]
    heapq.heapify(queue)
    while queue:
        distance, point = heapq.heappop(queue)
        if distance != result[point][0]:
            continue
        for idx in at[point]:
            edge = edges[idx]
            u, v = edge.ends
            neighbor = u if point == v else v
            length = distance + edge.length
            if neighbor not in result or length < result[neighbor][0]:
                result[neighbor] = (length, result[point][1])
                heapq.heappush(queue, (length, neighbor))
    return result


def joined_sections(edges, at, terminals, owners=None):
    # Two irregular terminal runs separated only by a short ordinary bit can be
    # pieces of one escape. Charge the entire intervening run, even if subdivided.
    unusual = {i for i, edge in enumerate(edges) if edge.off_angle}
    junctions = {v for i in unusual for v in edges[i].ends} - terminals.keys()
    joined = set(unusual)
    for start in junctions:
        queue, seen = [(0, start, ())], set()
        while queue:
            length, vertex, path = heapq.heappop(queue)
            if vertex in seen:
                continue
            seen.add(vertex)
            if path and vertex in junctions:
                # Ignore cap shortcuts back to an already continuous escape.
                # The centerline path through that same escape was counted once.
                if owners is None or owners[start] != owners[vertex]:
                    joined.update(path)
                continue
            for i in at[vertex]:
                edge = edges[i]
                u, v = edge.ends
                target = v if u == vertex else u
                distance = length + edge.length
                if not edge.off_angle and target not in seen and target not in terminals and distance < pcb.FromMM(1.0):
                    heapq.heappush(queue, (distance, target, path + (i,)))
    return joined


def components(joined, edges, at, terminals):
    pending = set(joined)
    while pending:
        members = {pending.pop()}
        stack = list(members)
        while stack:
            for point in edges[stack.pop()].ends:
                if point not in terminals:
                    neighbors = pending.intersection(at[point])
                    pending.difference_update(neighbors)
                    members.update(neighbors)
                    stack.extend(neighbors)
        yield members


def angle_runs(board, protected_classes):
    """Yield every connected ordinary off-angle run with its full escape length."""
    groups, pads, vias = defaultdict(list), defaultdict(list), defaultdict(list)
    for pad in board.GetPads():
        pads[pad.GetNetCode()].append(pad)
    for t in board.GetTracks():
        if protected_classes.intersection(t.GetNetClassName().split(",")):
            continue
        if isinstance(t, pcb.PCB_VIA):
            vias[t.GetNetCode()].append(t)
        else:
            groups[t.GetNetCode(), t.GetLayer()].append(t)
    for (net, layer), tracks in groups.items():
        off_angle_ids = {track.m_Uuid.AsString() for track in tracks if is_off_angle(track)}
        if not off_angle_ids:
            continue
        terminals = [t for t in chain(pads[net], vias[net]) if t.IsOnLayer(layer)]
        extra, gaps, unresolved = copper_contacts(board, tracks)
        edges, at = section_graph(tracks, terminals, extra, off_angle_ids)
        nodes = terminal_nodes(terminals, at, edges, layer)
        distance = distances_to_terminals(edges, at, nodes)
        joined = joined_sections(edges, at, nodes)
        # A cap-only join can unite neighboring escapes for review. It cannot
        # create a shorter approach to a pad or via and qualify an interior kink.
        if gaps:
            owners = {p: group for group, members in enumerate(components(joined, edges, at, nodes))
                      for i in members for p in edges[i].ends if p not in nodes}
            for u, v in gaps:
                idx = len(edges)
                edges.append(Section(None, (u, v), math.dist(u, v), False, 0))
                at[u].append(idx)
                at[v].append(idx)
            joined.update(joined_sections(edges, at, nodes, owners))
        for members in components(joined, edges, at, nodes):
            sources, ends, total = set(), set(), 0
            ambiguous = False
            for i in members:
                edge = edges[i]
                if edge.off_angle:
                    sources.add(edge.source)
                else:
                    ambiguous = True
                total += edge.length
                for vertex in edge.ends:
                    incident = at[vertex]
                    if vertex in nodes or len(incident) == 1 or any(i not in joined for i in incident):
                        ends.add(vertex)
                    if vertex in nodes:
                        continue
                    if len(incident) > 2 and sum(i in joined for i in incident) >= 2:
                        ambiguous = True
            # A continuous pad-to-via run must fit as a whole, even with anchors at both ends.
            approach, label = min((distance[p] for p in ends if p in distance), default=(math.inf, None))
            yield AngleRun(tracks[0].GetNetname(), board.GetLayerName(layer),
                           min(ends or edge.ends), tuple(sorted(sources)), total + approach, label,
                           ambiguous, bool(sources & unresolved))
