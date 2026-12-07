# hawk-cam Rev A — BetterSPICE Simulation Suite

All 7 circuits match the current Rev A schematic (`schematics/*.kicad_sch`) and DC-bias-derated MLCC capacitances (`bom/capacitor-audit.md`), and are built with **100% native BetterSPICE primitives** (`loadsw`, `ldo`, `reg`, `uvlo`, `softstart`, `not`, `vswitch`, `vcvs`, `vccs`, `diode`, `res`, `cap`, `ind`, `vpwl`, `vdc`, `idc`).

Using native parts ensures every circuit runs identically in BetterSPICE's live schematic view, `bspice tran` / `bspice ac`, and `bspice report --run-missing` (BetterSPICE's native engine treats external `subckt` parts as accurate-only and leaves their pins open in live view and HTML reports). All 7 files validate with **0 errors and 0 warnings** (`bspice validate simulations`), and all 43 report traces across the 7 HTML reports in `simulations/reports/` are verified active (0 flat traces).

## Native Component Models

| Ref(s) | Part | Native BetterSPICE implementation | Notes |
|---|---|---|---|
| `D2` | `SMF6.5A` | `diode:zener` (`bv=7.51075, ibv=1m, is=9.57e-13, n=1.24682, rs=0.12, cj0=590p`) | Exact 0.1%-fit parameters from BetterSPICE's `smf6r5a` diode model |
| `FB2` | `BLM03AX121SN1D` | Exact 9-element RLC equivalent network (`R1..R4`, `L1..L3`, `C1..C2`) | Direct schematic transcription of Murata's `BLM03AX121SN1.mod` |
| `U5` | `TPS259470ARPWR` | `loadsw:efuse` (`ron=28m, k_ilim=3337, t_rise=11.75m`) + `R42/R50/C68` EN delay + `R47/R48` + `uvlo` (`1.20/1.09 V`) fast OVLO disconnect + `R49=5.1 kΩ` (`0.654 A` ILIM) | Models cold-start `0.426 V/ms` ramp, `6.504 V / 5.908 V` OVLO trip/recovery, and ILIM |
| `U3, U4, U6, U8` | `TPS62903RPJR` | Sequencing/camera: `uvlo` (`1.00/0.90 V`) + switched `500 kΩ` disabled EN pulldown + `softstart` (`333 µs`) + `vcvs`/`vswitch`/Schottky + `L2/L3/L1/L5` + `U3` `40 Ω` active discharge + open-drain `PG` (`95%/90%`). PDN transient: `reg:buck` (`tau=20 µs`, `rout=12–15 mΩ`, `fsw=1/2.5 MHz`). | Matches Rev A setpoints (`0.8994 V`, `1.776 V`, `3.150 V`, `1.146 V`), `R33/R64/C55` and `R41/R65/C60` PG delays, and `U3`-only active discharge |
| `U7` | `TPS7A2028PDBVR` | `ldo:en_pg` (`vset=2.800 V, vdo=0.14 V, ilim=0.30 A`) + `120 Ω` active discharge | Driven from `VCC_3V3` (`3.15 V`), feeds `C77/C69` + H1 flex + ST module bank |
| `U9` | `TPS22919DCKR` | `loadsw:loadsw` (`ron=92 mΩ, t_rise=2.5 ms`) + `145 Ω` QOD active discharge (`R53=0 Ω`) | Driven from `VCC_1V8` (`1.776 V`) into `C71/C81` + module `4.9 µF` |
| `U10` (DNP) | `TPS3840DL35DBVR` | `uvlo` (`3.71/3.50 V`) + `C82=22 nF` (`13.7 ms` RC release timer + fast Schottky discharge) + open-drain `EN_CORE` clamp | Models optional brownout/OVLO restart holdoff |

## Simulation Index & Verified HTML Report Results

