# CAM-5943-081CLR camera interface

The intended H1 module is the **STMicroelectronics CAM-5943-081CLR**, the 81° clear-filter promodule with a monochrome VD5943 sensor. Its 30-contact Hirose BM28B0.6-30DP/2-0.35V plug mates with the board's BM28B0.6-30DS/2-0.35V(53) receptacle, LCSC C3643247. The exported rvcam connections match ST's supplies, I²C, external clock, reset, and two CSI-2 data lanes in the orientation below. [ST module brief, Fig. 1 and Table 2](CAM-5943-081CLR-data-brief.pdf) · [Exact module schematic, Fig. 1](CAM-5943-081CLR-schematic.pdf) · [Hirose receptacle drawing, sheet 1](Hirose-BM28B0.6-30DS-53-drawing.pdf)

## Placement on the carrier

The four-layer carrier measures **28 × 26 mm**. Dimensions below use the upper-left board corner in the lens-side view, with the JST harness exiting at the bottom. H1 is centered at **(14.00, 22.75) mm** on the camera face, with pin 1 at the lower left. The flex runs upward over U1 on the reverse face. U1's CSI pad row faces H1. The board marks the flex direction on the front silkscreen and fabrication layer. [Carrier layout](../../rvcam.kicad_pcb) · [ST reference carrier Gerbers](https://www.st.com/resource/en/board_manufacturing_specification/steval-cam-m0i-gerber.zip)

| Enclosure interface | Center (right, down), mm | Face and access |
|---|---:|---|
| J1 USB harness | (5.50, 22.60) | Reverse. The right-angle JST opens toward the bottom edge. Its nominal body face is recessed 0.83 mm from the cut. |
| Key1 recovery | (3.00, 21.50) | Camera face. The top actuator can be approached independently of the harness. |
| J2 service header | (25.45, 7.95) | Camera face. Allow access normal to the board for the 2 × 3 service plug. |
| LED2 status | (6.25, 4.30) | Camera face. Use this emitter center for the sightline. |

At the registered H1 position, the 8.90 × 2.90 mm courtyard clears both front-side flex keepouts by 0.05 mm along the flex. The nominal connector body is 2.40 mm from the board edge. Review that spacing against the 2.50 mm assembly guideline when panelizing. [Camera connector footprint](../../lib/rvlib.pretty/CONN-SMD_BM28B0.6-30DS-2-0.35V-51.kicad_mod) · [Assembly spacing rules](../jlcpcb/README.md)

