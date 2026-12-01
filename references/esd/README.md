# Connector ESD protection

D1 and D2 protect J1. Stock figures are dated separately for each LCSC part. EasyEDA supplies a symbol and footprint for each listed C-number.

| Use | Manufacturer and MPN | LCSC | Stock (date) | Qty per board |
|---|---|---|---:|---:|
| J1 USB data | Texas Instruments TPD4E05U06DQAR, USON-10 | [C138714](https://www.lcsc.com/product-detail/C138714.html) | 19,990 (2026-11-26) | 1 |
| J1 5 V VBUS | Littelfuse SMF6.5A, SOD-123FL | [C720056](https://www.lcsc.com/product-detail/C720056.html) | 3,000 (2026-11-29) | 1 |

**J1.** D1-1 protects J1-3 (D+) and D1-2 protects J1-2 (D−). Leave spare channels 4 and 5 open. D2-1 (cathode) connects to VBUS upstream of U5, and D2-2 (anode) connects to ground. The SMF6.5A has a 6.5 V standoff and an 11.2 V maximum clamp at its rated pulse current. At that clamp voltage, R42/R50 put about 3.78 V on U5 EN/UVLO. J1-4 is the harness ground return. The J1 solder anchors are isolated. [Littelfuse SMF electrical ratings](https://www.littelfuse.com/assetdocs/tvs-diodes-smf-datasheet?assetguid=7eb8a5b6-bdd0-4561-8f19-0c3cc6f9b2af) · [USB input sheet](../../schematics/usb-input.kicad_sch)

D1 has four independent ground-referenced channels with a 5.5 V standoff and 0.5 pF typical capacitance. TI rates the array for ±12 kV contact and ±15 kV air discharge and gives a 10 V clamp at 1 A TLP. Rockchip recommends sub-1 pF protection on the USB data lines. [TI datasheet](https://www.ti.com/lit/ds/symlink/tpd4e05u06.pdf) · [Rockchip hardware guide, §3.3.1](../luckfox-pico/Hardware/Rockchip-RV1103G-RV1106G-hardware-design-guide-CN.pdf)

**Routing.** Put D1 next to J1, route the connector pair to its protected pads first and keep the ground return short. Continue to the matched 2.2 Ω resistors R62 (D+) and R63 (D−) near U1, then to U1-19 and U1-18 respectively. The 0201 footprints also accept 0 Ω links for harness eye testing. On D1, pads 1, 2, 4 and 5 are the protected inputs. Give pads 3 and 8 separate ground vias in their marked footprint areas and connect each via to both inner GND planes. Leave pads 6, 7, 9 and 10 open. Route each USB conductor through its protected pad on the way to its damping resistor. The endpoint rule in KiCad requires zero stub length to D1. [Routing checks](../jlcpcb/README.md#power-and-return-paths) · [Rockchip hardware guide, Table 2-10](../luckfox-pico/Hardware/Rockchip-RV1103G-RV1106G-hardware-design-guide-CN.pdf#page=28) · [TI layout examples, §7.4](https://www.ti.com/lit/ds/symlink/tpd4e05u06.pdf)

**Other interfaces.** For an enclosed H1 camera connection, the internal J2 debug header and a recovery switch behind an insulating actuator, prioritize J1. If H1 becomes field-accessible, budget low-capacitance protection for the six CSI conductors and protection for the clock, control pins and exposed supply rails. If a debug contact or the recovery signal is user-accessible, protect the exposed pins at the enclosure entry according to their working voltages.
