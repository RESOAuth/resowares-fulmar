# Developing Fulmar v0.1

Open [RESOWares-Fulmar.kicad_pro](../design/RESOWares-Fulmar.kicad_pro) in KiCad 10. The symbol and footprint tables use project-relative paths. The five local STEP models cover the standard build. The optional detector uses KiCad’s SOT-89-3 model from the installed 3D library.

## Tools

Use KiCad 10 with `kicad-cli` on PATH, GNU Make and Python 3.12 or later. Run the commands from the repository root. The review files were generated with KiCad 10.0.9 and Python 3.12. The PDF drawings use ReportLab.

```sh
make setup
make check
make previews
make pcbway
```

Use `make setup PYTHON=python3.12` to select a specific interpreter. `make open` uses the macOS file association or the `kicad` executable on Linux. On other systems, run `python scripts/fulmar.py check` from a Python environment with [the drawing dependency](../scripts/requirements.txt).

## Updating a build

1. Edit the [schematic](../design/RESOWares-Fulmar.kicad_sch), update the [board](../design/RESOWares-Fulmar.kicad_pcb) and refill the zones. Check [parts.csv](../assembly/parts.csv) and [the expected pin assignments](../verification/Nets.txt) against any intentional changes.
2. Run `make check`. The script works on a temporary copy, so a refill cannot alter the source. A failed check stops the build. Use only the results of a successful run.
3. Run `make previews`. The script omits paste and unused models in temporary render copies only. Review the four images in `build/previews/`. The published close-ups and routing illustrations are separate design studies.
4. Run `make pcbway`. This repeats verification and generates the plots, drawings and order archives. Review `build/verification/`, `build/manufacturing/`, `build/assembly/` and `build/packages/` before updating the corresponding tracked files in `verification/`, `manufacturing/native/`, `assembly/native/` and `manufacturing/packages/`.
5. Inspect the plots in GerbView and confirm U1 orientation, R1 placement and all four copper links. Check supplier artwork before ordering. The drawing dimensions, part outlines and constraints in the scripts describe v0.1. Review them for any new revision.

The build selects fitted parts from the schematic and full position export, then checks their centres against the paste Gerber. Keep the axial holes and the 0603 lands on R1. Both `--smd-only` and `--exclude-fp-th` omit this hybrid footprint from KiCad’s CSV.

## Credits

The original Fulmar files use [CC BY-SA 4.0](../LICENSE). The [open source hardware gear](https://oshwa.org/resources/open-source-hardware-logo/) was designed by Macklin Chaffee. The board uses a monochrome adaptation for the rear legend. The RESOAuth lion is adapted for single-colour printing. The optional KiCad model is referenced externally and remains subject to the [KiCad library licence](https://www.kicad.org/libraries/license/). Product names and marks belong to their respective owners.
