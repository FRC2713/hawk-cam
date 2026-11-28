# /// script
# requires-python = ">=3.12,<3.14"
# dependencies = ["build123d==0.13.0", "trimesh==5.2.2"]
# ///
"""rvcam enclosure, build123d algebra mode. All lengths in mm.

Lens-side view: X right, Y up, Z out through the lens. The carrier's top
edge is Y=0. Z=0 is the nominal reverse mask. Run with --help for options.
"""

import argparse
from math import cos, radians, tan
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

from pcb_lands import LANDS


HERE = Path(__file__).resolve().parent
PCB = HERE.parents[1] / "rvcam.kicad_pcb"
VARIANTS = (7.75, 10.75)
REGISTERED = 10.75
MASK_OFFSET = 0.05024  # KiCad dielectric-body zero to outside of reverse Cu + mask
BACK = -7.0            # three-point cassette seating plane
FACE = -14.6           # front face of the tube
ROW = 14.0             # Y of the robot bolt row
RIM = 4.3              # keeper hard stop on cradle
DECK = 6.8             # bezel seating plane
LIP = 27.5
USB_X, USB_Z = -9.5, -1.765
KEY = (-10.37, -15.45)
LED_X, LED_Y = 12.2, (-22.25, -24.45)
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


def probe_axis(diameter, length):
    # The tip is on the Key1 actuator. The handle leans left, away from the guard.
    return Pos(*KEY, 3.13) * Rot(0, -18, 0) * Cylinder(diameter / 2, length, align=BOTTOM)


def cradle():
    body = plate(-22.5, 22.5, -32, 6, BACK, RIM, 3.5)
    ears = plate(-32, 32, -24, -4, BACK, -3.8, 4.5)
    body += ears
    # Square internal corners accept the routed rectangular PCB. A through-notch
    # admits the shell vertically, and the cable overmold horizontally.
    body -= block(-15.15, 15.15, -26.15, .15, -4.65, 5)
    body -= block(-16.55, -2.45, -33, -25.70, -8, 5)
    for x0, y0, x1, y1 in LANDS.values():
        body += block(x0, x1, y0, y1, -4.66, 0)
        if x0 < -15 or x1 > 15:
            body -= block(x0-.35, x1+.35, y0-.35, y1+.35, 1.2, RIM+.1)
    for x, y in LID + GUARD:
        body -= insert_pilot(x, y, RIM, RIM - 6.8)
    body = drill(body, SERVICE, 3.4, BACK - 1, -3)
    body -= pin(*PINS[0], BACK - 1, -3.55, 3.15)
    # Long axis parallel to the pin baseline. Only one receiver locates X.
    body -= Pos(*PINS[1], BACK - 1) * extrude(SlotOverall(4.15, 3.15), amount=4.45)
    return body


def keeper():
    p = plate(-22.5, 22.5, -32, 6, RIM, DECK, 3.5)
    p -= plate(-7.95, 7.95, -18.65, .15, RIM - 1, DECK + 1, 1.0)
    # A common rectangular head passage clears the square holder in both positions.
    p = drill(p, LID + GUARD, 3.4, RIM - 1, DECK + 1)
    p -= probe_axis(4.5, 55)
    for y in LED_Y:
        p -= pin(LED_X, y, RIM - 1, DECK + 1, 1.8)
    # Vent and inspection slots below the camera head, away from the LED wells.
    for x in (-3.0, 2.5):
        p -= Pos(x, -25.1, RIM - 1) * extrude(SlotOverall(4.3, 1.7), amount=5)
    # Opposed insulating lands and 0.50 mm foam. Screw heads bottom on the rim.
    for x0, y0, x1, y1 in LANDS.values():
        p += block(x0, x1, y0, y1, 1.95, RIM + .02)
    return p


