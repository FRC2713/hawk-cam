# Buck regulators

## Follow the copper

1. Overlay the high-side and low-side conduction paths. Their difference is the **input switching loop**. Trace its two PCB connections from the local ceramic’s positive pad to VIN and from the channel’s power ground back to the negative pad. Check both for detours, necks, and remote ground vias. A nearby capacitor body can still have a long return. [Analog Devices AN-136, Figs. 2–3](https://www.analog.com/en/resources/app-notes/an-136.html)
2. Follow SW/LX to the inductor’s switching pad. Look for a short connection wide enough for peak current, with limited exposed switching copper. Follow the **other** inductor pad through the local output capacitors and their return to the regulator. Identify overlaps with FB, clocks, or analog supplies on adjacent layers and check for an intervening continuous ground plane. Cite the actual interaction before assigning severity. [AN-136, power stage and small-signal layout](https://www.analog.com/en/resources/app-notes/an-136.html)
3. Trace the **feedback** in three pieces. Follow the quiet post-inductor output capacitor pad to the upper resistor, the high-impedance divider midpoint to the FB pin, and the lower resistor to the regulator’s quiet ground reference. Look for a separate voltage pickup, a short midpoint trace, and shared copper that could inject switching or load-return voltage. Check the feed-forward capacitor across the upper resistor and the divider’s location relative to every nearby LX/SW node. Use the part’s specified sense point if it supports remote sensing. [TI TPS6282x, §11 and Fig. 52](https://www.ti.com/lit/ds/symlink/tps62823.pdf#page=21) · [Everanalog EA3036C v1.4, pp. 13–14][ea-app]

## U4 · Everanalog EA3036CQBR

The three channels share `VSYS_5V` and have separate switching pins, input current returns and feedback dividers. All pin numbers below are on U4. The upper/lower resistors and regulated nets come from the [PMIC sheet](../../../../schematics/pmic.kicad_sch). [Everanalog pin descriptions, p. 2][ea-pins]

| Output after inductor | VIN / power GND pins | LX pin → inductor | FB pin / net | Upper / lower / feed-forward |
| --- | --- | --- | --- | --- |
| `VCC_3V3`, 3.251 V nominal | 10 / 12, 13 | 11 → L1 | 14 / `FB1_SENSE` | R30 / R31 / C41 |
| `CAM_VCORE_1V15`, 1.146 V nominal | 7 / 4, 5 | 6 → L2 | 3 / `FB2_SENSE` | R34 / R35 / C56 |
| `VCC_DDR`, 1.800 V nominal | 19 / 1 | 20 → L3 | 2 / `FB3_SENSE` | R36 / R38 / C62 |

Find which of C45/C48/C51 actually bypasses each VIN/GND pair on the PCB. The shared net cannot establish that assignment. Check VCC pin 16 for its own nearby bypass, AGND pins 15/17 for a direct via path to inner ground, and exposed pad 21 for grounded copper and heat-spreading vias. Everanalog recommends local 10 µF input ceramics per channel and illustrates individual capacitor ground connections. Judge alternatives by their current paths and capacitance at bias. [Everanalog pp. 2, 7 and 14][ea-layout] · [Project capacitor audit](../../../../bom/capacitor-audit.md)

Recalculate the fitted setpoints with `Vout = Vref × (1 + Rupper/Rlower)`. Bound the divider using resistor tolerances and the applicable Vref range. Check simultaneous loads against the 1 A continuous rating per channel and the datasheet’s combined output-power condition below 6 W. Compute die heating from conversion losses. [Everanalog pp. 1, 5, 13–14][ea-app]

## U6 · TI TPS62823DLCR

Trace C72 between VIN pin 7 and PGND pin 5, SW pin 6 through L4 to `VDD_0V9`, and C73/C74 back to power ground. The R43/R44 midpoint and C75 reach FB pin 2 on sheet-local `CORE_FB`. R44 references ground. TI places the divider by FB and AGND pin 3. AGND is internally tied to PGND and TI permits the pin to float. Assess the actual quiet return using Fig. 52 and the EVM copper. [Core regulator sheet](../../../../schematics/core-camera-power.kicad_sch) · [TI §§6, 11, Fig. 52][ti-layout] · [EVM Figs. 4–8](https://www.ti.com/lit/ug/slvuba0/slvuba0.pdf#page=5)

R43/R44 at 49.9 kΩ / 100 kΩ set about 0.899 V. TI recommends a lower resistor ≤120 kΩ and 120 pF across the upper resistor when the lower one is 100 kΩ. For the 470 nH L4 and output bank, check the **nominal** L/C pair in Table 3 and the separate **effective** capacitance limits of 3 µF at VIN and 5 µF at VOUT. Account for the load-end bank when assessing the total filter, and for interconnect inductance when deciding which caps can supply the switching loop. [TI §§9.2.2.2–9.2.2.7, Table 3](https://www.ti.com/lit/ds/symlink/tps62823.pdf#page=11) · [Capacitance at project rail voltages](../../../../bom/capacitor-audit.md)

For either buck, screen `Ipeak ≈ Iload + ΔIL/2` in continuous conduction at high VIN, low effective L, and the applicable switching frequency. Compare peak against the converter’s minimum current limit. For U4’s DFE252012P-1R5M inductors, Murata’s allowable current uses the earlier of 30% inductance loss or 40 °C temperature rise. For U6’s XFL4015-471MEC, Coilcraft lists separate inductance-drop and temperature-rise currents. Compare at a stated criterion and use RMS current and DCR for heating. [Murata DFE252012P, rating footnotes](https://www.murata.com/~/media/webrenewal/products/inductor/chip/tokoproducts/wirewoundmetalalloychiptype/m_dfe252012p.ashx) · [Coilcraft XFL4015, Isat and Irms](https://www.coilcraft.com/en-us/products/power/shielded-inductors/molded-inductor/xfl/xfl4015/)

[ea-pins]: https://storage.googleapis.com/graviton-electric-symbols/document_assets/lcsc/2005300208_Everanalog-IC-design-EA3036CQBR_C570857.pdf#page=2
[ea-app]: https://storage.googleapis.com/graviton-electric-symbols/document_assets/lcsc/2005300208_Everanalog-IC-design-EA3036CQBR_C570857.pdf#page=13
[ea-layout]: https://storage.googleapis.com/graviton-electric-symbols/document_assets/lcsc/2005300208_Everanalog-IC-design-EA3036CQBR_C570857.pdf#page=14
[ti-layout]: https://www.ti.com/lit/ds/symlink/tps62823.pdf#page=22
