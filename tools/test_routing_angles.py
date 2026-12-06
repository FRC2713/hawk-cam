"""Exercise whole-escape geometry with stock KiCad's pcbnew Python interpreter."""

from collections import defaultdict
import math
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

import pcbnew as pcb

from routing_angles import angle_runs


def add_route(board, name, row, paths, pad_point, via_point):
    """Add one independent F.Cu example. Coordinates in paths are millimetres."""
    net = pcb.NETINFO_ITEM(board, name)
    board.Add(net)

    def point(xy):
        return pcb.VECTOR2I(pcb.FromMM(xy[0]), pcb.FromMM(xy[1] + 4 * row))

    for path in paths:
        for start, end in zip(path, path[1:]):
            track = pcb.PCB_TRACK(board)
            track.SetNet(net)
            track.SetLayer(pcb.F_Cu)
            track.SetWidth(pcb.FromMM(0.15))
            track.SetStart(point(start))
            track.SetEnd(point(end))
            board.Add(track)

    if pad_point is not None:
        footprint = pcb.FOOTPRINT(board)
        footprint.SetReference(f"J{row}")
        footprint.SetPosition(point(pad_point))
        board.Add(footprint)
        pad = pcb.PAD(footprint)
        pad.SetNumber("1")
        pad.SetAttribute(pcb.PAD_ATTRIB_SMD)
        pad.SetShape(pcb.PAD_SHAPE_CIRCLE)
        pad.SetSize(pcb.VECTOR2I(pcb.FromMM(.20), pcb.FromMM(.20)))
        layers = pcb.LSET()
        layers.AddLayer(pcb.F_Cu)
        pad.SetLayerSet(layers)
        pad.SetPosition(point(pad_point))
        pad.SetNet(net)
        footprint.Add(pad)

    if via_point is not None:
        via = pcb.PCB_VIA(board)
        via.SetViaType(pcb.VIATYPE_THROUGH)
        via.SetWidth(pcb.FromMM(.45))
        via.SetDrill(pcb.FromMM(.20))
        via.SetNet(net)
        via.SetPosition(point(via_point))
        board.Add(via)


class TestRoutingAngles(unittest.TestCase):
    def test_contact_midway_along_an_arc(self):
        # The straight track's lower UUID makes KiCad return the arc as its contact.
        # A base-class PCB_TRACK proxy for that contact must not turn the arc into a chord.
        with TemporaryDirectory() as workspace:
            path = Path(workspace) / "arc_contact.kicad_pcb"
            path.write_text("""(kicad_pcb (version 20260206) (generator "pcbnew")
                (layers (0 "F.Cu" signal) (2 "B.Cu" signal))
                (segment (start 0 0.27) (end 0.45 0.27) (width 0.15) (layer "F.Cu")
                    (net "CURVE") (uuid "00000000-0000-4000-8000-000000000001"))
                (arc (start -0.25 0) (mid 0 0.25) (end 0.25 0) (width 0.15) (layer "F.Cu")
                    (net "CURVE") (uuid "00000000-0000-4000-8000-000000000010"))
                (via (at -0.25 0) (size 0.45) (drill 0.2) (layers "F.Cu" "B.Cu")
                    (net "CURVE") (uuid "00000000-0000-4000-8000-000000000020")))""", encoding="utf-8")
            reader = pcb.PCB_IO_KICAD_SEXPR()
            saved = reader.LoadBoard(str(path), None)
            self.assertTrue(saved.BuildConnectivity())
            run, = angle_runs(saved, set())
        self.assertAlmostEqual(run.length_nm / 1e6, math.pi / 4)
        self.assertTrue(run.unresolved_arc)
        self.assertFalse(run.allowed)

    def test_complete_escapes(self):
        origin = (0, 0)
        # Each expected tuple is (whole length in mm, allowed, ambiguous split).
        cases = [
            ("exact_limit", [[origin, (.3, .4), (.6, .8)]],
             origin, (.6, .8), [(1.0, True, False)]),
            ("split_over_limit", [[origin, (.36, .48), (.72, .96)]],
             origin, (.72, .96), [(1.2, False, False)]),
            ("ordinary_approach", [[origin, (.6, 0), (.9, .4)]],
             origin, None, [(1.1, False, False)]),
            ("short_subdivided_bridge", [[origin, (.24, .32), (.44, .32), (.64, .32), (.88, .64)]],
             origin, (.88, .64), [(1.2, False, True)]),
            ("independent_ends", [[origin, (.24, .32), (.74, .32), (1.24, .32), (1.48, .64)]],
             origin, (1.48, .64), [(.4, True, False), (.4, True, False)]),
            ("off_angle_tee", [[(-.24, -.32), origin, (.24, -.32)], [origin, (.24, .32)]],
             (-.24, -.32), (.24, -.32), [(1.2, False, True)]),
            ("touching_end_caps", [[origin, (.36, .48)], [(.39, .52), (.75, 1.)]],
             origin, (.75, 1.), [(1.25, False, True)]),
            ("offset_regular_bridge", [[origin, (.24, .32)], [(.275, .32), (.575, .32)],
                                        [(.61, .32), (.85, .64)]],
             origin, (.85, .64), [(1.17, False, True)]),
            ("separate_end_caps", [[origin, (.36, .48)], [(.48, .64), (.84, 1.12)]],
             origin, (.84, 1.12), [(.6, True, False), (.6, True, False)]),
            ("unanchored", [[origin, (.30, .40)]],
             None, None, [(None, False, False)]),
        ]
        board = pcb.BOARD()
        for row, (name, paths, pad, via, _) in enumerate(cases, 1):
            add_route(board, name, row, paths, pad, via)

        with TemporaryDirectory() as workspace:
            path = str(Path(workspace) / "escape_tests.kicad_pcb")
            self.assertTrue(pcb.SaveBoard(path, board))
            saved = pcb.LoadBoard(path)
            actual = defaultdict(list)
            for run in angle_runs(saved, set()):
                length = round(run.length_nm / 1e6, 6) if math.isfinite(run.length_nm) else None
                actual[run.net].append((length, run.allowed, run.ambiguous_split))
            self.assertEqual(list(angle_runs(saved, {"Default"})), [])
        for name, _, _, _, expected in cases:
            with self.subTest(net=name):
                self.assertCountEqual(actual[name], expected)


if __name__ == "__main__":
    unittest.main()
