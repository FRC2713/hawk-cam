# Connector ESD protection

D1 and D2 protect J1. LCSC reported the quantities below on 2026-11-26. EasyEDA supplies a symbol and footprint for each listed C-number.

| Use | Manufacturer and MPN | LCSC | Stock | Qty per board |
|---|---|---|---:|---:|
| J1 USB data and CC | Texas Instruments TPD4E05U06DQAR, USON-10 | [C138714](https://www.lcsc.com/product-detail/C138714.html) | 19,990 | 1 |
| J1 5 V VBUS | STMicroelectronics ESDA7P120-1U1M, QFN-2L 1.6 × 1.0 mm | [C2969802](https://www.lcsc.com/product-detail/C2969802.html) | 4,100 | 1 |

**J1.** D1 pads 1, 2, 4 and 5 connect to D+, D−, CC1 and CC2, respectively. Keep R27 and R29 as separate 5.1 kΩ pulldowns. D2 pin 1 (cathode) connects to connector VBUS upstream of U5, and pin 2 (anode) connects to ground. Its 5.5 V standoff suits this 5 V sink. ST rates it at ±30 kV contact/air and reports a typical 7.7 V at 30 ns after a +8 kV contact discharge. Its typical 800 pF capacitance belongs on the power line. [ST datasheet, table 4 and figure 8](https://www.st.com/resource/en/datasheet/esda7p120-1u1m.pdf)

D1 has four independent ground-referenced channels with a 5.5 V standoff and 0.5 pF typical capacitance. TI rates the array for ±12 kV contact and ±15 kV air discharge and gives a 10 V clamp at 1 A TLP. Rockchip recommends sub-1 pF protection on the USB data lines. [TI datasheet](https://www.ti.com/lit/ds/symlink/tpd4e05u06.pdf) · [Rockchip hardware guide, §3.3.1](../luckfox-pico/Hardware/Rockchip-RV1103G-RV1106G-hardware-design-guide-CN.pdf)

**Routing.** Put D1 next to J1, route the traces to its protected pads first and keep the ground return short. On D1, pads 1, 2, 4 and 5 are the protected inputs. Ground both 3 and 8. Pads 6, 7, 9 and 10 have no internal connection. Any straight-through signal path across opposite pads needs continuous PCB copper. [TI layout examples, §7.4](https://www.ti.com/lit/ds/symlink/tpd4e05u06.pdf)

**Other interfaces.** For an enclosed H1 camera connection, internal bare debug pads and a recovery switch behind an insulating actuator, prioritize J1. If H1 becomes field-accessible, budget low-capacitance protection for the six CSI conductors and protection for the clock, control pins and exposed supply rails. If a debug pad or the recovery signal is user-accessible, protect the exposed pins at the enclosure entry according to their working voltages.
