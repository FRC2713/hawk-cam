# Buck regulators

## Follow the copper

1. Overlay the high-side and low-side conduction paths. Their difference is the **input switching loop**. Trace its two PCB connections from the local ceramic’s positive pad to VIN and from the channel’s power ground back to the negative pad. Check both for detours, necks, and remote ground vias. A nearby capacitor body can still have a long return. [Analog Devices AN-136, Figs. 2–3](https://www.analog.com/en/resources/app-notes/an-136.html)
2. Follow SW/LX to the inductor’s switching pad. Look for a short connection wide enough for peak current, with limited exposed switching copper. Follow the **other** inductor pad through the local output capacitors and their return to the regulator. Identify overlaps with FB, clocks, or analog supplies on adjacent layers and check for an intervening continuous ground plane. Cite the actual interaction before assigning severity. [AN-136, power stage and small-signal layout](https://www.analog.com/en/resources/app-notes/an-136.html)
3. Trace the **feedback** in three pieces. Follow the quiet post-inductor output capacitor pad to the upper resistor, the high-impedance divider midpoint to the FB pin, and the lower resistor to the regulator’s quiet ground reference. Look for a separate voltage pickup, a short midpoint trace, and shared copper that could inject switching or load-return voltage. Check the feed-forward capacitor across the upper resistor and the divider’s location relative to every nearby LX/SW node. [TI TPS65000, layout section](https://www.ti.com/lit/ds/symlink/tps65000.pdf) · [Everanalog EA3036C v1.4, pp. 13–14][ea-app]

## U4 · Everanalog EA3036CQBR

The three channels share `VSYS_5V` and have separate switching pins, input current returns and feedback dividers. All pin numbers below are on U4. The upper/lower resistors and regulated nets come from the [PMIC sheet](../../../../schematics/pmic.kicad_sch). [Everanalog pin descriptions, p. 2][ea-pins]

| Output after inductor | VIN / power GND pins | LX pin → inductor | FB pin / net | Upper / lower / feed-forward |
| --- | --- | --- | --- | --- |
| `VCC_3V3`, 3.251 V nominal | 10 / 12, 13 | 11 → L1 | 14 / `FB1_SENSE` | R30 / R31 / C41 |
| `VDD_0V9`, 0.8994 V nominal | 7 / 4, 5 | 6 → L2 | 3 / `FB2_SENSE` | R34 / R35 / C56 |
| `VCC_DDR`, 1.800 V nominal | 19 / 1 | 20 → L3 | 2 / `FB3_SENSE` | R36 / R38 / C62 |

Find which of C45/C48/C51 actually bypasses each VIN/GND pair on the PCB. The shared net cannot establish that assignment. Check VCC pin 16 for its own nearby bypass, AGND pins 15/17 for a direct via path to inner ground, and exposed pad 21 for grounded copper and heat-spreading vias. Everanalog recommends local 10 µF input ceramics per channel and illustrates individual capacitor ground connections. Judge alternatives by their current paths and capacitance at bias. [Everanalog pp. 2, 7 and 14][ea-layout] · [Project capacitor audit](../../../../bom/capacitor-audit.md)

Recalculate the fitted setpoints with `Vout = Vref × (1 + Rupper/Rlower)`. Bound the divider using resistor tolerances and the applicable Vref range. Check simultaneous loads against the 1 A continuous rating per channel and the datasheet’s combined output-power condition below 6 W. Compute die heating from conversion losses. [Everanalog pp. 1, 5, 13–14][ea-app]

## U8 · TI TPS65000RTER

Trace C72 from VINDCDC pin 6 to PGND pin 4. Follow SW pin 5 through L5 to C70 and H1-29 on `CAM_VCORE_1V15`. Sense the quiet output at R51-1. R51/R52 and C80 reach FB_DCDC pin 9 on `FB_CORE`. Check AGND pin 10, PGND and exposed pad 17 against the ground plane. Fit U8, L5 and C70 close together near H1 to keep the regulator loop short and supply the connector locally. [Camera regulator sheet](../../../../schematics/core-camera-power.kicad_sch) · [TI TPS65000, pin functions and layout](https://www.ti.com/lit/ds/symlink/tps65000.pdf)

R51/R52 at 91 kΩ / 100 kΩ set 1.146 V nominal. L5 is 2.2 µH and C70 is 22 µF. The mated ST module adds 21 µF nominal. TI gives a 10–22 µF recommended buck output range. Include flex impedance and DC bias when assessing the load the regulator sees. Scope startup and load steps with the actual module at H1. [TI §§8.3 and 10.2.1.2.1](https://www.ti.com/lit/ds/symlink/tps65000.pdf#page=5) · [Capacitance at project rail voltages](../../../../bom/capacitor-audit.md)

For either buck, screen `Ipeak ≈ Iload + ΔIL/2` in continuous conduction at high VIN, low effective L, and the applicable switching frequency. Compare with the converter’s minimum current limit and the fitted inductor’s inductance-loss and temperature-rise ratings. Use RMS current and DCR for heating. L1–L3 use the Murata DFE252012P-1R5M and L5 uses the DFE322520F-2R2M. [L1–L3 drawing](https://datasheet.lcsc.com/datasheet/pdf/f000b5313295e6b828c059ad93815fba.pdf) · [L5 drawing](https://datasheet.lcsc.com/datasheet/pdf/443eaffd9f2351d22c5933e20a4ea65e.pdf)

[ea-pins]: https://storage.googleapis.com/graviton-electric-symbols/document_assets/lcsc/2005300208_Everanalog-IC-design-EA3036CQBR_C570857.pdf#page=2
[ea-app]: https://storage.googleapis.com/graviton-electric-symbols/document_assets/lcsc/2005300208_Everanalog-IC-design-EA3036CQBR_C570857.pdf#page=13
[ea-layout]: https://storage.googleapis.com/graviton-electric-symbols/document_assets/lcsc/2005300208_Everanalog-IC-design-EA3036CQBR_C570857.pdf#page=14
