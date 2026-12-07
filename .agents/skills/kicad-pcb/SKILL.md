---
name: kicad-pcb
description: Review hawk-cam PCB edits and autorouter candidates using stock KiCad DRC, project routing checks, copper layer exports and 3D inspection.
---

# Review layout changes on hawk-cam

Use the project-root hawk-cam.kicad_pcb with its adjacent project and rule files. Save interactive edits before inspecting the file. For an autorouter experiment, copy the project to a temporary directory and keep the board basename. Capture a baseline before editing. Keep the active board under a single writer while comparing candidates.

## Check the saved copper

Run these PowerShell commands from the project root. Adjust the stock KiCad 10 installation path if needed. Use a fresh output directory for each baseline or candidate.

```powershell
$kiBin = Join-Path $env:ProgramFiles 'KiCad/10.0/bin'
$out = New-Item -ItemType Directory (Join-Path $env:TEMP ([guid]::NewGuid().ToString()))
& "$kiBin/kicad-cli.exe" pcb drc --refill-zones --exit-code-violations --format json -o "$out/drc.json" hawk-cam.kicad_pcb
& "$kiBin/python.exe" tools/check_routing.py hawk-cam.kicad_pcb
& "$kiBin/kicad-cli.exe" pcb export svg --mode-multi --layers F.Cu,B.Cu --common-layers Edge.Cuts --check-zones --fit-page-to-board -o "$out" hawk-cam.kicad_pcb
```

Read the DRC report even when the CLI exits with violations. Compare violation types, affected nets and locations, and unconnected items against the baseline. Check the routing script’s return-path findings **and** the printed count of open bypass paths. Record both counts. For a board with unfinished routing, report the remaining opens explicitly.

Open the SVGs to inspect pad escapes, track neck-downs, switch copper and feedback separation. Include inner copper layers in the export when tracing layer transitions or reference planes. In PCB Editor’s 3D Viewer, inspect connector access, enclosure clearance and component orientation on both faces. Identify missing models when they limit a clearance check.

## Evaluate a constrained autorouter pass

Hand-route the local bypass loops, switch and feedback paths, processor power exits and controlled pairs first. Protect completed copper and limit a trial to selected remaining nets, such as slow control lines. Check that the router honored the intended nets, widths, layers, via limits and fixed tracks after importing its result into the temporary project. Inspect the changed copper in KiCad, compare both reports and count newly completed connections before accepting a candidate.

For footprint changes use the [placement skill](../kicad-layout-placement/SKILL.md). For electrical review use the [power review](../kicad-power-review/SKILL.md) or [differential-pair routing](../kicad-diff-pair-routing/SKILL.md) as appropriate.

Review workflow adapted from KiStack v0.16.5. [Upstream source](https://github.com/BackplaneWorks/Backplane/tree/v0.16.5/deploy/kistack/skills/pcb) · [MIT license](LICENSE)
