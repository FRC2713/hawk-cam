# Input switch and camera rails

## USB-A harness to `VSYS_5V`

Follow J1-1 VBUS to C66 and U5 TPS259470ARPWR IN pin 5. OUT pin 6 feeds the downstream bank and VIN-6 on U3, U4, U6 and U8. Include cable and switch drop at the combined load. Measure the J1 current before USB configuration and at camera enable against the host allocation. [USB input sheet](../../../../schematics/usb-input.kicad_sch) · [Project USB power assumptions](../../../../references/luckfox-pico/README.md#usb-input-power)

C67 (4.7 nF) runs from DVDT to ground and gives a typical 0.426 V/ms cold-start slope. R42/R50/C68 bias and delay EN/UVLO. With R59 DNP, R47/R48 (4.42 kΩ / 1 kΩ) set 6.504 V nominal overvoltage trip (6.658 V maximum calculated) and 5.908 V nominal reconnect (5.807 V minimum). The TPS62903 bucks accept 3–17 V. D2 (SMF6.5A) clamps J1 VBUS upstream of U5 and the EN/UVLO divider. R49 sets 0.654 A nominal current limit. Check cold plug and rapid reconnect separately from overvoltage recovery, when U5 charges the load in current limit. [TI TPS25947, §§7.3.3 and 7.3.5](https://www.ti.com/lit/ds/symlink/tps25947.pdf) · [Capacitor audit and bias curves](../../../../bom/capacitor-audit.md)

## Camera analog, core, and I/O supplies

U1-54 drives CAM_EN to U7-3, U8-5 and U9-3. Follow U7 (TPS7A2028PDBVR) from its 3.15 V input to OUT-5 and H1-1 (2.80 V VANA). Follow U8 (TPS62903RPJR) SW-2 through L5 to H1-29 (1.146 V VCORE). Follow U9 (TPS22919DCKR) from `VCC_1V8` at pin 1 through OUT-6 to H1-3 (1.776 V before switch and trace drop). R53 connects QOD-5 to the switched output. The I²C pull-ups use that output. Verify VANA against 2.70–2.90 V at the module, including LDO headroom and connector drop. [Camera regulators](../../../../schematics/core-camera-power.kicad_sch) · [TI TPS7A20](https://www.ti.com/lit/ds/symlink/tps7a20.pdf) · [TI TPS22919](https://www.ti.com/lit/ds/symlink/tps22919.pdf)

Check C69 at H1-1, C70 at H1-29 and C71 at H1-3 for 10, 10 and 1 µF effective respectively, with short returns. Include the module’s 21 µF nominal core bank when checking U8’s response. Hold RESETN low while supplies and EXTCLK start. Verify H1-28 releases after the rails and clock settle, and returns low before clock-off during shutdown. [Carrier camera sheet](../../../../schematics/camera.kicad_sch) · [ST module drawing, Fig. 1 note 2](../../../../references/cam-5943-081clr/CAM-5943-081CLR-schematic.pdf#page=1) · [VD5943, Table 7 and §4.2](../../../../references/cam-5943-081clr/VD5943-datasheet.pdf#page=18)
