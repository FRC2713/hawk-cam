# /// script
# requires-python = ">=3.12,<3.14"
# dependencies = ["build123d==0.13.0", "trimesh==5.2.2"]
# ///
"""hawk-cam enclosure, build123d algebra mode. All lengths in mm.

Lens-side view: X right, Y up, Z out through the lens. The carrier's top
edge is Y=0. Z=0 is the nominal reverse mask. Run with --help for options.
"""

import argparse
from math import cos, radians
from pathlib import Path
import shutil
import subprocess
import tempfile

from build123d import (
    Align, Axis, Box, Color, Compound, Cone, Cylinder, Plane, Polygon,
    Pos, RectangleRounded, RegularPolygon, Rot, SlotOverall, Solid,
    export_step, export_stl, extrude, import_step, revolve,
)
import trimesh

import pcb_mounts as pcb


HERE = Path(__file__).resolve().parent
PCB = HERE.parents[1] / "hawk-cam.kicad_pcb"
VARIANTS = (7.75, 10.75)
REGISTERED = 10.75
MASK_OFFSET = 0.05024  # KiCad dielectric-body zero to outside of reverse Cu + mask
BACK = -7.0            # three-point cassette seating plane
FACE = -14.6           # front face of the tube
ROW = 14.0             # Y of the robot bolt row
RIM = 4.3              # cover hard stop on cradle
DECK = 6.8             # bezel seating plane
LIP = 27.5
FLOOR = -4.65
EDGE_GAP = .30
BOSS_OD, TAP_DRILL, PILOT_DEPTH = 4.80, 1.60, 6.00  # blind M2 x 0.4
PCB_SCREW_LENGTH = 6
JST_X, JST_Y = pcb.JST
JST_FACE = JST_Y - 2.575  # nominal F.Fab face toward the cable
WIRE_Z = -1.50
SADDLE_Y = -46.0
PINS = [(-15.5, -4.6), (15.5, -4.6)]
SERVICE = [(-27, -14), (27, -14)]
LID = [(x, y) for x in (-18.5, 18.5) for y in (-28.4, 2.4)]
GUARD = [(-18.6, -10), (18.6, -10)]
FRAME = [(-12.7, ROW), (12.7, ROW)]
BOTTOM = (Align.CENTER, Align.CENTER, Align.MIN)
MINIMUM = (Align.MIN, Align.MIN, Align.MIN)


def block(x0, x1, y0, y1, z0, z1):
    return Pos(x0, y0, z0) * Box(x1 - x0, y1 - y0, z1 - z0, align=MINIMUM)


def plate(x0, x1, y0, y1, z0, z1, radius):
    section = RectangleRounded(x1 - x0, y1 - y0, radius)
    return Pos((x0 + x1) / 2, (y0 + y1) / 2, z0) * extrude(section, amount=z1 - z0)


def pin(x, y, z0, z1, diameter):
    return Pos(x, y, z0) * Cylinder(diameter / 2, z1 - z0, align=BOTTOM)


def drill(part, centers, diameter, z0, z1):
    for x, y in centers:
        part -= pin(x, y, z0, z1, diameter)
    return part


def insert_pilot(x, y, top, bottom):
    lead = Pos(x, y, top - .3) * Cone(2, 2.3, .3, align=BOTTOM)
    return pin(x, y, bottom, top, 4) + lead


def led_sight(diameter):
    # Aim outboard past the guard, angled toward the top edge to clear J2.
    return Pos(*pcb.LED, 2.13) * Rot(Z=15) * Rot(Y=35) * Cylinder(diameter / 2, 60, align=BOTTOM)


def harness_notch():
    # Expose the two grip ears of the plug through the bottom wall and cover.
    return block(JST_X-6.6, JST_X+6.6, -33, -25.5, BACK-1, DECK+1)


def board_pocket(z0, z1):
    half = pcb.WIDTH/2 + EDGE_GAP
    return block(-half, half, -pcb.HEIGHT-EDGE_GAP, EDGE_GAP, z0, z1)


