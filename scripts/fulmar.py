"""Regenerate the Fulmar v0.1 prototype checks, plots and assembly package."""
import argparse
import csv
import hashlib
import json
import re
import shutil
import subprocess
import tempfile
import xml.etree.ElementTree as ET
from collections import Counter, defaultdict
from pathlib import Path
from zipfile import ZIP_DEFLATED, ZipFile

ROOT = Path(__file__).resolve().parents[1]
BUILD = ROOT / "build"
NAME = "RESOWares-Fulmar"
PCB, SCH = NAME + ".kicad_pcb", NAME + ".kicad_sch"
PACKAGE = "RESOWares_Fulmar_0.1"
LAYERS = "F.Cu,B.Cu,F.Mask,B.Mask,F.Silkscreen,B.Silkscreen,F.Paste,B.Paste,Edge.Cuts"


def require(ok, detail):
    if not ok:
        raise SystemExit(detail)


def cli(directory, *args):
    result = subprocess.run(["kicad-cli", *args], cwd=directory, text=True,
                            stdout=subprocess.PIPE, stderr=subprocess.PIPE)
    if result.returncode:
        details = ""
        if "-o" in args:
            output = directory / args[args.index("-o") + 1]
            if output.is_file() and output.suffix == ".rpt":
                details = output.read_text()
        raise SystemExit(f"{result.args} failed\n{result.stdout}\n{result.stderr}\n{details}")
    return result.stdout.strip()


def rows(path):
    with path.open(newline="", encoding="utf-8-sig") as f:
        return list(csv.DictReader(f))


def keyed(path, key):
    records = rows(path)
    index = {r[key]: r for r in records}
    require(len(index) == len(records), f"Duplicate reference in {path}")
    return index


def rules(work, checks):
    """Use KiCad's project rules and check the saved and recalculated zones."""
    cli(work, "sch", "erc", "--exit-code-violations", "-o", checks / "erc.rpt", SCH)
    for name, flags in (("drc-saved", []), ("drc", ["--refill-zones", "--save-board"])):
        cli(work, "pcb", "drc", "--all-track-errors", "--schematic-parity",
            "--exit-code-violations", *flags, "-o", checks / (name + ".rpt"), PCB)
    cli(work, "sch", "export", "netlist", "--format", "kicadxml", "-o", "net.xml", SCH)
    nets = {}
    for net in ET.parse(work / "net.xml").findall("nets/net"):
        nets[net.get("name").lstrip("/")] = sorted(
            n.get("ref") + "." + n.get("pin") for n in net.findall("node"))
    net_text = "".join(f"{n:<10} {', '.join(v)}\n" for n, v in sorted(nets.items()))
    (checks / "Nets.txt").write_text(net_text)
    require(net_text == (ROOT / "verification/Nets.txt").read_text(),
            "Net assignments changed. Compare the schematic to verification/Nets.txt before export.")


def drills(file):
    tools = {}
    holes = []
    for line in file.read_text().splitlines():
        if m := re.fullmatch(r"(T\d+)C([\d.]+)", line):
            tools[m[1]] = float(m[2])
        elif line in tools:
            diameter = tools[line]
        elif m := re.fullmatch(r"X([-\d.]+)Y([-\d.]+)", line):
            holes.append((float(m[1]), float(m[2]), diameter))
    require(Counter(d for x, y, d in holes) == {0.3: 6, 0.9: 7, 1.1: 4}, "Check drill sizes")
    require(sorted((x, y) for x, y, d in holes if d == 1.1) ==
            [(4.19, 1.9), (6.73, 1.9), (9.27, 1.9), (11.81, 1.9)], "Check J1 or drill origin")
    require(sorted(y for x, y, d in holes if x == 14.25 and d == 0.9) ==
            [6.03, 7.53, 9.03], "Check JP3 holes")
    return holes


def plot(work, fab):
    cli(work, "pcb", "export", "gerbers", "--use-drill-file-origin",
        "--layers", LAYERS, "-o", str(fab) + "/", PCB)
    cli(work, "pcb", "export", "drill", "--drill-origin", "plot", "--generate-tenting",
        "-o", str(fab) + "/", PCB)
    profile = next(fab.glob("*.gm1")).read_text()
    points = re.findall(r"X(-?\d+)Y(-?\d+)", profile)
    bounds = [(min(v), max(v)) for v in (list(map(int, a)) for a in zip(*points))]
    require(bounds == [(0, 16000000), (0, 25000000)], "Check profile and plot origin")
    return drills(fab / (NAME + ".drl"))


