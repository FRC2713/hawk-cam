"""Shared seat geometry and optional read-only audit. Run the audit with KiCad 10 Python."""

from pathlib import Path
import sys


# x_min, y_min, x_max, y_max in the enclosure's lens-side view (mm).
# The side ledges continue outside the carrier so they grow into the pocket walls.
LANDS = {
    "left": (-15.80, -11.25, -13.80, -8.25),
    "right": (14.42, -8.13, 15.80, -6.67),
    "bottom": (8.00, -24.80, 9.80, -23.40),
}


def audit(board_path):
    import pcbnew as k

    board = k.LoadBoard(str(board_path))

    def probe(rect, enlargement):
        x0, y0, x1, y1 = rect
        # KiCad origin is the upper left of the sheet, with Y increasing down.
        return k.SHAPE_RECT(
            k.FromMM(150 + x0 - enlargement), k.FromMM(98 - y1 - enlargement),
            k.FromMM(x1 - x0 + 2 * enlargement), k.FromMM(y1 - y0 + 2 * enlargement),
        )

    for cu, mask, courtyard in [
        (k.F_Cu, k.F_Mask, k.F_CrtYd), (k.B_Cu, k.B_Mask, k.B_CrtYd)
    ]:
        forbidden = []
        openings = k.SHAPE_POLY_SET()
        board.ConvertBrdLayerToPolygonalContours(mask, openings)
        forbidden.append(("solder-mask opening", openings))
        for fp in board.GetFootprints():
            if fp.GetLayer() == cu:
                fp.BuildCourtyardCaches()
                outline = fp.GetCourtyard(courtyard)
                if not outline.OutlineCount():
                    raise ValueError(f"Missing courtyard on {fp.GetReference()}")
                forbidden.append((fp.GetReference() + " courtyard", outline))
            for pad in fp.Pads():
                if pad.IsOnLayer(cu):
                    poly = k.SHAPE_POLY_SET()
                    pad.TransformShapeToPolygon(poly, cu, 0, k.FromMM(.01), k.ERROR_OUTSIDE)
                    forbidden.append((fp.GetReference() + " pad", poly))
        for item in board.GetTracks():
            if item.IsOnLayer(cu):
                poly = k.SHAPE_POLY_SET()
                item.TransformShapeToPolygon(poly, cu, 0, k.FromMM(.008), k.ERROR_OUTSIDE)
                forbidden.append((item.GetClass(), poly))
        zones = [z for z in board.Zones() if z.IsOnLayer(cu)]
        forbidden.extend((z.GetZoneName(), z.Outline()) for z in zones if z.GetIsRuleArea())
        for name, rect in LANDS.items():
            swept = probe(rect, .20)
            hits = [part for part, poly in forbidden if poly.Collide(swept)]
            if hits:
                raise ValueError(f"{name}, {board.GetLayerName(cu)}: {', '.join(hits)}")
            pours = [z.GetZoneName() for z in zones if z.HasFilledPolysForLayer(cu)
                     and z.GetFilledPolysList(cu).Collide(probe(rect, 0))]
            print(f"{name:6} {board.GetLayerName(cu)}   +/-0.20 mm clear   "
                  f"pours under nominal land: {', '.join(pours) or 'none'}")


if __name__ == "__main__":
    default = Path(__file__).resolve().parents[2] / "rvcam.kicad_pcb"
    audit(Path(sys.argv[1]) if len(sys.argv) > 1 else default)
