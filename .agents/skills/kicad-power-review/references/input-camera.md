# Input switch and camera rails

## USB-A harness to `VSYS_5V`

Follow J1-1 VBUS to C66 and U5 TPS259470ARPWR IN pin 5. OUT pin 6 feeds the downstream bank, all U4 supply inputs and U8 VIN pins 6/13/16. Include cable and switch drop at the combined load. Measure the J1 current before USB configuration and at camera enable against the host allocation. [USB input sheet](../../../../schematics/usb-input.kicad_sch) · [Project USB power assumptions](../../../../references/luckfox-pico/README.md#usb-input-power)

C67 (4.7 nF) runs from DVDT to ground and gives a typical 0.426 V/ms cold-start slope. R42/R50/C68 bias and delay EN/UVLO. With R59 DNP, R47/R48 set 5.688 V nominal overvoltage trip and 5.167 V reconnect. The prototype accepts exposure above U4’s 5.5 V operating limit before cutoff. R49 sets 0.654 A nominal current limit. Check cold plug and rapid reconnect separately from overvoltage recovery, when U5 charges the load in current limit. [TI TPS25947, §§7.3.3 and 7.3.5](https://www.ti.com/lit/ds/symlink/tps25947.pdf) · [Capacitor audit and bias curves](../../../../bom/capacitor-audit.md)

## Camera analog, core, and I/O supplies

U8 TPS65000RTER supplies the entire module. CAM_EN from U1-54 drives U8 pins 1/2/8. Trace LDO1 pin 12 to H1-1 (VANA), the buck at pin 5 through L5 to H1-29 (VCORE), and LDO2 pin 15 to H1-3 (VDDIO). The I²C pull-ups use switched VDDIO. Check VANA at the module against 2.70–2.90 V, including regulator accuracy at the actual load and connector drop. Observe input current and the three rail waveforms through camera enable and streaming. [Camera regulators](../../../../schematics/core-camera-power.kicad_sch) · [TI TPS65000](https://www.ti.com/lit/ds/symlink/tps65000.pdf)

Check C69 at H1-1, C70 at H1-29 and C71 at H1-3 for 10, 10 and 1 µF effective respectively, with short returns. Include the module’s 21 µF nominal core bank when checking U8’s response. Hold RESETN low while supplies and EXTCLK start. Verify H1-28 releases after the rails and clock settle, and returns low before clock-off during shutdown. [Carrier camera sheet](../../../../schematics/camera.kicad_sch) · [ST module drawing, Fig. 1 note 2](../../../../references/cam-5943-081clr/CAM-5943-081CLR-schematic.pdf#page=1) · [VD5943, Table 7 and §4.2](../../../../references/cam-5943-081clr/VD5943-datasheet.pdf#page=18)
