# rvcam capacitor audit

The USB-powered RV1103G1 schematic has two unpopulated capacitor positions, C39 and C54. The capacitances below are typical values interpolated from Samsung and Murata DC-bias curves at 25 °C using the DC voltage across each capacitor. The input stage is screened through 5.5 V, the upper operating voltage of U4. X5R parts are rated to +85 °C at the component. [Purchasing BOM and datasheets](lcsc-passives.csv) · [TI input switch](https://www.ti.com/lit/ds/symlink/tps25947.pdf) · [TI camera PMIC](https://www.ti.com/lit/ds/symlink/tps65000.pdf)

## Power and camera decisions

- **Converter inputs.** Place C45/C48/C51 at the U4 VIN pins and C72 at U8 VINDCDC. Each retains 10.20 µF typical at 5 V. C78/C79 each retain 2.62 µF at the two U8 LDO inputs. Keep these loops short. [TI §8.3](https://www.ti.com/lit/ds/symlink/tps65000.pdf)
- **USB input and eFuse ramp.** J1 sees C66 upstream of U5, 4.7 µF nominal and 2.62 µF at 5 V. With C39 unpopulated, the downstream `VSYS_5V` bank totals 106.9 µF nominal, 51.35 µF typical at 5 V and 46.65 µF typical at 5.5 V. C67 (4.7 nF) sets a typical cold-start ramp of 0.426 V/ms. At that slope the nominal bank draws about 46 mA near the start of the ramp. Measure total input current with the active system. [TI TPS25947, §7.3.5.1](https://www.ti.com/lit/ds/symlink/tps25947.pdf)
- **Camera buck qualification.** C70 at H1 is the only fitted carrier buck output capacitor. Place L5, U8, C70 and their return together. ST module C8/C17/C18 add 1 + 10 + 10 µF, bringing the connected total to 43 µF nominal. TI specifies 10–22 µF in §8.3. Bias reduces the actual value, but C70 alone retains 21.89 µF typical. The selected module and host bypass exceed the documented design range. Fit C70 for the prototype and scope startup, ripple and load-step ringing at H1 with the module attached. For production, obtain TI confirmation for the populated network or select a buck whose documented range covers it. [TI §8.3](https://www.ti.com/lit/ds/symlink/tps65000.pdf) · [ST Fig. 1](../references/cam-5943-081clr/CAM-5943-081CLR-schematic.pdf)
- **CAM-5943-081CLR.** At H1, C69 and C70 are 22 µF, 25 V, ±10%, 1206 (C12891). They retain 18.67 µF at 2.8 V and 21.89 µF at 1.146 V. C71 retains 3.81 µF at 1.8 V. ST calls for 10 µF effective on VANA, 10 µF on VCORE and 1 µF on VDDIO. At the rail maxima of 2.90, 1.26 and 1.90 V, applying the initial tolerance (−10% on C69/C70, −20% on C71), a −15% temperature allowance and a further −20% allowance for aging and other losses gives **11.3, 13.3 and 2.0 µF**, respectively. These are screening estimates from typical curves. The temperature class is specified at zero bias. Qualify minimum capacitance at the intended temperature and service life. Place these capacitors at H1 with short ground returns. [ST module schematic, note 2](../references/cam-5943-081clr/CAM-5943-081CLR-schematic.pdf) · [VD5943, tables 7 and 20](../references/cam-5943-081clr/VD5943-datasheet.pdf) · [C69/C70 curve](https://product.samsungsem.com/mlcc/CL31A226KAHNNN.do) · [C71 curve][samsung47]

## All capacitor positions

The schematic records voltage rating, initial tolerance and dielectric separately. Package sizes below are imperial. C0G parts have negligible DC-bias loss at these operating voltages.

| References | Rated value and LCSC part | Working bias and effective capacitance per part |
|---|---|---|
| C1, C42, C46, C47, C65, C71, C77, C81 | 4.7 µF, 16 V, ±20%, X5R, 0402 · C318563 | C42/C65/C71/C81 retain 3.81 µF at 1.8 V. C1 bypasses the internal codec reference on a 1.8 V domain, so 3.81 µF uses the upper bound on pin voltage. C46/C47 retain 2.70 µF at 3.251 V. C77 retains 3.03 µF at 2.8 V. [Samsung][samsung47] |
| C2, C3, C4, C11, C13, C24, C27, C28, C29, C32, C33, C35, C36, C37, C40, C43, C64 | 100 nF, 25 V, ±10%, X5R, 0201 · C76939 | C4/C11/C13/C24/C27/C28/C37/C43 retain 89.1 nF at 1.8 V. C2/C3/C29/C32/C33/C35/C36/C64 retain 72.3 nF at 3.251 V. C40 retains 53.4 nF at 5 V and 48.9 nF at 5.5 V. [Murata curve](https://ds.murata.co.jp/simserve/characteristics?ReqType=TechPDF&partnumber=GRM033R61E104KE14&techpdfname=technical_pdf_Capacitor01&lang=en) |
| C5, C8, C9, C12, C14–C16, C58, C59, C61 | 10 µF, 10 V, ±20%, X5R, 0402 · C3902158 | C5/C14–C16/C58/C59 each retain 9.08 µF at the 0.8994 V core setpoint. C8/C9/C12/C61 retain 6.86 µF at 1.8 V. [Samsung][samsung10] |
| C6, C10, C17, C18, C23, C44 | 1 µF, 16 V, ±20%, X5R, 0201 · C318540 | C6/C17/C18 retain 0.94 µF at 0.8994 V. C10/C23/C44 retain 0.77 µF at 1.8 V. All six use Samsung CL03A105MO3NRNC. [Samsung](https://product.samsungsem.com/mlcc/CL03A105MO3NRN.do) |
| C7, C19–C22, C55, C60, C68 | 100 nF, 16 V, ±10%, X5R, 0201 · C307380 | C7/C19–C22 retain 96.4 nF at 0.8994 V. C55/C60 charge toward VSYS_5V. R42 (10 kΩ) and R50 (5.1 kΩ) put 1.69 V across C68 at 5 V USB and 1.86 V at 5.5 V USB, giving 86.8 and 84.6 nF. Enable timing depends on capacitance through the rising threshold. [Samsung](https://product.samsungsem.com/mlcc/CL03A104KO3NNN.do) |
| C25, C26 | 18 pF, 50 V, ±5%, C0G, 0201 · C277474 | 24 MHz crystal load on the low-voltage oscillator, under 1.8 V in normal operation. Crystal load also includes pin and board stray capacitance. |
| C30, C34 | 1 nF, 50 V, ±5%, C0G, 0201 · C3870067 | SARADC_IN1 and recovery filter. Normal signals in the 1.8 V domain. |
| C31 | 1 µF, 25 V, ±10%, X5R, 0402 · C52923 | The NAND supply bypass retains 0.734 µF at 3.251 V. [Samsung](https://product.samsungsem.com/mlcc/CL05A105KA5NQN.do) |
| C38, C57, C66, C78, C79 | 4.7 µF, 35 V, ±10%, X5R, 0603 · C307467 | Each retains 2.62 µF at 5 V and 2.42 µF at 5.5 V. C38/C57 are downstream of U5. C66 is at the USB input. [Samsung](https://product.samsungsem.com/mlcc/CL10A475KL8NRN.do) |
| C41, C56, C62 | 220 pF, 50 V, ±5%, C0G, 0201 · C161418 | Across the upper U4 feedback resistors. DC differences are 2.65 V, 0.2994 V and 1.20 V respectively. |
| C45, C48, C51, C63, C72 | 22 µF, 25 V, ±20%, X5R, 0805 · C86816 | C45/C48/C51/C72 retain 10.20 µF each at 5 V. C63 retains 14.79 µF at 3.251 V. [Murata][murata22] |
| C67 | 4.7 nF, 50 V, ±5%, C0G, 0603 · C85980 | U5 DVDT to GND. TI calls for a capacitor rated for VIN + 5 V. [TPS25947, §6.3](https://www.ti.com/lit/ds/symlink/tps25947.pdf) · [Murata part](https://www.lcsc.com/product-detail/C85980.html) |
| C69, C70 | 22 µF, 25 V, ±10%, X5R, 1206 · C12891 | Host-side camera analog and core bypasses. See the operating-voltage values and screening estimates above. [Samsung](https://product.samsungsem.com/mlcc/CL31A226KAHNNN.do) |
| C80 | 180 pF, 50 V, ±1%, NP0, 0402 · C541470 | Across R51. The 91 kΩ / 100 kΩ divider gives 47.6 kΩ in parallel and an 8.58 µs RC product, within TI’s scaled 6.6–9.9 µs guidance. |
| C39 (DNP) | Optional 10 µF, 10 V, 0402 · C3902158 | Unpopulated supplemental reservoir on `VSYS_5V`. The input-bank total and order quantity exclude C39. The optional part would add 2.76 µF typical at 5 V. [Samsung][samsung10] |
| C54 (DNP) | Unspecified value, unpopulated 0201 · no ordering code | EN2 reaches VSYS_5V. Fitting a part here changes processor core startup timing and requires a new timing assessment. |

[ea3036]: https://storage.googleapis.com/graviton-electric-symbols/document_assets/lcsc/2005300208_Everanalog-IC-design-EA3036CQBR_C570857.pdf#page=13
[murata22]: https://e2e.ti.com/cfs-file/__key/communityserver-discussions-components-files/196/GRM21BR61E226ME44_5F00_EC_5F00_22uF_5F00_0805.pdf
[samsung47]: https://product.samsungsem.com/mlcc/CL05A475MO5NUN.do
[samsung10]: https://product.samsungsem.com/mlcc/CL05A106MP6NUN.do
