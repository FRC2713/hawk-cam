"""Continuous service sweeps and installation gauges for the enclosure generator."""

from math import hypot, radians, tan

from build123d import Compound, Cone, Plane, Pos, SlotOverall, extrude

import enclosure as e
from pcb_lands import LANDS


def clear(label, moving, obstacles):
    """Allow datum contact. Reject common solid volume above boolean noise."""
    for fixed in obstacles:
        overlap = fixed & moving
        common = overlap.volume if overlap is not None else 0
        if common > 1e-5:
            raise ValueError(f"{label} intersects {fixed.label or 'gauge'} by {common:.5f} mm3")


def bounds(shape):
    b = shape.bounding_box()
    return (*b.min, *b.max)


def placed(child, parent_location):
    # A lightweight located B-rep. Moving an assembly node with children and a
    # parent by deepcopy would also duplicate the entire KiCad product tree.
    return Compound.cast(child.wrapped.Moved(parent_location.wrapped))


def pcba_envelopes(board):
    ordinary = []
    camera = {}
    for child in board.children:
        if child.label.startswith("CAM-5943"):
            module, = child.children
            placement = board.location * child.location * module.location
            for item in module.children:
                camera[item.label] = placed(item, placement)
        else:
            ordinary.append((child.label, bounds(placed(child, board.location))))
    required = {"Lens_holder", "Head_stiffener", "Lens_barrel", "Retaining_ring",
                "Front_element", "BM28_plug", "Flex", "Tail_stiffener"}
    if set(camera) != required or not any("USB4105" in n for n, _ in ordinary):
        raise ValueError("Expected the registered ST exterior and the GCT USB4105 assembly")
    def centered(b):
        return (b[0]+b[3])/2, (b[1]+b[4])/2

    switch, = [b for n, b in ordinary if "1187" in n]
    sx, sy = centered(switch)
    if hypot(sx-e.KEY[0], sy-e.KEY[1]) > .025 or abs(switch[5]-3.13) > .025:
        raise ValueError("REC probe misses the modeled switch center or top")
    indicators = sorted(centered(b) for n, b in ordinary if "LED_0402" in n)
    if len(indicators) != 2 or any(
        hypot(x-e.LED_X, y-target) > .025
        for (x, y), target in zip(sorted(indicators, key=lambda xy: xy[1]), sorted(e.LED_Y))
    ):
        raise ValueError("LED windows do not align with the two fitted bodies")
    usb, = [b for n, b in ordinary if "USB4105" in n]
    if abs(centered(usb)[0]-e.USB_X) > .02 or abs(usb[1]+26) > .02:
        raise ValueError("Plug gauge is offset from the KiCad receptacle face")
    pcb, = [b for n, b in ordinary if n.endswith("_PCB")]
    if max(abs(a-b) for a, b in zip(pcb[:2] + pcb[3:5], (-15, -26, 15, 0))) > .015:
        raise ValueError("STEP registration mismatch. Export with --user-origin 150x98mm")
    return ordinary, camera


def board_entry(ordinary, camera, tray):
    # Space swept continuously by the carrier and all parts above its reverse face.
    clear("PCB normal entry", e.block(-15, 15, -26, 0, 0, 65), [tray])
    # Every underside part rises through the same pocket. Subtract the ledges
    # from a conservative reverse-side prism, then certify every body lies in it.
    underside = e.block(-15, 15, -26, 0, -4.64, 0)
    for x0, y0, x1, y1 in LANDS.values():
        underside -= e.block(x0, x1, y0, y1, -4.7, .01)
    clear("reverse entry volume", underside, [tray])
    low = 0
    for name, b in ordinary + [(n, bounds(s)) for n, s in camera.items()]:
        x0, y0, z0, x1, y1, z1 = b
        if x0 < -15.001 or x1 > 15.001 or y0 < -26.001 or y1 > .001 or z1 > 30:
            raise ValueError(f"{name} outside checked board insertion envelope")
        if z0 < 0:
            low = min(low, z0)
            if z0 <= -4.64:
                raise ValueError(f"{name} below pocket")
            for land, (a, b0, c, d) in LANDS.items():
                if x1 > a and x0 < c and y1 > b0 and y0 < d:
                    raise ValueError(f"{name} reverse component box overlaps {land} land")
    print(f"PCBA {len(ordinary)+1} top-level items; pocket floor clears lowest body by {4.65+low:.2f} mm")


