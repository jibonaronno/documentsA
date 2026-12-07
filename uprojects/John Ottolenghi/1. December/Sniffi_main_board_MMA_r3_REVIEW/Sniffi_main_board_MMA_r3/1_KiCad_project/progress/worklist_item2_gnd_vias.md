# Worklist: reviewer item 2, GND stitching vias (2026-12-07)

Reviewer: "add GND vias right next to (not in) the pads of U3, C13/C19, U8, C33, the ESP32 decoupling caps
(C20, C29, C30, C46) and the ESP32 GND pins."

All spots below were checked by adding the vias to a scratch copy of the board and running DRC with the project
rules: **0 clearance / via-in-pad / keep-out / hole errors.** Spots are also >= 0.8 mm from each other and from
existing vias. Via: 0.6 / 0.3 mm, net GND, through (it reaches the In1 plane and the B.Cu pour by itself).

How to place: add the via at the coordinate, then draw a short GND track (0.3-0.4 mm) from the pad to the via on
the pad's layer, unless the GND pour on that layer already joins them after refill. Column "gap" = via edge to pad edge.
"Now" = distance from the pad edge to the nearest existing GND via today.

## A. Regulators and their caps

| # | Part / pad | Layer | Pad at (x, y) | Now | Put via at (x, y) | Gap | Note |
|---|---|---|---|---|---|---|---|
| 1 | U3 pin 4 (GND) | F.Cu | 75.14, 25.95 | 6.5 mm | **76.34, 25.80** | 0.39 | |
| 2 | C13 pad 2 | F.Cu | 74.95, 28.10 | 2.2 mm | **75.95, 27.65** | 0.45 | |
| 3 | C19 pad 2 | F.Cu | 61.20, 8.65 | 6.3 mm | **62.35, 7.20** | 1.08 | |
| - | U8 pin 4 | F.Cu | 65.14, 31.95 | 0.8 mm | none needed | | already has a GND via within 1 mm |
| - | C33 pad 2 | F.Cu | 64.95, 34.10 | 0.9 mm | none needed | | already has a GND via within 1 mm |

## B. ESP32 decoupling caps

| # | Part / pad | Layer | Pad at (x, y) | Now | Put via at (x, y) | Gap | Note |
|---|---|---|---|---|---|---|---|
| 4 | C20 pad 2 | F.Cu | 61.20, 5.42 | 1.8 mm | **61.95, 6.22** | 0.46 | |
| 5 | C29 pad 2 | F.Cu | 59.40, 5.42 | 2.4 mm | no legal spot within 3 mm | | ESP32 antenna keep-out starts at y 4.5. **Instead: F.Cu GND track C29.2 -> C20.2 (1.8 mm apart)**, so it shares via #4 |
| 6 | C30 pad 2 | F.Cu | 59.40, 8.82 | 3.0 mm | **58.50, 10.97** | 1.73 | longer link; nothing closer is legal |
| 7 | C46 pad 2 | **B.Cu** | 30.50, 13.22 | 7.3 mm | **32.25, 13.03** | 1.20 | **inside sensor chamber** (item 4: keep tented) |

## C. ESP32 (U5) GND pins

