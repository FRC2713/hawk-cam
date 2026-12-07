---
name: kicad-diff-pair-routing
description: Route, revise, length-match, or diagnose high-speed differential pairs on the hawk-cam KiCad PCB, including rounded CSI or USB escapes, via transitions, and editable tuning patterns.
---

# KiCad differential-pair routing

## Choose the path before adding length

Read the interface row and layer assignment in the [board routing notes](../../../references/jlcpcb/README.md#routing-constraints). Resolve the actual pads, polarity, widths, edge gap, permitted transitions and length groups from the board, [project](../../../hawk-cam.kicad_pro) and [rules](../../../hawk-cam.kicad_dru). For dense U1/H1 routing, use the [CSI worked example](references/camera-link.md) to identify adjacent pads, both reference planes and the native length measurements to compare.

Capture baseline DRC and a two-layer view of the saved copper. For file-based edits, work in a temporary project copy that retains the board basename, sibling project/rules and relative libraries. Before applying the verified board, confirm the working board still matches the starting revision. If using the open editor, work against its current state.

Lay out all requested lanes together. Choose short, straight exits from the actual pad copper, reserve room for neighboring pins and their ground returns, and try the via field near the requested end. Measure each candidate via center to its corresponding pad center. Judge proximity together with the *direction* the two tracks enter and leave each land. A nearby via that forces a hook can make the path worse. Prefer editing existing signal vias in place (or preserving unused inner-layer pad removal) so inner-plane antipads do not expand unexpectedly. Place the return stitch where it bonds the reference planes and supports both members. Inspect nearby switching copper, inductors and bypass loops on the opposite face. Moving a power stage involves its local circuit and requires that placement work to be in scope.

## Construct the pair, then tune it

Use one centerline for the coupled trunk. Offset the two rail centers by **(track width + edge gap) / 2**. At each turn the rails share an arc center and have different radii. Join lines and arcs tangentially, keeping enough room for the inner rail and the short, gradual splay into each pad or via. When forward room into a via is tighter than the lateral splay offset, use a tangent fillet arc plus a straight segment rather than a single arc that sweeps past 90°, hooks back into the land, or inflates uncoupled length. Check the smallest **edge-to-edge** spacing on the inner bend and between successive tuning legs at finished copper width, keeping the folded same-net channel at or above the board's manufacturing minimum (and never tighter than the pair gap). For scripted construction, [pair_bends.py](scripts/pair_bends.py) emits line endpoints and three-point arcs from a chosen centerline. Map the two rails to net polarity at the actual pads. Its local geometry still needs board-level checks.

Use native track arcs to round ordinary corners. KiCad's **Length-Tuning Parameters** control the added meander. Measure the connected direct routes first. Use **Tune Length of a Differential Pair** when a lane needs additional length relative to the group, or **Tune Skew of a Differential Pair** when one member needs correction. For this board, prefer one editable, rounded tuning region on the outer layer with enough room. Keep the pad launches and via approaches direct. Leave naturally matched lanes direct. Preserve the generator, its actual member copper, baseline and target through save/reload. For a scripted pattern, use the [native KiCad example](references/camera-link.md#editing-a-native-pattern).

## Accept the saved geometry

Use the [checks and commands](references/verification.md) on the saved candidate. Use the reported layer, item and location to decide which part of the route to change. Early via contact calls for separating the tuning lobe from the land or reshaping the final approach. A plane-margin failure calls for checking neighboring antipads and the reference fill. A length failure calls for measuring the intended endpoint group after connectivity is sound. Once the requested geometry and board checks pass, additional matching is useful only if the actual interface budget calls for it.

- Run the geometry checker for tangent continuity at every same-layer join, including the short approach into each via. Trace every requested conductor pad to pad across its intended layers. Check the entire width of every line and arc against its own via land, including tuning members. Each approach should contact the land only at the intended termination. An electrically connected net can still bypass part of its tuning loop.
- Refill planes on disk before finalizing, then check return paths, native DRC and schematic parity. Compare individual findings with the baseline, including unconnected items, affected neighbors and new warnings (accounting for KiCad's per-rule assertion cap rollover). A clean result for the selected lanes can coexist with unrelated opens elsewhere on this prototype.
- Open the same-scale top and bottom copper views. Look from each pad toward the via for a hooked first turn, premature contact, trapped escapes, or an inner tuning gap that disappears at copper width. When a request changes tuning, confirm which layer holds the editable pattern.
- Report measured P/N differences and the spread for each applicable timing group, with the board limit. For a via-placement revision, report the actual change in distance and link the close-up. Distinguish verified layout geometry from measured electrical performance.
