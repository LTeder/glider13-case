"""DXF and CSV of the display's M4 inserts, for designing other cases."""
import csv

import ezdxf

from common import CAD, CX, CY, M3, M4, load


def rect(msp, w, h, layer):
    pts = [(-w / 2, -h / 2), (w / 2, -h / 2), (w / 2, h / 2), (-w / 2, h / 2)]
    msp.add_lwpolyline(pts, close=True, dxfattribs={"layer": layer})


if __name__ == "__main__":
    doc = ezdxf.new("R2010")
    doc.units = ezdxf.units.MM
    msp = doc.modelspace()
    for name, color in {"PANEL": 5, "DISPLAY_BODY": 3, "M4_INSERTS": 1, "MODOS_PLATE": 8, "MODOS_M3": 8, "NOTES": 7}.items():
        doc.layers.add(name, color=color)
    rect(msp, 285.8, 213.65, "PANEL")
    rect(msp, 293.8, 221.65, "DISPLAY_BODY")
    b = load("Back Plate1").BoundingBox()
    rect(msp, b.xlen, b.ylen, "MODOS_PLATE")
    for x, y in M4:
        msp.add_circle((x - CX, y - CY), 2.0, dxfattribs={"layer": "M4_INSERTS"})
    for x, y in M3:
        msp.add_circle((x - CX, y - CY), 1.9, dxfattribs={"layer": "MODOS_M3"})
    note = "Viewed from the screen side, mm, origin at panel centre. Mirror X to work from the back."
    msp.add_text(note, height=3.5, dxfattribs={"layer": "NOTES", "insert": (-146, 120)})
    doc.saveas(CAD / "m4_inserts_front_view.dxf")

    with open(CAD / "m4_inserts.csv", "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["id", "x_front_mm", "y_front_mm", "x_rear_view_mm", "y_rear_view_mm"])
        for n, (x, y) in enumerate(M4, 1):
            w.writerow([f"M4-{n:02d}", f"{x - CX:.3f}", f"{y - CY:.3f}", f"{CX - x:.3f}", f"{y - CY:.3f}"])
    print(f"{len(M4)} inserts written")
