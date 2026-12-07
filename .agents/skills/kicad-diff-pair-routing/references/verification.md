# Check a saved routing revision

Run these PowerShell examples from the project root. Substitute the actual board, nets and timing groups for the interface being changed. The helpers read the board on disk. Keep diagnostic reports and previews outside the source tree.

```powershell
$bin = Join-Path $env:ProgramFiles 'KiCad/10.0/bin'
$kp = Join-Path $bin 'python.exe'
$cli = Join-Path $bin 'kicad-cli.exe'
$helpers = '.agents/skills/kicad-diff-pair-routing/scripts'
$board = 'hawk-cam.kicad_pcb'
$nets = 'MIPI_LVDS_CLK_P','MIPI_LVDS_CLK_N','MIPI_LVDS_D0_P','MIPI_LVDS_D0_N','MIPI_LVDS_D1_P','MIPI_LVDS_D1_N'
$view = Join-Path $env:TEMP 'hawk-cam-pair-layers.svg'
```

**Constructing a rounded trunk.** For a scripted layout, give `pair_bends.py` the selected centerline vertices, track width, edge gap and centerline radius in millimeters. This example uses the CSI cross-section.

```powershell
& $kp "$helpers/pair_bends.py" --points "0,0 4,0 4,4" --radius 1 --width .119 --gap .2032
```

The JSON describes each rail in traversal order. Emit lines as `PCB_TRACK` and curves as `PCB_ARC` with the returned start, midpoint and end. Convert to KiCad integer coordinates consistently at shared endpoints. Assign the actual net, layer and class width to each item. The two output rail names describe sides of the directed path. Confirm P/N at the landing pads before connecting the fanouts.

**Scripted KiCad 10 edits.** When building or modifying routes with `pcbnew` in a temporary project copy:
- Write temporary `fp-lib-table` and `sym-lib-table` copies as UTF-8 without BOM (PowerShell's default UTF-8 BOM triggers `UNINITIALIZED` library-table warnings).
- Strip stale `(generated ...)` blocks from the PCB text before loading when replacing generator-owned tracks, and finish all `board.GetTracks()` removals or in-place edits before calling `board.Add(...)`. Always pass a layer to `PCB_VIA.GetWidth(layer)` to avoid blocking Windows debug asserts.
- Preserve unused inner-layer pad removal on through-vias (edit existing vias in place when possible) so inner-plane antipads do not expand.
- Refill zones on disk in a **fresh** Python process (`LoadBoard` → `ZONE_FILLER(board).Fill(board.Zones())` → `Save`) rather than on a board mutated in the same process; `kicad-cli pcb drc --refill-zones` only refills in memory. Confirm any `(generated ...)` block survives the refill save.

**Physical path.** On each selected two-pad net, walk the copper and check the via land against the full copper along the route. Compare the reported pads with the schematic mapping. Supply each name explicitly. The checker supports unbranched two-pad nets made of native tracks/arcs and centered circular vias. It checks for a second interval of copper contact and separately flags native tuning members touching the via, even when the contact is continuous. For a reported contact, inspect the member UUID on the named layer. A lead-in can leave the land monotonically while a generator owns it. Record that as a reviewed lead-in. A later re-entry makes a copper shortcut and invalidates the intended length. Inspect nonlocal overlaps between tuning legs separately in the copper view.

```powershell
$selection = foreach ($net in $nets) { '--net'; $net }
& $kp "$helpers/check_pair_geometry.py" $board @selection
```

**Rounded joins.** The geometry command also compares the outgoing and incoming centerline tangents at every same-layer junction, including via fanouts. It resets at each layer transition. The default 1-degree tolerance allows for rounded KiCad coordinates and is configurable with `--tangent-tolerance-deg`. Findings include joins inside via lands, so inspect the reported coordinates when assessing exposed copper. Length measurement remains available for connected routes with sharp bends.

**Lengths.** After topology passes, use KiCad's routed lengths including via height. For CSI, measure the three pairs in the same invocation so the spread includes data-to-clock matching. The helper creates temporary diagnostic rules and recognizes their native DRC results. Its measurement report serves a different purpose from DRC with the project's real rules. Multi-pad or branched paths such as USB through D1 need the native from-to rules and actual ordered pad path for that section.

```powershell
& $kp "$helpers/measure_pair_lengths.py" $board --cli $cli --pair $nets[0] $nets[1] --pair $nets[2] $nets[3] --pair $nets[4] $nets[5]
```

**Ground and board rules.** Run the [routing checks in the board notes](../../../../references/jlcpcb/README.md#routing-checks) on the starting board and the proposed revision. The project checker refills in memory and checks the adjacent grounded copper under the traces. Zero return-path findings says nothing about conductors that have yet to be routed. An all-severity DRC JSON includes warnings, open connections and schematic parity. Compare affected objects and locations even when totals agree; KiCad caps `assertion_failure` output at 199 entries, so resolving one assertion can expose previously truncated warnings without indicating a new regression.

```powershell
& $kp tools/check_routing.py $board
& $cli pcb drc --refill-zones --format json --severity-all --schematic-parity --output "$env:TEMP/hawk-cam-final-pair-drc.json" $board
```

**Copper view.** Generate and inspect the actual SVG. Both panels have the same orientation and scale. The drawing shows the selected nets and nearby ground vias. Include relevant neighboring signal names when checking a congested launch. Inspect the board and filled copper separately for switch-node proximity, available escape corridors and reference-plane coverage.

```powershell
& $kp "$helpers/plot_pair_layers.py" $board @nets -o $view
```