def cover_entry(ordinary, camera, offset, lid, guard):
    # A closing cover travels -Z. In the cover frame the stationary board starts
    # below it. Extending each obstruction DOWN from the seated position proves
    # the whole path, including passage of the retaining ring through the flange.
    for name, (x0, y0, z0, x1, y1, z1) in ordinary:
        if z1 > 1.95:
            swept = e.block(x0, x1, y0, y1, -35, z1)
            clear(f"{name} keeper entry", swept, [lid])
            if z1 > e.DECK:
                clear(f"{name} bezel entry", swept, [guard])
    dy = e.REGISTERED - offset
    for name, part in camera.items():
        x0, y0, z0, x1, y1, z1 = bounds(part)
        if name in {"Lens_barrel", "Retaining_ring", "Front_element"}:
            # Solid containment check against the registered mechanical barrel,
            # then use that conservative cylinder for either optical-center case.
            radius = 7.06
            cylinder = e.pin(0, -e.REGISTERED, z0-.1, z1+.1, 2*radius)
            outside = part - cylinder
            if outside is not None and outside.volume > 1e-5:
                raise ValueError(f"{name} exceeds the registered barrel envelope")
            swept = e.pin(0, -offset, -35, z1, 2*radius)
            y0, y1 = -offset-radius, -offset+radius
        else:
            if name in {"Head_stiffener", "Lens_holder"}:
                y0, y1 = y0+dy, y1+dy
            elif name == "Flex":
                # Span both possible head ends; the receptacle and tail stay fixed.
                y1 += dy
            swept = e.block(x0, x1, y0, y1, -35, z1)
        if y0 < -26 or y1 > 0:
            raise ValueError(f"{name} at {offset} leaves the tested board-loading passage")
        clear(f"{name} cover entry at {offset}", swept, [lid, guard])


def field_of_view(offset, obstacles):
    # A circular envelope contains the H/V rectangular corner as well as the
    # specified diagonal. Launch from the FULL ring + radial alignment budget.
    slope = max(tan(radians(81/2)), hypot(tan(radians(68/2)), tan(radians(55/2))))
    start, r0, end = 23.55, 7.05 + .55, 47.0
    field = Pos(0, -offset, start) * Cone(r0, r0 + (end-start)*slope, end-start, align=e.BOTTOM)
    clear("full field from finite lens face", field, obstacles)
    lip_margin = 11.5 - (r0 + (e.LIP-start)*slope)
    print(f"FOV  {offset:g} mm center: full 68 x 55 deg + diagonal, {lip_margin:.2f} mm radial spare at lip")


def check_installation(board, tray, lid, bracket, guards, tube, hardware):
    ordinary, camera = pcba_envelopes(board)
    board_entry(ordinary, camera, tray)
    clear("cradle seated", tray, [bracket, tube, lid])
    clear("frame bearing", bracket, [tube])
    # Bound the complete removable assembly from behind as it travels out.
    # The frame heads and steel dowels are the additional fixed protrusions.
    clear("closed cassette withdrawal", e.block(-32, 32, -32, 6, e.BACK, 65), [bracket, tube])

    # Continuous straight plug travel, fully inserted shoulder to 9 mm out.
    # The steel nose is gauged against the enclosure. The contacts are internal to J1.
    overmold = e.plug_body(9)
    xz = Plane(origin=(e.USB_X, -35, e.USB_Z), x_dir=(1, 0, 0), z_dir=(0, 1, 0))
    nose = extrude(xz * SlotOverall(8.25, 2.40), amount=9+6.85)
    stylus = e.probe_axis(2.0, 60)
    cord, tie = e.cable(), e.strap()
    clear("seated tie", tie, [bracket, cord])
    clear("recovery during USB insertion", stylus, [overmold, nose])
    # Upper keeper and closed-cassette tools are checked in the installed orientation.
    for offset, guard in guards.items():
        printed = [tray, lid, guard, bracket, tube]
        for item in hardware.children:
            clear(item.label, item, printed)
        clear("bezel flange seated", guard, [tray, lid, bracket])
        cover_entry(ordinary, camera, offset, lid, guard)
        field_of_view(offset, printed)
        for what, gauge in [("overmold stroke", overmold), ("plug nose stroke", nose),
                            ("R20 cable", cord), ("installed tie", tie), ("REC stylus", stylus)]:
            clear(what, gauge, printed)
        for y in e.LED_Y:
            clear("LED visible", e.pin(e.LED_X, y, 2.0, 52, 1.2), printed)
        for points, z, od in [(e.SERVICE, -.8, 7.4), (e.LID, e.DECK+3, 7.4),
                              (e.GUARD, 12.2, 7.4), (e.FRAME, -4.17, 10)]:
            for xy in points:
                clear("straight driver", e.pin(*xy, z, z+52, od), printed + [overmold, cord])
        # Fixed protrusions in the path when the complete closed camera pulls +Z.
        # All bracket material over BACK away from the saddle consists of the two pins.
        for xy in e.PINS:
            clear("dock pin engagement", e.pin(*xy, -42, -4, 3), [tray, lid, guard])
        for xy in e.FRAME:
            clear("cassette past frame head", e.pin(*xy, -60, -4.17, 10), [tray, lid, guard])
    for xy in e.FRAME:
        far = e.FACE-25.4
        clear("deep 3/8 in socket", e.annulus(xy, far-53, far-1, 14, 11.2), [tube, bracket])
        clear("frame shank", e.pin(*xy, far-12, -9, 4.826), [tube, bracket])
    print("FIT  both cover paths, closed dock, plug stroke, jacket/tie, REC, LEDs and drivers clear")
