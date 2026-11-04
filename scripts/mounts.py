"""DXF and CSV of the display's M4 mounting pattern."""
import csv

import ezdxf

from common import CAD, CX, CY, M3, M4, load

LAYERS = {
    "ORIGIN": 7, "PANEL_OUTLINE": 5, "CARRIER_OUTLINE": 3, "M4_MOUNT": 1, "M4_INSERT_OD": 6,
    "REF_MODOS_PLATE_M4_THROUGH": 8, "REF_MODOS_PLATE_M4_HEAD_RECESS": 8, "REF_MODOS_PLATE_OUTLINE": 8,
    "REF_MODOS_FRAME_OUTLINE": 8, "REF_MODOS_M3": 8, "REF_UNIDENTIFIED_EDGE_PARTS": 30, "NOTES": 7,
}
# parts on the left edge of the display, from Assembly.stp
EDGE_PARTS = [(-145.29, -137.29, -12.43, 1.92), (-145.03, -137.13, 5.18, 16.52), (-142.95, -138.41, 18.55, 24.95),
              (-142.95, -138.41, 29.55, 35.95), (-142.95, -138.41, 40.55, 46.95), (-142.85, -128.35, 49.65, 64.35)]
NOTES = ["MODOS GLIDER13 (13.3in mono) - M4 MOUNT PATTERN. Units mm.",
         "VIEW FROM FRONT (screen side). Origin = panel centre. Mirror X to cut from the rear.",
         "Source: Modos-Labs/Glider case/133 Assembly.stp + Back Plate1.stp. Verify with calipers before cutting."]

doc = ezdxf.new("R2010", setup=True)
doc.units = ezdxf.units.MM
msp = doc.modelspace()
for name, color in LAYERS.items():
    doc.layers.add(name, color=color)


def rect(cx, cy, w, h, layer):
    pts = [(cx - w / 2, cy - h / 2), (cx + w / 2, cy - h / 2), (cx + w / 2, cy + h / 2), (cx - w / 2, cy + h / 2)]
    msp.add_lwpolyline(pts, close=True, dxfattribs={"layer": layer})


def cross(x, y, s, layer):
    msp.add_line((x - s, y), (x + s, y), dxfattribs={"layer": layer})
    msp.add_line((x, y - s), (x, y + s), dxfattribs={"layer": layer})


cross(0, 0, 10, "ORIGIN")
rect(0, 0, 285.8, 213.65, "PANEL_OUTLINE")
rect(0, 0, 293.8, 221.65, "CARRIER_OUTLINE")
for part, layer in (("Back Plate1", "REF_MODOS_PLATE_OUTLINE"), ("Frame1", "REF_MODOS_FRAME_OUTLINE")):
    b = load(part).BoundingBox()
    rect(0, 0, b.xlen, b.ylen, layer)
for x, y in M4:
    x, y = x - CX, y - CY
    for r, layer in ((2.0, "M4_MOUNT"), (2.8, "M4_INSERT_OD"), (2.5, "REF_MODOS_PLATE_M4_THROUGH"),
                     (4.1, "REF_MODOS_PLATE_M4_HEAD_RECESS")):
        msp.add_circle((x, y), r, dxfattribs={"layer": layer})
    cross(x, y, 3.0, "M4_MOUNT")
for x, y in M3:
    for r in (1.9, 3.0):
        msp.add_circle((x - CX, y - CY), r, dxfattribs={"layer": "REF_MODOS_M3"})
for x0, x1, y0, y1 in EDGE_PARTS:
    rect((x0 + x1) / 2 - CX, (y0 + y1) / 2 - CY, x1 - x0, y1 - y0, "REF_UNIDENTIFIED_EDGE_PARTS")
for i, line in enumerate(NOTES):
    msp.add_text(line, height=3.5, dxfattribs={"layer": "NOTES", "insert": (-148, 122 + (2 - i) * 6)})
doc.saveas(CAD / "glider13_m4_mounts_front_view.dxf")

with open(CAD / "glider13_m4_positions.csv", "w", newline="") as f:
    w = csv.writer(f)
    w.writerow(["id", "x_front_mm", "y_front_mm", "x_rear_view_mm", "y_rear_view_mm", "x_modos_cad_mm", "y_modos_cad_mm"])
    for n, (x, y) in enumerate(M4, 1):
        w.writerow([f"M4-{n:02d}", f"{x - CX:.3f}", f"{y - CY:.3f}", f"{CX - x:.3f}", f"{y - CY:.3f}", f"{x:.1f}", f"{y:.1f}"])
