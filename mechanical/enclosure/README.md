# rvcam removable camera enclosure

The STEP, print files and fit checks below describe the earlier USB-C carrier and edge keeper. The JST harness, service header, M2 mounting-hole pattern and LED2 sightline require a new enclosure fit check. [PCB mounting centers](../../references/cam-5943-081clr/README.md#placement-on-the-carrier)

Two M3 screws release the closed camera from the robot. Two steel pins register its position and three raised pads set its aiming plane. The PCB keeper and lens bezel each have their own screws. A releasable cable tie transfers cable pull to the fixed bracket.

[Installed STEP assembly](output/rvcam-enclosure.step) · [Print files](output/stl/) · [Parametric Python](enclosure.py)

![Installed camera, cable and punched tube beside the exploded cradle, populated carrier, keeper and bezel](assembly-views.png)

## Installation datums

Use the vertical face of a horizontal **REV-21-3540** 1 × 1 in MAXTube as the reference installation. The front and opposite faces must be accessible. In the lens-side view, the bracket arrow points up and USB exits down. Dimensions below are from the midpoint between the frame screws on the tube's front face. [REV dimensioned tube drawing](https://www.revrobotics.com/content/docs/REV-21-3540-DR.pdf)

| Feature | Location or finished dimension |
|---|---|
| Robot fasteners | Two Ø5.20 mm bracket holes on one row, 12.70 mm left and right of the midpoint. Use every other Ø5.0 mm punch for **25.40 mm (1.000 in)** centers. |
| Carrier | Top edge 14.00 mm below the bolt row. The 30 mm width is centered between the bolts. |
| Lens axis | Straight out, normal to the tube face, centered across the carrier. **21.75 mm** below the bolt row for the 7.75 bezel or **24.75 mm** for the 10.75 bezel. |
| Front and cable envelope | Protective lip 42.10 mm forward of the tube face. The bracket extends 84.5 mm below the bolt row. Allow 107 mm below the row for the illustrated cable bend. Maximum printed width is 64 mm. |
| Dock | Ø3 mm pins on a 31 mm baseline. One Ø3.15 mm round receiver and one 4.15 × 3.15 mm slot along the baseline accommodate pin-spacing variation. Both are 3.45 mm deep. |

The assembly STEP contains the working KiCad carrier and ST camera at the **registered 10.75 mm** center. ST's Table 2 implies **7.75 mm** with H1 in the same place. Measure the adhered, mated head from the top edge of each production carrier. Select its matching bezel and record the measured camera-to-robot transform for that spare. The two centers differ by 3 mm in translation. [Carrier PCB](../../rvcam.kicad_pcb) · [Placement note and registration](../../references/cam-5943-081clr/README.md) · [ST DB5793, Table 2](../../references/cam-5943-081clr/CAM-5943-081CLR-data-brief.pdf#page=3)

## Print and hardware

Print one [bracket](output/stl/fixed-bracket.stl), [cradle](output/stl/cradle.stl), [edge keeper](output/stl/edge-keeper.stl) and either the [7.75 bezel](output/stl/bezel-7.75.stl) or [10.75 bezel](output/stl/bezel-10.75.stl). One notch marks 7.75 and two mark 10.75. Each STL is in mm, with its build face on Z=0. The keeper prints outside face down and the bezel prints flange down. Use opaque filament with a matte black optical lip. ASA, a 0.4 mm nozzle, 0.2 mm layers and four perimeters are a starting point for the first article. Dress the pin receivers and measure the narrow PCB ledge after printing.

| Qty per installation | Hardware |
|---:|---|
| 2 sets | #10-32 × 1¾ in socket-head cap screw, two flat washers (Ø10 × 1 mm envelope each) and one 3/8 in AF nylon-insert locknut per screw |
| 2 | Aluminum crush sleeves, Ø8 mm OD, Ø5.1 mm ID, nominal 22.225 mm long. Cut to the measured clear distance between the inner tube walls. |
| 2 | Ø3 × 8 mm steel dowel pins and filament-compatible bonding adhesive |
| 6 + 2 | M3 × 8 mm socket-head screws (four keeper, two dock) and M3 × 10 mm socket-head screws (two bezel), all 2.5 mm hex drive |
| 8 | M3 × 5.7 mm brass heat-set inserts, Ø4.6 mm knurl, Ø4.0 mm pilots. Six in the cradle, two in the bracket. [Insert reference](https://cnckitchen.store/products/heat-set-insert-m3-x-5-7-100-pieces) |
| 3 + 1 | 0.50 mm nonconductive, adhesive-backed silicone foam pads trimmed to the keeper fingers, plus the ST head-mounting adhesive supplied with the module |
| 1 | Releasable cable tie, up to 4.8 mm wide × 1.3 mm thick, with its release accessible. The cable envelope is based on the straight Amphenol 10165794 USB-C plug and Ø3.5 mm jacket. [Cable drawing, rev C](https://cdn.amphenol-cs.com/media/wysiwyg/files/drawing/10165794.pdf) |

## Build and pit swap

1. Fit the inserts flush or slightly subflush. Bond the pins into the fixed bracket with their tips **3.00 mm above the three seating pads**. Bolt the bracket through the tube, with the sleeves inside and washers on both bearing faces.
2. On the bench, orient and mate H1 using the board's FLEX arrow. Seat the head on its ST adhesive and inspect the flex before closing. Lower the populated carrier straight into the cradle, lens toward the open face and USB in the bottom notch. The USB locating holes belong to J1.
3. Apply the foam to the keeper fingers. Lower the keeper over the lens and seat its four corner screws against the cradle rim. The nominal 1.60 mm PCB leaves 0.35 mm for the compressed foam. Fit the measured bezel with its two M3 × 10 screws. The bezel can be replaced with the keeper installed.
4. Seat the closed cradle squarely on the pins and all three pads. Tighten the two outboard M3 dock screws. Insert USB, settle the jacket in the saddle and thread the tie through both slots. For a swap, release the tie, unplug and move the cord clear, remove the two dock screws and pull the cassette straight forward. Install the spare against the same clean pads.

## Fits checked in CAD

The land coordinates below are distances **from the carrier's left and top edges**, as seen from the lens. Each reverse support has an opposing foam-tipped keeper finger. The bottom land sits slightly inboard of the routed edge.

| Contact | From left (mm) | Down from top (mm) |
|---|---:|---:|
| Left | 0–1.20 | 8.25–11.25 |
| Right | 29.42–30.00 | 6.67–8.13 |
| Bottom | 23.00–24.80 | 23.40–24.80 |

- **PCB contact and loading.** On both faces, the land footprints enlarged by 0.20 mm in X and Y clear mask openings, pads, vias, routed tracks, component courtyards and camera keepouts. Solder-mask-covered ground fill runs under each land. The 30.30 × 26.30 mm pocket admits the populated carrier along the board normal with 1.31 mm from its lowest modeled body to the floor. Continuous clearance envelopes also checked the keeper and bezel passing over the assembled head. For the 7.75 case the head envelope moves 3 mm, the flex envelope spans the difference, and H1 stays registered. [Read-only PCB audit](pcb_lands.py) · [Solid fit checks](fit_checks.py)
- **Optics.** Both bezels clear ST's 68° horizontal, 55° vertical and 81° diagonal fields, including corners. The gauge starts 23.55 mm above the reverse board datum with a 7.05 mm radius plus 0.55 mm of radial decenter allowance. At the 27.50 mm lip, the required radius is 10.97 mm and the opening is 11.50 mm. The lip stands about 2.44 mm ahead of the registered retaining ring. The gauge's launch plane is a design assumption. [ST optical specification, Table 2](../../references/cam-5943-081clr/CAM-5943-081CLR-data-brief.pdf#page=3)
- **USB and strain relief.** The 14.10 mm notch clears an 11.2 × 6.7 × 24.0 mm maximum plug body through a continuous 9 mm stroke, plus the nose envelope. The jacket passes through the fixed saddle before a modeled 90° bend of 20 mm centerline radius. The tie loop clears the bracket through both 2.2 × 6.5 mm slots. [Amphenol cable drawing](https://cdn.amphenol-cs.com/media/wysiwyg/files/drawing/10165794.pdf)
- **Controls and tools.** A Ø2 mm probe reaches Key1 with its handle inclined 18° toward camera-view left while the USB plug moves. Independent Ø1.2 mm sightlines reach LED1 and LED2 through Ø1.8 mm windows. The installed assembly clears 52 mm of straight approach for Ø7.4 mm M3 and Ø10 mm frame drivers, plus a rear Ø14 mm deep socket. Use a 5/32 in hex for the frame screws. The dock pins engage through the straight withdrawal path.
- **Print files.** Each STL passed a single-body, watertight, positive-volume mesh check and a volume comparison with its CAD solid.

## First physical article

Confirm the PCB seats without rocking, especially on the **0.58 mm right ledge**. Check foam compression, pin slip fit, screw bottoming, insert retention and full three-pad contact. Plug the team's cable in while holding REC, check both LEDs, tug the tied jacket and inspect J1 and the flex for movement. Check the live image corners and glare in the intended crop. Record a target image or pose, swap between complete cameras several times, then compare drift against the robot's localization tolerance. Measure temperature and frame rate under sustained processing at robot ambient. Optical alignment, plug latch and bend behavior, impact strength, print creep and thermal performance require hardware.

## Regenerate

From the repository root, run the following with Python 3.12, uv and KiCad 10 with its standard STEP libraries. The generator exports the working board into a temporary directory. Its default output is this folder's `output` directory.

```powershell
uv run --no-project --python 3.12 mechanical/enclosure/enclosure.py
```

`--lens-from-top 9.2` also builds and checks an intermediate bezel. `--prints-only` generates the meshes without KiCad. `--out DIRECTORY` selects another output location. To reuse an existing PCBA file, export it using `kicad-cli pcb export step --user-origin 150x98mm --no-dnp --subst-models` and pass its path with `--pcba-step`. The delivered board SHA-256 begins `99bf3ae1e503`.

To repeat the six contact checks with KiCad's bundled Python on Windows, run

```powershell
& 'C:/Program Files/KiCad/10.0/bin/python.exe' mechanical/enclosure/pcb_lands.py
```
