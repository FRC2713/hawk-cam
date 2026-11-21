# rvcam RV1103G1 schematic migration

Use the **Luckfox Pico Mini schematic** as the electrical reference for the first prototype. The scope is schematic capture. Board outline, component placement and copper routing are rvcam design decisions. The original full-size Pico is available for physical comparison. The existing rvcam BG2 design is recorded at commit `134602f`. [Mini schematic](Hardware/Schematic/Luckfox-Pico-Mini.pdf)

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

## Physical check on the full-size Pico

**Pending observation:** Is **FB3** fitted or are its two pads bare? With the component side up and USB-C at the top, find the large U1 processor below the microSD area. FB3 is in the row immediately above U1 near its upper-right corner, between FB1 on the left and C44 on the right. Record the observation as evidence for the full-size Pico. The Mini has its own assembly options. [Enlarged U1 placement detail](Hardware/Pico-U1-placement-detail.png) · [Full placement drawing, page 1](Hardware/Pico-placement.pdf)

## Other references

The [original Pico schematic](Hardware/Schematic/Luckfox-Pico.pdf), original Pico mechanical drawings and base Pico SDK profile are comparison materials. For firmware bring-up select the Mini A or B configuration that matches the chosen boot medium and populated flash. Compare UART boot, SD, USB recovery, CSI capture and 5 V input power under the target camera workload. A 2 W budget corresponds to 400 mA at 5.0 V. The [source manifest](sources.json) records the downloaded references and revisions.
