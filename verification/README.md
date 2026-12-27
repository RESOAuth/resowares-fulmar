# RESOWares Fulmar v0.1 verification

KiCad 10.0.9, 27 December 2026. The [electrical rules check](erc.rpt), [saved copper check](drc-saved.rpt) and [refilled board and schematic parity check](drc.rpt) passed under the project rules. Supplier approval, assembly inspection and electrical tests are pending.

## Automated checks

`make check` compares the exported pin assignments with [Nets.txt](Nets.txt), checks the profile origin and drill counts and cross-checks the [schematic BOM](schematic-bom.csv), parts list, placements and stencil. See the [recorded results and source checksum](checks.json).

| Standard assembly | Result |
| --- | --- |
| Fitted references | Five SMT parts plus through-hole J1 |
| Top stencil | C1, C2, L1 and R1 have two apertures each. U1 has twelve. |
| Rear stencil | Empty |
| Plated holes | 6 vias, 7 resistor and JP3 holes, 4 header holes |
| R1 centroid | X 6.66 mm, Y 23.10 mm, 180°, front |

KiCad lists disabled checks in the reports. Enabling missing-courtyard checks separately flagged U2, the optional unpopulated detector that shares JP3. This footprint has no independent tab land or paste. [Inspect the fit](padtest.txt) before using it.

## Additional checks on this revision

These results record separate layout studies. Regenerate or review them after changing the design.

- The [open JP3](JP3-open.rpt) and [open R2 and R3](R2-R3-open.rpt) checks passed on temporary layout copies. Check actual cuts under magnification and with a meter.
- The [legend](Legend-clearances.txt) clears all 32 front and 15 rear mask openings by at least 0.155 mm nominal, rounded to three decimals. See [distances](Spacing.txt) and the [VOUT detail](Fulmar-ink-gap.png).
- [Routing](Routing.txt), [power widths](VIN.txt), [selector via](VSG-via.txt) and [ground return estimates](Ground-review.txt) describe the two-layer layout. The routing studies use the upper-left corner and positive Y down. Production plots and placements use the lower-left corner and positive Y up.
- The shortest front ground path from C1 to the exposed pad runs around L1. Probe directly across C1 and C2 with short ground springs when testing load steps. DC estimates alone cannot predict switching ripple.

## First-board tests

1. With power disconnected, inspect U1 and R1. Check for supply shorts, intact O–I and V–S links, R2 and R3 grounded, and an open EN jumper.
2. Use a current-limited 3.0 V supply, assert EN and check for 3.3 V at a 1 mA load. Keep both optional input parts absent.
3. Check cold starts, shutdown, no-load current and 10–20 µA loads. Test buck, boost, crossover, burst loads and temperature before publishing an output-current rating.
4. Test alternate settings and each optional input part separately. Check the supply remains within the [TPS63900 operating limits](https://www.ti.com/lit/ds/symlink/tps63900.pdf#page=4). Provide external charging and cell protection where needed.
