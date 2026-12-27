# RESOWares Fulmar v0.1

A 16 × 25 mm [TPS63900](https://www.ti.com/product/TPS63900) buck-boost breakout for breadboarding low-power circuits. It accepts 1.8–5.5 V at VIN and provides two selectable output voltages and a programmable average input current limit.

[KiCad project](design/) · [Schematic](assembly/native/Schematic.pdf) · [Fabrication drawing](manufacturing/native/Fabrication.pdf) · [Assembly drawing](assembly/native/Top.pdf) · [Parts and EIA codes](assembly/#parts-per-board)

<img src="docs/renders/fitted.png" width="25%" alt="Fulmar fitted with the four-pin right-angle header"> <img src="docs/renders/fitted-rear.png" width="25%" alt="Rear showing the resistor table and solder links"> <img src="docs/renders/assembly.png" width="40%" alt="Angled view of the standard 3.3 V assembly">

## PCBWay package

| Download | R1 | Output with EN high | Status |
| --- | --- | --- | --- |
| [Fulmar v0.1 SMD](manufacturing/packages/RESOWares_Fulmar_0.1_SMD.zip) | 36.5 kΩ, 0603 | 3.3 V, MAX | Prototype review |

Unpack the ZIP for Gerbers, plated drills, front stencil, BOM, centroid, schematic and both drawings. [ERC, DRC and schematic parity passed](verification/). Confirm the [JP3 hole rings](manufacturing/#jp3-review) with the fabricator. Supplier review and physical testing are pending.

## First use

With the components facing you and the header at the bottom, the four 2.54 mm pins run left to right.

| 1 · VOUT | 2 · GND | 3 · EN | 4 · VIN |
| --- | --- | --- | --- |
| Regulated output | Common return | Active high | Direct input, 1.8–5.5 V |

**Drive EN or bridge JP1 before use.** JP1 is open by default. For automatic start with the standard build, bridge JP1 and leave the EN header pin undriven. For external control, keep JP1 open and drive EN to a defined level, including during reset.

[Bare front](docs/renders/front.png) · [Rear](docs/renders/rear.png) · [Fitted front](docs/renders/fitted.png) · [Copper traces](docs/routing/Fulmar-SOT89-top-traces.png) · [Ground pours](docs/routing/Fulmar-SOT89-top-pours.png)

## [Configuration](assembly/#configuration)

- R1 and R2 set the high-SEL voltage and input current limit. The rear table gives three combinations. MAX disables the programmable limit. Output capability depends on the input and load.
- R3 selects the low-SEL voltage. The intact link selects 1.8 V. Cut V–S before joining S–G on JP2.
- JP3 connects VIN directly to the converter. Leave the holes empty for the standard build. [Optional TO-92 and SOT-89 arrangements](assembly/#optional-input-parts) share these pads.

## Development

[Set up the tools](docs/development.md) and edit the files in [design](design/).

| Command | Result |
| --- | --- |
| `make open` | Open the KiCad project |
| `make check` | Run electrical, layout, connectivity and assembly checks |
| `make previews` | Render bare, fitted, rear and angled views in `build/previews/` |
| `make pcbway` | Check the board and generate a review ZIP in `build/packages/` |

## PCBWay review

[Fabrication ZIP](manufacturing/native/RESOWares_Fulmar_0.1_PCBWay_Fab_REVIEW.zip) · [Specification](manufacturing/) · [Assembly ZIP](assembly/native/RESOWares_Fulmar_0.1_PCBWay_SMD_REVIEW.zip) · [BOM](assembly/native/BOM.csv) · [Centroid](assembly/native/Placement.csv) · [Assembly instructions](assembly/)

## Licence

© 2026 RESOAuth. The original RESOWares Fulmar design, documentation and project files are licensed under [Creative Commons Attribution-ShareAlike 4.0 International](https://creativecommons.org/licenses/by-sa/4.0/) ([CC BY-SA 4.0](LICENSE)).

Credit [RESOAuth, RESOWares Fulmar v0.1](https://github.com/RESOAuth/resowares-fulmar/tree/v0.1), link the licence and identify changes when sharing adaptations. See [third-party credits](docs/development.md#credits).
