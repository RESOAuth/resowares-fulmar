"""Fulmar v0.1 review drawings from the front mask, plated drills and SMT positions."""
import re

from reportlab.lib.colors import HexColor
from reportlab.lib.pagesizes import A4, landscape
from reportlab.pdfgen.canvas import Canvas

NAVY = "#152D40"
TEAL = "#006B65"
GRAY = "#405B6C"
GOLD = "#E7B950"
WHITE = "#FFFFFF"
PALE = "#EDF4F6"
RULE = "#CBDAE0"
X, Y, SCALE = 67, 95, 15.2


def label(c, x, y, text, size=10, colour=NAVY, bold=False, centre=False):
    c.setFont("Helvetica-Bold" if bold else "Helvetica", size)
    c.setFillColor(HexColor(colour))
    (c.drawCentredString if centre else c.drawString)(x, y, text)


def line(c, x, y, x2, y2, colour=RULE, width=0.75):
    c.setStrokeColor(HexColor(colour))
    c.setLineWidth(width)
    c.line(x, y, x2, y2)


def panel(c, x, y, w, h, colour, radius=0):
    c.setFillColor(HexColor(colour))
    c.roundRect(x, y, w, h, radius, fill=1, stroke=0)


def table(c, y, headings, data, widths):
    left = 356
    panel(c, left, y - 6, sum(widths), 22, NAVY)
    for i, row in enumerate([headings] + data):
        x = left
        if i and i % 2:
            panel(c, x, y - 6, sum(widths), 22, PALE)
        for j, (field, width) in enumerate(zip(row, widths)):
            label(c, x + 8, y + 1, field, 9.3, WHITE if not i else NAVY, not i or not j)
            x += width
        y -= 22
    line(c, left, y + 16, left + sum(widths), y + 16)


def board(c, mask, holes, placements):
    c.saveState()
    c.translate(X, Y)
    c.scale(SCALE, SCALE)
    panel(c, 0, 0, 16, 25, "#223744", 1.65)
    if placements:
        regions = re.findall(r"G36\*(.*?)G37\*", mask, re.S)
        if len(regions) != 32 or "G02*" in mask or "G03*" in mask:
            raise ValueError("Review front mask geometry for the assembly drawing")
        c.setFillColor(HexColor(GOLD))
        for region in regions:
            path = c.beginPath()
            for x, y, cmd in re.findall(r"X(-?\d+)Y(-?\d+)D0([12])", region):
                (path.moveTo if cmd == "2" else path.lineTo)(int(x) / 1e6, int(y) / 1e6)
            path.close()
            c.drawPath(path, fill=1, stroke=0)
    for x, y, diameter in holes:
        colour = {0.3: "#77D3CE", 0.9: GOLD, 1.1: WHITE}[diameter] if not placements else WHITE
        c.setFillColor(HexColor(colour))
        c.circle(x, y, diameter / 2, fill=1, stroke=0)
    if placements:
        bodies = {"R1": (1.6, .8), "C1": (1.6, 3.2), "C2": (1.6, 3.2),
                  "U1": (2.5, 2.5), "L1": (2.5, 2)}
        for p in placements:
            ref = p["Designator"]
            x, y = float(p["Mid X (mm)"]), float(p["Mid Y (mm)"])
            w, h = bodies[ref]
            panel(c, x - w/2, y - h/2, w, h, TEAL, .10)
            label(c, x, y - .19, ref, .55, WHITE, True, True)
            if ref == "U1":
                c.setFillColor(HexColor(WHITE))
                c.circle(x + .89, y + .89, .15, fill=1, stroke=0)
        label(c, 5.33, 12.4, "U1 pin 1", .58, WHITE, True, True)
        line(c, 6.65, 12.2, 6.26, 10.7, WHITE, .05)
        label(c, 6.66, 18.6, "R2   /   LINK", .56, WHITE, True, True)
        label(c, 12.65, 10.22, "U2   /   DNP", .54, WHITE, True, True)
        label(c, 12.65, 4.5, "JP3   /   EMPTY", .54, WHITE, True, True)
    else:
        label(c, 6.66, 22.9, "R1", .62, WHITE, True, True)
        label(c, 6.66, 19.9, "R2", .62, WHITE, True, True)
        for name, y in zip("OIG", [9.03, 7.53, 6.03]):
            label(c, 12.9, y - .2, name, .6, WHITE, True, True)
        label(c, 8, 4.36, "J1   /   2.54 PITCH", .54, WHITE, True, True)
    for x, value in zip([4.19, 6.73, 9.27, 11.81], ["VOUT", "GND", "EN", "VIN"]):
        label(c, x, 3.16, value, .50, WHITE, True, True)
    c.restoreState()
    right, top = X + SCALE*16, Y + SCALE*25
    for x in [X, right]:
        line(c, x, top - 1, x, top + 21, GRAY)
    for y in [Y, top]:
        line(c, X - 22, y, X + 1, y, GRAY)
    line(c, X, top + 15, right, top + 15, GRAY)
    line(c, X - 16, Y, X - 16, top, GRAY)
    label(c, X + 8*SCALE, top + 19, "16.00", 9, GRAY, True, True)
    c.saveState()
    c.translate(X - 21, Y + 12.5*SCALE)
    c.rotate(90)
    label(c, 0, 0, "25.00", 9, GRAY, True, True)
    c.restoreState()