ST’s data brief gives an overall module envelope of **23.7 × 14.0 × 23.1 mm**, a **13.2 mm square head**, and a **14.0 mm lens diameter**. With H1 centered on the carrier, the optical axis is **14.0 mm from either side**. The STEP model puts it 12.0 mm above H1, or **10.75 mm from the top edge**. Table 2 gives 15.0 mm above H1, or **7.75 mm from the top edge**. Measure a production sample before fixing the enclosure aperture. [ST data brief, Table 2](CAM-5943-081CLR-data-brief.pdf#page=3) · [ST 81° module CAD](https://www.st.com/resource/en/cad_design_files/cam-5943-081clr-step.zip)

The solid and dashed circles on `User.Drawings` mark the STEP and data-brief lens positions, respectively. Front-side component keepouts reserve the adhesive seat and flex across both positions. The 3D preview uses the exterior solids from ST’s STEP assembly, registered to the mated H1 connector. [Front and reverse placement views](carrier-placement.png) · [Camera model](../../lib/rvlib.3dshapes/CAM-5943-081CLR.stpz)

**PCB retention.** Use three M2 screws on insulating cradle bosses. MH1, MH2 and MH3 are centered at **(2.70, 2.70), (25.30, 2.70), and (25.30, 23.30) mm**, respectively. The top pair spans 22.60 mm and the right pair spans 20.60 mm. Each Ø2.20 mm non-plated drill leaves 1.60 mm of laminate to either adjoining edge. The Ø5.00 mm screw-head, boss and straight-tool envelope stays 0.20 mm inside both edges. The footprints reserve that envelope on both faces and all four copper layers. [Mounting footprint](../../lib/rvlib.pretty/MountingHole_M2_2.2mm_5mm_Keepout.kicad_mod) · [Carrier layout](../../rvcam.kicad_pcb)

Across all three mounts and both faces, the closest component courtyard to the Ø5.00 mm envelope is R38 at MH1, with 0.096 mm clearance. The closest copper land is R15 at MH1, with 0.285 mm clearance. A straight Ø5.00 mm cylindrical gauge cleared the fitted component STEP solids, including the registered camera, by at least 0.30 mm. J2 was checked by its lands and courtyard. Use the new hole and connector coordinates for the next enclosure fit check with the actual bosses, fasteners, driver and mated cables. The housing carries the robot-mount screw preload. The existing enclosure CAD represents the earlier edge keeper. Record the board revision and measured lens center from a seated production sample before updating the bezel. [Front and reverse placement views](carrier-placement.png) · [Enclosure revision and fit checks](../../mechanical/enclosure/README.md)

## Mating orientation and contact map

The H1 preview uses the BM28-30DS receptacle STEP. Its body measures 7.85 × 1.70 × 0.60 mm, and its two rows of 15 contacts align with the copper pads at 0.35 mm pitch. In KiCad's default top view, the pin-1 silkscreen dot is at the lower left. ST's Figure 1 shows the mating plug on the flex. [Hirose drawing, sheet 1](Hirose-BM28B0.6-30DS-53-drawing.pdf) · [STEP source](https://github.com/esden/pretty-kicad-libs/blob/45ba41c83460b82b878cf880d11ae3a49012e644/packages3d/pkl_connectors.3dshapes/Hirose_BM28-30DS.stp) · [ST module photograph, Figure 1](CAM-5943-081CLR-data-brief.pdf#page=2)

**Mark the flex direction on the PCB and assembly drawing.** Hirose specifies an unpolarized connector. ST numbers alternating sides of J2. The KiCad footprint numbers down one row and back along the other. At H1's zero rotation on the front of the board, the silkscreen dot marks H1-1 at (−2.45, +0.785) mm. Mate ST1 (VANA) there, ST3 at the adjacent H1-2, and ST2 directly across at H1-30. Turning the flex 180° would connect H1-1's 2.8 V supply to ST30 ground. Before applying power to the first assembly, check the flex exit direction against the mechanical fit and check for a short from each camera supply to ground with the module mated. [KiCad footprint](../../lib/rvlib.pretty/CONN-SMD_BM28B0.6-30DS-2-0.35V-51.kicad_mod) · [Hirose BM28 catalog](https://www.hirose.com/en/product/document?clcode=&documentid=en_BM28_CAT&documenttype=Catalog&lang=en&productname=&series=BM28)

Each row below follows a physical pair of facing contacts. ST numbers refer to module J2. H1 numbers refer to rvcam's symbol and physical copper pads. Both end-contact pairs, H1 pads 31–34, are grounded, as are all four end contacts on module J2. [Module schematic](CAM-5943-081CLR-schematic.pdf) · [Board schematic](../../schematics/camera.kicad_sch)

| ST J2 | H1 | Board connection | ST J2 | H1 | Board connection |
|---:|---:|---|---:|---:|---|
| 1 | 1 | VANA, 2.8 V | 2 | 30 | GND |
| 3 | 2 | GND | 4 | 29 | VCORE, 1.146 V |
| 5 | 3 | VDDIO, 1.8 V | 6 | 28 | RESETN, U1-2 / GPIO3_C5 |
| 7 | 4 | GPIO0, open | 8 | 27 | GND |
| 9 | 5 | GPIO1, open | 10 | 26 | DATA1P → RX D0+, U1-87 |
| 11 | 6 | GPIO2, open | 12 | 25 | DATA1N → RX D0−, U1-86 |
| 13 | 7 | DATA3P, open | 14 | 24 | GND |
| 15 | 8 | DATA3N, open | 16 | 23 | CLKP → RX CLK0+, U1-85 |
| 17 | 9 | GND | 18 | 22 | CLKN → RX CLK0−, U1-84 |
| 19 | 10 | DATA4P, open | 20 | 21 | GND |
| 21 | 11 | DATA4N, open | 22 | 20 | DATA2P → RX D1+, U1-83 |
| 23 | 12 | GND | 24 | 19 | DATA2N → RX D1−, U1-82 |
| 25 | 13 | SCL, U1-4 / I²C4 | 26 | 18 | GND |
| 27 | 14 | SDA, U1-5 / I²C4 | 28 | 17 | EXTCLK, U1-1 through R24 (22 Ω) |
| 29 | 15 | GND | 30 | 16 | GND |

## Power, clock and reset

| Sensor rail | rvcam nominal | ST operating range | Host-side decoupling target |
|---|---:|---:|---:|
| VANA (U7 TPS7A2028PDBVR) | 2.800 V | 2.70–2.90 V | 10 µF effective, C69 |
| VCORE (U8 TPS62903RPJR) | 1.146 V | 1.05–1.26 V | 10 µF effective, C70 |
| VDDIO (U9 TPS22919DCKR) | 1.776 V before switch drop | 1.70–1.90 V | 1 µF effective, C71 |

The module schematic's note 2 calls for extra capacitance on all three host-side rails. Place C69/C70/C71 on the corresponding supply and return paths to H1. Account for DC bias, tolerance, temperature and aging. The module already contains the sensor-pin bypass and charge-pump passives shown in its own schematic. [Module schematic, note 2](CAM-5943-081CLR-schematic.pdf) · [Sensor datasheet, §§3.2.3 and 7.2](VD5943-datasheet.pdf) · [Capacitor audit](../../bom/capacitor-audit.md)

The supplies and EXTCLK may start in any order while RESETN is low. R58 holds CAM_EN low at U7-3, U8-5 and U9-3 until firmware drives GPIO1_D3 (U1-54) high after boot and USB current allocation. R46 (10 kΩ) holds RESETN low during startup. Drive it high only after all three rails and EXTCLK are stable. At 25 MHz EXTCLK and 1 MHz I²C, ST lists typical delays of 100 µs from stable power to reset release, down to 1 µs from stable clock to release, and 5.5 ms from release to SYSTEM_UP. Allow margin and poll the sensor state. For an orderly shutdown, stop streaming, wait for software standby, assert RESETN low, then stop EXTCLK. The supplies may then turn off in any order. A dedicated analog-before-core sequencer is unnecessary for this module. [Sensor datasheet, §4.2 and Table 8](VD5943-datasheet.pdf)

The fitted module straps R1/R4 set CLK_RANGE0 high and CLK_RANGE1 low, selecting **12–24 MHz**, with 24 MHz optimal. Configure U1's MIPI_CLK0_OUT accordingly and verify 24 MHz at H1-17. U1's reset, clock, and I²C pins are in the 1.8 V VCCIO7 domain. R22/R23 pull SDA/SCL to the switched camera I/O rail. Keep U1 pins 4/5 open-drain with internal pulls disabled while the camera is off. Keep EXTCLK low and RESETN asserted until camera power is available. [Module schematic, Fig. 1](CAM-5943-081CLR-schematic.pdf) · [Sensor datasheet, §4.2.4](VD5943-datasheet.pdf) · [Pico Mini reference, U1B VCCIO7](../luckfox-pico/Hardware/Schematic/Luckfox-Pico-Mini.pdf)

## Capture bring-up

Use the VD5943 driver and a board-specific I²C4 node with `compatible = "st,vd5943"`, default 7-bit address **0x10**, active-low reset, and CSI-2 data lanes **1 and 2**. ST quotes the address as 0x20 including the R/W bit. Target 1280 × 992 at 60 fps with full-field ×2 horizontal and vertical analog subsampling (ST §4.3.1). RAW10 active payload is 762 Mb/s total, or 381 Mb/s per lane before overhead. Confirm the sensor mode and frame interval in firmware. The sensor has 2560 × 1984 active pixels, and the RV1103 specifies a maximum 4-megapixel ISP and 1.5 Gb/s per lane. The sensor's other two data lanes and its optional trigger/strobe GPIOs are open on rvcam. Capture, board power and reset timing still need measurement on the assembled hardware. [Sensor datasheet, §§4 and 5](VD5943-datasheet.pdf) · [RV1103 datasheet, pp. 7 and 11](../luckfox-pico/Docs/datasheets/Rockchip_RV1103_Datasheet_V1.5-20251212.pdf) · [ST V4L2 driver](https://github.com/STMicroelectronics/vd1943-linux-driver/blob/8960f4a6aa54abfc9564de83c07cbc5ab9c32e71/vd1943.c)

The pinned ST driver lists a 1280 × 720 mode and centers its crop. Add and verify a two-lane 1280 × 992 full-field mode in the board firmware. Its power-off routine also stops EXTCLK before asserting reset. Assert RESETN first when integrating the board’s switched camera supply. Bring up NAND and console with the Mini B SPI-NAND profile, then replace the reference SmartSens camera nodes. [ST driver mode table](https://github.com/STMicroelectronics/vd1943-linux-driver/blob/8960f4a6aa54abfc9564de83c07cbc5ab9c32e71/vd1943.c#L301-L330) · [ST driver shutdown](https://github.com/STMicroelectronics/vd1943-linux-driver/blob/8960f4a6aa54abfc9564de83c07cbc5ab9c32e71/vd1943.c#L1946-L1952) · [Luckfox Mini SPI-NAND profile](https://github.com/LuckfoxTECH/luckfox-pico/blob/824b817f889c2cbff1d48fcdb18ab494a68f69d1/project/cfg/BoardConfig_IPC/BoardConfig-SPI_NAND-Buildroot-RV1103_Luckfox_Pico_Mini-IPC.mk)

## Downloaded documents

Retrieved from the manufacturers on 2026-11-26.

| Local copy | Published document | Original |
|---|---|---|
| [CAM-5943 promodule data brief](CAM-5943-081CLR-data-brief.pdf) | DB5793 Rev 1, June 2026 | [ST](https://www.st.com/resource/en/data_brief/cam-5943-081clr.pdf) |
| [CAM-5943-081CLR schematic](CAM-5943-081CLR-schematic.pdf) | Rev 2, August 2026 | [ST](https://www.st.com/resource/en/schematic_pack/cam-5943-081clr-schematic.pdf) |
| [VD5943 sensor datasheet](VD5943-datasheet.pdf) | DS14968 Rev 3, July 2026 | [ST](https://www.st.com/resource/en/datasheet/vd5943.pdf) |
| [BM28B0.6-30DS/2-0.35V(53) receptacle](Hirose-BM28B0.6-30DS-53-drawing.pdf) | EDC-363044-53-00, three sheets | [Hirose](https://www.hirose.com/api/v1/products/CL0673-5021-0-53/documents/drawing_2d/content?lang=EN) |