def service_port(z0, z1, clearance):
    # Maximum service plug cross section (design allowance, centered over J2).
    x, y = pcb.HEADER
    return block(x-4-clearance, x+4+clearance, y-2.6-clearance, y+2.6+clearance, z0, z1)


def cradle():
    body = plate(-22.5, 22.5, -32, 6, BACK, RIM, 3.5)
    ears = plate(-32, 32, -24, -4, BACK, -3.8, 4.5)
    body += ears
    body -= board_pocket(FLOOR, RIM+1)
    body -= harness_notch()
    body -= service_port(3.75, RIM+1, .40)
    for x, y in pcb.MOUNTS.values():
        body += pin(x, y, FLOOR-.02, 0, BOSS_OD)
        body -= pin(x, y, -PILOT_DEPTH, .1, TAP_DRILL)
    for x, y in LID + GUARD:
        body -= insert_pilot(x, y, RIM, RIM - 6.8)
    body = drill(body, SERVICE, 3.4, BACK - 1, -3)
    body -= pin(*PINS[0], BACK - 1, -3.55, 3.15)
    # Long axis parallel to the pin baseline. Only one receiver locates X.
    body -= Pos(*PINS[1], BACK - 1) * extrude(SlotOverall(4.15, 3.15), amount=4.45)
    return body


def cover():
    p = plate(-22.5, 22.5, -32, 6, RIM, DECK, 3.5)
    p -= board_pocket(RIM-.1, RIM+.5)
    p -= plate(-7.95, 7.95, -18.65, .15, RIM - 1, DECK + 1, 1.0)
    p -= harness_notch()
    p -= service_port(RIM-1, DECK+1, .4)
    p = drill(p, LID + GUARD, 3.4, RIM - 1, DECK + 1)
    p -= pin(*pcb.KEY, RIM-1, DECK+1, 4.5)
    p -= led_sight(2.4)
    for x in (2.0, 7.5):
        p -= Pos(x, -24.75, RIM - 1) * extrude(SlotOverall(4.3, 1.7), amount=5)
    return p


def bezel(lens_from_top):
    y = -lens_from_top
    flange = plate(-22.15, 22.15, -21.15, 4.55, DECK, 9.2, 3.6)
    flange -= pin(0, y, DECK - 1, 10, 20.4)
    flange = drill(flange, GUARD, 3.4, DECK - 1, 10)
    # Tool reliefs for the upper cover screws.
    flange = drill(flange, LID, 8.35, DECK - 1, 10)
    # Clockwise meridian: thick root, narrowed barrel, short flared impact lip.
    profile = Plane.XZ * Polygon(
        (10.2, DECK), (12.4, DECK), (12.4, 11.5), (10.5, 18),
        (10.5, 22.7), (13.55, 26.7), (13.55, 27.15), (13.2, LIP),
        (11.5, LIP), (8.6, 23.55), (8.6, 17.45), (10.2, 14.35),
        align=None,
    )
    guard = flange + Pos(0, y, 0) * revolve(profile, axis=Axis.Z)
    guard -= pin(*pcb.KEY, DECK-1, LIP+1, 4.5)
    guard -= led_sight(2.4)
    # Protect the FTSH posts when closed. Remove the bezel to plug in J2.
    guard -= service_port(DECK-.1, 8.05, .4)
    # One tactile notch for the brief, two for the registered STEP.
    marks = [11.2] if lens_from_top < 9.25 else [11.2, 13.4]
    for x in marks:
        guard -= block(x - .50, x + .50, -21.3, -19.65, DECK-.1, 9.3)
    return guard


