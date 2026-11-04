"""Modos back plate split in two with dovetail tabs."""
import cadquery as cq

from common import CY, box, load, save_stl

SEAM_X = -15.05                         # clear of every screw hole
NECK, HEAD, DEPTH = 12.0, 18.0, 8.0     # dovetail size
TABS_Y = [CY - 75, CY, CY + 75]
CLEARANCE = 0.2


def tab(yc, grow):
    s = SEAM_X
    pts = [(s - 1, yc - NECK / 2), (s, yc - NECK / 2), (s + DEPTH, yc - HEAD / 2), (s + DEPTH, yc + HEAD / 2),
           (s, yc + NECK / 2), (s - 1, yc + NECK / 2)]
    w = cq.Workplane("XY").workplane(offset=-30).polyline(pts).close()
    if grow:
        w = w.offset2D(grow, "intersection")
    return w.extrude(60).val()


def split(plate, clearance=CLEARANCE):
    half = box(SEAM_X - 400, SEAM_X, -200, 200, -30, 30)
    return (plate.intersect(half.fuse(*[tab(y, 0) for y in TABS_Y])),
            plate.cut(half.fuse(*[tab(y, clearance) for y in TABS_Y])))


if __name__ == "__main__":
    left, right = split(load("Back Plate1"))
    save_stl(left, "plate_A_left")
    save_stl(right, "plate_B_right")