def bezel(lens_from_top):
    y = -lens_from_top
    flange = plate(-22.15, 22.15, -21.15, 4.55, DECK, 9.2, 3.6)
    flange -= pin(0, y, DECK - 1, 10, 20.4)
    flange = drill(flange, GUARD, 3.4, DECK - 1, 10)
    # Cut the same tool reliefs the crew uses to reach the upper keeper screws.
    flange = drill(flange, LID, 8.35, DECK - 1, 10)
    # Clockwise meridian: thick root, narrowed barrel, short flared impact lip.
    profile = Plane.XZ * Polygon(
        (10.2, DECK), (12.4, DECK), (12.4, 11.5), (10.5, 18),
        (10.5, 22.7), (13.55, 26.7), (13.55, 27.15), (13.2, LIP),
        (11.5, LIP), (8.6, 23.55), (8.6, 17.45), (10.2, 14.35),
        align=None,
    )
    guard = flange + Pos(0, y, 0) * revolve(profile, axis=Axis.Z)
    guard -= probe_axis(4.5, 55)
    # One tactile notch for the brief, two for the registered STEP.
    marks = [11.2] if lens_from_top < 9.25 else [11.2, 13.4]
    for x in marks:
        guard -= block(x - .50, x + .50, -21.3, -19.65, DECK-.1, 9.3)
    return guard


def bracket():
    # A continuous back is the build face. The crossbar carries both service ears.
    b = plate(-20.6, 20.6, -22.9, 21.5, FACE, -10.0, 4)
    b += plate(-32, 32, -24.5, -3.5, FACE, -10.0, 5)
    b += plate(USB_X - 8.8, USB_X + 8.8, -70.5, -18.0, FACE, -10.0, 3)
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
    b += plate(USB_X - 8.6, USB_X + 8.6, -70.2, -60.3, -10.1, USB_Z - .60, 2)
    axis = Plane(origin=(USB_X, -71, USB_Z), x_dir=(1, 0, 0), z_dir=(0, 1, 0))
    b -= Solid.make_cylinder(1.8, 12.0, axis)
    for x in (USB_X - 5.0, USB_X + 5.0):
        b -= block(x - 1.1, x + 1.1, -68.5, -62.0, FACE - 1, 0)
    return b


def host():
    # Representative 1 x 1 x 1/16 in REV section. Only the mating pair of faces
    # is punched in this installation reference. Outside corner radius is assumed.
    section = RectangleRounded(25.4, 25.4, 1.6) - RectangleRounded(22.225, 22.225, .6)
    yz = Plane(origin=(-50.8, ROW, FACE - 12.7), x_dir=(0, 1, 0), z_dir=(1, 0, 0))
    tube = extrude(yz * section, amount=101.6)
    return drill(tube, [(n * 12.7, ROW) for n in range(-3, 4)], 5.0, FACE - 26, FACE + 1)


def along_y(radius, y0, y1, x=USB_X, z=USB_Z):
    return Solid.make_cylinder(radius, y1-y0, Plane(origin=(x, y0, z), z_dir=(0, 1, 0)))


def plug_body(travel=0):
    # Amphenol 10165794 rev C tolerance maximum block, including tail boot.
    # Extend the box along -Y for a continuous insertion/extraction proof.
    return block(USB_X-5.6, USB_X+5.6, -50-travel, -26, USB_Z-3.35, USB_Z+3.35)


def cable():
    # Sweep the jacket straight through the saddle before a 90 degree R20 turn.
    straight = along_y(1.75, -71.0, -49.95)
    bend_plane = Plane(origin=(USB_X + 20, -71, USB_Z), x_dir=(-1, 0, 0), z_dir=(0, 0, 1))
    bend = Solid.make_torus(20, 1.75, bend_plane, major_angle=90)
    tail = Solid.make_cylinder(1.75, 17, Plane(origin=(USB_X + 20, -91, USB_Z), z_dir=(1, 0, 0)))
    return straight + bend + tail


def strap():
    # Closed 4.8 x 1.0 mm tie witness, relaxed rectangular route behind the arm.
    # XZ outline includes the open space inside the loop.
    z = USB_Z
    outer = [(-5.55, FACE-1.1), (5.55, FACE-1.1), (5.55, z+.82),
             (1.55, z+2.75), (-1.55, z+2.75), (-5.55, z+.82)]
    inner = [(-4.55, FACE-.1), (4.55, FACE-.1), (4.55, z+.27),
             (1.45, z+1.75), (-1.45, z+1.75), (-4.55, z+.27)]
    strip = Polygon(*outer, align=None) - Polygon(*inner, align=None)
    band = Pos(USB_X, -62.85, 0) * extrude(Plane.XZ * strip, amount=4.8)
    lock = block(USB_X+3.8, USB_X+7.4, -68.0, -62.4, z+.75, z+4.0)
    return band + lock