def drawings(fab, assy, holes, placements):
    mask = next(fab.glob("*.gts")).read_text()
    for top in (False, True):
        title = "Top assembly" if top else "Fabrication"
        c = Canvas(str(assy / "Top.pdf" if top else fab / "Fabrication.pdf"),
                   pagesize=landscape(A4), invariant=True)
        c.setTitle("RESOWares Fulmar v0.1 | " + title)
        c.setAuthor("RESOAuth")
        label(c, 36, 551, "RESOWares  /  Fulmar", 21, NAVY, True)
        label(c, 356, 551, title, 21, NAVY, True)
        label(c, 671, 553, "v0.1    /    FOR REVIEW", 11, TEAL, True)
        line(c, 36, 529, 806, 529, TEAL, 1.3)
        board(c, mask, holes, placements if top else [])
        label(c, 189, 69, "COMPONENT SIDE    /    FRONT", 9, GRAY, True, True)
        if top:
            label(c, 356, 488, "Five SMT placements", 15, NAVY, True)
            data = [[p["Designator"], p["MPN"], *(f"{float(p[k]):.2f}" for k in
                    ["Mid X (mm)", "Mid Y (mm)"]), str(int(float(p["Rotation (deg CCW)"]))) + "°"]
                    for p in placements]
            table(c, 455, ["Part", "Order code", "X", "Y", "CCW"], data, [48, 199, 63, 63, 77])
            sections = [
                ("Orientation and paste", [
                    "U1 pin 1 faces the upper right, beside the triangle. Ground the exposed pad.",
                    "Use 20 front paste openings, including two on the U1 centre pad. No rear paste.",
                    "Fit R1 as a 36.5 kOhm, 1% 0603. Leave its two axial holes empty."]),
                ("Links and optional parts", [
                    "Leave JP1 open. Preserve V-S on JP2, O-I on JP3 and both R2 and R3 links.",
                    "Leave U2 and JP3 empty. Keep solder off the cuttable links.",
                    "J1 is through-hole. Fit after reflow with pins pointing out past the lower edge."]),
                ("First power-up", [
                    "Check for shorts before power-up. Drive EN high for the 3.3 V default.",
                    "Use a current-limited supply. MAX disables the programmable input limit."])]
        else:
            label(c, 356, 488, "Plated drill schedule", 15, NAVY, True)
            table(c, 455, ["Feature", "Qty", "Diameter", "Treatment"], [
                ["Vias", "6", "0.30", "Tent both sides"],
                ["R1 and R2", "4", "0.90", "Keep open"],
                ["JP3", "3", "0.90", "Keep open"],
                ["J1", "4", "1.10", "Keep open"]], [128, 65, 98, 159])
            sections = [
                ("Board construction", [
                    "Two-layer FR-4, 1.60 mm, 1 oz per side, ENIG, black mask and white legends.",
                    "Route the outline on its centreline. Four R1.65 corners. No edge plating.",
                    "Use 6/6 mil track and spacing. Leave all six vias unfilled and uncapped."]),
                ("Confirm JP3 before fabrication", [
                    "O, I and G are on 1.50 mm pitch. Confirm the 0.15 mm nominal short-axis ring.",
                    "Preserve 0.30 mm between pad rows and the 0.75 mm rear O-I copper link.",
                    "Request approval before changing the holes, openings, pads or legends."]),
                ("Bare-board continuity", [
                    "VIN_RAW, VIN and SEL form one group. GND, CFG2 and CFG3 form another.",
                    "Keep EN isolated from VIN. Keep panel tabs away from JP3 and J1."])]
        for (heading, lines), y in zip(sections, [311, 223, 135]):
            label(c, 356, y, heading, 13, TEAL, True)
            for i, message in enumerate(lines):
                label(c, 356, y - 19 - 15*i, message, 10.2, GRAY)
        line(c, 36, 47, 806, 47)
        label(c, 36, 26, "RESOAuth    /    TPS63900    /    DIRECT INPUT", 9, TEAL, True)
        label(c, 356, 26, "mm    /    Origin at lower left    /    +Y upwards    /    Do not scale drawing",
              9, GRAY, True)
        c.save()
