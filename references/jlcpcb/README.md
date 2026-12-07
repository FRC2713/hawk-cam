# JLCPCB rules for hawk-cam

Use **Standard PCB Assembly** for this revision. The schematic has 81 fitted 0201 parts and a 0.35 mm pitch RV1103G1. JLCPCB lists 01005 and 0.35 mm IC pitch for Standard, and 0402 and 0.40 mm for Economic. [Assembly capabilities](https://jlcpcb.com/capabilities/pcb-assembly-capabilities)

The [offline capability archive](capabilities-2026-11-26.zip) contains the full rigid PCB, assembly and stencil tables, the package-spacing matrix, the manufacturer’s diagrams and the original source pages. Extract it and open `index.html`. The snapshot dates to 26 November 2026. [Rigid PCB capabilities](https://jlcpcb.com/capabilities/pcb-capabilities) · [Stencil capabilities](https://jlcpcb.com/capabilities/pcb-stencil-manufacturing) · [Assembly spacing](https://jlcpcb.com/help/article/minimum-spacing-for-smd-components)

## Active KiCad rules

Order **JLC04161H-3313** with controlled impedance, rigid four-layer FR-4, 1.6 mm nominal thickness, 1 oz outer copper, 0.5 oz inner copper, green solder mask, CNC-routed edges and tented through vias. Select Nan Ya NP-155F to match JLCPCB’s calculator. The 3313 prepreg between each outer signal layer and its reference plane is 0.0994 mm thick (εr 4.10). The center core dielectric is 1.265 mm thick (εr 4.43 for NP-155F cores over 0.70 mm). [JLCPCB stackup table](https://jlcpcb.com/impedance) · [JLCPCB’s NP-155F material table](https://rs.jlcpcb.com/static/image/blog/pcb/nan-ya-plastics-np-155f.png) · [Board stackup](../../hawk-cam.kicad_pcb)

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

Board Setup holds the global constraints and router presets. The board file holds mask plotting settings. The custom rule file adds the checks for individual object types. The community rules and their pass/fail boards were a cross-check. The numerical limits here follow JLCPCB’s published tables. [Project settings](../../hawk-cam.kicad_pro) · [Custom rules](../../hawk-cam.kicad_dru) · [KiCad rule reference](https://docs.kicad.org/10.0/en/pcbnew/pcbnew.html#custom_design_rules) · [Community rules with tests](https://github.com/tinfever/KiCAD-Custom-DRC-Rules-for-JLCPCB-with-Unit-Tests)

## Routing constraints

| Layer, camera face to reverse | Copper thickness | Assignment |
| --- | ---: | --- |
| L1 · F.Cu | 35 µm | Signals and local power. Escape H1 on this face and use broad copper for U3’s processor core supply after inductor L2. |
| L2 · In1.Cu | 15.2 µm | Continuous GND reference for F.Cu. |
| L3 · In2.Cu | 15.2 µm | Continuous GND reference for B.Cu. |
| L4 · B.Cu | 35 µm | Signals and local power. Start CSI at U1 on this face. Prefer it for USB and SPI NAND, and keep the Y1 crystal loop here. |

The two ground planes give the camera link a nearby reference at both ends of its transition between U1 and H1. Both fills connect to J2-1. DRC reserves In1.Cu for GND. On In2.Cu it allows ordinary tracks inside their net-specific crossing areas and a camera 2.8 V pour inside its marked boundary. Put a GND stitch within 1.00 mm of each controlled-signal via, positioned symmetrically for a pair. After refill, verify the ground beneath each protected route, including its fanouts and via fields. [Board and reference planes](../../hawk-cam.kicad_pcb) · [Rockchip hardware guide, §3.2](../luckfox-pico/Hardware/Rockchip-RV1103G-RV1106G-hardware-design-guide-CN.pdf#page=38)

The widths below use JLCPCB’s **non-coplanar** differential or single-ended model on either outer layer. Select rigid, four layers, 1.6 mm, 1 oz outer and 0.5 oz inner copper, then select **JLC04161H-3313**. The calculator lists this construction at 1.56 mm finished thickness with ±10% thickness tolerance. On 2026-11-30 its coated outer-layer model used εr 4.3 and returned the widths below. KiCad records the nominal 3313 material value of 4.10. [Impedance calculator](https://jlcpcb.com/pcb-impedance-calculator/) · [Calculator model and parameters](https://jlcpcb.com/help/article/user-guide-to-the-jlcpcb-impedance-calculator)

| KiCad class | Assigned signals | Target | Calculator width | KiCad width / pair gap |
| --- | --- | --- | ---: | --- |
| `CSI_100ohm` | `MIPI_LVDS_CLK_P/N`, `MIPI_LVDS_D0_P/N`, `MIPI_LVDS_D1_P/N` | 100 Ω differential ±10% | 4.69 mil | 0.119 / 0.2032 mm |
| `USB_90ohm` | `USB_P/N` on U1 and `USB_CONN_P/N` on J1/D1 | 90 Ω differential ±10% | 6.05 mil | 0.1524 / 0.2032 mm |
| `FSPI_50ohm` | `FSPI_CLK_SOC`, `/Storage/FSPI_CLK`, `FSPI_CS0N`, `FSPI_D0`–`FSPI_D3` | 50 Ω single-ended ±10% | 5.94 mil | 0.1524 mm |
| `Camera_MCLK` | `MIPI_CLK` and `/Camera/MIPI_LVDS_MCLK0` across R24 | 50 Ω single-ended design target | 5.94 mil | 0.1524 mm |

Route the four controlled classes with tracks and 0.45 mm diameter / 0.20 mm drill through vias. DRC prohibits pours on those nets and keeps other same-layer pours 0.50 mm from the tracks. Route differential pairs at an 8 mil gap. KiCad counts fanout and runs outside the 7–9 mil range against the uncoupled-length limits below. Specify finished impedance and tolerance on the fabrication order. [KiCad differential-pair rules](https://docs.kicad.org/10.0/en/pcbnew/pcbnew.html#custom_design_rules) · [JLCPCB impedance calculator](https://jlcpcb.com/pcb-impedance-calculator/)

| Other routing classes | Exact track width | Use |
| --- | ---: | --- |
| `Default` | 0.20 mm | I²C, UART, both sides of the SWD resistors R60/R61, camera enable and reset, status LED, recovery switch and U9 discharge control. |
| `Crystal`, `Analog_Sense` | 6 mil | The crystal loop stays on B.Cu with zero vias. Quiet nodes include feedback, ADC, calibration, eFuse controls, U10-CT, the core-enable divider, both 330 kΩ power-good outputs and the two filtered downstream enables. Maintain 0.50 mm from switch-node trunks and pours to quiet tracks and vias. |
| `Core_Power` | 1.00 mm | U3 output after L2, `VDD_0V9`. Use broad local copper for distribution. |
| `Power` | 0.50 mm | `VBUS`, `VSYS_5V`, `VCC_3V3`, `VCC_DDR` and `VCC_1V8`. |
| `Local_Supply` | 0.30 mm | All three camera rails including `CAM_IO_1V8`, VCCIO6 and the four local analog supply branches. |
| `Buck_SW`, `Core_SW` | 0.50 / 0.80 mm | U6/L1 (LX1), U4/L3 (LX3) and U8/L5 (SW_CAM) use 0.50 mm. U3/L2 (LX2) uses 0.80 mm. Each TPS62903 switch pin 2 faces its inductor. The project allows 3 mm of track and zero vias per switch node. |
| `Ground` | 0.25 mm | Routed stubs. Use ground planes and direct local copper for power, bypass and ESD returns. |
| `No_Connect` | — | The `unconnected-*` pattern protects 53 intentional single-pin nets. DRC forbids tracks, vias and pours on them. J1’s two unnumbered solder anchors have no electrical net. |

All 81 routable nets have explicit assignments, including the optional U10/C82 timing connection. The four feedback dividers sense the output after the inductor. Take each VOS and divider pickup from the output capacitor’s positive pad and return the lower resistor to quiet ground. Size distribution copper for the load and allowable voltage drop. [Net assignments](../../hawk-cam.kicad_pro) · [Native DRC rules](../../hawk-cam.kicad_dru) · [TI TPS62903 layout](https://www.ti.com/lit/ds/symlink/tps62903.pdf)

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

### Interface routing budgets

| Interface | Native DRC and endpoint checks |
| --- | --- |
| Camera CSI | Route all six conductors from U1 on B.Cu to H1 on F.Cu with one matched via transition per conductor. DRC limits the spread across all six lengths to 24 mil (0.6096 mm), each conductor to 7.2 in, and each pair to 2 mm total uncoupled track. This board allocation also leaves 18 mil against Rockchip’s 42 mil clock-to-data allowance. |
| USB | Route J1-3 through D1-1 to R62-1 and J1-2 through D1-2 to R63-1. Continue from the resistor outputs to U1-19 and U1-18 respectively. Each section gets 15 mil P/N skew, totaling 30 mil worst case. The U1 section allows 6 mm, zero vias and 2 mm uncoupled. The J1 section allows 146.4 mm, two vias per conductor and 4 mm uncoupled. DRC checks that each ESD land lies directly on the corresponding J1-to-resistor path, with zero stub length. |
| SPI NAND | Route U1-33 to R13-1 within 3 mm on B.Cu. KiCad compares R13-2 → U2-6 with the five U1 → U2 data and chip-select paths, excluding the R10/R11 pull-up branches. Each of these six paths may be up to 98.6 mm, with 4.62 mm maximum spread. Including the source section keeps the full clock within 4 in and each signal within 300 mil (7.62 mm) of that clock. Each pull-up branch gets a separate 4 mm limit, including via height. |
| Camera MCLK | Route U1-1 to R24-1 within 3 mm on B.Cu. The R24-2 → H1-17 section gets one via to reach F.Cu. |

The skew splits, via counts, uncoupled lengths and source-to-resistor limits are project allocations for this placement. KiCad includes via height. U1 has no pad-to-die flight lengths entered, so the package contribution to CSI and flash timing still needs verification. KiCad’s endpoint rules measure connected paths after routing. [Rockchip hardware guide, §§3.2–3.3](../luckfox-pico/Hardware/Rockchip-RV1103G-RV1106G-hardware-design-guide-CN.pdf#page=47) · [KiCad endpoint rules](https://docs.kicad.org/10.0/en/pcbnew/pcbnew.html#custom_design_rules)

### Power and return paths

| Connection | Routing requirement |
| --- | --- |
| Buck input capacitors | For U3/C48, U4/C51, U6/C45 and U8/C72, route regulator VIN-6 to capacitor pad 1 and GND-4 to pad 2 on the component side. Each of the eight paths has its own 3 mm limit and allows zero vias. A connection through a pour needs a continuous local path in the filled copper. |
| USB ESD ground | Give D1-3 and D1-8 separate GND vias. Put each entire via land inside the corresponding footprint rule area and connect it directly on D1’s side. Both vias must bond to In1.Cu and In2.Cu. With the current placement, a 0.60/0.30 mm via fits on the pad 3 side and a 0.45/0.20 mm via fits around the end of the pad 8 row. |
| Controlled-signal layer changes | Each CSI, USB, FSPI and camera MCLK signal via needs a GND via connected to both inner fills within **1.00 mm center to center**. A single stitch can serve both pair members if it meets the distance for each. Place it symmetrically. The distance is a project allocation for this board. |
| Processor core output | Give front-side `VDD_0V9` pours serving L2, C58 or C59 a **1.00 mm minimum copper neck**, equal to the core distribution track width. Connect L2-2 solidly. If C58-1 or C59-1 uses thermal relief, provide at least two resolved spokes at 0.35 mm minimum. The neck rule applies to each qualifying pour. The marked capacitor, sense and processor track landings retain their own width rules. |
| Reference-plane edges | Keep **40 mil (1.016 mm)** of connected GND beyond the edges of CSI and USB tracks and arcs on their adjacent reference layer. Include fanouts and internal plane cutouts. Each inner GND plane is set back 0.20 mm from the board edge, so KiCad warns within 1.22 mm of an Edge.Cuts graphic. The separate 0.20 mm copper-to-routed-edge minimum is an error. FSPI, camera MCLK and the crystal loop need continuous GND directly under their traces. |

The filled-copper checker refills the board in memory. It measures coverage against the continuous GND fill reaching J2-1 on each inner layer and checks the copper contact at each stitching via. At a signal transition it allows for the signal’s own via clearance hole and its differential mate’s hole. It tests a pour-only bypass or D1 return for a continuous 0.10 mm wide path of at most 3 mm on a 0.05 mm grid. For a path it cannot verify, route the connection explicitly or review the filled geometry between the reported pads. [Return-path checker](../../tools/check_routing.py) · [Rockchip plane-edge guidance, §3.2](../luckfox-pico/Hardware/Rockchip-RV1103G-RV1106G-hardware-design-guide-CN.pdf#page=39) · [TI buck layout](https://www.ti.com/lit/ds/symlink/tps62903.pdf)

### Routing checks

SPECCTRA is a PCB autorouter whose design and session formats are also used by external routers such as Freerouting. KiCad’s `.dsn` export includes placement, connectivity, reference planes and supported routing rules. Import the resulting `.ses` session to bring the tracks and vias back into KiCad. Run all three checks below on the imported board or after routing directly in KiCad. [KiCad DSN export](https://docs.kicad.org/10.0/en/pcbnew/pcbnew.html#specctra_dsn) · [KiCad SES import](https://docs.kicad.org/10.0/en/pcbnew/pcbnew.html#specctra-session-import) · [Freerouting](https://github.com/freerouting/freerouting)

From the project directory, the first command fails on native DRC errors, including open connections. The second includes warnings. The third uses KiCad’s bundled Python and exits with status 1 for filled-copper findings. On the unrouted board, native DRC reports 352 open connections, two missing D1 vias, zero schematic parity entries and 243 warnings. The filled-copper summary counts the routes and vias it could check. After routing, require zero opens, zero DRC errors and zero parity entries, and review the warnings and return-path results. KiCad 10.0.7 caps assertion findings at 199. [KiCad DRC reporting limits](https://github.com/KiCad/kicad-source-mirror/blob/10.0.7/pcbnew/drc/drc_engine.cpp)

```powershell
& "$env:ProgramFiles/KiCad/10.0/bin/kicad-cli.exe" pcb drc --refill-zones --format json --severity-error --exit-code-violations --schematic-parity --output "$env:TEMP/hawk-cam-drc-errors.json" hawk-cam.kicad_pcb
& "$env:ProgramFiles/KiCad/10.0/bin/kicad-cli.exe" pcb drc --refill-zones --format json --severity-all --schematic-parity --output "$env:TEMP/hawk-cam-drc.json" hawk-cam.kicad_pcb
& "$env:ProgramFiles/KiCad/10.0/bin/python.exe" tools/check_routing.py hawk-cam.kicad_pcb
```

Route ordinary copper horizontally, vertically or on 45° diagonals. KiCad flags individual off-angle segments over 1 mm. The project checker also traces connected pieces back to a pad or via and reports escapes that exceed 1 mm in total or lack a terminal. These angle checks exclude CSI, USB, flash SPI, camera master clock and crystal routes.

## Assembly checks

- KiCad warns about pasted, numbered SMD copper lands with a dimension below JLCPCB’s general 0.25 × 0.25 mm guidance. The Standard service also lists 0.35 mm pitch. For fine-pitch packages, check the manufacturer’s land pattern and have JLCPCB confirm the copper, mask and paste geometry together. [Rigid PCB capabilities](https://jlcpcb.com/capabilities/pcb-capabilities) · [Assembly capabilities](https://jlcpcb.com/capabilities/pcb-assembly-capabilities)
- JLCPCB measures component spacing from whichever extends farther, the body or the lands. KiCad checks same-side land spacing for the assigned chip, QFN and SOT packages, including same-net pads on different populated parts. Examples include 0.15 between 0201s and 1.00 between a QFN and a chip. Check the package bodies and connector overhangs during placement. Courtyard overlaps are errors. An edge warning uses the courtyard as a conservative proxy for JLCPCB’s 2.50 mm body-to-board-edge requirement. Review intentional edge connectors on the assembly panel. [Spacing matrix and drawing](https://jlcpcb.com/help/article/minimum-spacing-for-smd-components) · [Assembly DFM terms](https://jlcpcb.com/help/article/terms-and-conditions-of-jlcpcb-assembly-service)
- A tented via drill within 0.10 mm of an SMD solder land raises a project warning, including on the same net. Review paste wicking or specify a filled and capped process for intentional via-in-pad. [JLCPCB via processes](https://jlcpcb.com/help/article/pcb-via-covering)
- Standard assembly requires rails and fiducials. The assembly unit or panel must be at least 70 × 70 mm. JLCPCB can add rails to a smaller finished board. For customer panelization, its guidance gives 5 mm rails, 2 mm tooling holes and 1 mm fiducials. [Panel tooling](https://jlcpcb.com/help/article/specifications-for-adding-process-edges-and-positioning-holes) · [Assembly FAQ](https://jlcpcb.com/help/article/common-pcba-after-sales-issues-and-faq)
- In the plotted files, inspect same-net trace channels and hatched copper against the published 0.25 mm spacing, check routed non-plated slots on Edge.Cuts for 1.00 mm width and inspect stencil apertures against the published greater-than-0.08 mm limit. Review exposed-pad paste coverage, tooling, panel dimensions and machining tolerances with the selected process. [Rigid PCB capabilities](https://jlcpcb.com/capabilities/pcb-capabilities) · [Stencil capabilities](https://jlcpcb.com/capabilities/pcb-stencil-manufacturing)

## Footprint review

The original footprint review used a 144-footprint test board that included TF1 and its protection arrays. The current schematic has 148 electrical positions, 143 fitted. R21, R59, C39, C82 and U10 are DNP. U10 uses the same KiCad SOT-23-5 footprint as U7 for the TI DBV package. The board also carries three mechanical mounting holes.

- **U1 RV1103G1.** Use the schematic’s ordering code C5307358. Ground pad 89 has 6.50 × 6.50 mm copper and sixteen 1.30 mm square paste windows on a 1.60 mm pitch. The 0.30 mm webs give 64% nominal paste coverage. Check the stencil proof and thermal via locations together for solder wicking. [U1 footprint](../../lib/rvlib.pretty/QFN-88_L9.0-W9.0-P0.35-TL-EP6.5.kicad_mod) · [QFN stencil design, §4.4](https://www.ti.com/lit/an/slua271c/slua271c.pdf#page=11)
- **U3/U4/U6/U8 TPS62903RPJR.** The four bucks share TI’s nine-pin RPJ package. Inspect the narrow signal lands, the wider GND-4 and VIN-6 connections, and stencil alignment on 0.50 mm pitch. [Carrier RPJ footprint](../../lib/rvlib.pretty/VQFN-HR-9_L2.0-W1.5-P0.50-TL.kicad_mod) · [TI package drawing](https://www.ti.com/lit/ds/symlink/tps62903.pdf)
- **U2 W25N01KVZEIR.** The 4.30 × 3.40 mm ground land uses five Ø0.65 mm paste openings. The four outer centers span 1.80 × 1.30 mm, with the fifth at the center. Together they expose 1.66 mm² (11.4% of the copper). Winbond specifies a 0.10 mm foil, a standard JLCPCB option. That gives a circular aperture area ratio of 1.63 and a theoretical paste volume of 0.166 mm³ before transfer losses. The F.Cu footprint keepout excludes vias across pad 9. [U2 footprint](../../lib/rvlib.pretty/WSON-8_L8.0-W6.0-P1.27-TL-EP-1.kicad_mod) · [Winbond AN0000009, p. 21](https://www.winbond.com/resource-files/AN0000009%20SpiFlash%20PCB%20Layout%20Guideline%20v2.1%2006122020.pdf#page=21) · [JLCPCB foil thicknesses](https://jlcpcb.com/capabilities/pcb-stencil-manufacturing)
- **D2 SMF6.5A.** The KiCad `Diode_SMD:D_SMF` footprint uses two 1.30 × 1.40 mm lands on 2.90 mm centers. The cathode mark identifies pad 1 on J1 VBUS. [Littelfuse package and polarity](https://www.littelfuse.com/assetdocs/tvs-diodes-smf-datasheet?assetguid=7eb8a5b6-bdd0-4561-8f19-0c3cc6f9b2af) · [USB input sheet](../../schematics/usb-input.kicad_sch)
- **TF1, previous microSD revision.** The two plastic locating pegs now use 1.00 mm non-plated holes. The test board’s drill export places both holes in the NPTH file and DRC clears both former annular-ring errors. [Socket footprint](../../lib/rvlib.pretty/TF-SMD_TF-01A.kicad_mod)
- **J1, USB harness header.** JST SM04B-SRSS-TB uses four signal lands and two isolated, unnumbered solder anchors. The project footprint uses the KiCad 10 Connector_JST land pattern with 0.15 mm silkscreen strokes. [Upstream KiCad footprint](https://gitlab.com/kicad/libraries/kicad-footprints/-/blob/10.0.0/Connector_JST.pretty/JST_SH_SM04B-SRSS-TB_1x04-1MP_P1.00mm_Horizontal.kicad_mod) · [KiCad library license](https://www.kicad.org/libraries/license/) Check the keyed plug extraction envelope at the board edge. [JST header](https://www.lcsc.com/product-detail/C160404.html)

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
