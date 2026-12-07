# hawk-cam RV1103G1 schematic migration

Use the **Luckfox Pico Mini schematic** as the electrical reference for the first prototype. The scope is schematic capture. Board outline, component placement and copper routing are hawk-cam design decisions. The available comparison board is a Luckfox Pico Plus. The existing hawk-cam BG2 design is recorded at commit `134602f`. [Mini schematic](Hardware/Schematic/Luckfox-Pico-Mini.pdf)

## Part selection

For a fitted-only KiCad purchasing export, exclude DNP parts and group by MPN and LCSC Part. The full export includes the fitted J2 debug header. The passive purchasing CSV lists fitted reference designators and order quantities, with optional parts such as C39 in the DNP column. [Passive BOM](../../bom/lcsc-passives.csv) · [Capacitor audit](../../bom/capacitor-audit.md)

- Rev A uses a dedicated USB-A-to-J1 data harness. For any connector substitution, record the manufacturer part number, LCSC C-number and stock check date. Verify the mating housing, contact numbering, polarity, anchors and land pattern against the selected drawing.
- Check the hawk-cam library first. When a selected part needs an LCSC symbol, footprint or 3D model, **ask the user to import it** with their script on the other machine. Give the reference designator, exact MPN, LCSC C-number and which model is missing.
- Use the Mini processor pin assignments, voltage straps, enable timing and fitted options as the starting point. Confirm variant-specific flash population separately. Use the [RV1103G1 pin worksheet](RV1103G1-pins.csv) and [Rockchip datasheet](Docs/datasheets/Rockchip_RV1103_Datasheet_V1.5-20251212.pdf) when preparing the G1 symbol.

## Mini power supply

The Pico Mini uses an EA3036C triple buck with the dividers below. The hawk-cam carrier uses individual TPS62903RPJR converters and power-good sequencing. [Mini schematic, lower right](Hardware/Schematic/Luckfox-Pico-Mini.pdf) · [Carrier PMIC sheet](../../schematics/pmic.kicad_sch)

| Channel | Mini output | Upper / lower feedback resistors | Calculated nominal |
|---|---|---|---:|
| LX1 | VCC_3V3 | R30 40.2 kΩ / R31 9.1 kΩ | 3.251 V |
| LX2 | VDD_0V9 | R34 47 kΩ / R35 100 kΩ | 0.882 V |
| LX3 | VCC_DDR, DDR2 | R36 200 kΩ / R38 100 kΩ | 1.800 V |

The EA3036C uses a 0.6 V feedback reference on all three channels. The Mini drawing marks the VCC_DDR-to-VCC_1V8 link FB3 both 0 Ω and DNP. Its Mini B population remains unverified. The hawk-cam prototype fits the 0 Ω link to supply VCC_1V8. [Mini schematic](Hardware/Schematic/Luckfox-Pico-Mini.pdf) · [hawk-cam PMIC sheet](../../schematics/pmic.kicad_sch)

## Unused integrated Ethernet PHY

