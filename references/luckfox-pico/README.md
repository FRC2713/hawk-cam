# rvcam RV1103G1 schematic migration

Use the **Luckfox Pico Mini schematic** as the electrical reference for the first prototype. The scope is schematic capture. Board outline, component placement and copper routing are rvcam design decisions. The available comparison board is a Luckfox Pico Plus. The existing rvcam BG2 design is recorded at commit `134602f`. [Mini schematic](Hardware/Schematic/Luckfox-Pico-Mini.pdf)

## Part selection

The KiCad BOM preset `Purchasing by MPN` groups fitted parts by manufacturer part number, LCSC number, footprint and library symbol. The bare debug pads are excluded from the purchasing BOM. The purchasing CSV records the fitted reference designators and order quantities. [Passive BOM](../../bom/lcsc-passives.csv) · [Capacitor audit](../../bom/capacitor-audit.md)

- Keep the selected **TF-01A microSD socket**, LCSC C91145. Map the Mini SD signals to the socket by pin function, including card detect, switch polarity and shell connections.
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

rvcam fits U2 for Mini B. Mini A omits U2 and boots from TF1. R21 and C54 are DNP. R20 selects 3.3 V for VCCIO6. FB3 is fitted at 0 Ω on rvcam. The Mini drawing's net index shows no alternate onboard feed to VCC_1V8.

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

