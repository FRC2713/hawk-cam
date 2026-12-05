"""Continuous service sweeps and installation gauges for the enclosure generator."""

from math import hypot, radians, tan

from build123d import Compound, Cone, GeomType, Pos

import enclosure as e
import pcb_mounts as pcb


def clear(label, moving, obstacles):
    """Allow datum contact. Reject common solid volume above boolean noise."""
    a = moving.bounding_box()
    for fixed in obstacles:
        b = fixed.bounding_box()
        if any(low >= high for low, high in zip((*a.min, *b.min), (*b.max, *a.max))):
            continue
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


def pcba_envelopes(board, header):
    ordinary = []
    camera = {}
    mounting_gauges = [
        e.named(e.pin(*xy, e.FLOOR, 55, pcb.KEEPOUT), f"{ref} boss and driver")
        for ref, xy in pcb.MOUNTS.items()
    ]
    clear("J2 header", header, mounting_gauges)
    for child in board.children:
        if child.label.startswith("CAM-5943"):
            module, = child.children
            placement = board.location * child.location * module.location
            for item in module.children:
                camera[item.label] = placed(item, placement)
        else:
            part = placed(child, board.location)
            ordinary.append((child.label, bounds(part)))
            if child.label.endswith("_PCB"):
                # Measure the actual NPTH cylinders independently of the case data.
                holes = []
                for face in part.faces().filter_by(GeomType.CYLINDER):
                    if abs(2*face.radius - pcb.DRILL) < .005:
                        box = face.bounding_box()
                        holes.append((round(box.center().X, 3), round(box.center().Y, 3)))
                if sorted(holes) != sorted(pcb.MOUNTS.values()):
                    raise ValueError(f"STEP mounting drills {holes} differ from the three bosses")
                clear("J2 tail registration in six PCB drills", header, [part])
            else:
                clear(child.label, part, mounting_gauges)
    required = {"Lens_holder", "Head_stiffener", "Lens_barrel", "Retaining_ring",
                "Front_element", "BM28_plug", "Flex", "Tail_stiffener"}
    if set(camera) != required:
        raise ValueError("Expected the registered ST exterior assembly")
    def centered(b):
        return (b[0]+b[3])/2, (b[1]+b[4])/2

    switch, = [b for n, b in ordinary if "1187" in n]
    sx, sy = centered(switch)
    if hypot(sx-pcb.KEY[0], sy-pcb.KEY[1]) > .025 or abs(switch[5]-3.13) > .025:
        raise ValueError("REC probe misses the modeled switch center or top")
    led, = [b for n, b in ordinary if "LED_0402" in n]
    lx, ly = centered(led)
    if hypot(lx-pcb.LED[0], ly-pcb.LED[1]) > .025 or abs(led[5]-2.13) > .025:
        raise ValueError("LED2 sightline misses the fitted emitter")
    jst, = [b for n, b in ordinary if "JST_SH_SM04B" in n]
    if (abs(centered(jst)[0]-e.JST_X) > .02 or abs(jst[1]-e.JST_FACE) > .12
            or abs((jst[2]+jst[5])/2-e.WIRE_Z) > .05):
        raise ValueError("JST harness gauge misses the reverse-side header")
    substrate, = [b for n, b in ordinary if n.endswith("_PCB")]
    if max(abs(a-b) for a, b in zip(substrate[:2] + substrate[3:5],
                                    (-pcb.WIDTH/2, -pcb.HEIGHT, pcb.WIDTH/2, 0))) > .015:
        raise ValueError("STEP registration mismatch. Export with --user-origin 150x98mm")
    ordinary.append((header.label, bounds(header)))
    return ordinary, camera, mounting_gauges


def board_entry(ordinary, camera, tray):
    engagement = e.PCB_SCREW_LENGTH - pcb.THICKNESS
    if not 0 < engagement < e.PILOT_DEPTH or e.BOSS_OD > pcb.KEEPOUT:
        raise ValueError("M2 screw engagement or boss diameter exceeds the reserved space")
    # Space swept continuously by the carrier and all parts above its reverse face.
    half = pcb.WIDTH/2
    clear("PCB normal entry", e.block(-half, half, -pcb.HEIGHT, 0, 0, 65), [tray])
    # The previous solid gauges establish that every fitted body misses each
    # Ø5 column. The tray may touch the board only at its three bearing faces.
    underside = e.block(-half, half, -pcb.HEIGHT, 0, e.FLOOR+.01, 0)
    for ref, xy in pcb.MOUNTS.items():
        underside -= e.pin(*xy, e.FLOOR, .01, e.BOSS_OD)
        seat = e.annulus(xy, -.2, 0, e.BOSS_OD, e.TAP_DRILL)
        skin = e.pin(*xy, e.BACK, -e.PILOT_DEPTH, e.TAP_DRILL)
        for required in (seat, skin):
            missing = required - tray
            if missing is not None and missing.volume > 1e-5:
                raise ValueError(f"{ref} lost its bearing face or blind pilot floor")
        clear(f"{ref} tap pilot", e.pin(*xy, -e.PILOT_DEPTH, 0, e.TAP_DRILL), [tray])
    clear("reverse entry volume", underside, [tray])
    low = 0
    for name, b in ordinary + [(n, bounds(s)) for n, s in camera.items()]:
        x0, y0, z0, x1, y1, z1 = b
        if x0 < -half-.001 or x1 > half+.001 or y0 < -pcb.HEIGHT-.001 or y1 > .001 or z1 > 30:
            raise ValueError(f"{name} outside checked board insertion envelope")
        if z0 < 0:
            low = min(low, z0)
            if z0 <= e.FLOOR+.01:
                raise ValueError(f"{name} below pocket")
    print(f"PCBA lowest body clears floor by {low-e.FLOOR:.2f} mm; three blind bosses align with STEP drills")