def bracket():
    # A continuous back is the build face. The crossbar carries both service ears.
    b = plate(-20.6, 20.6, -22.9, 21.5, FACE, -10.0, 4)
    b += plate(-32, 32, -24.5, -3.5, FACE, -10.0, 5)
    b += plate(JST_X - 8.8, JST_X + 8.8, SADDLE_Y-5.5, -18.0, FACE, -10.0, 3)
    for xy in [(-27, -8.5), (-27, -19.5), SERVICE[1]]:
        b += pin(*xy, -10.1, BACK, 7.9)
    # Recess this boss so only the three pads above define the seating plane.
    b += pin(*SERVICE[0], -10.1, BACK - .45, 8)
    for xy, top in zip(SERVICE, [BACK - .45, BACK]):
        b -= insert_pilot(*xy, top, FACE - .1)
    for xy in PINS:
        b += pin(*xy, -10.1, BACK - .5, 7)
        # Reamed/bonded pins project 3.00 mm from the pad plane.
        b -= pin(*xy, -12.0, BACK + .1, 3.05)
    b = drill(b, FRAME, 5.2, FACE - 1, -9)
    arrow = Polygon((-2.7, ROW - .9), (-.8, ROW - .9), (-.8, ROW - 3.2),
                    (.8, ROW - 3.2), (.8, ROW - .9), (2.7, ROW - .9),
                    (0, ROW + 2.7), align=None)
    b -= Pos(0, 0, -10.7) * extrude(arrow, amount=.75)
    # Strap threads from the front through both slots, under the saddle and back.
    b += plate(JST_X-8.6, JST_X+8.6, SADDLE_Y-5, SADDLE_Y+5, -10.1, WIRE_Z-.60, 2)
    b -= along_y(2.05, SADDLE_Y-6, SADDLE_Y+6)
    for x in (JST_X-5, JST_X+5):
        b -= block(x-1.1, x+1.1, SADDLE_Y-3.25, SADDLE_Y+3.25, FACE-1, 0)
    return b


def host():
    # Representative 1 x 1 x 1/16 in REV section. Only the mating pair of faces
    # is punched in this installation reference. Outside corner radius is assumed.
    section = RectangleRounded(25.4, 25.4, 1.6) - RectangleRounded(22.225, 22.225, .6)
    yz = Plane(origin=(-50.8, ROW, FACE - 12.7), x_dir=(0, 1, 0), z_dir=(1, 0, 0))
    tube = extrude(yz * section, amount=101.6)
    return drill(tube, [(n * 12.7, ROW) for n in range(-3, 4)], 5.0, FACE - 26, FACE + 1)


def along_y(radius, y0, y1, x=JST_X, z=WIRE_Z):
    return Solid.make_cylinder(radius, y1-y0, Plane(origin=(x, y0, z), z_dir=(0, 1, 0)))


def plug_grip():
    # Exposed portion of the JST SHR-04V-S-B. The 6.25 mm mated length leaves
    # 2 mm outside the nominal 4.25 mm header. The grip ears span 7 mm.
    return block(JST_X-3.5, JST_X+3.5, JST_FACE-2, JST_FACE, WIRE_Z-1.4, WIRE_Z+1.4)


def leads():
    return Compound(children=[
        along_y(.40, -35, JST_FACE-2, JST_X+dx) for dx in (-1.5, -.5, .5, 1.5)
    ])


def cable():
    # Design envelope for the sleeved bundle on the robot, Ø4 mm with an R20 bend.
    start = SADDLE_Y - 6
    straight = along_y(2, start, -35)
    bend_plane = Plane(origin=(JST_X+20, start, WIRE_Z), x_dir=(-1, 0, 0), z_dir=(0, 0, 1))
    bend = Solid.make_torus(20, 2, bend_plane, major_angle=90)
    tail = Solid.make_cylinder(2, 17, Plane(origin=(JST_X+20, start-20, WIRE_Z), z_dir=(1, 0, 0)))
    return straight + bend + tail


def strap():
    # Closed 4.8 x 1.0 mm tie witness, relaxed rectangular route behind the arm.
    # XZ outline includes the open space inside the loop.
    z = WIRE_Z
    outer = [(-5.55, FACE-1.1), (5.55, FACE-1.1), (5.55, z+.82),
             (1.55, z+3.00), (-1.55, z+3.00), (-5.55, z+.82)]
    inner = [(-4.55, FACE-.1), (4.55, FACE-.1), (4.55, z+.27),
             (1.45, z+2.00), (-1.45, z+2.00), (-4.55, z+.27)]
    strip = Polygon(*outer, align=None) - Polygon(*inner, align=None)
    band = Pos(JST_X, SADDLE_Y+2.4, 0) * extrude(Plane.XZ * strip, amount=4.8)
    lock = block(JST_X+3.8, JST_X+7.4, SADDLE_Y-2.8, SADDLE_Y+2.8, z+.75, z+4.0)
    return band + lock


