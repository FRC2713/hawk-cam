"""Draw selected nets on both outer copper layers using KiCad's Python."""

import argparse
import colorsys
import math
from pathlib import Path
import xml.etree.ElementTree as ET

import pcbnew as pcb


LAYERS = (pcb.F_Cu, pcb.B_Cu)
BACKGROUND = "#101820"
GROUND = "#929fa9"
ERROR = pcb.FromMM(0.001)


def element(parent, tag, **attrs):
    return ET.SubElement(parent, tag, {k.replace("_", "-"): str(v) for k, v in attrs.items()})


def label(parent, x, y, value, size=14):
    element(parent, "text", x=x, y=y, fill="#ecf2f5", font_size=size).text = value


def net_color(index):
    hue = (0.09 + index * 0.618034) % 1
    rgb = colorsys.hsv_to_rgb(hue, 0.64, 0.97)
    return "#" + "".join(f"{round(c * 255):02x}" for c in rgb)


def polygon_path(polys):
    rings = []
    for i in range(polys.OutlineCount()):
        contours = [polys.COutline(i)]
        contours.extend(polys.CHole(i, j) for j in range(polys.HoleCount(i)))
        for contour in contours:
            points = []
            for j in range(contour.PointCount()):
                point = contour.CPoint(j)
                points.append(f"{pcb.ToMM(point.x):.6f},{pcb.ToMM(point.y):.6f}")
            if points:
                rings.append("M" + " L".join(points) + " Z")
    return " ".join(rings)


def draw_item(group, item, layer, color):
    net = item.GetNetname()
    is_pad = isinstance(item, pcb.PAD)
    is_via = isinstance(item, pcb.PCB_VIA)
    if not item.IsOnLayer(layer):
        return
    polys = pcb.SHAPE_POLY_SET()
    if not (is_via or is_pad) or item.FlashLayer(layer):
        item.TransformShapeToPolygon(polys, layer, 0, ERROR, pcb.ERROR_INSIDE)
    path = polygon_path(polys)
    if path:
        surface = element(group, "path", d=path, fill=color, fill_rule="evenodd")
        if is_pad:
            surface.set("fill-opacity", "0.68")
            caption = f"{item.GetParentFootprint().GetReference()}.{item.GetNumber()} pad"
        else:
            caption = "via" if is_via else "track"
        element(surface, "title").text = f"{net} · {caption}"
    if is_via:
        point = item.GetPosition()
        element(group, "circle", cx=pcb.ToMM(point.x), cy=pcb.ToMM(point.y),
                r=pcb.ToMM(item.GetDrillValue()) / 2, fill=BACKGROUND)
    elif is_pad and item.HasHole():
        hole = pcb.SHAPE_POLY_SET()
        item.TransformHoleToPolygon(hole, 0, ERROR, pcb.ERROR_INSIDE)
        element(group, "path", d=polygon_path(hole), fill=BACKGROUND, fill_rule="evenodd")


