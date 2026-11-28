# rvcam RV1103G1 schematic migration

Use the **Luckfox Pico Mini schematic** as the electrical reference for the first prototype. The scope is schematic capture. Board outline, component placement and copper routing are rvcam design decisions. The available comparison board is a Luckfox Pico Plus. The existing rvcam BG2 design is recorded at commit `134602f`. [Mini schematic](Hardware/Schematic/Luckfox-Pico-Mini.pdf)

## Part selection

For a fitted-only KiCad purchasing export, exclude DNP parts and group by MPN and LCSC Part. The full export includes the fitted J2 debug header. The passive purchasing CSV lists fitted reference designators and order quantities, with optional parts such as C39 in the DNP column. [Passive BOM](../../bom/lcsc-passives.csv) · [Capacitor audit](../../bom/capacitor-audit.md)

- USB-C and similar connectors may be substituted with functionally suitable parts in stock at LCSC. At selection time record the manufacturer part number, LCSC C-number and stock check date. Verify contact numbering, USB orientation, CC pins, shell tabs and footprint against the selected datasheet.
- Check the rvcam library first. When a selected part needs an LCSC symbol, footprint or 3D model, **ask the user to import it** with their script on the other machine. Give the reference designator, exact MPN, LCSC C-number and which model is missing.
- Use the Mini processor pin assignments, voltage straps, enable timing and fitted options as the starting point. Confirm variant-specific flash population separately. Use the [RV1103G1 pin worksheet](RV1103G1-pins.csv) and [Rockchip datasheet](Docs/datasheets/Rockchip_RV1103_Datasheet_V1.5-20251212.pdf) when preparing the G1 symbol.

## Mini power supply

The Mini uses one EA3036C at U4. Reuse rvcam's EA3036C symbol and footprint after checking pin mappings. Reconfigure the feedback and enable networks from the Mini drawing during schematic capture. The separate TLV62569 added for the BG2 design falls outside the Mini power circuit. [Mini schematic, lower right](Hardware/Schematic/Luckfox-Pico-Mini.pdf)

| Channel | Mini output | Upper / lower feedback resistors | Calculated nominal |
|---|---|---|---:|
| LX1 | VCC_3V3 | R30 40.2 kΩ / R31 9.1 kΩ | 3.251 V |
| LX2 | VDD_0V9 | R34 47 kΩ / R35 100 kΩ | 0.882 V |
| LX3 | VCC_DDR, DDR2 | R36 200 kΩ / R38 100 kΩ | 1.800 V |

The schematic uses 0.6 V feedback on all three channels. FB3, the discrete link between VCC_DDR and VCC_1V8, carries both 0 Ω and DNP annotations. Trace this connection during capture and confirm Mini population or an alternate feed before finalizing the assembly.

## Unused integrated Ethernet PHY

U1 pins 67–70 are open. Keep the GMAC disabled in the rvcam device tree. Pin 66 shares its filtered 1.8 V supply with OTP and the temperature ADC. Pin 71 retains its 3.3 V supply and R3 provides the 6.04 kΩ reference from pin 72 to ground specified by Rockchip. [Hardware design guide, §2.3.4](Hardware/Rockchip-RV1103G-RV1106G-hardware-design-guide-CN.pdf)

## Physical check on the Pico Plus

**FB3 is populated on the inspected Pico Plus.** The board owner visually confirmed a component between FB1 and C44, above the upper-right corner of U1. Its value and the Mini assembly population remain unverified. [Enlarged U1 placement detail](Hardware/Pico-Plus-FB3.png) · [Full placement drawing, page 1](Hardware/Pico-Plus-placement.pdf)

## Other references

### Captured prototype

rvcam boots from the W25N01KV SPI NAND at U2, as on the Mini B. R21, C39 and C54 are DNP. R20 selects 3.3 V for VCCIO6. FB3 is fitted at 0 Ω on rvcam. The Mini drawing's net index shows no alternate onboard feed to VCC_1V8.

| Fitted processor supply path | U1 pins |
|---|---|
| LX1 → L1, 3.251 V nominal | 7, 20, 27, 43, 51, 71 |
| LX1 → L1 → R20 | 59 |
| U6 TPS62823 → L4, 0.899 V nominal | 6, 36, 39, 44, 58, 73, 74, 75 |
| LX3 → L3, 1.800 V nominal | 34, 35, 40 |
| LX3 → L3 → FB3 | 38, 47 |
| LX3 → L3 → FB3 → R2 | 17 |
| LX3 → L3 → FB3 → FB1 | 23 |
| LX3 → L3 → FB3 → FB2 | 66 |
| LX3 → L3 → FB3 → R25 | 88 |

