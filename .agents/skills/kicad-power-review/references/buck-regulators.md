# Buck regulators

## Follow the copper

1. Overlay the high-side and low-side conduction paths. Their difference is the **input switching loop**. Trace its two PCB connections from the local ceramic’s positive pad to VIN and from the channel’s power ground back to the negative pad. Check both for detours, necks, and remote ground vias. A nearby capacitor body can still have a long return. [Analog Devices AN-136, Figs. 2–3](https://www.analog.com/en/resources/app-notes/an-136.html)
2. Follow SW/LX to the inductor’s switching pad. Look for a short connection wide enough for peak current, with limited exposed switching copper. Follow the **other** inductor pad through the local output capacitors and their return to the regulator. Identify overlaps with FB, clocks, or analog supplies on adjacent layers and check for an intervening continuous ground plane. Cite the actual interaction before assigning severity. [AN-136, power stage and small-signal layout](https://www.analog.com/en/resources/app-notes/an-136.html)
3. Follow the output capacitor positive pad to VOS (pin 3) and to the upper feedback resistor. Keep the FB/VSET midpoint (pin 9) and the lower resistor’s ground return away from SW. The TPS62903 includes a feed-forward capacitor between VOS and FB. The external 1 nF capacitors at pin 8 program soft start. [TI pin functions, feedback and layout](https://www.ti.com/lit/ds/symlink/tps62903.pdf)

## TPS62903RPJR processor and camera rails

Each converter takes `VSYS_5V` at VIN-6 and returns to GND-4. Trace each input ceramic directly across that pin pair. Follow SW-2 through its inductor to the local output bank, then check the VOS and divider pickup at that bank. [Processor regulators](../../../../schematics/pmic.kicad_sch) · [Camera regulators](../../../../schematics/core-camera-power.kicad_sch)

| Buck and output | Input bypass | Inductor | Upper / lower feedback | Output capacitors | Soft start |
|---|---|---|---|---|---|
| U3 · `VDD_0V9`, 0.8994 V | C48 | L2, 2.2 µH | R34/R35, 49.9/100 kΩ | C58, C59 | C56 |
| U4 · `VCC_DDR`, 1.776 V | C51 | L3, 1.5 µH | R36/R38, 100/51 kΩ | C61, C65, C44 | C62 |
| U6 · `VCC_3V3`, 3.150 V | C45 | L1, 1.5 µH | R30/R31, 51/12 kΩ | C63, C46, C47, C64 | C41 |
| U8 · `CAM_VCORE_1V15`, 1.146 V | C72 | L5, 1.5 µH | R51/R52, 91/100 kΩ | C70 at H1 | C80 |

R40 (13.7 kΩ, ±1%) at U3-7 selects 1 MHz forced PWM with active output discharge. U4, U6 and U8 ground MODE/S-CONF for the 2.5 MHz setting with automatic power-save operation. Recalculate setpoints with `Vout = 0.6 V × (1 + Rupper/Rlower)`. Include divider tolerances, feedback regulation and FB leakage in the output margin. [TI Table 7-1 and §§6.5, 8.2.2.2](https://www.ti.com/lit/ds/symlink/tps62903.pdf)

U4’s C61/C65/C44 bank provides about 20.1 µF typical at 1.776 V, including 12.39 µF from C65. TI specifies at least 10 µF effective at 2.5 MHz. U3’s two local capacitors provide about 18.2 µF typical at 0.8994 V. Check load steps at U3 and U1 after routing the distributed processor bypass bank. For U8, locate L5, C70 and H1-29 together to keep the output and ground path short. The host’s 22 µF and the module’s 21 µF give 43 µF nominal. Check the effective bank and flex response at startup and during a load step. [TI §6.3 and Table 8-3](https://www.ti.com/lit/ds/symlink/tps62903.pdf#page=18) · [Capacitance at bias](../../../../bom/capacitor-audit.md)

For each buck, screen `Ipeak ≈ Iload + ΔIL/2` in continuous conduction at high VIN, low effective inductance and the selected frequency. Compare the peak with the converter’s minimum current limit and the fitted inductor’s saturation and temperature-rise ratings. L1/L3/L5 use Murata DFE252012P-1R5M. L2 uses DFE322520F-2R2M. [1.5 µH inductor](https://datasheet.lcsc.com/datasheet/pdf/f000b5313295e6b828c059ad93815fba.pdf) · [2.2 µH inductor](https://datasheet.lcsc.com/datasheet/pdf/443eaffd9f2351d22c5933e20a4ea65e.pdf)
