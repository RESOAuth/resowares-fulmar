# RESOWares Fulmar v0.1 assembly

[Assembly package](native/RESOWares_Fulmar_0.1_PCBWay_SMD_REVIEW.zip) · [Schematic](native/Schematic.pdf) · [Placement drawing](native/Top.pdf) · [BOM](native/BOM.csv) · [Centroid](native/Placement.csv) · [Stencil](native/Top-paste.gtp)

## Parts per board

| References | Qty | Value | Board code | Package | Manufacturer | Part number |
| --- | ---: | --- | --- | --- | --- | --- |
| C1, C2 | 2 | 22 µF, 6.3 V, ±20%, X7R | 226 | 1206 | TDK | CGA5L1X7R0J226M160AC |
| L1 | 1 | 2.2 µH | 2R2 | 2.5 × 2.0 mm | Murata | DFE252010F-2R2M=P2 |
| R1 | 1 | 36.5 kΩ, 1% | 36K5 | 0603 | Yageo | RC0603FR-0736K5L |
| U1 | 1 | TPS63900 | TPS63900 | WSON-10, DSK | Texas Instruments | TPS63900DSKR |
| J1 | 1 | 4-way right angle | — | 2.54 mm through-hole | Würth Elektronik | 61300411021 |

The 226 and 2R2 markings identify the passive values. The resistor codes in the rear table use K as the decimal point in kΩ. Order by part number.

## Placement

- Reflow C1, C2, L1, R1 and U1 on the front. Fit J1 separately after reflow, with the long pins pointing beyond the short edge. Pin 1 is the square VOUT pad.
- The centroid uses millimetres from the lower left when viewed from above, positive Y upwards and KiCad angles in degrees counterclockwise. Confirm U1 pin 1 at the upper right of the IC, under the triangle.
- Ground the exposed U1 pad. Its two stencil windows and ten leads account for 12 of 20 front paste openings. There is no rear paste.
- **Fit R1 on the central 0603 lands.** Its axial holes share the footprint. A KiCad SMD-only export drops R1. The supplied placement file includes it. Leave both R1 holes empty.
- Leave R2, R3, U2 and JP3 unpopulated. Retain the R2, R3, V–S and O–I copper links. Leave JP1 open.

## Configuration

Disconnect power before cutting links or changing resistors. Verify isolation with a meter, then fit the new part. Use one resistor per position, 1% or better, with short leads. Never power up with an open CFG pin. U1 samples the resistors at start-up.

| R1 | VOUT with SEL high | R2 | Average input limit |
| --- | ---: | --- | ---: |
| 36K5 | 3.3 V | ZERO, link intact | MAX |
| 30K1 | 3.2 V | 5K11 | 2.5 mA |
| 1K15 | 2.0 V | 6K49 | 1 mA |
| 30K1 | 3.2 V | 2K74 | 10 mA |

The first three combinations are printed on the rear. The 10 mA example uses a 2.74 kΩ resistor. Cut the front R2 bridge before fitting any non-zero R2. R1 and R2 accept either 0603 or axial resistors on 10.16 mm centres. Remove the existing R1 before fitting an alternative.

MAX disables the programmable average input limit. The converter retains internal switch protection. A sustained load above the available power pulls VOUT down. See [TI tables 7-2 and 7-3](https://www.ti.com/lit/ds/symlink/tps63900.pdf#page=14) for all resistor combinations.

| Control | Default | Change |
| --- | --- | --- |
| JP1 · EN | Open | Drive EN externally or bridge for always-on operation with no external drive. |
| JP2 · SEL | V–S linked | Cut V–S, check for isolation and bridge S–G for the R3 preset. Joining all three shorts VIN to ground. |
| R3 · CFG3 | Rear link, 1.8 V | For a 2.0 V alternate, cut the rear R3 link and fit 511 Ω, 0603. The input limit stays the same. |
| JP3 · O/I/G | O–I linked | Keep intact for direct input. Cut only to insert a regulator between I and O. |

[Selector close-up](../docs/renders/selector.png) · [O/I/G pads](../docs/renders/pads.png) · [Pin assignments](../verification/Nets.txt)

## Optional input parts

The two alternatives share copper and are for hand-fit trials. Fit only one at a time. Neither is included in the assembly order.

**MCP1702, TO-92.** Remove power, cut the rear O–I link and check isolation before fitting. From the top of the board down, O is pin 3 (regulator output), I is pin 2 (raw input) and G is pin 1 (ground). Form the leads for 1.50 mm pitch. C1 now sits on the regulator output. Provide local input bypass across I and G as required by the [MCP1702 data sheet](https://ww1.microchip.com/downloads/aemDocuments/documents/APID/ProductDocuments/DataSheets/MCP1702-Data-Sheet-DS20002008.pdf). JP1 connects EN to the regulated rail for automatic start. Keep elevated raw VIN away from EN. Check output headroom, dissipation and stability before loading.

**TC54VC2102EMB713, SOT-89.** Keep O–I intact, JP1 open and the EN header undriven. Pin 1 drives EN, pin 2 and the tab connect to I, and pin 3 goes to G. Use a direct 1.8–5.5 V supply. The [trial position](../docs/renders/detector.png) offsets the body 0.23 mm towards O. Estimated clearance from the widest tab to exposed G is only 0.215 mm before tolerances. The tab can overlap O and solder can wick into I. Check [the package](https://ww1.microchip.com/downloads/aemDocuments/documents/MSLD/ProductDocuments/DataSheets/20001434K.pdf#page=11), seating, shorts and restart behaviour on hardware. The detector controls EN and leaves residual battery drain.
