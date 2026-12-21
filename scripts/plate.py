"""Modos back plate with stronger M4 bosses, split in two with dovetail tabs."""
import cadquery as cq

from common import CY, M3, M4, box, cyl, load, save_stl

SEAM_X = -15.05                         # clear of every screw hole
NECK, HEAD, DEPTH = 12.0, 18.0, 8.0     # dovetail size
TABS_Y = [CY - 75, CY, CY + 75]
CLEARANCE = 0.2
BOSS_D = 13.0                           # Modos: 8.2
M4_HEAD_D, M3_HEAD_D = 8.5, 6.4         # Modos: 8.2 and 6.0


def build():
    p = load("Back Plate1")
    p = p.fuse(*[cyl(q, BOSS_D, -6.5, -4.0) for q in M4])
    p = p.cut(*[cyl(q, 5.0, -9, -3) for q in M4], *[cyl(q, M4_HEAD_D, -9, -6.8) for q in M4])
    for q in M3:
        p = p.cut(cyl(q, M3_HEAD_D, -9, -6.99))    # 0.01 off the ledge, a coplanar cut breaks the solid
    return p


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
    left, right = split(build())
    save_stl(left, "plate_A_left_rev2")
    save_stl(right, "plate_B_right_rev2")
    save_stl(left.intersect(box(-50, 0, 40, 116, -30, 30)), "plate_test_coupon")