def screw(xy, bearing, length, major=3, head=5.5, height=3, socket=2.5):
    x, y = xy
    bolt = pin(x, y, bearing-length, bearing+.05, major)
    bolt += pin(x, y, bearing, bearing+height, head)
    key = RegularPolygon(socket / (2*cos(radians(30))), 6)
    return bolt - Pos(x, y, bearing+height*.52) * extrude(key, amount=height)


def annulus(xy, z0, z1, od, bore):
    return pin(*xy, z0, z1, od) - pin(*xy, z0-.1, z1+.1, bore)


def service_header():
    # The working J2 footprint has no STEP. Samtec FTSH-103-01-L-D, straight
    # -01 posts and solder tails, at the six plated holes in the exported board.
    x, y = pcb.HEADER
    base = pcb.THICKNESS
    body = block(x-1.905, x+1.905, y-1.715, y+1.715, base, base+2.51)
    contacts = [
        block(x+dx-.2, x+dx+.2, y+dy-.2, y+dy+.2, base-2.29, base+2.51+3.05)
        for dx in (-1.27, 0, 1.27) for dy in (-.635, .635)
    ]
    return body.fuse(*contacts)


def named(shape, label, color=None):
    shape.label = label
    if color:
        shape.color = Color(color)
    return shape


def fasteners():
    items = []
    for name, axes, z, length in [
        ("dock", SERVICE, -3.8, 8), ("cover", LID, DECK, 8), ("bezel", GUARD, 9.2, 10)
    ]:
        for i, xy in enumerate(axes, 1):
            items.append(named(screw(xy, z, length), f"{name} M3x{length} {i}", "#747d86"))
            top = RIM if name != "dock" else BACK - (.45 if i == 1 else 0)
            # Installed pilot-size representation of the insert; knurls melt into the print.
            items.append(named(annulus(xy, top-5.7, top-.05, 4, 3), f"{name} insert {i}", "#bf9250"))
    for i, xy in enumerate(PINS, 1):
        items.append(named(pin(*xy, -12, -4, 3), f"index pin {i}", "#aeb9be"))
    for ref, xy in pcb.MOUNTS.items():
        # Use the tap-drill diameter inside the tapped boss so the smooth STEP
        # solids meet without interference; the shank in the PCB is full Ø2.
        bolt = screw(xy, pcb.THICKNESS, pcb.THICKNESS, major=2, head=3.8, height=2, socket=1.5)
        bolt += pin(*xy, pcb.THICKNESS-PCB_SCREW_LENGTH, 0, TAP_DRILL)
        items.append(named(bolt, f"{ref} M2x{PCB_SCREW_LENGTH}", "#747d86"))
    for i, xy in enumerate(FRAME, 1):
        bearing = -9.0
        items.append(named(screw(xy, bearing, 44.45, 4.826, 7.92, 4.83, 3.969),
                           f"frame 10-32 x 1.75 in {i}", "#67717b"))
        items.append(named(annulus(xy, -10, bearing, 10.0, 5.1), f"front washer {i}", "#bdc3c6"))
        far = FACE - 25.4
        items.append(named(annulus(xy, far-1, far, 10, 5.1), f"rear washer {i}", "#bdc3c6"))
        inside = 1.5875
        items.append(named(annulus(xy, far+inside, FACE-inside, 8, 5.1), f"crush sleeve {i}", "#abb5ba"))
        nut = Pos(*xy, far-1-6.0) * extrude(RegularPolygon(9.525/(2*cos(radians(30))), 6), amount=6)
        nut -= pin(*xy, far-8, far, 4.826)
        items.append(named(nut, f"10-32 nyloc {i}", "#818b94"))
    return Compound(label="Mounting hardware - smooth thread envelopes", children=items)


def find_kicad(cli):
    if cli:
        return cli
    exe = shutil.which("kicad-cli")
    if exe:
        return exe
    windows = Path("C:/Program Files/KiCad/10.0/bin/kicad-cli.exe")
    if windows.exists():
        return str(windows)
    raise SystemExit("Supply --kicad-cli or --pcba-step. The guide gives the STEP export origin.")


