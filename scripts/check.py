"""Fit checks for the back plate against Modos's CAD.

Usage: python scripts/check.py [path to Modos Assembly.stp]
"""
import sys

import cadquery as cq

import plate
from common import M3, REAR, cyl, load

INSERT_DEPTH, TO_GLASS = 3.0, 4.0       # from the display's rear face
MIN_GAP = 0.5
failed = []


def check(label, ok, detail=""):
    print(f"{'pass' if ok else 'FAIL'}  {label} {detail}")
    if not ok:
        failed.append(label)


body = plate.build()
left, right = plate.split(body)
check("one solid each", all(s.isValid() and len(s.Solids()) == 1 for s in (body, left, right)))
check("halves do not overlap", left.intersect(right).Volume() < 1e-3)
check("clears frame", body.intersect(load("Frame1")).Volume() < 1e-3)
check("clears buttons", body.intersect(load("Button1")).Volume() < 1e-3)
check("M4 holes open", all(body.intersect(cyl(p, 4.9, -15, 0)).Volume() < 1e-6 for p in plate.MOUNTS))
check("M3 holes open", all(body.intersect(cyl(p, 3.7, -15, 0)).Volume() < 1e-6 for p in M3))

seat = plate.SEAT_Z - REAR
for below_head in (3.5, 5.0):
    tip = seat + below_head             # flat-underside head
    print(f"info  screw with {below_head} mm below a flat head: {tip:.1f} mm past the plate, {TO_GLASS - tip:.1f} mm from the glass")
check("3.5 mm screw stays inside the insert", 1.5 <= seat + 3.5 <= INSERT_DEPTH)

if len(sys.argv) > 1:
    parts = cq.importers.importStep(sys.argv[1]).val().Solids()
    proud = [s for s in parts if s.BoundingBox().zmin < REAR - 0.02]
    check("clears display", sum(body.intersect(s).Volume() for s in proud) < 1e-3)
    # the header sits inside its own window, so it is allowed to be closer
    gaps = [(body.distance(s), s.BoundingBox()) for s in proud if s.BoundingBox().zmin > -7]
    gap, b = min(gaps, key=lambda t: t[0])
    check("gap to electronics", gap >= MIN_GAP, f"{gap:.2f} mm near x={b.xmin:.0f}, y={b.ymin:.0f}")
else:
    print("skip  display clearance (pass the path to Assembly.stp)")
sys.exit(1 if failed else 0)
