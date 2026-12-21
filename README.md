# Glider 13 case

Printable case for the 13.3" Modos Glider e-paper dev kit, based on Modos's sample case.
It is split to fit a 270 mm bed, with a recessed, ribbed back plate that takes short M4 screws.

**Use M4 screws with no more than 3.5 mm of length below the head.** Longer ones can reach the screen glass.
Test each screw in `prints/screw_test_coupon.stl`: the tip should stick out 2 to 3 mm.

## Printing

Files in `prints/` are already turned the right way up. Glue the halves together before assembly.

| Part | Supports | Notes |
|---|---|---|
| `plate_rev3_left`, `plate_rev3_right` | on | Ribs up. Supports only touch the hidden side |
| `frame_left`, `frame_right` | off | Screen side down |
| `buttons` | off | Fit into the left frame before the display |
| `screw_test_coupon` | off | Print first |

Set the brim to none or outer only, because an inner brim closes the screw holes.
The frame needs 14 M3x6 screws with thin, flat-underside heads.

## Building

```
pip install -r requirements.txt
python scripts/plate.py     # back plate; settings are at the top of the file
python scripts/frame.py     # frame halves and buttons
python scripts/mounts.py    # DXF and CSV of the display's M4 inserts
python scripts/check.py path/to/glider/case/133/Assembly.stp
```

`Assembly.stp` comes from the [Modos Glider repo](https://github.com/Modos-Labs/Glider/tree/main/case/133). It is 32 MB, so it isn't copied here.

## License

[CERN-OHL-S-2.0](LICENSE), the same as Modos's hardware design.
`reference/modos/` holds unmodified files from [Modos-Labs/Glider](https://github.com/Modos-Labs/Glider) at commit `ed94ef7`.

Modified by LTeder, 2026-12-21: split the frame and back plate with printable joints, and redesigned the back plate
with a recessed middle, ribs, fewer M4 holes and shallower screw seats.
