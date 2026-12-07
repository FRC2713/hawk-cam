"""Carrier datums shared by the case and its read-only KiCad 10 mounting audit."""

from pathlib import Path
import sys


WIDTH, HEIGHT, THICKNESS = 28.0, 26.0, 1.60
ORIGIN = (150.0, 98.0)  # KiCad coordinates of the middle of the top routed edge
DRILL, KEEPOUT = 2.20, 5.00


def from_top_left(right, down):
    """Drawing coordinates to lens-side CAD coordinates, X right and Y up."""
    return right - WIDTH / 2, -down


MOUNTS = {
    "MH1": from_top_left(2.70, 2.70),
    "MH2": from_top_left(25.30, 2.70),
    "MH3": from_top_left(25.30, 23.30),
}
JST = from_top_left(5.50, 22.60)
HEADER = from_top_left(25.45, 7.95)
KEY = from_top_left(3.00, 21.50)
LED = from_top_left(22.285, 5.495)
H1 = from_top_left(14.00, 22.75)


def audit(board_path):
    import pcbnew as k

    board = k.LoadBoard(str(board_path))
    footprints = {fp.GetReference(): fp for fp in board.GetFootprints()}

    def board_point(x, y):
        return k.VECTOR2I(k.FromMM(ORIGIN[0] + x), k.FromMM(ORIGIN[1] - y))

    outline = k.SHAPE_POLY_SET()
    if not board.GetBoardPolygonOutlines(outline, False):
        raise ValueError("Missing routed outline")
    edges = outline.BBox()
    if (edges.GetOrigin() != board_point(-WIDTH/2, 0)
            or edges.GetEnd() != board_point(WIDTH/2, -HEIGHT)
            or board.GetDesignSettings().GetBoardThickness() != k.FromMM(THICKNESS)):
        raise ValueError("Carrier outline, origin or thickness differs from the cradle")

    interfaces = [
        ("J1", JST, k.B_Cu, 180), ("J2", HEADER, k.F_Cu, 0),
        ("Key1", KEY, k.F_Cu, 90), ("LED2", LED, k.F_Cu, 270), ("H1", H1, k.F_Cu, 0),
    ]
    for ref, xy, side, angle in interfaces:
        fp = footprints[ref]
        if (fp.GetPosition() != board_point(*xy) or fp.GetLayer() != side
                or fp.GetOrientationDegrees() % 360 != angle):
            raise ValueError(f"{ref} moved relative to its enclosure interface")

    copper = list(board.GetEnabledLayers().CuStack())
    for ref, xy in MOUNTS.items():
        mount = footprints[ref]
        pad, = mount.Pads()
        center = board_point(*xy)
        if (pad.GetAttribute() != k.PAD_ATTRIB_NPTH or pad.GetPosition() != center
                or pad.GetDrillSize() != k.VECTOR2I(k.FromMM(DRILL), k.FromMM(DRILL))):
            raise ValueError(f"{ref} needs a round {DRILL:.2f} mm NPTH on the boss axis")
        radius = k.FromMM(KEEPOUT / 2)
        gauge = k.SHAPE_CIRCLE(center, radius)
        disk = k.SHAPE_POLY_SET()
        gauge.TransformToPolygon(disk, k.FromMM(.001), k.ERROR_INSIDE)
        area, = [z for z in mount.Zones() if z.GetIsRuleArea()]
        for boundary in (outline, area.Outline()):
            outside = k.SHAPE_POLY_SET(disk)
            outside.BooleanSubtract(boundary)
            if outside.OutlineCount():
                raise ValueError(f"{ref} bearing envelope extends outside its reserved area")
        if not (area.GetDoNotAllowVias() and area.GetDoNotAllowTracks()
                and area.GetDoNotAllowZoneFills() and area.GetDoNotAllowFootprints()
                and all(area.IsOnLayer(layer) for layer in copper)):
            raise ValueError(f"{ref} is missing its all-layer mounting keepout")
        for other, fp in footprints.items():
            if other == ref:
                continue
            fp.BuildCourtyardCaches()
            for side in (k.F_CrtYd, k.B_CrtYd):
                if fp.GetCourtyard(side).Collide(gauge):
                    raise ValueError(f"{other} courtyard enters {ref} tool/boss clearance")
            for p in fp.Pads():
                if any(p.IsOnLayer(layer) and p.GetEffectiveShape(layer).Collide(gauge)
                       for layer in copper):
                    raise ValueError(f"{other} pad enters {ref} keepout")
        for track in board.GetTracks():
            if track.GetEffectiveShape().Collide(gauge):
                raise ValueError(f"Track or via enters {ref} keepout")
        for z in board.Zones():
            if z.GetIsRuleArea():
                if z.GetDoNotAllowFootprints() and z.Outline().Collide(gauge):
                    raise ValueError(f"{ref} enters reserved area {z.GetZoneName()}")
                continue
            # A fill may meet the keepout boundary. KiCad's integer distance
            # can round down by one nanometer at a tangent.
            for layer in copper:
                if z.IsOnLayer(layer) and z.HasFilledPolysForLayer(layer):
                    fill = z.GetFilledPolysList(layer)
                    if not fill.IsEmpty() and fill.Distance(center) < radius - 1:
                        raise ValueError(f"Copper fill on {board.GetLayerName(layer)} enters {ref} keepout")
        print(f"{ref}: {xy} in case coordinates, {DRILL:.2f} mm NPTH, "
              f"{KEEPOUT:.2f} mm clear on both faces and {len(copper)} copper layers")


if __name__ == "__main__":
    default = Path(__file__).resolve().parents[2] / "hawk-cam.kicad_pcb"
    audit(Path(sys.argv[1]) if len(sys.argv) > 1 else default)
