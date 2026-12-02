# Camera link on rvcam

On the saved CSI example, the B.Cu processor pads lead to one through transition per conductor, then F.Cu leads into the H1 connector. Use pad numbers to establish polarity on the two faces before choosing a direction for the common centerline.

| Pair | U1 pads N / P | H1 pads N / P |
| --- | --- | --- |
| Data 0 | 86 / 87 | 25 / 26 |
| Clock | 84 / 85 | 22 / 23 |
| Data 1 | 82 / 83 | 19 / 20 |

Read the current board rules before reusing these dimensions. In revision `8b219a7`, `CSI_100ohm` used 0.119 mm tracks, a 0.2032 mm edge gap and 0.45/0.20 mm signal vias. The 24 mil (0.6096 mm) skew allocation covered **all six** lengths. Each pair had a 2 mm total uncoupled allowance. The F.Cu reference was In1.Cu and the B.Cu reference was In2.Cu. The checker required connected GND extending 1.016 mm beyond the trace edges and a stitch bonded to both planes within 1 mm of each signal via. A single suitably located stitch can serve both members. [Stackup, exceptions and interface budgets](../../../../references/jlcpcb/README.md#interface-routing-budgets)

Treat the rest of the connector escape as occupied routing space. Check H1 GND pins 18, 21, 24 and 27, clock pin 17, reset pin 28, supply pin 29, and the B.Cu route from U1-88 toward C37/R25. Keep the P/N launch at the controlled width. An off-center landing within the pad can free room at 0.35 mm pitch, and crossing staggered GND via pairs perpendicular to their via-to-via line maximizes clearance before squaring the pair inside the launch boundary. KiCad tests whether the full copper envelope (`centerline ± width/2`) is inside the footprint launch area; an arc or tilted split straddling the boundary picks up trunk spacing. Under the current H1 footprint, south keepout and 0.357 mm trunk-spacing rule, the four interleaved H1 GND vias (`18/21/24/27`) remain pitch-limited to `0.25/0.15 mm`. Where a neighbor is unrouted, check that a legal exit remains. The separate camera reference clock through R24 is single-ended. USB has its own width, resistor-bounded timing sections and in-line ESD pads at D1. Use the USB rows in the rules for that interface.

At `158407e` the front-layer CLK_N and D0_N generator lead-ins touched their respective via lands continuously as each trace left its via. That warrants inspecting the generator boundary. The actual meander arcs began beyond the lands. A later working copy had a different fault on the bottom where the clock-positive tuning loop re-entered its own via after leaving it. All six nets had pad-to-pad connectivity in both cases. The second contact on CLK+ bypassed part of the intended tuning path. In `a0efbc4` the bottom pair exits run directly from U1, all intentional lengthening is a wide-gap (`0.251 mm` same-net copper channel) editable F.Cu clock-pair pattern, and each conductor contacts its via once per face without via hooks. The largest P/N difference was `0.1616 mm` and the group spread was `0.4394 mm` (down from `0.5819 mm` and a `0.109 mm` fold gap at `8b219a7`). Those figures describe this placement. Future routes should use the active rules and their own measured lengths.

U8/L5 and the local camera buck passives were also repositioned during that revision. The fast switch node moved to one side of H1, and the bypass, sense and feedback paths were reworked together. Recheck those paths if a future assignment includes moving that stage.

## Editing a native pattern

The saved board at `8b219a7` is a working KiCad 10 example. Inspect its `(generated ...)` block of type `tuning_pattern` and the tracks/arcs named by its `members` UUIDs. It uses `tuning_mode "diff_pair"`, paired baselines and rounded corners. The saved generator and its physical tracks must describe the same pattern. Keep the baseline endpoints, width/gap, target range, layer and member IDs synchronized. A copied generator referring to stale UUIDs can look correct until it is edited. When creating or rebuilding a generator outside the editor, open tuning properties and exercise a small adjustment on a disposable copy, then reload it and inspect the joins and spacing. Use KiCad's native tuner directly when it can construct the intended pattern.