def stencil(fab):
    """Group KiCad X2 flashes by reference. Units are integer nanometres."""
    top = next(fab.glob("*.gtp")).read_text()
    bottom = next(fab.glob("*.gbp")).read_text()
    require("%MOMM*%" in top and "%FSLAX46Y46*%" in top, "Unexpected Gerber units")
    require("G36*" not in top + bottom and "D03*" not in bottom, "Review stencil geometry")
    flashes = defaultdict(list)
    ref = None
    for line in top.splitlines():
        if line.startswith("%TO.C,"):
            ref = line[6:-2]
        elif line == "%TD*%":
            ref = None
        elif line.endswith("D03*"):
            xy = re.fullmatch(r"X(-?\d+)Y(-?\d+)D03\*", line)
            require(ref and xy, f"Unrecognised paste flash {line}")
            flashes[ref].append(tuple(map(int, xy.groups())))
    require({k: len(v) for k, v in flashes.items()} ==
            {"C1": 2, "C2": 2, "L1": 2, "R1": 2, "U1": 12}, "Unexpected stencil contents")
    return flashes


def placements(work, checks, assy, fab):
    # The 0603 R1 shares its footprint with axial holes. Never filter for SMD-only.
    cli(work, "pcb", "export", "pos", "--format", "csv", "--units", "mm", "--side", "both",
        "--use-drill-file-origin", "--exclude-dnp", "-o", "positions.csv", PCB)
    cli(work, "sch", "export", "bom", "--exclude-dnp", "--fields",
        "Reference,Value,MPN,Footprint", "-o", checks / "schematic-bom.csv", SCH)
    pos = keyed(work / "positions.csv", "Ref")
    bom = keyed(checks / "schematic-bom.csv", "Reference")
    paste = stencil(fab)
    parts = {}
    for part in rows(ROOT / "assembly/parts.csv"):
        refs = part["Designator"].split(",")
        require(len(refs) == int(part["Quantity"]), "Incorrect BOM quantity")
        for ref in refs:
            require(ref not in parts, f"Duplicate BOM reference {ref}")
            parts[ref] = part
    require(set(pos) == set(bom) == set(parts) == set(paste) | {"J1"}, "Fitted parts disagree")
    require(parts["R1"]["MPN"] == "RC0603FR-0736K5L", "Check the 36.5k SMD default")
    for ref, part in parts.items():
        require(part["MPN"] == bom[ref]["MPN"] and part["Value"] == bom[ref]["Value"]
                and pos[ref]["Val"] == part["Value"] and pos[ref]["Side"] == "top"
                and bom[ref]["Footprint"].split(":")[-1] == pos[ref]["Package"]
                and part["Process"] == ("SMT" if ref in paste else "THT"),
                f"Check BOM, side and footprint for {ref}")
    with (assy / "Placement.csv").open("w", newline="") as out:
        writer = csv.writer(out)
        writer.writerow(["Designator", "Mid X (mm)", "Mid Y (mm)", "Layer", "Rotation (deg CCW)", "MPN"])
        for ref, pads in sorted(paste.items()):
            p = pos[ref]
            for col, axis in zip(("PosX", "PosY"), zip(*pads)):
                require(abs(sum(axis) / len(axis) - float(p[col]) * 1e6) < 1,
                        f"{ref} placement does not match its stencil centre")
            writer.writerow([ref, p["PosX"], p["PosY"], "Top", p["Rot"], parts[ref]["MPN"]])
    shutil.copyfile(ROOT / "assembly/parts.csv", assy / "BOM.csv")
    shutil.copyfile(next(fab.glob("*.gtp")), assy / "Top-paste.gtp")
    return {r: len(v) for r, v in sorted(paste.items())}


def archive(path, files):
    with ZipFile(path, "w", compression=ZIP_DEFLATED) as z:
        for file in sorted(files):
            z.write(file, file.name)
    with ZipFile(path) as z:
        require(z.testzip() is None and len(z.namelist()) == len(set(z.namelist())),
                f"Invalid archive {path}")


