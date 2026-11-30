# JLCPCB rules for rvcam

Use **Standard PCB Assembly** for this revision. The schematic has 75 fitted 0201 parts and a 0.35 mm pitch RV1103G1. JLCPCB lists 01005 and 0.35 mm IC pitch for Standard, and 0402 and 0.40 mm for Economic. [Assembly capabilities](https://jlcpcb.com/capabilities/pcb-assembly-capabilities)

The [offline capability archive](capabilities-2026-11-26.zip) contains the full rigid PCB, assembly and stencil tables, the package-spacing matrix, the manufacturer’s diagrams and the original source pages. Extract it and open `index.html`. The snapshot dates to 26 November 2026. [Rigid PCB capabilities](https://jlcpcb.com/capabilities/pcb-capabilities) · [Stencil capabilities](https://jlcpcb.com/capabilities/pcb-stencil-manufacturing) · [Assembly spacing](https://jlcpcb.com/help/article/minimum-spacing-for-smd-components)

## Active KiCad rules

The routing profile uses **JLC04161H-3313**, a rigid four-layer FR-4 stack ordered at 1.6 mm nominal, with 1 oz outer copper, 0.5 oz inner copper, green solder mask, CNC-routed edges and tented through vias. Both outer signal layers are 0.0994 mm from their adjacent reference planes. The inner dielectric is 1.265 mm. Select this stack and controlled impedance when ordering. [JLCPCB stackup table](https://jlcpcb.com/impedance) · [Board stackup](../../rvcam.kicad_pcb)

| Feature | Project setting in mm |
| --- | --- |
| Routing | 0.20 default trace width and clearance. Manufacturing floors of 0.10 for trace width, copper spacing and copper necks. Exact class widths apply to tracks and arcs. Local pad exits use only the widths listed below. |
| SMD pads | 0.15 different-net land spacing within a footprint for the project routing classes. At the two 0.35 mm pitch parts, U1 and H1, a track or arc may approach a pad to 0.15. Ordinary inter-footprint and trace-to-trace clearance is 0.20. |
| Through vias | 0.60 diameter / 0.30 drill by default, 0.45 / 0.20 compact preset, 0.25 / 0.15 absolute minimum. Minimum radial ring 0.05. Smaller, potentially extra-cost drill options raise a warning. |
| Component holes | Plated pad radial ring 0.18. Drill edge to foreign copper 0.20, plated pad hole to outer trace 0.28 and to inner copper 0.30. Round drill-to-drill spacing 0.20, raised to 0.45 between two footprint drills. |
| Slots and NPTH | Round NPTH diameter 0.50. Plated slots in footprints must be at least 0.50 wide and twice as long as wide. Non-plated slots in footprints must be at least 1.00 wide. |
| Copper to edge | 0.20 to a CNC-routed edge or cutout. V-scoring requires 0.40 copper clearance at each score line on the production panel. |
| Solder mask | Pad openings at 1:1, green mask web 0.10, opening to foreign copper 0.09. KiCad flags merged openings that bridge different nets. |
| Silkscreen | 1.00 text height, 0.15 text and graphic stroke, 0.15 clearance to exposed pads. |

Board Setup holds the global constraints and router presets. The board file holds mask plotting settings. The custom rule file adds the checks for individual object types. The community rules and their pass/fail boards were a cross-check. The numerical limits here follow JLCPCB’s published tables. [Project settings](../../rvcam.kicad_pro) · [Custom rules](../../rvcam.kicad_dru) · [KiCad rule reference](https://docs.kicad.org/10.0/en/pcbnew/pcbnew.html#custom_design_rules) · [Community rules with tests](https://github.com/tinfever/KiCAD-Custom-DRC-Rules-for-JLCPCB-with-Unit-Tests)

## Routing constraints

Use F.Cu over ground on In1.Cu and B.Cu over ground on In2.Cu for the controlled signals. For both outside layers, JLCPCB’s calculator gives the following widths with the **non-coplanar** differential or single-ended model. To reproduce them, select rigid, four layers, 1.6 mm, 1 oz outer and 0.5 oz inner copper, then select the **JLC04161H-3313** result. Keep continuous ground under these routes and stitch the reference planes beside signal layer changes. [Impedance calculator](https://jlcpcb.com/pcb-impedance-calculator/) · [Calculator model and parameters](https://jlcpcb.com/help/article/user-guide-to-the-jlcpcb-impedance-calculator)

| KiCad class | Assigned signals | Target | Calculator width | KiCad width / pair gap |
| --- | --- | --- | ---: | --- |
| `CSI_100ohm` | `MIPI_LVDS_CLK_P/N`, `MIPI_LVDS_D0_P/N`, `MIPI_LVDS_D1_P/N` | 100 Ω differential ±10% | 4.69 mil | 0.119 / 0.2032 mm |
| `USB_90ohm` | `USB_P/N` on U1 and `USB_CONN_P/N` on J1/D1 | 90 Ω differential ±10% | 6.05 mil | 0.1524 / 0.2032 mm |
| `FSPI_50ohm` | `FSPI_CLK_SOC`, `/Storage/FSPI_CLK`, `FSPI_CS0N`, `FSPI_D0`–`FSPI_D3` | 50 Ω single-ended ±10% | 5.94 mil | 0.1524 mm |
| `Camera_MCLK` | `MIPI_CLK` and `/Camera/MIPI_LVDS_MCLK0` across R24 | 50 Ω single-ended design target | 5.94 mil | 0.1524 mm |

USB, FSPI and camera MCLK share a 6 mil CAD width. Their routing and spacing constraints differ. All four controlled classes select 0.45/0.20 mm through vias, use the two modeled outer layers, and require 0.50 mm to same-layer pours. The coupled pair gap target is 8 mil. Parallel sections outside 7–9 mil raise a review warning. The fabrication order specifies finished impedance and tolerance. [JLCPCB impedance calculator](https://jlcpcb.com/pcb-impedance-calculator/) · [Rigid PCB capabilities](https://jlcpcb.com/capabilities/pcb-capabilities)

| Other routing classes | Exact track width | Use |
| --- | ---: | --- |
| `Default` | 0.20 mm | Digital controls, I²C, UART, SWD, sequencing, the status LED and the recovery switch. Also applies to new unclassified nets. |
| `Crystal`, `Analog_Sense` | 6 mil | Crystal loop and quiet analog nodes, including regulator feedback, ADC, calibration and eFuse controls. Crystal nets allow zero vias. |
| `Core_Power` | 1.00 mm | U3 output after L2, `VDD_0V9`. Use broad local copper for distribution. |
| `Power` | 0.50 mm | `VBUS`, `VSYS_5V`, `VCC_3V3`, `VCC_DDR` and `VCC_1V8`. |
| `Local_Supply` | 0.30 mm | All three camera rails including `CAM_IO_1V8`, VCCIO6 and the four local analog supply branches. |
| `Buck_SW`, `Core_SW` | 0.50 / 0.80 mm | U6/L1 (LX1), U4/L3 (LX3) and U8/L5 (SW_CAM) use 0.50 mm. U3/L2 (LX2) uses 0.80 mm. Each TPS62903 switch output is pin 2. Switch nodes stay on the component layer with zero vias. |
| `Ground` | 0.25 mm | Routed stubs. Use ground planes and direct local copper for power, bypass and ESD returns. |

Copper width, clearance, hole sizes and copper-to-edge limits are independent DRC checks. The per-class track-width minimum, preferred value and maximum are equal. Splitting a trace into shorter segments preserves the same width requirement. Size each power trunk or pour for its load and allowable voltage drop. [Exact net assignments](../../rvcam.kicad_pro) · [Native DRC rules](../../rvcam.kicad_dru)

### Pad-local width exceptions

For a listed landing, select its width preset, route directly outward from the pad, then switch back to the net class. The entire narrow track or arc, including its end caps, must fit inside the named landing. It must also touch the contact marker inside that land and carry the designated net. These footprint areas follow placement and side changes. Each pin also accepts its normal class width. Ordinary trace clearances and the board-edge rule still apply.

| Physical connection | Permitted local width |
| --- | ---: |
| U1 and H1 fine-pitch power, ground and ordinary digital pins with marked exits | 0.14 mm |
| TPS62903RPJR at U3/U4/U6/U8, marked SW-2, VOS-3, GND-4 and VIN-6 landings | 0.20 mm |
| U5 eFuse IN and OUT bar pads | 0.30 mm |
| J2-4 VTREF (either outer layer) and the supply-side pad of R30 (3.3 V), R34 (processor core), R36 (DDR) and R51 (camera core) | 0.20 mm |
| Supply-side pad of the marked 0201/0402 `VDD_0V9` capacitors and both pads of the FB3 rail link | 0.35 mm |

The project-local passive footprints use the KiCad 10 `Capacitor_SMD` and `Resistor_SMD` land, mask, paste and 3D geometry with pad-local rule areas added. [Upstream KiCad footprints](https://gitlab.com/kicad/libraries/kicad-footprints) · [KiCad library license](https://www.kicad.org/libraries/license/)

FSPI trunk-to-trunk clearance is 12 mil. USB trunks require 0.51 mm and CSI trunks 0.357 mm to unrelated routed signals. Pair mates retain their coupled gap. Short footprint-defined signal launches allow the ordinary track clearance at the relevant U1, H1 or D1 pins. Launch widths follow the net class. On adjacent U1 pins, start just off the pad centerline where needed to keep the 0.20 mm trace-to-trace clearance and the full class width. At R62 and R63, end each 0.1524 mm USB trace 0.05 mm outward from its pad center along the resistor axis. This leaves 0.588 mm between the opposing trace ends, meeting the 0.51 mm rule.

| Interface | Check after routing |
| --- | --- |
| Camera CSI | KiCad checks 24 mil (0.6096 mm) P/N skew separately for each pair. Compare each data pair with the clock pair to the tighter 42 mil (1.0668 mm) package-plus-PCB limit in Rockchip §3.3.6. The U1 footprint has no package flight lengths entered. Include those when available. |
| USB | Compare the full D+ path (J1-3 → D1-1 → R62 → U1-19) with D− (J1-2 → D1-2 → R63 → U1-18). KiCad checks the pair on each side of the resistors separately. Sum both copper sections for each polarity. The 30 mil (0.762 mm) skew budget applies end to end. Place D1 by J1 and the matched damping resistors by U1. |
| SPI NAND | Compare each data and CS route with the sum of U1-33 → R13-1 and R13-2 → U2-6. Rockchip allows 300 mil (7.62 mm) to the clock. Group the two clock nets in Net Inspector to obtain their combined board length. |

The project includes via height in length calculations. The physical reference-plane continuity and interface endpoint checks apply to hand-routed, scripted and imported copper. The SPECCTRA exporter carries class width, clearance and through-via settings. Run native KiCad DRC on any imported result to apply the project’s differential and custom rules. [Rockchip hardware guide, §§3.2–3.3](../luckfox-pico/Hardware/Rockchip-RV1103G-RV1106G-hardware-design-guide-CN.pdf) · [KiCad length and rule behavior](https://docs.kicad.org/10.0/en/pcbnew/pcbnew.html#custom_design_rules) · [KiCad 10.0.7 SPECCTRA exporter](https://github.com/KiCad/kicad-source-mirror/blob/10.0.7/pcbnew/specctra_import_export/specctra_export.cpp#L1694-L1775)

Run the first command from the project directory to fail on DRC errors, including off-width tracks. The second command includes warnings for review. Before fabrication, require zero unconnected items and zero schematic parity entries in the full report, then review the JLCPCB advisories in `violations`. An earlier populated pre-routing revision reported 335 open connections, zero other DRC errors, zero schematic parity issues and 300 warnings covering small lands, assembly edge distances and silkscreen. KiCad 10.0.7 caps the combined assertion findings at 199, so the individual pads and strokes listed can vary. The named JLCPCB warnings also confirm the custom rules loaded. [KiCad DRC reporting limits](https://github.com/KiCad/kicad-source-mirror/blob/10.0.7/pcbnew/drc/drc_engine.cpp)

```powershell
& "$env:ProgramFiles/KiCad/10.0/bin/kicad-cli.exe" pcb drc --format json --severity-error --exit-code-violations --schematic-parity --output "$env:TEMP/rvcam-drc-errors.json" rvcam.kicad_pcb
& "$env:ProgramFiles/KiCad/10.0/bin/kicad-cli.exe" pcb drc --format json --severity-all --schematic-parity --output "$env:TEMP/rvcam-drc.json" rvcam.kicad_pcb
```

## Assembly checks

- KiCad warns about pasted, numbered SMD copper lands with a dimension below JLCPCB’s general 0.25 × 0.25 mm guidance. The Standard service also lists 0.35 mm pitch. For fine-pitch packages, check the manufacturer’s land pattern and have JLCPCB confirm the copper, mask and paste geometry together. [Rigid PCB capabilities](https://jlcpcb.com/capabilities/pcb-capabilities) · [Assembly capabilities](https://jlcpcb.com/capabilities/pcb-assembly-capabilities)
- JLCPCB measures component spacing from whichever extends farther, the body or the lands. KiCad checks same-side land spacing for the assigned chip, QFN and SOT packages, including same-net pads on different populated parts. Examples include 0.15 between 0201s and 1.00 between a QFN and a chip. Check the package bodies and connector overhangs during placement. Courtyard overlaps are errors. An edge warning uses the courtyard as a conservative proxy for JLCPCB’s 2.50 mm body-to-board-edge requirement. Review intentional edge connectors on the assembly panel. [Spacing matrix and drawing](https://jlcpcb.com/help/article/minimum-spacing-for-smd-components) · [Assembly DFM terms](https://jlcpcb.com/help/article/terms-and-conditions-of-jlcpcb-assembly-service)
- A tented via drill within 0.10 mm of an SMD solder land raises a project warning, including on the same net. Review paste wicking or specify a filled and capped process for intentional via-in-pad. [JLCPCB via processes](https://jlcpcb.com/help/article/pcb-via-covering)
- Standard assembly requires rails and fiducials. The assembly unit or panel must be at least 70 × 70 mm. JLCPCB can add rails to a smaller finished board. For customer panelization, its guidance gives 5 mm rails, 2 mm tooling holes and 1 mm fiducials. [Panel tooling](https://jlcpcb.com/help/article/specifications-for-adding-process-edges-and-positioning-holes) · [Assembly FAQ](https://jlcpcb.com/help/article/common-pcba-after-sales-issues-and-faq)
- In the plotted files, inspect same-net trace channels and hatched copper against the published 0.25 mm spacing, check routed non-plated slots on Edge.Cuts for 1.00 mm width and inspect stencil apertures against the published greater-than-0.08 mm limit. Review exposed-pad paste coverage, tooling, panel dimensions and machining tolerances with the selected process. [Rigid PCB capabilities](https://jlcpcb.com/capabilities/pcb-capabilities) · [Stencil capabilities](https://jlcpcb.com/capabilities/pcb-stencil-manufacturing)

## Footprint review

The original footprint review used a 144-footprint test board that included TF1 and its protection arrays. The current schematic has 146 electrical positions, 141 fitted. R21, R59, C39, C82 and U10 are DNP. U10 uses the same KiCad SOT-23-5 footprint as U7 for the TI DBV package. The board also carries three mechanical mounting holes.

- **U1 RV1103G1.** Use the schematic’s ordering code C5307358. Ground pad 89 has 6.50 × 6.50 mm copper and sixteen 1.30 mm square paste windows on a 1.60 mm pitch. The 0.30 mm webs give 64% nominal paste coverage. Check the stencil proof and thermal via locations together for solder wicking. [U1 footprint](../../lib/rvlib.pretty/QFN-88_L9.0-W9.0-P0.35-TL-EP6.5.kicad_mod) · [QFN stencil design, §4.4](https://www.ti.com/lit/an/slua271c/slua271c.pdf#page=11)
- **U3/U4/U6/U8 TPS62903RPJR.** The four bucks share TI’s nine-pin RPJ package. Inspect the narrow signal lands, the wider GND-4 and VIN-6 connections, and stencil alignment on 0.50 mm pitch. [Carrier RPJ footprint](../../lib/rvlib.pretty/VQFN-HR-9_L2.0-W1.5-P0.50-TL.kicad_mod) · [TI package drawing](https://www.ti.com/lit/ds/symlink/tps62903.pdf)
- **U2 W25N01KVZEIR.** The 4.30 × 3.40 mm ground land uses five Ø0.65 mm paste openings. The four outer centers span 1.80 × 1.30 mm, with the fifth at the center. Together they expose 1.66 mm² (11.4% of the copper). Winbond specifies a 0.10 mm foil, a standard JLCPCB option. That gives a circular aperture area ratio of 1.63 and a theoretical paste volume of 0.166 mm³ before transfer losses. The F.Cu footprint keepout excludes vias across pad 9. [U2 footprint](../../lib/rvlib.pretty/WSON-8_L8.0-W6.0-P1.27-TL-EP-1.kicad_mod) · [Winbond AN0000009, p. 21](https://www.winbond.com/resource-files/AN0000009%20SpiFlash%20PCB%20Layout%20Guideline%20v2.1%2006122020.pdf#page=21) · [JLCPCB foil thicknesses](https://jlcpcb.com/capabilities/pcb-stencil-manufacturing)
- **D2 SMF6.5A.** The KiCad `Diode_SMD:D_SMF` footprint uses two 1.30 × 1.40 mm lands on 2.90 mm centers. The cathode mark identifies pad 1 on J1 VBUS. [Littelfuse package and polarity](https://www.littelfuse.com/assetdocs/tvs-diodes-smf-datasheet?assetguid=7eb8a5b6-bdd0-4561-8f19-0c3cc6f9b2af) · [USB input sheet](../../schematics/usb-input.kicad_sch)
- **TF1, previous microSD revision.** The two plastic locating pegs now use 1.00 mm non-plated holes. The test board’s drill export places both holes in the NPTH file and DRC clears both former annular-ring errors. [Socket footprint](../../lib/rvlib.pretty/TF-SMD_TF-01A.kicad_mod)
- **J1, USB harness header.** JST SM04B-SRSS-TB uses four signal lands and two isolated MP solder anchors. The project footprint uses the KiCad 10 Connector_JST land pattern with 0.15 mm silkscreen strokes. [Upstream KiCad footprint](https://gitlab.com/kicad/libraries/kicad-footprints/-/blob/10.0.0/Connector_JST.pretty/JST_SH_SM04B-SRSS-TB_1x04-1MP_P1.00mm_Horizontal.kicad_mod) · [KiCad library license](https://www.kicad.org/libraries/license/) Check the keyed plug extraction envelope at the board edge. [JST header](https://www.lcsc.com/product-detail/C160404.html)

Specify 0.10 mm at U2 on the stencil drawing. At that foil thickness the U1 (0.15 × 0.74 mm) and H1 (0.18 × 0.33 mm) peripheral apertures have area ratios of 0.62 and 0.58. A local 0.08 mm foil gives 0.78 and 0.73 respectively. Review those fine-pitch releases with the assembler. If the whole foil is changed to 0.08 mm, U2’s theoretical deposit falls to 0.133 mm³. Check the actual thickness and five U2 apertures on the production stencil proof. [JLCPCB stencil capabilities](https://jlcpcb.com/capabilities/pcb-stencil-manufacturing) · [TI QFN stencil area ratio, §§4.1–4.4](https://www.ti.com/lit/an/slua271c/slua271c.pdf#page=11)

### Previous U7 X2SON footprint

TI’s DQN0004A drawing 4215302/E gives **0.235 mm between solder-paste apertures** on sheet 3. Sheet 2 gives **0.220 mm typical between exposed lands**, and calls for copper to extend at least 0.050 mm under the solder mask around each opening. At the nominal exposed gap, that leaves about 0.120 mm between the underlying copper edges if each extends 0.050 mm toward the other. JLCPCB lists 0.150 mm for different-net SMD copper pads. [TI package drawing, sheets 2–3](TI-DQN0004A-package.pdf) · [TI original](https://www.ti.com/lit/ml/qfnd355c/qfnd355c.pdf) · [JLCPCB fabrication capabilities](https://jlcpcb.com/capabilities/pcb-capabilities)

The previous TPS7A2028PDQNR footprint used the same shape for copper, mask and paste. Its four outer copper pads had a 0.100 mm outline stroke. The different-net copper gaps measured 0.1341–0.1342 mm, and the closest paste gap was also about 0.134 mm. A temporary zero-stroke test increased the copper gaps to 0.1841–0.1842 mm. [Original project footprint](../../lib/rvlib.pretty/X2SON-4_L1.0-W1.0-P0.65-TL-EP.kicad_mod) · [JLCPCB X2SON listing](https://jlcpcb.com/partdetail/C2873380)

### H1 camera connector land pattern

Hirose drawing EDC-363044-53-00 specifies 0.180 ±0.020 mm signal-land width at 0.350 mm pitch. That leaves 0.170 mm between adjacent pads. Widening to 0.250 mm would leave 0.100 mm, below JLCPCB’s 0.150 mm different-net pad spacing. Retain the specified width and flag it for JLCPCB DFM review. [Hirose drawing, sheet 1](../cam-5943-081clr/Hirose-BM28B0.6-30DS-53-drawing.pdf) · [JLCPCB land and spacing limits](https://jlcpcb.com/capabilities/pcb-capabilities)

| H1 feature | Project library and board | Hirose drawing |
| --- | --- | --- |
| 30 signal lands | 0.180 × 0.330 mm at Y = ±0.785 mm | 1.900 mm outside span and 1.240 mm inside span |
| Four end lands | 0.530 × 0.310 mm at X = ±3.155 mm, Y = ±0.745 mm | 6.310 mm center spacing and 1.180 mm inside span |
| Stencil and center region | Paste matches the lands. A 5.780 × 1.180 mm footprint rule area excludes top traces, vias, pads and copper pours. | The drawing hatches the area inside the end lands. Nominal paste apertures match the recommended lands with an 80 µm stencil. |

The rule area moves with H1 and leaves its inner reference plane available. Review the drawn apertures and local stencil thickness at assembly. [Hirose drawing, sheets 1 and 3](../cam-5943-081clr/Hirose-BM28B0.6-30DS-53-drawing.pdf) · [JLCPCB connector listing](https://jlcpcb.com/partdetail/C3643247)
