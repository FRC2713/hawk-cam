"""Print transformed pad centers from a saved KiCad board, in board coordinates."""

import argparse
from pathlib import Path

import pcbnew


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("board", type=Path)
    parser.add_argument("references", nargs="+", metavar="REF")
    args = parser.parse_args()
    if not args.board.is_file():
        parser.error(f"board file does not exist: {args.board}")
    board = pcbnew.LoadBoard(str(args.board.resolve()))
    for ref in args.references:
        footprint = board.FindFootprintByReference(ref)
        if footprint is None:
            parser.error(f"{ref} not found on {args.board.name}")
        print(f"{ref} ({board.GetLayerName(footprint.GetLayer())})")
        print("  pad     x (mm)    y (mm)  net")
        pads = sorted(footprint.Pads(), key=lambda p: (p.GetPosition().y, p.GetPosition().x))
        for pad in pads:
            pos = pad.GetPosition()
            print(f"  {pad.GetNumber():>3}  {pcbnew.ToMM(pos.x):9.3f}"
                  f" {pcbnew.ToMM(pos.y):9.3f}  {pad.GetNetname()}")


if __name__ == "__main__":
    main()
