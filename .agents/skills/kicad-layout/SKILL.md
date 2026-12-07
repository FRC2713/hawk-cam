---
name: kicad-layout
description: Route ordinary single-ended signals and power distribution on the hawk-cam PCB with KiCad’s interactive router, or plan a constrained autorouter trial for remaining low-speed nets.
---

# Route the hawk-cam board

Open hawk-cam.kicad_pro in stock KiCad and enter PCB Editor. Inspect the ratsnest, existing copper, assigned net classes, custom rules and reference planes. Use the [placement skill](../kicad-layout-placement/SKILL.md) when a footprint blocks a pad escape. Verify pin assignments against the schematic before changing connectivity. A pin swap needs verified functional equivalence and a corresponding schematic update.

## Route from the constrained end

Use Route Single Track from the pad with the tightest exit. Select the track width and via dimensions for that net and board region. Inspect both sides of each layer transition for room and follow the reference plane across the transition. Use the interactive router’s walk-around mode near critical finished copper. If using shove, review displaced tracks as part of the change.

For the 3.3 V regulator, check the current saved board for completed paths first. Keep the input bypass and local grounds compact. Run the feedback midpoint to U6 pad 9 clear of the U6-to-L1 switch copper, and take C41 pad 1 to U6 pad 8. Preserve the output-bank sense pickup. Work outward from the processor’s supply pins and local decouplers, then join these exits and the U2/C29 branch to the output-bank trunk. Use the [differential-pair skill](../kicad-diff-pair-routing/SKILL.md) for paired signals.

## Try an autorouter on the remainder

Choose a short list of ordinary low-speed nets. On a temporary copy of the project, lock completed copper, export Specctra DSN from PCB Editor and check that the external router can restrict its pass to the selected nets. Verify the imported widths, clearances and via choices before routing. Where the router cannot express a project rule, keep the affected nets out of the trial.

Import the returned Specctra SES into that same project copy and refill zones. Check for changed protected tracks, newly introduced vias, interrupted return paths and copper outside the selected nets. Use the [PCB review skill](../kicad-pcb/SKILL.md) to compare DRC, project checks and remaining connections with the baseline. Keep the original project as the baseline until the candidate has been reviewed.

Routing workflow adapted from KiStack v0.16.5. [Upstream source](https://github.com/BackplaneWorks/Backplane/tree/v0.16.5/deploy/kistack/skills/layout) · [MIT license](LICENSE)
