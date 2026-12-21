"""Back plate: recessed ribbed middle, seats for short M4 screws, split in two."""
import math

import cadquery as cq

from common import CAD, CX, CY, M3, OUTER, REAR, RIM_IN, box, cyl, load, save_stl

# --- change these ---
FLOOR_Z = -6.4          # outer face of the recessed middle
RIB_H = 1.4             # rib height above the floor
RIBS = [(-86.1, -58, 58), (-61.5, -58, 58), (-36.9, -18, 33), (-12.3, -58, 58),
        (12.3, -58, 58), (36.9, -18, 33), (61.5, -58, 58), (86.1, -58, 58)]  # x, y from, y to (plate centre)
RIB_FLAT, RIB_FILLET = 1.5, 6.0      # half width of the crest, run of the side curve
RECESS = (116.0, 80.0, 28.0)         # half width, half height, corner radius
COVE = 8.0                           # run of the curve around the recess
SEAT_Z = -5.4                        # screw head seat
SEAT_CHAMFER = 0.3
HEAD_D, HOLE_D = 8.5, 5.0
LIP = 0.8                            # chamfer around each screw opening
SEAM_X = -20.9
GLUE = 0.2                           # joint clearance

MOUNTS = [(-120.2, -86.4), (127.6, -86.4), (-120.2, 89.2), (138.6, 89.2),   # corners
          (-33.8, -28.4), (41.2, -28.4), (-33.8, 46.6), (41.2, 46.6)]       # 75 mm square
# electronics pockets: x0, x1, y0, y1, ceiling z
POCKETS = [(-150, -114, -15.5, 67.5, -6.0), (-115, -53, -15.5, 67.5, -5.2),
           (-54, 47, 6.5, 38.5, -5.2), (-62.5, -53.5, -9.0, 39.0, -5.6),
           (36.0, 45.0, 6.5, 39.0, -5.6), (54, 79, 53.0, 63.0, -5.2)]
TABS = [(-92, 14, REAR, -6.0), (-45, 18, REAR, -5.2), (-15, 16, REAR, -5.2),
        (60, 18, REAR, -5.2), (92, 14, REAR, -6.0)]     # y from centre, width, z range


def s_curve(w, x0, y0, x1, y1):
    """Two tangent arcs, flat at both ends."""
    dx, dy = x1 - x0, y1 - y0
    r = (dx * dx + dy * dy) / (4 * abs(dy))
    a = math.asin(abs(dx) / (2 * r)) / 2
    sx, sy = math.copysign(1, dx), math.copysign(1, dy)
    m1 = (x0 + sx * r * math.sin(a), y0 + sy * r * (1 - math.cos(a)))
    m2 = (x1 - sx * r * math.sin(a), y1 - sy * r * (1 - math.cos(a)))
    return w.threePointArc(m1, ((x0 + x1) / 2, (y0 + y1) / 2)).threePointArc(m2, (x1, y1))


def fuse(parts):
    return parts[0].fuse(*parts[1:]).clean()


def recess_cutter():
    """Rounded rectangle whose wall is an S curve from the floor up to the rim."""
    hx, hy, r = RECESS
    top = OUTER - 2
    prof = s_curve(cq.Workplane("XZ").moveTo(0, FLOOR_Z).lineTo(r - COVE, FLOOR_Z), r - COVE, FLOOR_Z, r, OUTER)
    prof = prof.lineTo(r, top).lineTo(0, top).close()
    post = prof.revolve(360, (0, 0, 0), (0, 1, 0)).val()
    posts = [post.translate(cq.Vector(CX + sx * (hx - r), CY + sy * (hy - r), 0)) for sx in (-1, 1) for sy in (-1, 1)]

    def bar(half, length):
        w = cq.Workplane("XZ").moveTo(-half + COVE, FLOOR_Z).lineTo(half - COVE, FLOOR_Z)
        w = s_curve(w, half - COVE, FLOOR_Z, half, OUTER).lineTo(half, top).lineTo(-half, top).lineTo(-half, OUTER)
        return s_curve(w, -half, OUTER, -half + COVE, FLOOR_Z).close().extrude(length, both=True).val()
    b1 = bar(hx, hy - r).translate(cq.Vector(CX, CY, 0))
    b2 = bar(hy, hx - r).rotate(cq.Vector(), cq.Vector(0, 0, 1), 90).translate(cq.Vector(CX, CY, 0))
    return fuse([b1, b2] + posts)