U6 power-good releases the R33/C55 delay for U4 EN3 (DDR and 1.8 V I/O). DDR then charges R41/C60 for EN1 (3.251 V). The 3.251 V rail enables U4 EN2 (camera core) and U7 (camera analog). Measure rail order and spacing at cold start and rapid restart on the assembled board.

U1 pins 41 and 89 connect to ground. Before the USB input switch was added, the KiCad export matched the Mini drawing across 118 electrical components and 419 contact assignments after connector and package mappings. ERC went from 59 errors and 18 warnings to zero errors and zero warnings.

J1 is a right-angle 1 mm JST SH header. Build a dedicated USB-A data cable using the SHR-04V-S-B housing and SSH-003T-P0.2 contacts. Wire by molded pin number at each end. Pin 1 is +5 V, 2 D−, 3 D+, 4 GND. Maintain a twisted 90 Ω differential pair to the termination, minimize the unshielded pigtail and anchor the jacket to the enclosure. The board connector has no shield contact. A USB-C source requires a cable or adapter with the correct sink termination at its Type-C interface. Mark the device end USB 5 V to distinguish it from Qwiic/STEMMA QT cables. [JST board connector](https://www.lcsc.com/product-detail/C160404.html) · [Housing C394367](https://www.lcsc.com/product-detail/C394367.html) · [Contacts C160231](https://www.lcsc.com/product-detail/C160231.html) · [JST SH drawing](https://datasheet.lcsc.com/datasheet/pdf/40c649e22fa9bda892cfec952005fd51.pdf?productCode=C160404)

H1 is the 30-contact Hirose BM28 camera receptacle (C3643247) for the CAM-5943-081CLR module. U4 LX2 supplies H1 pad 29 at 1.146 V. U7 supplies pad 1 at 2.8 V. FB3 feeds the 1.8 V I/O rail at pad 3. R46 holds camera reset low until the host drives it high after supplies and EXTCLK stabilize. The ST module schematic and VD5943 datasheet give the connector mapping, reset timing and host capacitor requirements. [CAM-5943-081CLR review and source drawings](../cam-5943-081clr/README.md)

### Programming and debug

J1 powers the board and carries Rockusb programming traffic. J1 pin 3 connect to U1 pin 19 (USB_DP), and J1 pin 2 connect to U1 pin 18 (USB_DM). The programming target is the W25N01KV SPI NAND at U2. On Windows, install the Rockchip USB driver, open SocToolKit, select its RV1106 family entry, and use the RV1103G1 Mini B SPI NAND image or its rvcam derivative. Hold Key1 while plugging in a USB data cable and release it when the tool detects a Loader or MaskRom device. Select the matching image and start the upgrade. [Luckfox Mini flashing guide](https://wiki.luckfox.com/Luckfox-Pico-Plus-Mini/Flash-image/)

Key1 is a normally open recovery button. R17 (10 kΩ) pulls SARADC_IN0, U1 pin 16, up to 1.8 V. Pressing Key1 grounds the input through R18 (100 Ω). Compatible boot firmware samples that input at startup to enter USB recovery. [Rockchip hardware guide, §2.3.8](Hardware/Rockchip-RV1103G-RV1106G-hardware-design-guide-CN.pdf)

Fit the XKB TS-1187A-B-A-B (LCSC C318884) at Key1. Place its top actuator under a recessed access hole marked **REC** near J1 so the switch can be held while plugging in USB. Align the insulating plunger and its travel stop to the switch during enclosure design. [Switch drawing](https://datasheet.lcsc.com/datasheet/pdf/56c8799ae5193945a16a1ffbe378246a.pdf?productCode=C318884)

J2 is a Samtec FTSH-103-01-L-D unshrouded 2 × 3 header on 1.27 mm centers. The square land marks pin 1. Check pin 1 on the mating service cable before attachment. The pinout is specific to rvcam. [Samtec header](https://www.lcsc.com/product-detail/C6045485.html)

| J2 pin | Function | Connection |
|---|---|---|
| 1 | GND | Ground return for serial adapter or debug probe |
| 2 | Board TX | U1 pin 49, UART2_TX_M1 through R6 (100 Ω), to adapter RX |
| 3 | Board RX | U1 pin 50, UART2_RX_M1 through R7 (100 Ω), from adapter TX |
| 4 | VTREF | VCC_3V3, voltage sense for a probe |
| 5 | CPU SWCLK | U1 pin 14, JTAG_CPU_TCK_M0 (CPU_SWCLK) |
| 6 | CPU SWDIO | U1 pin 13, JTAG_CPU_TMS_M0 (CPU_SWDIO) |

Use a 3.3 V logic-level USB-to-UART adapter at **115200 baud, 8N1, no flow control** for boot logs and the Linux console. Power through J1 and leave the adapter supply disconnected. For CPU halt and single-step, Rockchip documents an Arm DSTREAM probe in two-wire SWD mode. U1 pin 8 (SDMMC_DET/GPIO3_A1_u) uses its internal pull-up to select debug at startup. J2 pins 5 and 6 connect directly to the CPU debug pins. Verify serial output and probe attachment on first hardware. [Rockchip hardware guide, §§2.1.4–2.1.5 and 2.3.9](Hardware/Rockchip-RV1103G-RV1106G-hardware-design-guide-CN.pdf) · [RV1103G1 pin table](RV1103G1-pins.csv) · [Console configuration](SDK/rv1106.dtsi)

### USB input power

Rev A supports USB programming with the PC awake. PC suspend is outside the Rev A requirements.

J1 VBUS feeds U5, the TPS259470ARPWR eFuse, through pin 5. C66 provides 4.7 µF at the input. U5 pin 6 supplies U4 and U6 on VSYS_5V. R42 (10 kΩ), R50 (5.1 kΩ) and C68 (100 nF) delay enable. R47 (3.74 kΩ) and R48 (1 kΩ), both 0.1%, set a nominal 5.69 V OVLO rising threshold (about 5.60–5.81 V including comparator limits and resistor tolerance). The nominal reconnect threshold is 5.17 V. Test hot-plug at a sustained 5.50 V: an insertion spike that trips OVLO may keep U5 off until VBUS drops below its reconnect threshold. R49 (5.1 kΩ) sets a nominal 0.654 A fault limit. Host current allocation must still be respected during normal operation. [TI datasheet](https://www.ti.com/lit/ds/symlink/tps25947.pdf) · [LCSC eFuse](https://www.lcsc.com/product-detail/C3662799.html)

C67 (4.7 nF from DVDT to GND) sets a typical cold-start slope of 0.426 V/ms. With C39 unpopulated, the downstream bank is 97.5 µF nominal and 46.11 µF typical at 5 V. Charging the nominal bank at that slope draws about 42 mA near the start of the ramp. Measure J1 current and VSYS_5V during cold plug, rapid reconnect and recovery from overvoltage with the camera attached. Check USB high-speed enumeration and sustained camera streaming with the intended harness. The 470 variant recovers from OVLO in current limit and bypasses the DVDT ramp. [TI datasheet, §§7.3.3 and 7.3.5](https://www.ti.com/lit/ds/symlink/tps25947.pdf) · [Capacitor audit](../../bom/capacitor-audit.md)

### USB cable presence

The Pico Mini reference schematic has a 51 kΩ / 100 kΩ divider. Its PDF net index lists only R26-1 and R28-2 on `USB_DET_IN`. The original Pico and Pico Plus also bring that node to P1-1. On rvcam, removing the USB cable removes operating power, so the divider was omitted. The Mini firmware selects USB peripheral mode and inherits `rockchip,vbus-always-on` for the OTG PHY. [Mini schematic](Hardware/Schematic/Luckfox-Pico-Mini.pdf) · [Pico schematic](Hardware/Schematic/Luckfox-Pico.pdf) · [Pico Plus schematic](Hardware/Schematic/Luckfox-Pico-Plus.pdf) · [RV1103 device tree](SDK/rv1103.dtsi) · [Mini device tree](https://github.com/LuckfoxTECH/luckfox-pico/blob/824b817f889c2cbff1d48fcdb18ab494a68f69d1/sysdrv/source/kernel/arch/arm/boot/dts/rv1103g-luckfox-pico-mini.dts#L51-L55)

D1 and D2 protect J1. The ESD wiring note includes the connector pin assignments. [ESD parts and wiring](../esd/README.md)

The [original Pico schematic](Hardware/Schematic/Luckfox-Pico.pdf), original Pico mechanical drawings and base Pico SDK profile are comparison materials. For rvcam firmware bring-up, use the Mini B SPI NAND configuration and disable the SDMMC host in the board device tree. Check UART boot, USB recovery, CSI capture and 5 V input power under the target camera workload. A 2 W budget corresponds to 400 mA at 5.0 V. The [source manifest](sources.json) records the downloaded references and revisions.
