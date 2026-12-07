# RV1103G1 power delivery

## Trace the fitted rail to the package

U1 is the QFN88 RV1103G1 with embedded DDR2. Use the G1 pinout, Rockchip’s operating limits, and the fitted hawk-cam schematic. U3 powers the shared processor core. The carrier uses a U5 input ramp, three PG-sequenced processor bucks and GPIO-switched camera supplies. [Rockchip RV1103 rev. 1.5, §§2.1, 2.6 and Table 3-2][rock-ds] · [G1 pin worksheet](../../../../references/luckfox-pico/RV1103G1-pins.csv) · [Project migration notes](../../../../references/luckfox-pico/README.md)

Use these paths to find the relevant pins, then verify population and connectivity in the current files. FB1 and FB3 are 0 Ω links. FB2 is the pin-66 ferrite. The `FB1_SENSE`, `FB2_SENSE` and `FB3_SENSE` nets are the U6, U3 and U4 divider midpoints respectively. [Processor sheet](../../../../schematics/processor.kicad_sch) · [Processor supplies and straps](../../../../schematics/bypass.kicad_sch) · [Camera-side MIPI supply filter](../../../../schematics/camera.kicad_sch)

| Source or branch | U1 pin(s) | What to verify |
| --- | --- | --- |
| U3 SW-2 → L2 → `VDD_0V9` | 6, 36, 39, 58, 73, 75 (DVDD), 74 (CPU), 44 (oscillator/PLL/PMU digital) | All three domains share a fixed voltage. Check the tightest operating window and the supported CPU clock/voltage operating points. |
| U4 SW-2 → L3 → `VCC_DDR` | 34, 35, 40 | All three DDR2 VDDQ pins receive the nominal 1.776 V rail, with a local bypass and return path. |
| `VCC_DDR` → FB3 → `VCC_1V8` | 38, 47 directly. Branches via R2 to 17, FB1 to 23, FB2 to 66, R25 to 88 | The feed depends on FB3 being fitted at 0 Ω. FB1 stays at 0 Ω with C12 (10 µF) at pin 23. FB2 (120 Ω at 100 MHz, 0.23 Ω maximum DCR) and C28 (100 nF) isolate pin 66 for OTP, TSADC and the PHY. Trace C28 to the pin and its local return. |
| U6 SW-2 → L1 → `VCC_3V3` | 7, 20, 27, 43, 51, 71 directly. R20 to 59 | Pin 59 selects VCCIO6 through R20. The alternate 1.8 V strap R21 is DNP. Check the selected voltage against the attached devices. |
| `GND` | 41 (TVSS), 89 (exposed VSS pad) | Inspect pad attachment to the ground plane and the return from each supply bypass. |

## Check the margin at the load

- On the common core rail, Table 3-2 gives 0.85–0.95 V for logic and PMU, and 0.85–1.05 V for CPU. The nominal 0.8994 V leaves 49.4 mV to the lower limit before regulator error, divider tolerance, DC drop, ripple, and a load step. Compute the remaining allowance at the most distant loaded pin, including return-path drop. [Rockchip Table 3-2][rock-ds]
- Rockchip permits a fixed shared CPU/logic supply with a limited maximum CPU frequency. Its guide gives 0.4 A CPU and up to 1.6 A logic/NPU peaks as design inputs. State which loads can coincide and verify the selected firmware operating points if available. For logic decoupling the guide calls for a local 100 nF per supply pin and two 10 µF capacitors distributed near the entry and far side of the processor. Trace each pin to a capacitor **and its ground return**. Inspect rail necks, vias, plane voids and shared returns. [Rockchip hardware guide §2.2.3, Figs. 2-7–2-12][rock-pdn]
- If a load step is known, `Ztarget = remaining transient voltage allowance / ΔI` gives a PDN screening target for the applicable frequency range. Use fitted capacitance at bias and mounting inductance. Where the layout, stackup, or load profile is missing, identify the unknown. A discriminating bench check compares regulator COUT against a U1 bypass using a short ground connection during the same CPU/NPU or camera workload transition. [TI SPRAC76H, §§4–5, PDN analysis method](https://www.ti.com/lit/an/sprac76h/sprac76h.pdf) · [Project capacitor data](../../../../bom/capacitor-audit.md)

## Check the rail waveforms required at startup

Rockchip’s G1 diagram orders `VDD_0V9` first, `VCC_1V8` and `VCC_DDR` together, then `VCC_3V3`. The inter-group intervals T0 and T1 each exceed 1 ms and rail rise time exceeds 100 µs. Fig. 2-5 shows RESET 10 ms after the 3.3 V group (T2). The G1 package implements NPOR internally from the PMU supply. The guide allows simultaneous power-off. [Rockchip §§2.1.2 and 2.2.1–2.2.2, Fig. 2-5][rock-start]

R32/R39 (100/39 kΩ) set U3-5’s cold-start threshold at about 3.76 V typical on `VSYS_5V`. R33 and R41 (330 kΩ) pull up U3 PG-1 and U4 PG-1. The 10 kΩ series resistors R64 and R65 connect these outputs to the next EN-5 and its 33 nF capacitor (C55 or C60). At 5 V the model gives 2.73 ms from PG release with EN initially at 0 V to turn-on and 0.57 ms from steady high EN to turn-off after PG asserts low. U10 and its 22 nF timer C82 are DNP. With both fitted, the 3.5 V supervisor clamps `EN_CORE` and its nominal release delay after a full CT discharge is 13.7 ms. The 1 nF soft-start capacitors set roughly 333 µs output ramps. Check T0/T1 and the actual rail rise times at U1 on cold plug, rapid reconnect and OVLO recovery. [Enable networks](../../../../schematics/pmic.kicad_sch) · [TI TPS62903](https://www.ti.com/lit/ds/symlink/tps62903.pdf)

[rock-ds]: ../../../../references/luckfox-pico/Docs/datasheets/Rockchip_RV1103_Datasheet_V1.5-20251212.pdf#page=21
[rock-pdn]: ../../../../references/luckfox-pico/Hardware/Rockchip-RV1103G-RV1106G-hardware-design-guide-CN.pdf#page=21
[rock-start]: ../../../../references/luckfox-pico/Hardware/Rockchip-RV1103G-RV1106G-hardware-design-guide-CN.pdf#page=20