def cover_entry(ordinary, camera, offset, lid, guard, service_gauges):
    # A closing cover travels -Z. In the cover frame the stationary board starts
    # below it. Extending each obstruction DOWN from the seated position proves
    # the whole path, including passage of the retaining ring through the flange.
    for name, (x0, y0, z0, x1, y1, z1) in ordinary:
        if z1 > pcb.THICKNESS:
            swept = e.block(x0, x1, y0, y1, -35, z1)
            clear(f"{name} cover entry", swept, [lid])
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
        if y0 < -pcb.HEIGHT or y1 > 0:
            raise ValueError(f"{name} at {offset} leaves the tested board-loading passage")
        clear(f"{name} cover entry and service paths at {offset}", swept, [lid, guard, *service_gauges])


def field_of_view(offset, obstacles):
    # A circular envelope contains the H/V rectangular corner as well as the
    # specified diagonal. Launch from the FULL ring + radial alignment budget.
    slope = max(tan(radians(81/2)), hypot(tan(radians(68/2)), tan(radians(55/2))))
    start, r0, end = 23.55, 7.05 + .55, 47.0
    field = Pos(0, -offset, start) * Cone(r0, r0 + (end-start)*slope, end-start, align=e.BOTTOM)
    clear("full field from finite lens face", field, obstacles)
    lip_margin = 11.5 - (r0 + (e.LIP-start)*slope)
    print(f"FOV  {offset:g} mm center: full 68 x 55 deg + diagonal, {lip_margin:.2f} mm radial spare at lip")


def check_installation(board, header, tray, lid, bracket, guards, tube, hardware):
    ordinary, camera, mounting_gauges = pcba_envelopes(board, header)
    board_entry(ordinary, camera, tray)
    clear("cradle seated", tray, [bracket, tube, lid])
    clear("frame bearing", bracket, [tube])
    # Bound the complete removable assembly from behind as it travels out.
    # The frame heads and steel dowels are the additional fixed protrusions.
    clear("closed cassette withdrawal", e.block(-32, 32, -32, 6, e.BACK, 65), [bracket, tube])

    # Full housing including grip ears, with 0.1 mm allowance on each side.
    # Sweep its 5 mm length continuously from seated to 9 mm withdrawn.
    plug = e.block(e.JST_X-3.6, e.JST_X+3.6, e.JST_FACE-2-9, e.JST_FACE+3,
                   e.WIRE_Z-1.5, e.WIRE_Z+1.5)
    jaws = [e.block(e.JST_X+dx, e.JST_X+dx+1, -38, e.JST_FACE-.35,
                    e.WIRE_Z-1, e.WIRE_Z+1) for dx in (-4.6, 3.6)]
    stylus = e.pin(*pcb.KEY, 3.13, 55, 2)
    sight = e.led_sight(1.2)
    clear("LED2 sightline past J2", sight, [header])
    service_plug = e.service_port(pcb.THICKNESS+2.51, 58, 0)
    cord, tie = e.cable(), e.strap()
    clear("seated tie", tie, [bracket, cord])
    clear("recovery during JST insertion", stylus, [plug, *jaws])
    clear("J2 plug with bezel removed", service_plug, [tray, lid, bracket, tube, *hardware.children])
    for ref, xy in pcb.MOUNTS.items():
        clear(f"{ref} driver with cover removed", e.pin(*xy, pcb.THICKNESS, 55, pcb.KEEPOUT), [tray])
    for c in board.children:
        if c.label.startswith("CAM-5943"):
            continue  # both head positions are checked below
        gauges = [g for target, g in [("JST_SH_SM04B", plug), ("LED_0402", sight), ("1187", stylus)]
                  if target not in c.label]
        clear(c.label, placed(c, board.location), [*gauges, *jaws, service_plug])
    pcb_screws = [s for s in hardware.children if s.label.startswith("MH")]
    for s in pcb_screws:
        clear(s.label, s, [header, service_plug, sight, stylus])
    screw_boxes = [(s.label, bounds(s)) for s in pcb_screws]
    for offset, guard in guards.items():
        printed = [tray, lid, guard, bracket, tube]
        for item in hardware.children:
            clear(item.label, item, printed)
        clear("bezel flange seated", guard, [tray, lid, bracket])
        cover_entry(ordinary + screw_boxes, camera, offset, lid, guard,
                    [*mounting_gauges, sight, stylus, service_plug])
        field_of_view(offset, printed)
        for what, gauge in [("JST plug stroke", plug), ("left grip jaw", jaws[0]), ("right grip jaw", jaws[1]),
                            ("harness leads", e.leads()), ("R20 sleeve", cord), ("installed tie", tie),
                            ("REC stylus", stylus), ("LED2 sightline", sight)]:
            clear(what, gauge, printed)
            clear(what, gauge, hardware.children)
        for points, z, od in [(e.SERVICE, -.8, 7.4), (e.LID, e.DECK+3, 7.4),
                              (e.GUARD, 12.2, 7.4), (e.FRAME, -4.17, 10)]:
            for xy in points:
                clear("straight driver", e.pin(*xy, z, z+52, od), printed + [plug, cord])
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
    print("FIT  M2 mounts, cover and bezel entry, dock, JST stroke and grip, J2 port, REC, LED2 and drivers clear")
