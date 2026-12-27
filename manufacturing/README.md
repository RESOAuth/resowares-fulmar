# RESOWares Fulmar v0.1 fabrication

[Complete PCBWay review package](packages/RESOWares_Fulmar_0.1_SMD.zip) · [Fabrication drawing](native/Fabrication.pdf) · [Gerbers and drills](native/RESOWares_Fulmar_0.1_PCBWay_Fab_REVIEW.zip) · [Assembly](../assembly/)

Unpack the complete package. Use its inner fabrication ZIP for PCB upload. Supply the BOM, placement CSV and all three PDFs for assembly. The top paste layer in the fabrication ZIP matches the [separate stencil](../assembly/native/Top-paste.gtp). No production order has been placed as part of this review.

| Order field | Specification |
| --- | --- |
| Board | 16 × 25 mm on the profile centreline, R1.65 corners, routed, unplated edges |
| Stack | Two-layer FR-4, 1.60 mm, 1 oz finished copper per side |
| Finish | ENIG, black solder mask and white legends on both sides |
| Minimum track / spacing | 6/6 mil. Actual minima are 0.200 / 0.160 mm. |
| Smallest drill | 0.30 mm. Tent all six vias on both faces. No filling or capping. |
| Plated component holes | Four Ø1.10 mm for J1 and seven Ø0.90 mm for R1, R2 and JP3. Keep all eleven open. |
| Panel | Confirm rails, fiducials and tab positions for machine assembly. Keep tabs away from J1 and JP3. |

## JP3 review

Ask PCBWay to confirm the three Ø0.90 mm finished component holes on 1.50 mm pitch with a 1.20 mm pad height. This gives a 0.15 mm nominal ring on the short axis. The [component-hole guidance in row 17](https://www.pcbway.com/capabilities.html) differs from the general via ring guidance. Request approval before resizing the holes or pads.

Preserve the 0.30 mm gaps between the O/I/G rows and the exposed 0.75 mm rear O–I bridge. The closest rear copper gap is 0.160 mm between VIN_RAW and the G pad. Review the [mask and legend proof](../verification/Spacing.txt) around O/I/G, the 5.5 V decimal and the rear logos before fabrication.

## Electrical test

Test VIN_RAW, VIN and SEL as one group. CFG2, CFG3 and GND form a second group. EN and CFG1 remain separate. Retain the 0.20 mm links at R2, R3 and V–S. Leave JP1 open.

All plots, plated drills and placements share the lower-left origin. The KiCad job file includes the width of the outline stroke. Use the Edge.Cuts centreline for the finished dimensions.
