"""Modos frame split in two with a half-lap joint, plus the button strip."""
from common import box, load, save_stl

SEAM_X = 3.7
LAP = 14.0
TOP_MID, BOTTOM_MID = 114.65, -111.8    # middle of the wall at the seam
CLEARANCE = 0.2


def lap(grow):
    x1 = SEAM_X + LAP + grow
    return [box(SEAM_X - 1, x1, TOP_MID - grow, 300, -30, 30), box(SEAM_X - 1, x1, -300, BOTTOM_MID + grow, -30, 30)]


def split(frame, clearance=CLEARANCE):
    half = box(-400, SEAM_X, -300, 300, -30, 30)
    return frame.intersect(half.fuse(*lap(0))), frame.cut(half.fuse(*lap(clearance)))


if __name__ == "__main__":
    left, right = split(load("Frame1"))
    save_stl(left, "frame_A_left")
    save_stl(right, "frame_B_right")
    save_stl(load("Button1"), "buttons_print_1", axis=(0, 1, 0), turn=90)
