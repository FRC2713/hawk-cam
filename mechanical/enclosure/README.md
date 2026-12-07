# hawk-cam removable camera enclosure

The **28 × 26 mm carrier** seats on three insulating bosses in the printed cradle. Fit one M2 × 6 socket-head screw through each Ø2.20 mm non-plated hole from the lens side. The cover seats on the cradle rim. Two separate M3 dock screws release the closed camera from the robot, two steel pins register its position, and three pads set its aiming plane. A releasable tie on the fixed bracket takes the harness load. [Carrier layout and mounting footprint](../../references/cam-5943-081clr/README.md#placement-on-the-carrier)

[Installed STEP assembly](output/hawk-cam-enclosure.step) · [Print files](output/stl/) · [Parametric Python](enclosure.py)

![Installed camera and JST harness, exploded cassette and the three M2 mounting bosses](assembly-views.png)

## Carrier mounting plan

Measure right and down from the upper-left board corner, looking at the lens with J1 at the bottom. The boss centers span 22.60 mm across the top and 20.60 mm down the right side.

| Mount | Right (mm) | Down (mm) |
|---|---:|---:|
| MH1 | 2.70 | 2.70 |
| MH2 | 25.30 | 2.70 |
| MH3 | 25.30 | 23.30 |

Each boss has a Ø4.80 mm bearing face at the reverse PCB surface and a blind Ø1.60 mm tap pilot, 6.00 mm deep. Finish to M2 × 0.4 with at least 4.8 mm of full thread. The nominal 1.60 mm board leaves 4.40 mm of screw engagement and 1.60 mm from screw tip to pilot bottom. A Ø3.8 mm socket head and a straight 1.5 mm hex driver with a shaft up to Ø5 mm fit the reserved Ø5.00 mm envelope. Fit these screws on the bench with the cover off.

## Installation datums

Use the vertical face of a horizontal **REV-21-3540** 1 × 1 in MAXTube as the reference installation. The front and opposite faces must be accessible. In the lens-side view, the bracket arrow points up and the JST harness exits down. Dimensions below are from the midpoint between the frame screws on the tube's front face. [REV dimensioned tube drawing](https://www.revrobotics.com/content/docs/REV-21-3540-DR.pdf)

| Feature | Location or finished dimension |
|---|---|
| Robot fasteners | Two Ø5.20 mm bracket holes on one row, 12.70 mm left and right of the midpoint. Use every other Ø5.0 mm punch for **25.40 mm (1.000 in)** centers. |
| Carrier | Top edge 14.00 mm below the bolt row. The 28 mm width is centered between the bolts. |
| Lens axis | Straight out, normal to the tube face, centered across the carrier. **21.75 mm** below the bolt row for the 7.75 bezel or **24.75 mm** for the 10.75 bezel. |
| Front and cable envelope | Protective lip 42.10 mm forward of the tube face. The bracket extends 65.5 mm below the bolt row. Allow 88 mm below the row for the illustrated harness bend. Maximum printed width is 64 mm. |
| Dock | Ø3 mm pins on a 31 mm baseline. One Ø3.15 mm round receiver and one 4.15 × 3.15 mm slot along the baseline accommodate pin-spacing variation. Both are 3.45 mm deep. |

The assembly STEP contains the working KiCad carrier and ST camera at the **registered 10.75 mm** center. ST's Table 2 implies **7.75 mm** with H1 in the same place. Measure the adhered, mated head from the top edge of each production carrier. Select its matching bezel and record the measured camera-to-robot transform for that spare. The two centers differ by 3 mm in translation. [Carrier PCB](../../hawk-cam.kicad_pcb) · [Placement note and registration](../../references/cam-5943-081clr/README.md) · [ST DB5793, Table 2](../../references/cam-5943-081clr/CAM-5943-081CLR-data-brief.pdf#page=3)

## Print and hardware

Print one [fixed bracket](output/stl/fixed-bracket.stl), [cradle](output/stl/cradle.stl), [cover](output/stl/cover.stl) and either the [7.75 bezel](output/stl/bezel-7.75.stl) or [10.75 bezel](output/stl/bezel-10.75.stl). To adapt an existing three-boss enclosure to the board with LED2 beside J2, replace the cover and the selected bezel. One notch marks 7.75 and two mark 10.75. Each STL is in mm with its build face on Z=0. The bosses print upright, the cover outside face down and the bezel flange down. Use opaque filament with a matte black optical lip. ASA, a 0.4 mm nozzle, 0.2 mm layers and four perimeters are a starting point for the first article.

| Qty per installation | Hardware |
|---:|---|
| 2 sets | #10-32 × 1¾ in socket-head cap screw, two flat washers (Ø10 × 1 mm envelope each) and one 3/8 in AF nylon-insert locknut per screw |
| 2 | Aluminum crush sleeves, Ø8 mm OD, Ø5.1 mm ID, nominal 22.225 mm long. Cut to the measured clear distance between the inner tube walls. |
| 2 | Ø3 × 8 mm steel dowel pins and filament-compatible bonding adhesive |
| 3 | M2 × 6 mm socket-head cap screws, Ø3.8 × 2 mm heads, 1.5 mm hex drive. The heads bear directly on the board at MH1–MH3. |
| 6 + 2 | M3 × 8 mm socket-head screws (four cover, two dock) and M3 × 10 mm socket-head screws (two bezel), all 2.5 mm hex drive |
| 8 | M3 × 5.7 mm brass heat-set inserts, Ø4.6 mm knurl, Ø4.0 mm pilots. Six in the cradle, two in the bracket. [Insert reference](https://cnckitchen.store/products/heat-set-insert-m3-x-5-7-100-pieces) |
| 1 | ST head-mounting adhesive supplied with the camera module |
| 1 | Four-wire JST SH harness with an SHR-04V-S-B grip-ear housing. The saddle assumes a Ø4 mm sleeved bundle. [JST SH housing and mating dimensions, pp. 1–2](https://www.jst.com/wp-content/uploads/2021/01/eSH.pdf) |
| 1 | Releasable cable tie through both 2.2 × 6.5 mm bracket slots. The modeled tie is 4.8 mm wide × 1.0 mm thick. |

## Build and pit swap

1. Prepare the empty cradle on the bench. Size the three blind pilots with a depth stop, finish the M2 threads with a bottoming tap and clear the chips. Fit the eight M3 inserts flush or slightly subflush. Dress the bracket pin holes and cradle receivers. Bond the pins into the bracket with their tips **3.00 mm above the three seating pads**. Bolt the bracket through the tube with sleeves inside and washers on both bearing faces.
2. Orient and mate H1 using the board's FLEX arrow. Seat the head on its ST adhesive. Lower the carrier straight onto the bosses, lens outward and J1 toward the bottom notch. Start all three M2 screws by hand, then snug them evenly until the board bears on all three bosses. Inspect the flex and measure the seated lens center.
3. Lower the cover over the head and J2 and fasten it to the rim with four M3 × 8 screws. Fit the matching bezel with two M3 × 10 screws. To use J2, lift off the bezel and approach straight through the cover. Withdraw the service plug before refitting the bezel.
4. Seat the closed cradle on both pins and all three pads, then tighten the two outboard M3 dock screws. Insert J1 and tie the **sleeved** section into the saddle with slack at the plug. For a swap, release the tie, grip the plug's two ears and withdraw it straight toward the bottom. Move the harness clear, remove the dock screws and pull the closed camera straight forward.

## Fits checked in CAD

- **Carrier and fasteners.** The KiCad audit checks the three NPTH centers, diameters, courtyards and copper keepouts. The STEP check independently measures the holes and passes Ø5 mm boss and driver gauges past the populated board and camera. The 28.60 × 26.60 mm pocket admits the carrier along its normal, with **1.66 mm** between the lowest modeled body and the floor. The seated screw heads clear the cover through its full installation stroke. [Read-only PCB audit](pcb_mounts.py) · [Assembly fit checks](fit_checks.py)
- **Optics.** Both bezels clear ST's 68° horizontal, 55° vertical and 81° diagonal fields, including corners. The gauge starts 23.55 mm above the reverse board datum with a 7.05 mm radius plus 0.55 mm of radial decenter allowance. At the 27.50 mm lip, the required radius is 10.97 mm and the opening is 11.50 mm. The lip stands about 2.44 mm ahead of the registered retaining ring. The gauge's launch plane is a design assumption. [ST optical specification, Table 2](../../references/cam-5943-081clr/CAM-5943-081CLR-data-brief.pdf#page=3)
- **J1 and strain relief.** The bottom notch is 13.20 mm wide. A 7.2 × 3.0 mm gauge covers the 5 mm housing and its grip ears through a continuous 9 mm withdrawal. A 1 mm jaw fits on each side. The four leads run to a Ø4 mm sleeve and a fixed saddle before a modeled R20 bend. Sleeve size and bend radius are harness assumptions. [JST SH side-entry assembly and housing](https://www.jst.com/wp-content/uploads/2021/01/eSH.pdf)
- **J2 service access.** The header model uses the FTSH-103-01-L-D drawing and registers in the six plated PCB holes. The installed bezel clears its posts. With the bezel off, an **8.0 × 5.2 mm** plug gauge reaches J2 normal to the board through the 8.8 × 6.0 mm cover opening. That gauge defines the available service-plug envelope. [Samtec FTSH drawing](https://suddendocs.samtec.com/catalog_english/ftsh_th.pdf)
- **Status LED.** LED2 is 22.285 mm right and 5.495 mm down from the upper-left board corner. View it from the upper right through the Ø2.4 mm bore. The bore tilts 35° from the board normal, with its in-plane direction 15° from right toward the top edge. A Ø1.2 mm sightline clears both bezels, the MH2 screw and the installed J2 header. The nominal gap from the sightline to J2 is 0.44 mm.
- **Controls and tools.** A straight Ø2 mm probe reaches Key1 with either bezel fitted while J1 moves. The dock and cover hardware clear a 52 mm approach for Ø7.4 mm M3 and Ø10 mm frame drivers, plus a rear Ø14 mm deep socket. Use a 5/32 in hex for the frame screws.
- **Print files.** Each STL passed a single-body, watertight, positive-volume mesh check and a volume comparison with its CAD solid.

## First physical article

Check that all three screws start freely through the board and pull it flat onto the bosses. Inspect the threads for stripping, the PCB for bow, and the screw tips for bottoming. Check dock pin slip fit and three-pad seating. Mate the team's service adapter and JST harness, operate REC while plugging in, view LED2, then tug the tied sleeve and watch J1 and the flex. Check image corners and glare in the intended crop. Record a target pose, swap complete cameras several times and compare drift against the robot's localization tolerance. Measure temperature and frame rate under sustained processing at robot ambient. Thread retention under vibration, optical alignment and harness behavior still need a physical article.

## Regenerate

From the repository root, run the following with Python 3.12, uv and KiCad 10 with its standard STEP libraries. The generator exports the working board into a temporary directory. Its default output is this folder's `output` directory.

```powershell
uv run --no-project --python 3.12 mechanical/enclosure/enclosure.py
```

`--lens-from-top 9.2` also builds and checks an intermediate bezel. `--prints-only` generates the meshes without KiCad. `--out DIRECTORY` selects another output location. To reuse an existing PCBA file, export it using `kicad-cli pcb export step --user-origin 150x98mm --no-dnp --subst-models` and pass its path with `--pcba-step`. The supplied assembly uses the working [carrier PCB](../../hawk-cam.kicad_pcb) with Git blob ID `0bbf400ec259b8061b109574e747cb78675c96dc` (compare with `git hash-object hawk-cam.kicad_pcb`). The assembly represents the engaged M2 threads at the tap-drill diameter.

To check the carrier datums and mounting reserves with KiCad's bundled Python on Windows, run

```powershell
& 'C:/Program Files/KiCad/10.0/bin/python.exe' mechanical/enclosure/pcb_mounts.py
```
