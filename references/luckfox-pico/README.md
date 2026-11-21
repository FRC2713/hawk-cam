# rvcam RV1103G1 schematic migration

Use the **Luckfox Pico Mini schematic** as the electrical reference for the first prototype. The scope is schematic capture. Board outline, component placement and copper routing are rvcam design decisions. The available comparison board is a Luckfox Pico Plus. The existing rvcam BG2 design is recorded at commit `134602f`. [Mini schematic](Hardware/Schematic/Luckfox-Pico-Mini.pdf)

## Part selection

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

## Physical check on the Pico Plus

**FB3 is populated on the inspected Pico Plus.** The board owner visually confirmed a component between FB1 and C44, above the upper-right corner of U1. Its value and the Mini assembly population remain unverified. [Enlarged U1 placement detail](Hardware/Pico-Plus-FB3.png) · [Full placement drawing, page 1](Hardware/Pico-Plus-placement.pdf)

## Other references

### Captured prototype

rvcam fits U2 for Mini B. Mini A omits U2 and boots from TF1. R21 and C54 are DNP. R20 selects 3.3 V for VCCIO6. FB3 is fitted at 0 Ω on rvcam. The Mini drawing's net index shows no alternate onboard feed to VCC_1V8. H2 pin 22 is an output through R12 (10 Ω).

| Fitted path from U4 | U1 pins |
|---|---|
| LX1 → L1, 3.251 V nominal | 7, 20, 27, 43, 51, 71 |
| LX1 → L1 → R20 | 59 |
| LX2 → L2, 0.882 V nominal | 6, 36, 39, 44, 58, 73, 74, 75 |
| LX3 → L3, 1.800 V nominal | 34, 35, 40 |
| LX3 → L3 → FB3 | 38, 47 |
| LX3 → L3 → FB3 → R2 | 17 |
| LX3 → L3 → FB3 → FB1 | 23 |
| LX3 → L3 → FB3 → FB2 | 66 |
| LX3 → L3 → FB3 → R25 | 88 |

U1 pins 41 and 89 connect to ground. The KiCad export matches the Mini drawing across 118 electrical components and 419 contact assignments after connector and package mappings. ERC went from 59 errors and 18 warnings to zero errors and zero warnings.

J1 uses GCT USB4105-GF-A, C3020560. LCSC reported 8,794 in stock on 2026-11-21. The assigned KiCad footprint is the GCT USB4105-xx-A top-mount pattern. Both plug orientations share D+ and D−. Each CC has a 5.1 kΩ pulldown. The four VBUS contacts feed the input. The four ground contacts and shell are grounded. Both SBU contacts are open. [GCT drawing](https://datasheet.lcsc.com/datasheet/pdf/76718c6dacc0a6125953c12b5ebc82df.pdf?productCode=C3020560) · [LCSC listing](https://www.lcsc.com/product-detail/C3020560.html)

TF1 pins 1–8 carry DAT2, DAT3, CMD, 3.3 V, CLK, GND, DAT0 and DAT1. Detect pin 9 reaches U1 pin 8 through R9 (100 Ω). Shell pads 10–13 are grounded. The HRO drawing omits the switch truth table. Continuity from pad 9 to the shell with the card removed and inserted remains a hardware check. [HRO TF-01A drawing](https://datasheet.lcsc.com/datasheet/pdf/7650eac21a54674b08ad4ba21e17fceb.pdf?productCode=C91145)

H1 is a 20-contact camera header with its mounting contact grounded and its footprint deferred by request. H2 represents the Mini expansion contacts. H2 and recovery switch Key1 also have no assigned mechanical footprint.

The [original Pico schematic](Hardware/Schematic/Luckfox-Pico.pdf), original Pico mechanical drawings and base Pico SDK profile are comparison materials. For firmware bring-up select the Mini A or B configuration that matches the chosen boot medium and populated flash. Compare UART boot, SD, USB recovery, CSI capture and 5 V input power under the target camera workload. A 2 W budget corresponds to 400 mA at 5.0 V. The [source manifest](sources.json) records the downloaded references and revisions.