def package(work, fab, assy, packages, holes):
    from drawings import drawings
    cli(work, "sch", "export", "pdf", "--exclude-pdf-property-popups", "--exclude-pdf-metadata",
        "-o", assy / "Schematic.pdf", SCH)
    drawings(fab, assy, holes, rows(assy / "Placement.csv"))
    gerbers = [f for f in fab.iterdir() if f.suffix in
               {".gtl", ".gbl", ".gts", ".gbs", ".gto", ".gbo", ".gm1", ".gtp", ".drl"}]
    require(len(gerbers) == 9, "Missing or unexpected fabrication layers")
    bare = fab / f"{PACKAGE}_PCBWay_Fab_REVIEW.zip"
    archive(bare, gerbers)
    assembly_files = [assy / f for f in ("BOM.csv", "Placement.csv", "Schematic.pdf", "Top.pdf")]
    archive(assy / f"{PACKAGE}_PCBWay_SMD_REVIEW.zip", assembly_files + [assy / "Top-paste.gtp"])
    archive(packages / f"{PACKAGE}_SMD.zip", assembly_files + [bare, fab / "Fabrication.pdf"])


def previews(work, output):
    # Only these disposable preview copies omit paste and unpopulated 3D models.
    source = (work / PCB).read_text().replace('(color "Black")', '(color "#060912F9")')
    source = source.replace(' "F.Mask" "F.Paste")', ' "F.Mask")')
    for name, side, bare, angle in (("front", "top", True, False), ("rear", "bottom", True, False),
                                     ("fitted", "top", False, False), ("assembly", "top", False, True)):
        view = re.sub(r'\(model ".*?\n\t\t\)',
                      lambda m: "" if bare or "SOT-89-3.step" in m[0] else m[0], source, flags=re.S)
        board = work / (name + ".kicad_pcb")
        board.write_text(view)
        h, zoom, pan = (1580, ".898734", "0,0,0") if bare else (2000, ".71", "0,2.04,0")
        extra = []
        if angle:
            h, zoom, pan = 1840, ".676", "-.72,2.47,0"
            extra = ["--rotate", "-26,12,23", "--perspective"]
        cli(work, "pcb", "render", "--side", side, "--use-board-stackup-colors",
            "--background", "transparent", "--zoom", zoom, "--pan", pan, *extra,
            "-w", "1520" if angle else "1030", "-h", str(h), "--light-camera", ".102",
            "--light-top", ".435", "--light-bottom", ".435", "--light-side", ".25",
            "-o", output / (name + ".png"), board)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action", choices=["check", "previews", "pcbway"])
    action = parser.parse_args().action
    BUILD.mkdir(exist_ok=True)
    with tempfile.TemporaryDirectory(dir=BUILD) as tmp:
        temp = Path(tmp)
        work = temp / "design"
        shutil.copytree(ROOT / "design", work, ignore=shutil.ignore_patterns(
            "*.kicad_prl", "*.lck", "*-backups", "_autosave-*"))
        if action == "previews":
            out = BUILD / "previews"
            out.mkdir(exist_ok=True)
            previews(work, out)
            return
        paths = [temp / n for n in ("verification", "manufacturing", "assembly", "packages")]
        checks, fab, assy, packages = paths
        for directory in paths:
            directory.mkdir()
        rules(work, checks)
        holes = plot(work, fab)
        counts = placements(work, checks, assy, fab)
        summary = {"kicad": cli(work, "version"), "plated_holes": len(holes),
                   "paste_apertures": counts, "origin_mm": "bottom left, Y up",
                   "pcb_sha256": hashlib.sha256((ROOT / "design" / PCB).read_bytes()).hexdigest()}
        (checks / "checks.json").write_text(json.dumps(summary, indent=2) + "\n")
        if action == "pcbway":
            package(work, fab, assy, packages, holes)
        for directory in (paths if action == "pcbway" else [checks]):
            shutil.copytree(directory, BUILD / directory.name, dirs_exist_ok=True)
        print("ERC, DRC, schematic parity, pin nets, drills, BOM and 5 top placements passed.")


if __name__ == "__main__":
    main()