def screw(xy, bearing, length, major=3, head=5.5, height=3, socket=2.5):
    x, y = xy
    bolt = pin(x, y, bearing-length, bearing+.05, major)
    bolt += pin(x, y, bearing, bearing+height, head)
    key = RegularPolygon(socket / (2*cos(radians(30))), 6)
    return bolt - Pos(x, y, bearing+height*.52) * extrude(key, amount=height)


def annulus(xy, z0, z1, od, bore):
    return pin(*xy, z0, z1, od) - pin(*xy, z0-.1, z1+.1, bore)


def named(shape, label, color=None):
    shape.label = label
    if color:
        shape.color = Color(color)
    return shape


def fasteners():
    items = []
    for name, axes, z, length in [
        ("dock", SERVICE, -3.8, 8), ("keeper", LID, DECK, 8), ("bezel", GUARD, 9.2, 10)
    ]:
        for i, xy in enumerate(axes, 1):
            items.append(named(screw(xy, z, length), f"{name} M3x{length} {i}", "#747d86"))
            top = RIM if name != "dock" else BACK - (.45 if i == 1 else 0)
            # Installed pilot-size representation of the insert; knurls melt into the print.
            items.append(named(annulus(xy, top-5.7, top-.05, 4, 3), f"{name} insert {i}", "#bf9250"))
    for i, xy in enumerate(PINS, 1):
        items.append(named(pin(*xy, -12, -4, 3), f"index pin {i}", "#aeb9be"))
    for land, (x0, y0, x1, y1) in LANDS.items():
        items.append(named(block(x0, x1, y0, y1, 1.60, 1.95), f"{land} foam - compressed", "#65635d"))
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
    return Compound(label="Hardware and edge pads - smooth thread envelopes", children=items)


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
            path = Path(tmp) / "rvcam.step"
            subprocess.run([find_kicad(args.kicad_cli), "pcb", "export", "step",
                            "--user-origin", "150x98mm", "--no-dnp", "--subst-models",
                            "-o", str(path), str(PCB)], check=True)
            board = import_step(path)
    board.move(Pos(Z=MASK_OFFSET))
    return named(board, "rvcam PCBA - registered 10.75")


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
            parser.error("the common keeper is dimensioned for 7.75 to 10.75 mm")
        if args.lens_from_top not in offsets:
            offsets.append(args.lens_from_top)
    stls = args.out / "stl"
    stls.mkdir(parents=True, exist_ok=True)
    base = named(bracket(), "Fixed robot bracket", "#486273")
    tray = named(cradle(), "Indexed cradle", "#354b50")
    lid = named(keeper(), "PCB edge keeper", "#688079")
    guards = {d: named(bezel(d), f"Replaceable bezel {d:g}", "#d68b47") for d in offsets}
    printable(base, "fixed-bracket", stls)
    printable(tray, "cradle", stls)
    printable(lid, "edge-keeper", stls, flip=True)
    for d, part in guards.items():
        printable(part, f"bezel-{d:g}", stls)
    if args.prints_only:
        return

    from fit_checks import check_installation
    board = load_board(args)
    tube = named(host(), "REV 21-3540 tube witness", "#aeb9bd")
    hardware = fasteners()
    check_installation(board, tray, lid, base, guards, tube, hardware)
    cable_ref = Compound(label="Cable envelope - Amphenol 10165794", children=[
        named(plug_body(), "Maximum overmold", "#454a51"), named(cable(), "Jacket R20", "#454a51"),
        named(strap(), "Releasable tie on fixed bracket", "#959da6"),
    ])
    assembly = Compound(label="rvcam - installed - lens 10.75 mm", children=[
        base, tray, lid, guards[REGISTERED], board, hardware, tube, cable_ref,
    ])
    path = args.out / "rvcam-enclosure.step"
    if not export_step(assembly, path):
        raise OSError(path)
    print(f"STEP {path}")


if __name__ == "__main__":
    main()
