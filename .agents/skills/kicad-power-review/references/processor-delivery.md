# RV1103G1 power delivery

## Trace the fitted rail to the package

U1 is the QFN88 RV1103G1 with embedded DDR2. Use the G1 pinout, Rockchip’s operating limits, and the fitted rvcam schematic. The Pico Mini drawing predates the dedicated U6 core buck and the camera supply on U4 channel 2. Treat the RV1103B datasheet and other Pico variants as different designs. [Rockchip RV1103 rev. 1.5, §§2.1, 2.6 and Table 3-2][rock-ds] · [G1 pin worksheet](../../../../references/luckfox-pico/RV1103G1-pins.csv) · [Project migration notes](../../../../references/luckfox-pico/README.md)

Use these paths to find the relevant pins, then verify population and connectivity in the current files. FB1–FB3 on the bypass sheet are two-terminal links. The similarly named `FBx_SENSE` nets connect to U4’s divider midpoints. [Processor sheet](../../../../schematics/processor.kicad_sch) · [Processor supplies and straps](../../../../schematics/bypass.kicad_sch) · [Camera-side MIPI supply filter](../../../../schematics/camera.kicad_sch)

| Source or branch | U1 pin(s) | What to verify |
| --- | --- | --- |
| U6 → L4 → `VDD_0V9` | 6, 36, 39, 58, 73, 75 (DVDD), 74 (CPU), 44 (oscillator/PLL/PMU digital) | All three domains share a fixed voltage. Check the tightest operating window and the supported CPU clock/voltage operating points. |
| U4 LX3 → L3 → `VCC_DDR` | 34, 35, 40 | All three DDR2 VDDQ pins receive 1.8 V, with a local bypass and return path. |
| `VCC_DDR` → FB3 → `VCC_1V8` | 38, 47 directly. Branches via R2 to 17, FB1 to 23, FB2 to 66, R25 to 88 | The feed depends on FB3 being fitted at 0 Ω. Verify FB1/FB2 population, branch drop, and load-side decoupling. Pin 66 also supplies OTP and TSADC when Ethernet is unused. |
| U4 LX1 → L1 → `VCC_3V3` | 7, 20, 27, 43, 51, 71 directly. R20 to 59 | Pin 59 selects VCCIO6 through R20. The alternate 1.8 V strap R21 is DNP. Check the selected voltage against the attached devices. |
| `GND` | 41 (TVSS), 89 (exposed VSS pad) | Inspect pad attachment to the ground plane and the return from each supply bypass. |

## Check the margin at the load

- On the common core rail, Table 3-2 gives 0.85–0.95 V for logic and PMU, and 0.85–1.05 V for CPU. The nominal 0.899 V leaves about 49 mV to the lower limit **before** regulator error, divider tolerance, DC drop, ripple, and a load step. Compute the remaining allowance at the most distant loaded pin, including return-path drop. Use the published limits for each domain and flag entries marked TBD when they affect a conclusion. [Rockchip Table 3-2][rock-ds]
- Rockchip permits a fixed shared CPU/logic supply with a limited maximum CPU frequency. Its guide gives 0.4 A CPU and up to 1.6 A logic/NPU peaks as design inputs. State which loads can coincide and verify the selected firmware operating points if available. For logic decoupling the guide calls for a local 100 nF per supply pin and two 10 µF capacitors distributed near the entry and far side of the processor. Trace each pin to a capacitor **and its ground return**. Inspect rail necks, vias, plane voids and shared returns. [Rockchip hardware guide §2.2.3, Figs. 2-7–2-12][rock-pdn]
- If a load step is known, `Ztarget = remaining transient voltage allowance / ΔI` gives a PDN screening target for the applicable frequency range. Use fitted capacitance at bias and mounting inductance. Where the layout, stackup, or load profile is missing, identify the unknown. A discriminating bench check compares regulator COUT against a U1 bypass using a short ground connection during the same CPU/NPU or camera workload transition. [TI SPRAC76H, §§4–5, PDN analysis method](https://www.ti.com/lit/an/sprac76h/sprac76h.pdf) · [Project capacitor data](../../../../bom/capacitor-audit.md)

## Check the rail waveforms required at startup

Rockchip’s G1 diagram orders `VDD_0V9` first, `VCC_1V8` and `VCC_DDR` together, then `VCC_3V3`. The inter-group intervals T0 and T1 each exceed 1 ms and rail rise time exceeds 100 µs. Fig. 2-5 shows RESET 10 ms after the 3.3 V group (T2). The G1 package implements NPOR internally from the PMU supply. The guide allows simultaneous power-off. [Rockchip §§2.1.2 and 2.2.1–2.2.2, Fig. 2-5][rock-start]

Trace U6 PG pin 8 (`CORE_PG`, open drain, R45 pull-up), through R33/C55 to U4 EN3 pin 18. Then trace `VCC_DDR` through R41/C60 to U4 EN1 pin 9. `VCC_3V3` enables U4 EN2 pin 8 via R32 (C54 is normally DNP) and U7 pin 3 directly. Derive earliest and latest plausible starts from PG validity, pull-up supply, EN thresholds, RC tolerances, and capacitor bias. Use actual output ramps to assess T0/T1. A nominal RC constant or enable edge alone cannot establish rail timing. For rapid reconnect, account for residual charge on rails and timing capacitors. Compare cold-start and short-off-time captures at load-side bypass pads. [Core and PG sheet](../../../../schematics/core-camera-power.kicad_sch) · [U4 enable networks](../../../../schematics/pmic.kicad_sch) · [TI §§7.5, 8.3.2–8.3.3](https://www.ti.com/lit/ds/symlink/tps62823.pdf#page=8)

[rock-ds]: ../../../../references/luckfox-pico/Docs/datasheets/Rockchip_RV1103_Datasheet_V1.5-20251212.pdf#page=21
[rock-pdn]: ../../../../references/luckfox-pico/Hardware/Rockchip-RV1103G-RV1106G-hardware-design-guide-CN.pdf#page=21
[rock-start]: ../../../../references/luckfox-pico/Hardware/Rockchip-RV1103G-RV1106G-hardware-design-guide-CN.pdf#page=20