def rib(x, y0, y1):
    a, b, z0, z1 = RIB_FLAT, RIB_FLAT + RIB_FILLET, FLOOR_Z + 0.3, FLOOR_Z - RIB_H
    w = s_curve(cq.Workplane("XZ").moveTo(-a, z1).lineTo(a, z1), a, z1, b, FLOOR_Z).lineTo(b, z0).lineTo(-b, z0)
    half = (y1 - y0) / 2
    w = s_curve(w.lineTo(-b, FLOOR_Z), -b, FLOOR_Z, -a, z1).close().extrude(half, both=True).val()
    e = s_curve(cq.Workplane("XZ").moveTo(0, z1).lineTo(a, z1), a, z1, b, FLOOR_Z).lineTo(b, z0).lineTo(0, z0).close()
    e = e.revolve(360, (0, 0, 0), (0, 1, 0)).val()
    ends = [e.translate(cq.Vector(0, k * half, 0)) for k in (-1, 1)]
    return fuse([w] + ends).translate(cq.Vector(CX + x, CY + (y0 + y1) / 2, 0))


def seat(p, face_z):
    c, r = SEAT_CHAMFER, HEAD_D / 2
    w = cq.Workplane("XZ").moveTo(0, -3).lineTo(HOLE_D / 2, -3).lineTo(HOLE_D / 2, SEAT_Z + c)
    w = w.lineTo(HOLE_D / 2 + c, SEAT_Z).lineTo(r, SEAT_Z).lineTo(r, face_z + LIP).lineTo(r + LIP, face_z)
    w = w.lineTo(r + LIP, OUTER - 1).lineTo(0, OUTER - 1)
    return w.close().revolve(360, (0, 0, 0), (0, 1, 0)).val().translate(cq.Vector(p[0], p[1], 0))


def outline(orig):
    sec = orig.intersect(box(-200, 200, -200, 200, -6.505, -6.495))
    face = max((f for f in sec.Faces() if abs(f.normalAt().z) > 0.9), key=lambda f: f.Area())
    return face.outerWire()


def build():
    orig = load("Back Plate1")
    wire = outline(orig)
    zw = wire.BoundingBox().zmin
    rim = cq.Solid.extrudeLinear(wire, [], cq.Vector(0, 0, RIM_IN - OUTER)).translate(cq.Vector(0, 0, OUTER - zw))
    pb = orig.BoundingBox()
    i = 2.6                                     # stay inside the frame wall
    core = box(pb.xmin + i, pb.xmax - i, pb.ymin + i, pb.ymax - i, RIM_IN - 0.5, REAR)
    for x, y in M3:                             # room for the frame's screw posts
        core = core.cut(box(x - 3.4, x + 3.4, y - 3.4, y + 3.4, RIM_IN, REAR + 1))
    body = rim.fuse(core).clean()
    body = body.cut(recess_cutter())
    body = body.fuse(*[rib(*r) for r in RIBS]).clean()
    for x0, x1, y0, y1, z in POCKETS:
        body = body.cut(box(x0, x1, y0, y1, z, REAR + 1))
    for n, p in enumerate(MOUNTS):
        body = body.cut(seat(p, OUTER if n < 4 else FLOOR_Z))
    for p in M3:
        body = body.cut(cyl(p, 3.8, -9, -3)).cut(cyl(p, 6.4, -9, -6.99))
    return body.cut(box(-130.06, -126.32, 35.34, 44.18, -9, -3)).clean()    # header window


def tab(y, w, z0, z1, grow):
    s, d, neck, yc = SEAM_X, 8.0, w - 5.0, CY + y
    lo, hi = min(z0, z1), max(z0, z1)
    pts = [(s - 1, yc - neck / 2), (s, yc - neck / 2), (s + d, yc - w / 2), (s + d, yc + w / 2),
           (s, yc + neck / 2), (s - 1, yc + neck / 2)]
    wp = cq.Workplane("XY").polyline(pts).close()
    if grow:
        wp = wp.offset2D(grow, "intersection")
    return wp.extrude(hi + 1 - (lo - grow)).translate((0, 0, lo - grow)).val()


def split(body):
    left = box(-400, SEAM_X, -300, 300, -20, 20)
    a = body.intersect(left.fuse(*[tab(*t, 0) for t in TABS]))
    b = body.cut(left.fuse(*[tab(*t, GLUE) for t in TABS]))
    return a, b


if __name__ == "__main__":
    body = build()
    left, right = split(body)
    cq.exporters.export(body, str(CAD / "plate_rev3.step"))
    # display side on the bed, ribs up
    save_stl(left, "plate_rev3_left", turn=180)
    save_stl(right, "plate_rev3_right", turn=180)
    save_stl(body.intersect(box(24, 60, -46, -10, -9, -3)), "screw_test_coupon", turn=180)