J1 uses GCT USB4105-GF-A, C3020560. LCSC reported 8,794 in stock on 2026-11-21. The assigned KiCad footprint is the GCT USB4105-xx-A top-mount pattern. Both plug orientations share D+ and D−. Each CC has a 5.1 kΩ pulldown. The four VBUS contacts feed the U5 input circuit. The four ground contacts and shell are grounded. Both SBU contacts are open. [GCT drawing](https://datasheet.lcsc.com/datasheet/pdf/76718c6dacc0a6125953c12b5ebc82df.pdf?productCode=C3020560) · [LCSC listing](https://www.lcsc.com/product-detail/C3020560.html)

TF1 pins 1–8 carry DAT2, DAT3, CMD, 3.3 V, CLK, GND, DAT0 and DAT1. Detect pin 9 reaches U1 pin 8 through R9 (100 Ω). Shell pads 10–13 are grounded. The HRO drawing omits the switch truth table. Continuity from pad 9 to the shell with the card removed and inserted remains a hardware check. [HRO TF-01A drawing](https://datasheet.lcsc.com/datasheet/pdf/7650eac21a54674b08ad4ba21e17fceb.pdf?productCode=C91145)

H1 is the 30-contact Hirose BM28 camera receptacle (C3643247) for the CAM-5943-081CLR module. U4 LX2 supplies H1 pad 29 at 1.146 V. U7 supplies pad 1 at 2.8 V. FB3 feeds the 1.8 V I/O rail at pad 3. R46 holds camera reset low until the host drives it high after supplies and EXTCLK stabilize. The ST module schematic and VD5943 datasheet give the connector mapping, reset timing and host capacitor requirements. [CAM-5943-081CLR review and source drawings](../cam-5943-081clr/README.md)

### Programming and debug

J1 powers the board and carries Rockusb programming traffic. J1 A6/B6 connect to U1 pin 19 (USB_DP), and J1 A7/B7 connect to U1 pin 18 (USB_DM). The programming target is the W25N01KV SPI NAND at U2. On Windows, install the Rockchip USB driver, open SocToolKit, select its RV1106 family entry, and use the RV1103G1 Mini B SPI NAND image or its rvcam derivative. Hold Key1 while plugging in a USB data cable and release it when the tool detects a Loader or MaskRom device. Select the matching image and start the upgrade. [Luckfox Mini flashing guide](https://wiki.luckfox.com/Luckfox-Pico-Plus-Mini/Flash-image/)

Key1 is a normally open recovery button. R17 (10 kΩ) pulls SARADC_IN0, U1 pin 16, up to 1.8 V. Pressing Key1 grounds the input through R18 (100 Ω). Compatible boot firmware samples that input at startup to enter USB recovery. [Rockchip hardware guide, §2.3.8](Hardware/Rockchip-RV1103G-RV1106G-hardware-design-guide-CN.pdf)

Fit the XKB TS-1187A-B-A-B (LCSC C318884) at Key1. Place its top actuator under a recessed access hole marked **REC** near J1 so the switch can be held while plugging in USB. Align the insulating plunger and its travel stop to the switch during enclosure design. [Switch drawing](https://datasheet.lcsc.com/datasheet/pdf/56c8799ae5193945a16a1ffbe378246a.pdf?productCode=C318884)

| Bare board pad | Function | Connection |
|---|---|---|
| TP1 | GND | Ground return for serial adapter or debug probe |
| TP2 | Board TX | U1 pin 49, UART2_TX_M1 through R6 (100 Ω), to adapter RX |
| TP3 | Board RX | U1 pin 50, UART2_RX_M1 through R7 (100 Ω), from adapter TX |
| TP4 | VTREF | VCC_3V3, voltage sense for a probe |
| TP5 | CPU SWCLK | U1 pin 14, JTAG_CPU_TCK_M0, shared with TF1 DAT2 |
| TP6 | CPU SWDIO | U1 pin 13, JTAG_CPU_TMS_M0, shared with TF1 DAT3 |

Use a 3.3 V logic-level USB-to-UART adapter at **115200 baud, 8N1, no flow control** for boot logs and the Linux console. Power through J1 and leave the adapter supply disconnected. For CPU halt and single-step, Rockchip documents an Arm DSTREAM probe in two-wire SWD mode. Remove the microSD card and verify SDMMC_DET (U1 pin 8) is high at startup to select the SD socket’s debug function. Keep TP5/TP6 close to the SD traces during layout. Verify serial output and probe attachment on first hardware. [Rockchip hardware guide, §§2.1.4–2.1.5 and 2.3.9](Hardware/Rockchip-RV1103G-RV1106G-hardware-design-guide-CN.pdf) · [RV1103G1 pin table](RV1103G1-pins.csv) · [Console configuration](SDK/rv1106.dtsi)

### USB input power

Rev A supports USB programming with the PC awake. PC suspend is outside the Rev A requirements.

J1 VBUS feeds U5 (TI TPS22917DBVR, LCSC C2681320) with 4.7 µF nominal directly across its input at C66. U5 supplies U4 and U6 through `VSYS_5V`. The capacitors on the switched rail total 107.5 µF nominal, with about 46 µF effective at 5 V from typical DC-bias curves. C67 (4.7 nF, CT to VIN) sets the ramp. R42 (10 kΩ) and C68 (100 nF) delay the enable edge. U5 QOD is open. [Capacitor audit](../../bom/capacitor-audit.md) · [TI datasheet, §§7.6, 9.3–9.4](https://www.ti.com/lit/ds/symlink/tps22917.pdf) · [LCSC switch listing](https://www.lcsc.com/product-detail/C2681320.html)

At 5 V the typical 10–90% rise time is 8.5 ms. Using nominal capacitance, charging the bank through the middle 4 V of that ramp gives about 51 mA. Actual charging current depends on capacitance throughout the ramp, and USB also supplies the regulators and board load. Check J1 VBUS, VSYS_5V and total USB current at plug-in with the camera attached. J1 is the product's power input. [TI datasheet, §§7.5–7.6, 9.4](https://www.ti.com/lit/ds/symlink/tps22917.pdf)

### USB cable presence

The Pico Mini reference schematic has a 51 kΩ / 100 kΩ divider. Its PDF net index lists only R26-1 and R28-2 on `USB_DET_IN`. The original Pico and Pico Plus also bring that node to P1-1. On rvcam, removing the USB cable removes operating power, so the divider was omitted. The Mini firmware selects USB peripheral mode and inherits `rockchip,vbus-always-on` for the OTG PHY. The two 5.1 kΩ CC pulldowns identify the board as a Type-C sink in either plug orientation. [Mini schematic](Hardware/Schematic/Luckfox-Pico-Mini.pdf) · [Pico schematic](Hardware/Schematic/Luckfox-Pico.pdf) · [Pico Plus schematic](Hardware/Schematic/Luckfox-Pico-Plus.pdf) · [RV1103 device tree](SDK/rv1103.dtsi) · [Mini device tree](https://github.com/LuckfoxTECH/luckfox-pico/blob/824b817f889c2cbff1d48fcdb18ab494a68f69d1/sysdrv/source/kernel/arch/arm/boot/dts/rv1103g-luckfox-pico-mini.dts#L51-L55)

D1 and D2 protect the USB-C port. D3 and D4 protect the removable microSD socket. The ESD wiring note includes the connector pin assignments. [ESD parts and wiring](../esd/README.md)

### microSD card detection at bring-up

The pinned Mini Linux device tree sets `non-removable`, so the driver assumes a card is present. For removable media, drop that property in the rvcam device tree. With TF1 empty and then populated, measure pad 9 against the grounded shell. If insertion grounds pad 9, the native active-low SDMMC_DET pinmux with its pull-up can stay. If insertion opens pad 9, mux U1 pin 8 as GPIO3_A1 with a pull-up and specify `cd-gpios = <&gpio3 RK_PA1 GPIO_ACTIVE_HIGH>;` in the SDMMC node, replacing the native detect mux while retaining CLK, CMD and DAT0–3. The pinned driver's native CDETECT path tests for zero directly. Check SD boot separately if the bootloader uses card detect. [Mini Linux device tree](https://github.com/LuckfoxTECH/luckfox-pico/blob/824b817f889c2cbff1d48fcdb18ab494a68f69d1/sysdrv/source/kernel/arch/arm/boot/dts/rv1103g-luckfox-pico-mini.dts#L30-L46) · [MMC driver](https://github.com/LuckfoxTECH/luckfox-pico/blob/824b817f889c2cbff1d48fcdb18ab494a68f69d1/sysdrv/source/kernel/drivers/mmc/host/dw_mmc.c#L989-L1017)

The [original Pico schematic](Hardware/Schematic/Luckfox-Pico.pdf), original Pico mechanical drawings and base Pico SDK profile are comparison materials. For firmware bring-up select the Mini A or B configuration that matches the chosen boot medium and populated flash. Compare UART boot, SD, USB recovery, CSI capture and 5 V input power under the target camera workload. A 2 W budget corresponds to 400 mA at 5.0 V. The [source manifest](sources.json) records the downloaded references and revisions.
