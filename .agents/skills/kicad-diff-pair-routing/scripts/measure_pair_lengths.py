"""Measure whole, unbranched two-pad nets with KiCad 10 DRC, including via height.

The companion geometry audit rejects disconnected paths and via re-entry on the
same temporary board. Continuous contact with a generated lead-in is reported
for review alongside the lengths.
"""
import argparse
import json
import os
from pathlib import Path
import re
import shutil
import subprocess
import sys
import tempfile
from decimal import Decimal
from uuid import uuid4


def check_topology(board_path, nets):
    # Runs with KiCad's Python even if the command was started with plain Python.
    import pcbnew
    from check_pair_geometry import audit

    board = pcbnew.LoadBoard(board_path)
    if not board.BuildConnectivity():
        sys.exit("Cannot build KiCad connectivity")
    for net in nets:
        try:
            findings = audit(board, net)
        except (ValueError, RuntimeError) as exc:
            sys.exit(f"{net}: {exc}")
        for severity, finding in findings:
            print(f"{severity} {net}: {finding}")
        if any(severity != "REVIEW" for severity, _ in findings):
            sys.exit(f"Cannot report a physical path length for {net}")


def measure(board, nets, cli, kicad_python, work):
    scratch = work / board.name
    shutil.copyfile(board, scratch)
    project = json.loads(board.with_suffix(".kicad_pro").read_text(encoding="utf-8-sig"))
    settings = project["board"]["design_settings"]
    settings.setdefault("rules", {})["use_height_for_length_calcs"] = True
    severities = settings.setdefault("rule_severities", {})
    for check in ("length_out_of_range", "unconnected_items", "track_dangling", "via_dangling"):
        severities[check] = "error"
    scratch.with_suffix(".kicad_pro").write_text(json.dumps(project), encoding="utf-8")
    subprocess.run([kicad_python, "-B", str(Path(__file__).resolve()), "--check-topology",
                    str(scratch), *nets], check=True)

    # Footprints and stackup are embedded in the board. Resolve the project's
    # local footprint table as well for KiCad's footprint-library comparison.
    table = board.parent / "fp-lib-table"
    if table.is_file():
        content = table.read_text(encoding="utf-8").replace("${KIPRJMOD}", board.parent.as_posix())
        (work / table.name).write_text(content, encoding="utf-8")

    prefix = f"measure_{uuid4().hex}_"
    names = {f"{prefix}{i}": net for i, net in enumerate(nets)}
    rules = ["(version 1)"]
    for name, net in names.items():
        rules.append(f"""(rule "{name}" (condition "A.NetName == '{net}'") (constraint length (max 0mm)))""")
    scratch.with_suffix(".kicad_dru").write_text("\n".join(rules), encoding="utf-8")
    report = work / "lengths.json"
    subprocess.run([cli, "pcb", "drc", "--format", "json", "--units", "mm",
                    "--severity-all", "--refill-zones", "-o", str(report), str(scratch)],
                   cwd=work, stdout=subprocess.DEVNULL, check=True,
                   env={**os.environ, "LANG": "C", "LC_ALL": "C"})
    data = json.loads(report.read_text(encoding="utf-8"))
    failures = data["unconnected_items"] + [
        v for v in data["violations"] if v["type"] in {"track_dangling", "via_dangling"}]
    for v in failures:
        for net in nets:
            if any(f"[{net}]" in item["description"] for item in v["items"]):
                raise ValueError(f"{net} has an open or dangling connection")
    lengths = {}
    for v in data["violations"]:
        if v["type"] != "length_out_of_range":
            continue
        result = re.search(r"rule '(" + prefix + r"\d+)'[^;]*; actual ([\d.]+) mm\)", v["description"])
        if not result or result[1] not in names:
            continue
        net = names[result[1]]
        if net in lengths:
            raise ValueError(f"{net} has multiple native length measurements")
        for item in v["items"]:
            marker = re.search(r"\[([^\]]+)\]", item["description"])
            if marker and marker[1] != net:
                raise ValueError(f"{net} length diagnostic marks copper on {marker[1]}")
        lengths[net] = Decimal(result[2])
    missing = set(nets) - lengths.keys()
    if missing:
        raise ValueError("no native two-pad length measurement for " + ", ".join(sorted(missing)))
    return lengths


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("board", type=Path)
    parser.add_argument("--pair", nargs=2, metavar=("P_NET", "N_NET"), action="append", required=True)
    default_cli = shutil.which("kicad-cli") or str(Path(os.environ.get("ProgramFiles", "")) /
                                                 "KiCad/10.0/bin/kicad-cli.exe")
    parser.add_argument("--cli", default=default_cli, help="path to KiCad 10 kicad-cli")
    parser.add_argument("--kicad-python", help="Python with the matching KiCad pcbnew module")
    args = parser.parse_args()
    nets = [net for pair in args.pair for net in pair]
    if len(set(nets)) != len(nets) or any(not re.fullmatch(r"[A-Za-z0-9_/.+ ():-]+", n) for n in nets):
        parser.error("supply distinct literal net names using letters, digits, spaces or _/.+():-")
    try:
        bundled_python = Path(shutil.which(args.cli) or args.cli).with_name("python.exe")
        kicad_python = args.kicad_python or (str(bundled_python) if bundled_python.is_file() else sys.executable)
        with tempfile.TemporaryDirectory(prefix="pair-lengths-") as tmp:
            lengths = measure(args.board.resolve(), nets, args.cli, kicad_python, Path(tmp))
    except (OSError, ValueError, KeyError, subprocess.CalledProcessError) as exc:
        sys.exit(f"Measurement failed: {exc}")
    print("KiCad routed lengths in mm, including via height")
    for p, n in args.pair:
        print(f"{p} {lengths[p]:.4f}   {n} {lengths[n]:.4f}   pair skew {abs(lengths[p]-lengths[n]):.4f}")
    print(f"Spread across all selected conductors: {max(lengths.values())-min(lengths.values()):.4f} mm")


if __name__ == "__main__":
    if sys.argv[1:2] == ["--check-topology"]:
        check_topology(sys.argv[2], sys.argv[3:])
    else:
        main()