| # | Pin | Pad at (x, y) | Now | Put via at (x, y) | Gap | Note |
|---|---|---|---|---|---|---|
| 8 | 42 | 77.50, 8.90 | 3.6 mm | **76.60, 8.70** | 0.20 | tight but legal (rule min 0.2) |
| 9 | 46 | 76.45, 5.30 | 3.0 mm | **76.60, 6.55** | 0.55 | |
| 10 | 47 | 75.60, 5.30 | 1.2 mm | **75.25, 6.20** | 0.22 | also serves pin 48 (0.6 mm) |
| 11 | 49 (optional) | 73.90, 5.30 | 1.3 mm | 74.30, 8.55 | 2.56 | long; skip if #10 is placed |
| 12 | 61 (EP, row y 10.65) | 70.50 / 72.15, 10.65 | 2.2 mm | **73.25, 10.40** | 1.85 | right of the EP |
| 13 | 61 (EP, row y 12.30) | 72.15, 12.30 | 1.4 mm | **74.80, 10.70** | 1.98 | |
| 14 | 61 (EP, row y 12.30) | 68.85, 12.30 | 1.2 mm | **66.65, 14.50** | 1.96 | left of the EP |
| 15 | 61 (EP, row y 13.95) | 68.85, 13.95 | 1.6 mm | **68.25, 15.90** | 1.05 | below the EP |
| 16 | 61 (EP, row y 13.95) | 70.50, 13.95 | 2.1 mm | **69.00, 16.20** | 1.58 | below the EP |
| 17 | 61 (EP, row y 13.95) | 72.15, 13.95 | 3.0 mm | **74.65, 16.30** | 2.28 | below the EP |
| 18 | 63 | 63.50, 19.30 | 2.6 mm | **65.80, 18.40** | 1.66 | |
| 19 | 64 | 77.50, 19.30 | 1.4 mm | **75.10, 18.40** | 1.76 | |
| - | 1, 2, 43, 48, 65 | | <= 1.0 mm | none needed | | |

ESP32 limits:
- **EP (pin 61, 3 x 3 grid of 1.2 mm pads, 1.65 mm pitch):** the gaps between the EP pads are 0.45 mm. A via
  needs 0.6 + 2 x 0.2 = 1.0 mm, so no via fits between them under our no-via-in-pad rule. The vias have to go
  around the EP (#12-17). The only way to stitch the EP directly is via-in-pad (filled and capped); ask JLC for the
  price on a 4-layer board if the reviewer wants that.
- **Top row, pins 50-60 (y 5.30):** no legal spot. The module's antenna keep-out comes down to y 4.5, 0.4 mm above
  the pad edge, and the signal fan-out fills the space below. Each pin already has an F.Cu GND track chaining
  it to corner pins 62/65, which have vias at 1.0-1.3 mm. Suggestion: widen that chain to 0.3-0.4 mm where it fits.
- Vias #12-19 sit under the module body. That's fine for JLC (tented), but they must stay tented on F.Cu.

## D. Board-wide survey (for information)

There are 131 GND SMD pads: 94 are > 1 mm, 74 are > 2 mm and 62 are > 3 mm from the nearest GND via or THT pad
(straight line, ignoring the pour). This matches the reviewer's "about 70". Not in the reviewer's list, with the
worst distance in mm (pad count if more than one):

J7 7.5 (2), LED1 7.4, R2 7.1, J9 6.8 (3), R11 6.3, R51 5.9 (B), Q5 5.7, C24 5.5, C28 5.4, R12 4.7, C45 4.7 (B),
R54 4.6 (B), Q10 4.5 (B), C41 4.5 (B), C6 4.3, R23 4.1, U2 4.0, U11 4.0, C5 4.0, C26 4.0, R41 3.6 (B), SW2 3.5 (2),
R9 3.5, C42 3.5 (B), Q6 3.2 (B), C43 3.2 (B), R56 3.1 (B), U4 3.0, U12 2.8, SW3 2.6, R8 2.5, C40 2.5 (B), C31 2.4,
C36 2.1. Most are pull-downs/signal parts where the pour is enough. Worth a via if room: J7, J9, LED1, U2, U11, U4
(C24/C28/C5/C6/C26 if they are local decoupling). I can run the same spot search for these on request.

## After placing
Close KiCad and ask Claude to run DRC (also checks item 4: vias in the chamber stay tented).

## Status 2026-12-07
Vias #1-10 and #12-19 placed by Claude (#11 skipped). DRC clean. Still to route (user): pad->via tracks for
#3, #7, #13-17, #18, #19, and the C29.2 -> C20.2 track. The other vias are already joined to their pad by the pour.

Update 2026-12-07: tracks drawn for #19 and C29.2->C20.2. #3, #7, #13-17, #18 are boxed in by signal tracks on the pad layer;
no via spot within 2.5 mm reachable without moving other nets. Vias left in place as plane stitching (see PLAN.md).
