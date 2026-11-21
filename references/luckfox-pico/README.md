# Original Luckfox Pico reference for rvcam

The replication target is the base **Luckfox Pico with RV1103G1**, integrated 64 MB DDR2, microSD boot, USB-C and a camera FPC. The existing BG2 design is preserved at git commit `134602f`. Use the four-page schematic from the pinned Luckfox repository as the drawing of record. The archived drawings are for revision comparison. [Luckfox variant comparison](https://wiki.luckfox.com/Luckfox-Pico/Luckfox-Pico-RV1103/) · [Official downloads](https://wiki.luckfox.com/Luckfox-Pico-RV1106/Downloads/)

## Working references

| File | Use |
|---|---|
| [Original Pico schematic](Hardware/Schematic/Luckfox-Pico.pdf) | Sheet 1 covers SoC power, analog domains and microSD. Sheet 2 covers clock, flash option, headers, camera FPC, LED and recovery. Sheet 3 maps the remaining pin banks and CSI signals. Sheet 4 covers USB-C input and all three buck converters. |
| [Placement drawing](Hardware/Pico-placement.pdf), [DWG](Hardware/Pico.dwg), [STEP](Hardware/Pico.step) | Top and bottom designators, mechanical drawing and assembled envelope. The original Pico members have been extracted from the manufacturer's multi-board archives. |
| [Board pinout](Hardware/Pico-pinout.webp) and [product photo](Hardware/Pico-product.webp) | Cross-check the external pin numbering, connector positions and orientation against a reference unit. |
| [Rockchip datasheet v1.5](Docs/datasheets/Rockchip_RV1103_Datasheet_V1.5-20251212.pdf), [package pin worksheet](RV1103G1-pins.csv), [Rockchip hardware guide, Chinese](Hardware/Rockchip-RV1103G-RV1106G-hardware-design-guide-CN.pdf) | Datasheet pp. 15–20 cover G1 ordering, QFN88 package and pins. The worksheet transcribes all 88 pins plus the grounded exposed pad from Table 2-1. Page 21 gives operating voltages. |
| [Component datasheets](Parts/) | MP1605, MP1658, MBR230LSFT1G and W25N01KVxxxR. The latter identifies the flash drawn at U2. |
| [SDK snapshot](SDK/), [English manuals](Docs/en/) and [supplementary Chinese guides](Docs/zh/) | Board configuration, device tree, GPIO, boot media, BSP, ISP and camera bring-up. The SDK directory contains selected source files. Use the full upstream SDK at the revision in the manifest to build. |
| [Source manifest](sources.json) | Download URLs, Git revisions, byte sizes and SHA-256 values. Extracted mechanical and placement files identify their parent archive and member. |

## What to carry into the first prototype

| Circuit | Original Pico evidence | Action for the first capture |
|---|---|---|
| Processor | RV1103G1, QFN88 with exposed pad. The G1 and BG2 use different pin assignments. | Create a fresh G1 symbol from the worksheet and verify pad 1, exposed-pad numbering and land pattern against the G1 package drawing before assigning a footprint. |
| Core | U5 MP1605GTF-Z. R30 = 43 kΩ and R34 = 100 kΩ give 0.858 V on the net named VDD_0V9. The SoC datasheet specifies 0.85 V minimum for CPU and logic. | Preserve the reference divider and sequence in the drawing. On the reference unit and first prototype, measure at the processor under camera load. Nominal margin above minimum is only 8 mV. |
| DDR and 1.8 V domains | U6 MP1605GTF-Z generates 1.8 V for DDR2. Sheet 4 shows FB3 between VCC_DDR and VCC_1V8 with both 0 Ω and DNP annotations. | Establish how a working base Pico energizes VCC_1V8. Check unpowered continuity and actual FB3 population, then measure both rails at startup. Document any copper bridge or alternate feed before releasing a BOM. |
| 3.3 V and input | U7 MP1658 supplies VCC_3V3. USB-C VBUS feeds VSYS through D1. Sheet 4 calls for core first, DDR/1.8 V second and 3.3 V third. | Copy enable straps, divider networks, CC pulldowns, grounds and USB detection. Check the L3 package against the physical unit: the drawing shows both “4.7uH 2520” and “SWPA6020S4R7MT”. |
| Boot and flash | The original Pico SDK selects SD card. Sheet 2 depicts W25N01KVZEIR and directs the reader to the latest AVL for population. The FSPI pins also reach the header. | Preserve the optional circuit and straps in the capture. Use the base Pico assembly as the population reference. Establish boot from the vendor microSD image before adding an rvcam flash requirement. |
| Camera, clocks and controls | Sheet 2 shows the 20-pin FPC H1, 24 MHz crystal Y1, GPIO LED and recovery key. The package pin list distinguishes both MIPI clock pairs. | Match FPC contact side, pin 1, CSI lane order/polarity, camera clock, I²C, reset, power and grounds end to end. Retain UART2 and USB recovery access for first boot. |

## Evidence still needed for an exact physical copy

I found the schematic, package drawings, STEP, DWG and two-sided component map. The published hardware archives inspected do not supply a routed PCB database, Gerber/drill set, layer stack, placement coordinates or a revision-matched fitted BOM/AVL. The drawings support a schematic reconstruction and external mechanical comparison. Inner-layer routing, exact land patterns, unspecified connector MPNs and assembly options remain open. Luckfox has also described the limits of its hardware release in its support forum. [Hardware repository](https://github.com/LuckfoxTECH/Luckfox-Pico-docs/tree/main/Hardware) · [Luckfox support discussion](https://forums.luckfox.com/viewtopic.php?t=1132)

For an exact copy, obtain the same-revision fabrication and assembly package from Luckfox. A stock original Pico also provides a reference for board markings, top/bottom photos, populated options, connector mating direction, startup waveforms and firmware behavior. Record its PCB revision before comparing it with any archived schematic. Carry any unresolved differences explicitly into the first prototype review.

## Bring-up order for the later hardware change

1. Capture the four schematic sheets with the original reference designators. Cross-check each IC pin and passive endpoint, including NC/DNP options, against the selected drawing and a matching assembled unit.
2. Compare the outline, header pitch, hole locations, USB face, card insertion and FPC mating direction against the DWG, STEP and physical board. Establish the stackup and differential impedance targets before routing USB and MIPI.
3. Prepare a microSD with the base Pico Buildroot image. Preserve the image version and checksum. The pinned SDK configuration is [BoardConfig-SD_CARD-Buildroot-RV1103_Luckfox_Pico-IPC.mk](SDK/BoardConfig-SD_CARD-Buildroot-RV1103_Luckfox_Pico-IPC.mk) and selects [rv1103g-luckfox-pico.dts](SDK/rv1103g-luckfox-pico.dts). [Vendor image archive](https://drive.google.com/drive/folders/1u_NjMInOKLcOb9zYSmoMiDgt_rQ0EnKV)
4. Compare cold-start rail order, UART boot log, recognized memory, SD reads/writes, recovery enumeration, GPIO LED and a CSI frame capture on the stock board and the prototype. Measure input power with the same sensor, resolution, frame rate and encoder workload. At 5.0 V, the rvcam 2 W target corresponds to 400 mA at the input.
5. Record the passing reference configuration in git before introducing rvcam-specific changes.
