"""Paths, Modos coordinates and small helpers shared by the scripts."""
from pathlib import Path

import cadquery as cq

ROOT = Path(__file__).resolve().parent.parent
REF, PRINTS, CAD = ROOT / "reference/modos", ROOT / "prints", ROOT / "cad"

CX, CY = 3.7, 1.425                     # panel centre in Modos CAD coordinates

# all 15 M4 inserts in the display
M4 = [(-120.2, -86.4), (3.7, -86.4), (127.6, -86.4), (-120.2, -28.4), (-33.8, -28.4),
      (41.2, -28.4), (115.1, -28.4), (3.7, -2.0), (127.6, -2.0), (-33.8, 46.6),
      (41.2, 46.6), (3.7, 57.2), (120.6, 57.2), (-120.2, 89.2), (138.6, 89.2)]
# M3 screws joining plate and frame
M3 = [(-132.2, -109.2), (-42.2, -109.2), (49.6, -109.2), (139.6, -109.2), (-143.0, -98.4),
      (150.4, -98.4), (-143.0, -18.4), (150.4, -18.4), (-143.0, 101.2), (150.4, 101.2),
      (-132.2, 112.0), (-42.2, 112.0), (49.6, 112.0), (139.6, 112.0)]


def load(name):
    return cq.importers.importStep(str(REF / f"{name}.stp")).val()


def box(x0, x1, y0, y1, z0, z1):
    return cq.Workplane("XY").box(x1 - x0, y1 - y0, z1 - z0, centered=False).translate((x0, y0, z0)).val()


def save_stl(shape, name):
    b = shape.BoundingBox()
    cq.exporters.export(shape, str(PRINTS / f"{name}.stl"), tolerance=0.02, angularTolerance=0.1)
    ok = shape.isValid() and len(shape.Solids()) == 1
    print(f"{name}: {b.xlen:.1f} x {b.ylen:.1f} mm, {shape.Volume():.0f} mm3, {'ok' if ok else 'BROKEN'}")