def load_board(args):
    if args.pcba_step:
        board = import_step(args.pcba_step)
    else:
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "hawk-cam.step"
            subprocess.run([find_kicad(args.kicad_cli), "pcb", "export", "step",
                            "--user-origin", f"{pcb.ORIGIN[0]:g}x{pcb.ORIGIN[1]:g}mm", "--no-dnp", "--subst-models",
                            "-o", str(path), str(PCB)], check=True)
            board = import_step(path)
    board.move(Pos(Z=MASK_OFFSET))
    return named(board, "hawk-cam PCBA - registered 10.75")


def printable(part, name, out, flip=False):
    if not part.is_valid or len(part.solids()) != 1:
        raise ValueError(f"{name} is not one valid solid")
    oriented = Rot(180, 0, 0) * part if flip else part
    bb = oriented.bounding_box()
    centered = Pos(-bb.center().X, -bb.center().Y, -bb.min.Z) * oriented
    target = out / f"{name}.stl"
    if not export_stl(centered, target, tolerance=.035, angular_tolerance=.12):
        raise OSError(target)
    mesh = trimesh.load_mesh(target)
    if not mesh.is_volume or mesh.body_count != 1 or abs(mesh.volume / part.volume - 1) > .005:
        raise ValueError(f"{name} mesh failed closure, winding, body count or volume check")
    print(f"STL  {target.name:22} {len(mesh.faces):5} facets   {part.volume/1000:5.1f} cm3")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out", type=Path, default=HERE / "output")
    parser.add_argument("--lens-from-top", type=float, metavar="MM",
                        help="also build and check a measured bezel between 7.75 and 10.75 mm")
    parser.add_argument("--pcba-step", type=Path, help="use an existing registered KiCad STEP export")
    parser.add_argument("--kicad-cli", help="path to KiCad 10 kicad-cli")
    parser.add_argument("--prints-only", action="store_true", help="write and validate meshes without KiCad")
    args = parser.parse_args()
    offsets = list(VARIANTS)
    if args.lens_from_top is not None:
        if not min(VARIANTS) <= args.lens_from_top <= max(VARIANTS):
            parser.error("the cover is dimensioned for 7.75 to 10.75 mm")
        if args.lens_from_top not in offsets:
            offsets.append(args.lens_from_top)
    stls = args.out / "stl"
    stls.mkdir(parents=True, exist_ok=True)
    base = named(bracket(), "Fixed robot bracket", "#486273")
    tray = named(cradle(), "Indexed cradle", "#354b50")
    lid = named(cover(), "Service cover", "#688079")
    guards = {d: named(bezel(d), f"Replaceable bezel {d:g}", "#d68b47") for d in offsets}
    printable(base, "fixed-bracket", stls)
    printable(tray, "cradle", stls)
    printable(lid, "cover", stls, flip=True)
    for d, part in guards.items():
        printable(part, f"bezel-{d:g}", stls)
    if args.prints_only:
        return

    from fit_checks import check_installation
    board = load_board(args)
    tube = named(host(), "REV 21-3540 tube witness", "#aeb9bd")
    hardware = fasteners()
    header = named(service_header(), "J2 Samtec FTSH-103-01-L-D dimensional model", "#33383c")
    check_installation(board, header, tray, lid, base, guards, tube, hardware)
    cable_ref = Compound(label="J1 JST SH harness envelope", children=[
        named(plug_grip(), "SHR-04V-S-B exposed grip", "#e2e3d9"),
        named(leads(), "Four insulated leads", "#56676e"), named(cable(), "Sleeved bundle R20", "#454a51"),
        named(strap(), "Releasable tie on fixed bracket", "#959da6"),
    ])
    assembly = Compound(label="hawk-cam - installed - lens 10.75 mm", children=[
        base, tray, lid, guards[REGISTERED], board, header, hardware, tube, cable_ref,
    ])
    path = args.out / "hawk-cam-enclosure.step"
    if not export_step(assembly, path):
        raise OSError(path)
    print(f"STEP {path}")


if __name__ == "__main__":
    main()