| Circuit | Report | Purpose | Key Verified Report Results |
|---|---|---|---|
| `pmic-sequencing.bsc` | `reports/pmic-sequencing.html` | Stock (`U10` DNP) `U5 → U3 → U4 → U6`: cold start, 5 ms brownout (`25..30 ms`), 7.5 V OVLO (`55..58 ms`) | **8/8 active traces.** Steady rails: `VDD_0V9 = 0.899 V`, `VCC_DDR = 1.776 V`, `VCC_3V3 = 3.150 V` (`~203 µs` 10–90% rise; `516 µs / 1.86 ms / 2.71 ms` fall). `VSYS_5V` clamped at `5.66 V` peak during 7.5 V OVLO. On 3 ms OVLO recovery (`t = 59.5 ms`), `VDD_0V9` restarts while `VCC_3V3` is still decaying (`~0.44 V`). |
| `pmic-sequencing-u10.bsc` | `reports/pmic-sequencing-u10.html` | Same sequence with optional `U10` (`TPS3840DL35`) + `C82` (`22 nF`) populated | **7/7 active traces.** `U10_CT` resets in `15.2 µs` on both brownout and OVLO and holds `EN_CORE = 0 V` for `~13.7 ms` after `VSYS_5V > 3.71 V`, guaranteeing `VCC_3V3` discharges fully to `0 V` before `U3` restarts. |
| `usb-input-hotplug.bsc` | `reports/usb-input-hotplug.html` | 5.5 V USB hot-plug (`0.25 Ω`, `1 µH`) into `D2` + `C66` (`2.62 µF`) + `U5` + 12 V surge (`18..21 ms`) | **5/5 active traces.** `SMF6.5A` clamps 12 V surge to `VBUS_max = 9.17 V` (`< 11.2 V` spec, `< 26 V` eFuse abs max); `EFUSE_EN_max = 2.90 V` (`< 6.5 V` abs max); `EFUSE_OV` hits `1.69 V` and trips `OV_OK` in `6.2 ns`; `VSYS_5V` soft-starts (`10.57 ms` rise to `5.47 V`), disconnects during surge, and recovers cleanly. |
| `camera-power-enable.bsc` | `reports/camera-power-enable.html` | Simultaneous `CAM_EN` turn-on (`1 ms`), 60 fps streaming (`5..10 ms`: `39.5 mA` VANA, `176 mA` VCORE), shutdown (`12 ms`) | **5/5 active traces.** `CAM_VANA_MOD = 2.801 V` (`275 µs` rise; `VCC_3V3` dips `36 mV` to `3.114 V`, well above LDO dropout), `CAM_VCORE_MOD = 1.181 V` max (`208 µs` rise), `CAM_VDDIO = 1.776 V` (`1.52 ms` soft-start rise, `1.53 ms` QOD fall). Firmware should wait `≥ 4–5 ms` after `CAM_EN` before releasing `RESETN`. |
| `soc-pdn-transient.bsc` | `reports/soc-pdn-transient.html` | `VDD_0V9` (`+1.0 A`, `+1.4 A` NPU burst) and `VCC_DDR` (`+0.4 A`) load-step droop with `20–25 mΩ` / `1.5 nH` PCB path | **4/4 active traces (tight margin on `VDD_0V9`).** `VDD_0V9 @ U1` dips from `896.7 mV` to **`854.2 mV`** (`42.5 mV` droop, `4.2 mV` above RV1103 `850 mV` floor; `U3 COUT` only dips `16.1 mV` to `884.6 mV`, showing PCB IR drop dominates). `VCC_DDR @ U1` dips `15.8 mV` (`1.775 → 1.759 V`). Keep `U3 → U1` copper `< 15 mΩ`. |
| `soc-pdn-impedance-ac.bsc` | `reports/soc-pdn-impedance-ac.html` | Simultaneous `VDD_0V9` & `VCC_DDR` AC PDN impedance `Z(f)` (`1 kHz–100 MHz`, dual `1 A/V` `vccs` from `V_AC_REF`) | **4/4 active Bode traces.** `VDD_0V9`: `28.3 mΩ` @ 100 kHz, **`3.9 mΩ` @ 1 MHz**, `7.8 mΩ` @ 10 MHz, `48.6 mΩ` @ 100 MHz (no HF anti-resonance spikes; LF `463 mΩ @ 13.6 kHz` is open-loop `L2/COUT`). `VCC_DDR`: `36.4 mΩ` @ 100 kHz, **`5.4 mΩ` @ 1 MHz**, `7.0 mΩ` @ 10 MHz, `50.4 mΩ` @ 100 MHz. |
| `analog-filters-ac.bsc` | `reports/analog-filters-ac.html` | `VCC_1V8` analog branch filters: `FB2/C28`, `R2/C4`, `R25/C37`, `FB1/C12` (`10 kHz–200 MHz`) | **10/10 active Bode traces. FLAG on `FB2/C28`:** Murata `BLM03AX121SN1` + `C28` (`89.3 nF`) shows a **`+19.08 dB` (10 mA) to `+20.00 dB` (light load) LC resonance peak at `857.7 kHz`** (inside `U4`'s light-load PFM band), while rolling off to `-44.7 dB @ 10 MHz` and `-52.0 dB @ 100 MHz`. `R2/C4` (`AVDD1V8_USB`) and `R25/C37` (`MIPI_AVDD1V8`) are flat (`-0.09 dB` max, `-3 dB` @ `1.73 MHz`). |

## Re-Running & Regenerating Reports via BetterSPICE CLI

```powershell
$bsp = "C:\Users\wtoth\AppData\Local\BetterSPICE\bspice.exe"
& $bsp validate simulations

# Regenerate any HTML report (runs native engine automatically):
& $bsp report simulations\pmic-sequencing.bsc     --html simulations\reports\pmic-sequencing.html     --sections summary,parts,tran,diagnostics --run-missing
& $bsp report simulations\pmic-sequencing-u10.bsc --html simulations\reports\pmic-sequencing-u10.html --sections summary,parts,tran,diagnostics --run-missing
& $bsp report simulations\usb-input-hotplug.bsc   --html simulations\reports\usb-input-hotplug.html   --sections summary,parts,tran,diagnostics --run-missing
& $bsp report simulations\camera-power-enable.bsc --html simulations\reports\camera-power-enable.html --sections summary,parts,tran,diagnostics --run-missing
& $bsp report simulations\soc-pdn-transient.bsc   --html simulations\reports\soc-pdn-transient.html   --sections summary,parts,tran,diagnostics --run-missing
& $bsp report simulations\analog-filters-ac.bsc   --html simulations\reports\analog-filters-ac.html   --sections summary,parts,ac,diagnostics   --run-missing
& $bsp report simulations\soc-pdn-impedance-ac.bsc --html simulations\reports\soc-pdn-impedance-ac.html --sections summary,parts,ac,diagnostics --run-missing
```