def preview(board, names, ground, margin):
    colors = {name: net_color(i) for i, name in enumerate(names)}
    unknown = [name for name in names if not board.FindNet(name)]
    if unknown:
        raise ValueError("Unknown net(s): " + ", ".join(unknown))
    tracks, pads, vias, ground_vias = [], [], [], []
    for item in board.GetTracks():
        if item.GetNetname() in colors:
            (vias if isinstance(item, pcb.PCB_VIA) else tracks).append(item)
        elif isinstance(item, pcb.PCB_VIA) and item.GetNetname() == ground:
            ground_vias.append(item)
    for pad in board.GetPads():
        if pad.GetNetname() in colors:
            pads.append(pad)
    boxes = [item.GetBoundingBox() for item in tracks + pads + vias
             if any(item.IsOnLayer(layer) for layer in LAYERS)]
    if not boxes:
        raise ValueError("Selected nets have no outer-layer pads, tracks or vias")
    left = pcb.ToMM(min(b.GetLeft() for b in boxes)) - margin
    top = pcb.ToMM(min(b.GetTop() for b in boxes)) - margin
    right = pcb.ToMM(max(b.GetRight() for b in boxes)) + margin
    bottom = pcb.ToMM(max(b.GetBottom() for b in boxes)) + margin
    panel = 620
    scale = min(panel / (right - left), 620 / (bottom - top))
    height = (bottom - top) * scale
    width = 2 * panel + 54
    legend_y = 100 + height
    doc_height = math.ceil(legend_y + 26 * len(names) + 55)
    svg = ET.Element("svg", xmlns="http://www.w3.org/2000/svg", width=str(width),
                     height=str(doc_height), viewBox=f"0 0 {width} {doc_height}")
    svg.set("font-family", "sans-serif")
    element(svg, "title").text = "Outer copper layers · component-side orientation"
    element(svg, "rect", width="100%", height="100%", fill=BACKGROUND)
    label(svg, 18, 27, "Outer copper layers · both viewed from the front", 20)
    defs = element(svg, "defs")
    for index, layer in enumerate(LAYERS):
        x = 18 + index * (panel + 18)
        label(svg, x, 55, board.GetLayerName(layer), 16)
        origin_x = x + (panel - (right - left) * scale) / 2
        clip = element(defs, "clipPath", id=f"panel-{index}")
        element(clip, "rect", x=origin_x, y=67, width=(right-left)*scale, height=height)
        frame = element(svg, "g", clip_path=f"url(#panel-{index})")
        transform = f"translate({origin_x} 67) scale({scale}) translate({-left} {-top})"
        view = element(frame, "g", transform=transform)
        for item in ground_vias:
            box = item.GetBoundingBox()
            if (pcb.ToMM(box.GetRight()) >= left and pcb.ToMM(box.GetLeft()) <= right
                    and pcb.ToMM(box.GetBottom()) >= top and pcb.ToMM(box.GetTop()) <= bottom):
                draw_item(view, item, layer, GROUND)
        for item in pads + tracks + vias:
            draw_item(view, item, layer, colors[item.GetNetname()])
    for i, name in enumerate(names):
        y = legend_y + i * 26
        element(svg, "rect", x=18, y=y-10, width=17, height=9, fill=colors[name])
        label(svg, 45, y, name)
    note_y = legend_y + 26 * len(names)
    label(svg, 18, note_y, f"Muted fill = pad    Ring = via    Dark center = drill    Gray = {ground} via")
    length = 10 ** math.floor(math.log10(100 / scale))
    for factor in (5, 2):
        if factor * length * scale <= 100:
            length *= factor
            break
    element(svg, "path", d=f"M18,{note_y+25} h{scale*length}", stroke="white", stroke_width=2)
    label(svg, 26 + length * scale, note_y + 29, f"{length:g} mm")
    return ET.ElementTree(svg)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("board", type=Path)
    parser.add_argument("nets", nargs="+", help="Exact KiCad net names in legend order")
    parser.add_argument("-o", "--output", required=True, type=Path, help="Output SVG path")
    parser.add_argument("--ground-net", default="GND")
    parser.add_argument("--margin-mm", type=float, default=1.0)
    args = parser.parse_args()
    if args.output.suffix.lower() != ".svg" or args.output.resolve() == args.board.resolve():
        parser.error("Choose a separate .svg output file")
    if not math.isfinite(args.margin_mm) or args.margin_mm < 0:
        parser.error("--margin-mm must be finite and nonnegative")
    if not args.board.is_file():
        parser.error(f"Board file not found: {args.board}")
    try:
        tree = preview(pcb.LoadBoard(str(args.board)), list(dict.fromkeys(args.nets)),
                       args.ground_net, args.margin_mm)
        tree.write(args.output, encoding="utf-8", xml_declaration=True)
    except (OSError, ValueError) as error:
        parser.error(str(error))


if __name__ == "__main__":
    main()
