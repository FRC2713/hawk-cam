# JLCPCB rules for rvcam

Use **Standard PCB Assembly** for this revision. The schematic has 76 fitted 0201 parts and a 0.35 mm pitch RV1103G1. JLCPCB lists 01005 and 0.35 mm IC pitch for Standard, and 0402 and 0.40 mm for Economic. [Assembly capabilities](https://jlcpcb.com/capabilities/pcb-assembly-capabilities)

The [offline capability archive](capabilities-2026-11-26.zip) contains the full rigid PCB, assembly and stencil tables, the package-spacing matrix, the manufacturer’s diagrams and the original source pages. Extract it and open `index.html`. The snapshot dates to 26 November 2026. [Rigid PCB capabilities](https://jlcpcb.com/capabilities/pcb-capabilities) · [Stencil capabilities](https://jlcpcb.com/capabilities/pcb-stencil-manufacturing) · [Assembly spacing](https://jlcpcb.com/help/article/minimum-spacing-for-smd-components)

## Active KiCad rules

The profile assumes rigid FR-4, 1 oz outer copper, green solder mask, CNC-routed edges and tented through vias. The board currently specifies two copper layers and 1.6 mm thickness. The profile uses dimensions that also work on a conventional four-layer build. Select the production stackup and derive differential-pair dimensions from it before high-speed routing. JLCPCB offers controlled impedance on four or more layers. [Impedance calculator](https://jlcpcb.com/pcb-impedance-calculator)

| Feature | Project setting in mm |
| --- | --- |
| Routing | 0.20 default trace width and clearance. Manufacturing floors of 0.10 for trace width, copper spacing and copper necks. Width presets of 0.10 and 0.15 for escape routing. |
| SMD pads | 0.15 different-net pad clearance within the same footprint when both pads are in the Default net class. Inter-footprint copper and routes use their net-class clearance. Review the pad rule when assigning fine-pitch pins to additional net classes. |
| Through vias | 0.60 diameter / 0.30 drill by default, 0.45 / 0.20 compact preset, 0.25 / 0.15 absolute minimum. Minimum radial ring 0.05. Smaller, potentially extra-cost drill options raise a warning. |
| Component holes | Plated pad radial ring 0.18. Drill edge to foreign copper 0.20, plated pad hole to outer trace 0.28 and to inner copper 0.30. Round drill-to-drill spacing 0.20, raised to 0.45 between two footprint drills. |
| Slots and NPTH | Round NPTH diameter 0.50. Plated slots in footprints must be at least 0.50 wide and twice as long as wide. Non-plated slots in footprints must be at least 1.00 wide. |
| Copper to edge | 0.20 to a CNC-routed edge or cutout. V-scoring requires 0.40 copper clearance at each score line on the production panel. |
| Solder mask | Pad openings at 1:1, green mask web 0.10, opening to foreign copper 0.09. KiCad flags merged openings that bridge different nets. |
| Silkscreen | 1.00 text height, 0.15 text and graphic stroke, 0.15 clearance to exposed pads. |

Board Setup holds the global constraints and router presets. The board file holds mask plotting settings. The custom rule file adds the checks for individual object types. The community rules and their pass/fail boards were a cross-check. The numerical limits here follow JLCPCB’s published tables. [Project settings](../../rvcam.kicad_pro) · [Custom rules](../../rvcam.kicad_dru) · [KiCad rule reference](https://docs.kicad.org/10.0/en/pcbnew/pcbnew.html#custom_design_rules) · [Community rules with tests](https://github.com/tinfever/KiCAD-Custom-DRC-Rules-for-JLCPCB-with-Unit-Tests)

## Assembly checks

- KiCad warns about pasted, numbered SMD copper lands with a dimension below JLCPCB’s general 0.25 × 0.25 mm guidance. The Standard service also lists 0.35 mm pitch. For fine-pitch packages, check the manufacturer’s land pattern and have JLCPCB confirm the copper, mask and paste geometry together. [Rigid PCB capabilities](https://jlcpcb.com/capabilities/pcb-capabilities) · [Assembly capabilities](https://jlcpcb.com/capabilities/pcb-assembly-capabilities)
- JLCPCB measures component spacing from whichever extends farther, the body or the lands. KiCad checks same-side land spacing for the assigned chip, QFN and SOT packages, including same-net pads on different populated parts. Examples include 0.15 between 0201s and 1.00 between a QFN and a chip. Check the package bodies and connector overhangs during placement. Courtyard overlaps are errors. An edge warning uses the courtyard as a conservative proxy for JLCPCB’s 2.50 mm body-to-board-edge requirement. Review intentional edge connectors on the assembly panel. [Spacing matrix and drawing](https://jlcpcb.com/help/article/minimum-spacing-for-smd-components) · [Assembly DFM terms](https://jlcpcb.com/help/article/terms-and-conditions-of-jlcpcb-assembly-service)
- A tented via drill within 0.10 mm of an SMD solder land raises a project warning, including on the same net. Review paste wicking or specify a filled and capped process for intentional via-in-pad. [JLCPCB via processes](https://jlcpcb.com/help/article/pcb-via-covering)
- Standard assembly requires rails and fiducials. The assembly unit or panel must be at least 70 × 70 mm. JLCPCB can add rails to a smaller finished board. For customer panelization, its guidance gives 5 mm rails, 2 mm tooling holes and 1 mm fiducials. [Panel tooling](https://jlcpcb.com/help/article/specifications-for-adding-process-edges-and-positioning-holes) · [Assembly FAQ](https://jlcpcb.com/help/article/common-pcba-after-sales-issues-and-faq)
- In the plotted files, inspect same-net trace channels and hatched copper against the published 0.25 mm spacing, check routed non-plated slots on Edge.Cuts for 1.00 mm width and inspect stencil apertures against the published greater-than-0.08 mm limit. Review exposed-pad paste coverage, tooling, panel dimensions and machining tolerances with the selected process. [Rigid PCB capabilities](https://jlcpcb.com/capabilities/pcb-capabilities) · [Stencil capabilities](https://jlcpcb.com/capabilities/pcb-stencil-manufacturing)

## Footprint review

KiCad 10.0.7 checked all 144 assigned footprints on a temporary board with their schematic nets. Four fabrication errors remain at J1. The narrow-land warnings affect U1, U4, H1, D1, D3 and D4.

- **U7, 2.8 V camera regulator.** The onsemi NCP163ASN280T1G uses KiCad’s `Package_TO_SOT_SMD:SOT-23-5` footprint. Pins 1 and 3 connect to `VCC_3V3`, pin 2 to ground, and pin 5 to `CAM_VANA_2V8`. Pin 4 is open. The closest copper pads are 0.350 mm apart against the 0.150 mm rule. DRC flags eight 0.12 mm silkscreen strokes against the 0.15 mm minimum. [Onsemi pin table, p. 2](https://www.onsemi.com/pdf/datasheet/ncp163-d.pdf#page=2) · [JLCPCB C892208](https://jlcpcb.com/partdetail/onsemi-NCP163ASN280T1G/C892208)
- **TF1, microSD socket.** The two plastic locating pegs now use 1.00 mm non-plated holes. The test board’s drill export places both holes in the NPTH file and DRC clears both former annular-ring errors. [Socket footprint](../../lib/rvlib.pretty/TF-SMD_TF-01A.kicad_mod)
- **J1, USB-C receptacle.** GCT specifies two 0.65 mm locating holes on 5.78 mm centers and 0.60 × 1.15 mm ground lands on 6.40 mm centers. The assigned KiCad footprint follows those dimensions. A1/B12 share one physical land, and A12/B1 share the other. Each land is 0.1944 mm from its neighboring hole. A trial shortened only the hole-facing end of each ground land by 0.030 mm, giving 0.60 × 1.12 mm lands. The hole centers and the opposite ends of the lands stayed fixed. KiCad measured 0.2236 mm and cleared all four errors in that trial. The production schematic still uses the stock GCT footprint. [GCT recommended PCB layout, sheet 1](GCT-USB4105-drawing.pdf) · [GCT source](https://gct.co/files/drawings/usb4105.pdf) · [JLCPCB NPTH guidance](https://jlcpcb.com/blog/npth-design-guide)

### Previous U7 X2SON footprint

TI’s DQN0004A drawing 4215302/E gives **0.235 mm between solder-paste apertures** on sheet 3. Sheet 2 gives **0.220 mm typical between exposed lands**, and calls for copper to extend at least 0.050 mm under the solder mask around each opening. At the nominal exposed gap, that leaves about 0.120 mm between the underlying copper edges if each extends 0.050 mm toward the other. JLCPCB lists 0.150 mm for different-net SMD copper pads. [TI package drawing, sheets 2–3](TI-DQN0004A-package.pdf) · [TI original](https://www.ti.com/lit/ml/qfnd355c/qfnd355c.pdf) · [JLCPCB fabrication capabilities](https://jlcpcb.com/capabilities/pcb-capabilities)

The previous TPS7A2028PDQNR footprint used the same shape for copper, mask and paste. Its four outer copper pads had a 0.100 mm outline stroke. The different-net copper gaps measured 0.1341–0.1342 mm, and the closest paste gap was also about 0.134 mm. A temporary zero-stroke test increased the copper gaps to 0.1841–0.1842 mm. [Original project footprint](../../lib/rvlib.pretty/X2SON-4_L1.0-W1.0-P0.65-TL-EP.kicad_mod) · [JLCPCB X2SON listing](https://jlcpcb.com/partdetail/C2873380)

### H1 camera connector land pattern

Hirose drawing EDC-363044-53-00 specifies 0.180 ±0.020 mm signal-land width at 0.350 mm pitch. That leaves 0.170 mm between adjacent pads. Widening to 0.250 mm would leave 0.100 mm, below JLCPCB’s 0.150 mm different-net pad spacing. Retain the specified width and flag it for JLCPCB DFM review. [Hirose drawing, sheet 1](../cam-5943-081clr/Hirose-BM28B0.6-30DS-53-drawing.pdf) · [JLCPCB land and spacing limits](https://jlcpcb.com/capabilities/pcb-capabilities)

| H1 feature | Current library and board | Hirose nominal |
| --- | --- | --- |
| 30 signal lands | 0.180 × 0.410 mm at Y = ±0.800 mm | 0.180 × 0.330 mm at Y = ±0.785 mm, from 1.900 mm outside span and 1.240 mm inside span |
| Four end lands | 0.530 × 0.310 mm at X = ±3.160 mm, Y = ±0.740 mm | 0.530 × 0.310 mm at X = ±3.155 mm, Y = ±0.745 mm |
| Stencil and center region | Paste follows the current lands. The footprint has no routing keepout. | Nominal paste apertures match the recommended lands, with an 80 µm stencil. The hatched center between the two rows is marked free of conductive traces. |

Before placement, bring the land lengths, row positions and paste apertures to Hirose’s nominal drawing and keep top copper out of the hatched center. A temporary board with the nominal lands retained the same pad numbers, nets and 0.170 mm pad spacing. Send the drawn apertures and local stencil thickness for assembly review. [Hirose drawing, sheets 1 and 3](../cam-5943-081clr/Hirose-BM28B0.6-30DS-53-drawing.pdf) · [JLCPCB connector listing](https://jlcpcb.com/partdetail/C3643247)