U1 pins 67–70 are open. Keep the GMAC disabled in the hawk-cam device tree. FB2 (120 Ω at 100 MHz) feeds the shared OTP, temperature ADC and FEPHY supply at pin 66. Place C28 (100 nF) on the pin side of the bead. The codec at pin 23 has its own 0 Ω link FB1 and 10 µF C12. Pin 71 takes the 3.15 V rail and R3 provides the 6.04 kΩ reference from pin 72 to ground. [Rockchip hardware guide, Fig. 2-23](Hardware/Rockchip-RV1103G-RV1106G-hardware-design-guide-CN.pdf#page=29) · [Processor supplies](../../schematics/bypass.kicad_sch)

## Physical check on the Pico Plus

**FB3 is populated on the inspected Pico Plus.** The board owner visually confirmed a component between FB1 and C44, above the upper-right corner of U1. Its value and the Mini assembly population remain unverified. [Enlarged U1 placement detail](Hardware/Pico-Plus-FB3.png) · [Full placement drawing, page 1](Hardware/Pico-Plus-placement.pdf)

## Other references

### Captured prototype

hawk-cam boots from the W25N01KV SPI NAND at U2, as on the Mini B. R21, R59, C39 and the optional U10/C82 supervisor circuit are DNP. R20 selects the nominal 3.15 V rail for VCCIO6. FB3 is fitted at 0 Ω on hawk-cam. The Mini drawing's net index shows no alternate onboard feed to VCC_1V8.

| Fitted processor supply path | U1 pins |
|---|---|
| U6 SW → L1, 3.150 V nominal | 7, 20, 27, 43, 51, 71 |
| U6 → L1 → R20 | 59 |
| U3 SW → L2, 0.8994 V nominal | 6, 36, 39, 44, 58, 73, 74, 75 |
| U4 SW → L3, 1.776 V nominal | 34, 35, 40 |
| U4 → L3 → FB3 | 38, 47 |
| U4 → L3 → FB3 → R2 | 17 |
| U4 → L3 → FB3 → FB1 | 23 |
| U4 → L3 → FB3 → FB2 | 66 |
| U4 → L3 → FB3 → R25 | 88 |

R32/R39 start U3. Its PG output drives U4 EN through R64, and U4 PG drives U6 EN through R65. The 330 kΩ pull-ups and 10 kΩ series resistors charge C55/C60 (33 nF) at EN. At 5 V, each modeled delay is 2.73 ms to enable from zero and 0.57 ms to disable after PG goes low from steady state. If fitted, U10 pulls `EN_CORE` low at 3.5 V nominal on `VSYS_5V`. C82 (22 nF) sets a 13.7 ms nominal release delay after a full CT discharge. Measure all three processor rails on cold plug and rapid restart. U4’s 2.5 MHz local output bank C61/C65/C44 supplies about 20.1 µF typical at 1.776 V. [PMIC sheet](../../schematics/pmic.kicad_sch) · [Capacitor audit](../../bom/capacitor-audit.md)

R40 (13.7 kΩ) selects 1 MHz forced PWM with output discharge enabled on U3. R34/R35 (49.9 kΩ / 100 kΩ, both ±0.1%) set 0.8994 V nominal. TI’s ±0.9% external-feedback regulation range and the initial divider tolerances alone give 0.8907–0.9081 V. Allow for feedback leakage, resistor drift, ripple, load steps and distribution drop when assessing the 0.850–0.950 V window at U1. [TI electrical characteristics and SmartConfig table](https://www.ti.com/lit/ds/symlink/tps62903.pdf#page=6) · [Rockchip Table 3-2](Docs/datasheets/Rockchip_RV1103_Datasheet_V1.5-20251212.pdf)

U1 pins 41 and 89 connect to ground. Before the USB input switch was added, the KiCad export matched the Mini drawing across 118 electrical components and 419 contact assignments after connector and package mappings. ERC went from 59 errors and 18 warnings to zero errors and zero warnings.

J1 is a right-angle 1 mm JST SH header. Build a dedicated USB-A data cable using the SHR-04V-S-B housing and SSH-003T-P0.2 contacts. Wire by molded pin number at each end. Pin 1 is +5 V, 2 D−, 3 D+, 4 GND. Maintain a twisted 90 Ω differential pair to the termination, minimize the unshielded pigtail and anchor the jacket to the enclosure. Both J1 solder anchors are unnumbered mechanical pads and are electrically isolated. Pin 4 carries the cable ground return. A USB-C source requires a cable or adapter with the correct sink termination at its Type-C interface. Mark the device end USB 5 V to distinguish it from Qwiic/STEMMA QT cables. [JST board connector](https://www.lcsc.com/product-detail/C160404.html) · [Housing C394367](https://www.lcsc.com/product-detail/C394367.html) · [Contacts C160231](https://www.lcsc.com/product-detail/C160231.html) · [JST SH drawing](https://datasheet.lcsc.com/datasheet/pdf/40c649e22fa9bda892cfec952005fd51.pdf?productCode=C160404)

H1 is the 30-contact Hirose BM28 camera receptacle (C3643247) for the CAM-5943-081CLR module. U8 supplies H1-29 at 1.146 V. U7 (TPS7A2028PDBVR) supplies H1-1 at 2.800 V from the 3.150 V rail. U9 (TPS22919DCKR) switches the 1.776 V rail to H1-3. U1-54 enables all three after boot. The processor CSI receiver retains its own R25 feed. R46 holds camera reset low until the host drives it high after supplies and EXTCLK stabilize. The ST module schematic and VD5943 datasheet give the connector mapping, reset timing and host capacitor requirements. [CAM-5943-081CLR review and source drawings](../cam-5943-081clr/README.md)

### Programming and debug

J1 powers the board and carries Rockusb programming traffic. Its D+ contact (pin 3) reaches U1 pin 19 through R62 and D− (pin 2) reaches U1 pin 18 through R63. Both are fitted at 2.2 Ω, with D1 on the connector side. The programming target is the W25N01KV SPI NAND at U2. On Windows, install the Rockchip USB driver, open SocToolKit, select its RV1106 family entry, and use the RV1103G1 Mini B SPI NAND image or its hawk-cam derivative. Hold Key1 while plugging in the USB-A harness and release it when the tool detects a Loader or MaskRom device. Select the matching image and start the upgrade. [Luckfox Mini flashing guide](https://wiki.luckfox.com/Luckfox-Pico-Plus-Mini/Flash-image/)

Key1 is a normally open recovery button. R17 (10 kΩ) pulls SARADC_IN0, U1 pin 16, up to 1.8 V. Pressing Key1 grounds the input through R18 (100 Ω). Compatible boot firmware samples that input at startup to enter USB recovery. [Rockchip hardware guide, §2.3.8](Hardware/Rockchip-RV1103G-RV1106G-hardware-design-guide-CN.pdf)

Leave both ends of the 22 Ω NAND clock resistor R13 accessible for bench rework. Blank NAND should fall back to USB MaskROM. A readable first-stage loader can hang before checking Key1. If recovery through a closed enclosure must cover that case, provide a reversible way to inhibit NAND during ROM entry and restore flash access for programming. An open R13 also interrupts NAND writes. Demonstrate entry, programming and readback on the same unit before qualifying a service procedure. [Boot flash sheet](../../schematics/storage.kicad_sch) · [Winbond pin functions](Parts/W25N01KVxxxR.pdf)

Fit the XKB TS-1187A-B-A-B (LCSC C318884) at Key1. Place its top actuator under a recessed access hole marked **REC** near J1 so the switch can be held while plugging in USB. Align the insulating plunger and its travel stop to the switch during enclosure design. [Switch drawing](https://datasheet.lcsc.com/datasheet/pdf/56c8799ae5193945a16a1ffbe378246a.pdf?productCode=C318884)

J2 is a Samtec FTSH-103-01-L-D unshrouded 2 × 3 header on 1.27 mm centers. The square land marks pin 1. Check pin 1 on the mating service cable before attachment. The pinout is specific to hawk-cam. [Samtec header](https://www.lcsc.com/product-detail/C6045485.html)

| J2 pin | Function | Connection |
|---|---|---|
| 1 | GND | Ground return for serial adapter or debug probe |
| 2 | Board TX | U1 pin 49, UART2_TX_M1 through R6 (100 Ω), to adapter RX |
| 3 | Board RX | U1 pin 50, UART2_RX_M1 through R7 (100 Ω), from adapter TX |
| 4 | VTREF | VCC_3V3, voltage sense for a probe |
| 5 | CPU SWCLK | U1 pin 14, JTAG_CPU_TCK_M0 (CPU_SWCLK), through R60 (100 Ω) |
| 6 | CPU SWDIO | U1 pin 13, JTAG_CPU_TMS_M0 (CPU_SWDIO), through R61 (100 Ω) |

Use a 3.3 V logic-level USB-to-UART adapter at **115200 baud, 8N1, no flow control** for boot logs and the Linux console. Power through J1 and leave the adapter supply disconnected. Reference the probe I/O to J2-4 (3.15 V nominal) and disable its drivers when VTREF is absent. For CPU halt and single-step, Rockchip documents an Arm DSTREAM probe in two-wire SWD mode. U1 pin 8 (SDMMC_DET/GPIO3_A1_u) uses its internal pull-up to select debug at startup. Verify serial output and probe attachment on first hardware. [Rockchip hardware guide, §§2.1.4–2.1.5 and 2.3.9](Hardware/Rockchip-RV1103G-RV1106G-hardware-design-guide-CN.pdf) · [RV1103G1 pin table](RV1103G1-pins.csv) · [Console configuration](SDK/rv1106.dtsi)

LED2 is the status indicator. U1 pin 48 (GPIO1_A2) drives it active high through R15 (1 kΩ). When adapting the Mini device tree, assign `work_led` to `<&gpio1 RK_PA2 GPIO_ACTIVE_HIGH>` and keep the optional SPI LCD disabled because its D/C signal uses the same pin. [Status LED circuit](../../schematics/expansion.kicad_sch) · [Mini reference device tree](SDK/rv1103-luckfox-pico-ipc.dtsi)

### First-board measurements

Reserve probe access and a nearby ground at the listed capacitor pads during placement. At H1, mark the flex-exit direction on silkscreen and the assembly drawing. Check the mated camera rails for shorts to ground before applying power. [H1 contact map and orientation](../cam-5943-081clr/README.md#mating-orientation-and-contact-map)

| When | Probe or observe | What to check |
|---|---|---|
| Cold plug and rapid reconnect, camera off | C66-1 at J1 VBUS, C38-1 on VSYS_5V, and J1 input current | Capture the input ramp and current before USB configuration. |
| Processor startup and streaming | At U1, C5-1 or C19-1 for core, C8-1 for DDR, C23-1 for peripheral 1.8 V and C2-1 for 3.3 V. Use the adjacent ground pads. | Capture the three rail groups together. Check core first, DDR/peripheral second, then 3.3 V, with >1 ms between groups and >100 µs rise times. Under load, check the core against its 0.85–0.95 V shared operating window. |
| First programming | Factory-blank U2, USB-A-to-J1 harness and J2 UART. Connect adapter RX to J2-2 and ground to J2-1 for passive logs. | Verify MaskROM enumeration, NAND ID EF AE 21, image write/readback, then a released-key cold boot with UART output. Test Key1 separately with a working image. |
| Camera enable, stream start and shutdown | C69-1 (VANA), C70-1 (VCORE), C71-1 (VDDIO), R58-1 (CAM_EN), R46-1 (RESETN), R24-2 (EXTCLK), and J1 current | Use the intended module after USB current allocation. Check VANA at the module against 2.70–2.90 V, VCORE ringing at H1, the current peak and reset timing relative to the 24 MHz clock. Repeat at the intended temperature extremes. |

Rail limits and timing come from the processor and sensor specifications. The camera notes describe the board-specific firmware and target capture mode. [Rockchip power sequence, §2.2.1](Hardware/Rockchip-RV1103G-RV1106G-hardware-design-guide-CN.pdf#page=20) · [Rockchip pin operating limits](Docs/datasheets/Rockchip_RV1103_Datasheet_V1.5-20251212.pdf#page=21) · [Camera power and firmware](../cam-5943-081clr/README.md#power-clock-and-reset)

### USB input power

Rev A supports USB programming with the PC awake. PC suspend is outside the Rev A requirements.

J1 VBUS feeds U5, the TPS259470ARPWR eFuse, through pin 5. C66 provides 4.7 µF at the input. U5 pin 6 supplies the four TPS62903RPJR inputs on VSYS_5V (U3, U4, U6 and U8). R42 (10 kΩ), R50 (5.1 kΩ) and C68 (100 nF) delay enable. R49 (5.1 kΩ) sets a nominal 0.654 A fault limit. Host current allocation must still be respected during normal operation. [TI datasheet](https://www.ti.com/lit/ds/symlink/tps25947.pdf) · [LCSC eFuse](https://www.lcsc.com/product-detail/C3662799.html)

With R59 (47 kΩ) DNP, R47 (4.42 kΩ) and R48 (1 kΩ) set U5’s nominal overvoltage trip at 6.504 V rising and reconnect at 5.908 V falling. The static limits at J1 are 6.384–6.658 V rising and 5.807–6.075 V falling. These include TI’s comparator limits, ±0.1 µA pin leakage, ±0.1% resistor tolerances and worst-direction 25 ppm/°C drift from 25 °C over −40 to +85 °C. Returning VBUS to 5.50 V or below puts it below every calculated reconnect threshold. [TI electrical characteristics](https://www.ti.com/lit/ds/symlink/tps25947.pdf#page=9)

J1 is a 5 V USB input. The 6.658 V maximum static trip is below the downstream bucks’ 17 V operating limit. Fast edges can overshoot the static threshold during U5’s response. D2 (SMF6.5A) sits upstream of U5, has 6.5 V reverse standoff and specifies 7.22 V minimum breakdown at 10 mA and 25 °C. Opening U5 disconnects the load while D2 continues to see the source voltage. [USB-IF VBUS limits, Table 1](https://www.usb.org/sites/default/files/USB20_32_BC12_Drop_Droop_1_4_1.pdf#page=6) · [TPS62903 operating range](https://www.ti.com/lit/ds/symlink/tps62903.pdf#page=4) · [Input protection](../esd/README.md)

C67 (4.7 nF from DVDT to GND) sets a typical cold-start slope of 0.426 V/ms. With C39 unpopulated, the downstream bank is 97.5 µF nominal and 46.09 µF typical at 5 V. Charging the nominal bank at that slope draws about 42 mA near the start of the ramp. Measure J1 current and VSYS_5V during cold plug, rapid reconnect and recovery from overvoltage with the camera attached. Check USB high-speed enumeration and sustained camera streaming with the intended harness. The 470 variant recovers from OVLO in current limit and bypasses the DVDT ramp. [TI datasheet, §§7.3.3 and 7.3.5](https://www.ti.com/lit/ds/symlink/tps25947.pdf) · [Capacitor audit](../../bom/capacitor-audit.md)

### One-camera USB power budget

ST Table 25 gives 39.5 mA analog, 176 mA core and 0.52 mA I/O for full-frame global shutter at 60 fps, four lanes and 25 MHz. At those currents, VANA draws about 124 mW from U6’s 3.15 V rail through U7, VCORE uses 202 mW from U8, and I/O uses about 0.9 mW through U9. Assuming 85–90% efficiency for the feeding bucks gives **0.36–0.38 W at USB** for the sensor loads. Measure the actual two-lane, 24 MHz subsampled mode and board quiescent power. [ST Tables 23 and 25](../cam-5943-081clr/VD5943-datasheet.pdf) · [Camera power](../../schematics/core-camera-power.kicad_sch)

A Pico Mini B measured 0.320 W running a CPU/USB RNDIS workload. Using it as a baseline gives **about 0.68–0.70 W plus the change in processor, DDR, ISP, encoder, USB and board losses under the intended stream**. The 2 W target allows roughly 1.62–1.64 W total for those non-camera loads. Record J1 voltage × current during sustained capture with the intended firmware and ambient temperature. Capture boot and camera-enable peaks separately. [Mini B workload and meter reading](https://github.com/themrleon/luckfox-pico-mini-b#but-can-it-run-doom-)

GPIO1_D3 enables U7, U8 and U9 together after boot and USB allocation. C69, C77 and the module give about 47.7 µF nominal on VANA. Check U7 headroom at the lowest loaded input, camera-enable inrush at J1, and the three rail ramps at H1. Hold RESETN low until the 2.70–2.90 V analog rail, core, I/O and 24 MHz clock have settled. [TI TPS7A20](https://www.ti.com/lit/ds/symlink/tps7a20.pdf) · [ST §§4.2 and 7.2](../cam-5943-081clr/VD5943-datasheet.pdf)

### USB cable presence

The Pico Mini reference schematic has a 51 kΩ / 100 kΩ divider. Its PDF net index lists only R26-1 and R28-2 on `USB_DET_IN`. The original Pico and Pico Plus also bring that node to P1-1. On hawk-cam, removing the USB cable removes operating power, so the divider was omitted. The Mini firmware selects USB peripheral mode and inherits `rockchip,vbus-always-on` for the OTG PHY. [Mini schematic](Hardware/Schematic/Luckfox-Pico-Mini.pdf) · [Pico schematic](Hardware/Schematic/Luckfox-Pico.pdf) · [Pico Plus schematic](Hardware/Schematic/Luckfox-Pico-Plus.pdf) · [RV1103 device tree](SDK/rv1103.dtsi) · [Mini device tree](https://github.com/LuckfoxTECH/luckfox-pico/blob/824b817f889c2cbff1d48fcdb18ab494a68f69d1/sysdrv/source/kernel/arch/arm/boot/dts/rv1103g-luckfox-pico-mini.dts#L51-L55)

D1 and D2 protect J1. The ESD wiring note includes the connector pin assignments. [ESD parts and wiring](../esd/README.md)

The [original Pico schematic](Hardware/Schematic/Luckfox-Pico.pdf), original Pico mechanical drawings and base Pico SDK profile are comparison materials. For hawk-cam firmware bring-up, use the Mini B SPI NAND configuration and disable the SDMMC host in the board device tree. Check UART boot, USB recovery, CSI capture and 5 V input power under the target camera workload. A 2 W budget corresponds to 400 mA at 5.0 V. The [source manifest](sources.json) records the downloaded references and revisions.
