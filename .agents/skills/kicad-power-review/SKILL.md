---
name: kicad-power-review
description: Review KiCad power designs for buck placement, feedback routing, rail sequencing, and processor power delivery. Use for read-only reviews of rvcam power schematics or PCB layouts, including partially placed or routed boards.
---

# KiCad power design review

Return a review in the conversation. Keep the design and project files read-only. Direct exports and diagnostics to a temporary directory. Run tools that save beside their input on a temporary project copy.

## Establish what the design shows

Start from the current root schematic, fitted options, and saved board. Follow the requested rail from source through the regulator, feedback network, and distribution to the load pin and its ground return. For resolved nets and pin numbers, `kicad-cli sch export netlist --format kicadxml -o <temp>/rvcam.xml rvcam.kicad_sch` works from the project root. Check each series link’s DNP flag before tracing through it. Its pads can still appear on both nets when the part is omitted.

For physical claims, inspect the relevant footprints and their transformed pads, then follow the tracks, vias, and filled copper on their actual layers. A pad assignment establishes intent. A zone outline, footprint keepout, or ratsnest cannot establish a current path. With placement alone, assess pad orientation and proximity. With absent or incomplete copper, identify the affected checks and finish the schematic review. Use vendor pin tables and layout figures for the exact package when a board note or comparison design disagrees.

Read the reference for the circuit under review. The project mappings are starting points to verify against the checkout.

- For U4 processor and U8 camera buck placement, feedback, passives, and return paths, use [Buck regulators](references/buck-regulators.md).
- For U1 supply pins, decoupling, load margin, or power-up order, use [RV1103G1 power delivery](references/processor-delivery.md).
- For USB input, inrush, or camera supply loads, use [Input switch and camera rails](references/input-camera.md).

## Report blockers first

Lead with any demonstrated fault that prevents the intended operation or violates a required limit. If none is established, say so for the scope reviewed. Follow with credible risks, then evidence gaps and the smallest check that would resolve each. If the user asks for sign-off, state which decision an outstanding gap prevents.

For each finding, cite the project file and the relevant refdes, pin/pad, or net. Name the observed connection or geometry, its electrical consequence, and a specific correction or verification. For a layout finding, include endpoints and layer or location. For a limit, cite the manufacturer’s page, table, or figure and identify the operating conditions. Keep calculated estimates and layout preferences distinguishable from measured failures and specified limits.
