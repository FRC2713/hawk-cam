---
name: kicad-layout-placement
description: Place or revise footprints on the hawk-cam PCB, map transformed pad locations, evaluate decoupler and regulator placement, and preserve escape corridors on a partially routed board.
---

# Place footprints around their actual connections

Start with the saved project board and schematic. Identify the pads served by each candidate part, including both ends of each current loop. Check the mechanical drawing, fixed connectors, mounting holes, locked footprints, enclosure clearances and existing routes before choosing which parts can move.

## Inspect the pad map

From the project root in PowerShell, use the Python shipped with stock KiCad 10. Adjust the installation path for another installation.

```powershell
$kiBin = Join-Path $env:ProgramFiles 'KiCad/10.0/bin'
& "$kiBin/python.exe" .agents/skills/kicad-layout-placement/scripts/pad_map.py hawk-cam.kicad_pcb U6 C45 L1
```

The rows show actual board-space pad centers in millimetres, with board Y increasing downward. Match by footprint, pad number and net. Duplicate pad numbers can represent separate pieces of copper. Check pad shape, copper layer, clearance and the available approach in PCB Editor before selecting an orientation.

## Choose and test a placement

1. Reserve space for the shortest loops first. For a buck, inspect the input capacitor, VIN, switch ground and their return together. Keep the switch copper compact and give the output-bank feedback pickup a quiet path to the divider. For crystals, compare both signal paths and their load returns.
2. Orient each processor decoupler with its supply pad facing the served pin and room for its ground connection. For adjacent pins, try the parts as a group. Stagger or rotate one if a courtyard or its ground via blocks a neighbor. Put bulk caps and slow pull-ups where they leave these exits accessible.
3. Inspect every affected layer with existing tracks and zones visible. On hawk-cam, trace the exits from U1’s six 3.3 V pads and their decouplers before placing the 0.50 mm supply trunk. Preserve the core, DDR, flash and crystal routes and check the branch to U2 pad 8/C29.
4. Try the limiting connections in PCB Editor at their assigned widths and clearances. Verify a reachable ground plane or the specified direct pad-to-pad return. For C45 pad 2 to U6 pad 4, check the routed length against 3 mm with zero vias. A pad-center distance only estimates available space.
5. When a move affects routed copper, inspect the old endpoints, refill zones and compare native DRC and project routing checks before and after the edit. Follow the [PCB review procedure](../kicad-pcb/SKILL.md). Use the [power review](../kicad-power-review/SKILL.md) for the regulator and the [pair routing skill](../kicad-diff-pair-routing/SKILL.md) for CSI and USB escapes.

Placement workflow adapted from KiStack v0.16.5, layout-placement (Nordic placement lab v18). [Upstream source](https://github.com/BackplaneWorks/Backplane/tree/v0.16.5/deploy/kistack/skills/layout-placement) · [MIT license](LICENSE)
