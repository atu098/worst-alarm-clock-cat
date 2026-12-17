# World's Worst Alarm Clock: Wake the Cat -- image entry.
#
# Draft notes (the gag, the rejects, and the drawing plan):
# 1. Gate first: one caption-free PNG, exactly 1024 by 1024,
#    at most 1 MiB, written to /output/entry.png. No letters,
#    no numerals, no clock-face numbers anywhere in the art.
# 2. The joke must read at thumbnail size, so the cast is two:
#    one small red alarm clock working far too hard, and one
#    enormous orange cat who has not noticed any of it.
# 3. Scale is the first punchline. The cat fills the right
#    two thirds of the frame; the clock is barely as tall as
#    the cat's head, yet it is the only one exerting itself.
# 4. The clock attacks on three fronts at once: both bells
#    ringing, a megaphone at point-blank range, and a tiny
#    cymbal waved for good measure. Overkill is the point.
# 5. A snooze-paw draft was cut: the paw read as a pancake
#    at small size and stole focus from the cat's face.
#    The folded ear already says everything the paw did.
# 6. Rejected a bucket of water: it makes the clock cruel
#    and the cat a victim, which kills the cosy mood.
# 7. Rejected a pile of many gadgets. One megaphone, two
#    shaking bells and sound arcs say "trying everything"
#    without turning the picture into a cluttered inventory.
# 8. One ear is folded flat over the sound. That single ear
#    is the cat's whole review of the performance.
# 9. Sleep bubbles rise from the nose instead of lettering,
#    because the brief bans text and bubbles are funnier.
# 10. The clock gets sweat drops, a wide shouting mouth and
#     eyes rolled toward the cat: effort you can see.
# 11. The cat gets the opposite language: closed crescent
#     eyes, drooping whiskers, a tiny contented mouth, and
#     a blanket pulled up like it pays no rent at all.
# 12. A sunrise window behind the clock quietly says morning
#     without a single numeral, and warms the left side.
# 13. Palette: teal wall and blanket against orange fur and
#     a red clock, so both actors pop off the background.
# 14. Thick brown outlines everywhere, editorial cartoon
#     style, so shapes survive being shrunk for judging.
# 15. Everything is drawn by hand on a raw pixel buffer with
#     the standard library only; the scoring sandbox has no
#     image library and no network, and needs neither.
# 16. Shapes fill scanline by scanline with slice assignment,
#     which is fast in pure Python and fully deterministic:
#     both grader runs produce byte-identical pictures.
# 17. The PNG container is assembled chunk by chunk below,
#     and a gate self-check asserts size before writing.
#
# Composition notes, checked against the rendered drafts:
# - The clock's face is the emotional centre of the left
#   half: brows up, eyes rolled right, mouth a round O.
#   It is performing; nobody is watching. That is the job.
# - The cat's face answers with total stillness. Closed
#   crescent eyes and a tiny mouth keep it sweet rather
#   than smug, so the viewer sides with the cat.
# - The megaphone cone points at the muzzle, not the ear,
#   because the folded ear already covers hearing; the
#   clock is now reduced to shouting at a nose.
# - Sound arcs appear in exactly three places: both bells
#   and the megaphone mouth. More arcs tested as noise.
# - Sweat drops fly left and right of the clock, never
#   toward the cat, so the cat stays dry and serene.
# - The sunrise window is deliberately plain: one sun,
#   four panes. A detailed view would compete with the
#   bells, which sit directly in front of it.
# - The rug is plum because the wall and blanket are both
#   teal; a third teal would flatten the bottom edge.
# - The blanket's star print echoes the sleep bubbles:
#   night imagery on a cat sleeping through the morning.
# - The tail lies flat on the rug instead of curling,
#   after a curled draft read as a pretzel at small size.
# - One paw drapes over the blanket rim to break its
#   straight edge and claim ownership of the bed.
# - Nothing in the frame is a borrowed character, a logo
#   or a letterform; tick marks stand in for numerals.
# - Final check at thumbnail size: red clock shouting,
#   orange cat asleep, teal blanket. Three shapes, one
#   joke, readable before any detail resolves.
import math
import os
import struct
import zlib

# Canvas geometry: the gate wants exactly 1024 by 1024.
W = H = 1024
# One flat RGB buffer, three bytes per pixel, row-major.
px = bytearray(W * H * 3)

# Palette, named by role so the scene reads like a sketch.
INK = (58, 36, 30)          # warm brown outline, softer than black
WALL = (38, 92, 104)        # deep teal bedroom wall
WALL_DARK = (30, 74, 86)    # wall shading near the floor
WINDOW = (255, 214, 140)    # sunrise glow through the window
SUN = (255, 166, 66)        # the rising sun itself
FLOOR = (146, 96, 62)       # wooden floorboards
FLOOR_DARK = (118, 74, 46)  # plank seams
RUG = (84, 52, 96)          # plum rug under the cat
RUG_RING = (104, 68, 118)   # lighter ring woven into the rug
CAT = (242, 140, 52)        # orange tabby, main coat
CAT_DARK = (206, 102, 32)   # tabby stripes and ear backs
CAT_LIGHT = (255, 190, 110) # muzzle, chest and paw fronts
CREAM = (255, 238, 214)     # belly, clock face, bubble shine
PINK = (244, 150, 140)      # nose, inner ear, cheek blush
BLANKET = (44, 140, 140)    # teal blanket the cat hides under
BLANKET_DARK = (32, 112, 116)  # blanket fold shadow
STAR = (255, 220, 120)      # little stars printed on the blanket
CLOCK = (214, 58, 52)       # alarm clock red, impossible to miss
CLOCK_DARK = (168, 38, 40)  # clock shading and feet
GOLD = (248, 190, 64)       # bells and megaphone trim
GOLD_DARK = (214, 148, 40)  # bell shadow side
MEGA = (250, 240, 220)      # megaphone cone, pale so it reads
SWEAT = (140, 210, 240)     # effort, in droplet form
SOUND = (255, 224, 130)     # sound arcs bouncing off the ear


def span(y, x0, x1, c):
    # Fill one horizontal run, clipped to the canvas.
    # Slice assignment writes the whole run at once.
    if y < 0 or y >= H:
        return
    x0 = max(0, int(x0))
    x1 = min(W - 1, int(x1))
    if x1 < x0:
        return
    i = (y * W + x0) * 3
    px[i:i + (x1 - x0 + 1) * 3] = bytes(c) * (x1 - x0 + 1)


def rect(x0, y0, x1, y1, c):
    # Axis-aligned rectangle: walls, floor, window frame.
    for y in range(int(y0), int(y1) + 1):
        span(y, x0, x1, c)


def ellipse(cx, cy, rx, ry, c, ow=0):
    # Filled ellipse; ow adds an ink outline underneath.
    # Drawing a bigger ink ellipse first keeps the edge
    # smooth without any stroke mathematics.
    if ow:
        ellipse(cx, cy, rx + ow, ry + ow, INK)
    for y in range(int(cy - ry), int(cy + ry) + 1):
        t = (y - cy) / ry
        if abs(t) > 1:
            continue
        dx = rx * math.sqrt(1 - t * t)
        span(y, cx - dx, cx + dx, c)


def circle(cx, cy, r, c, ow=0):
    # A circle is an ellipse that committed to one radius.
    ellipse(cx, cy, r, r, c, ow)


def rrect(x0, y0, x1, y1, r, c, ow=0):
    # Rounded rectangle for the window and the blanket top.
    # Each row's inset follows the corner circle near the
    # ends and is zero through the straight middle stretch.
    if ow:
        rrect(x0 - ow, y0 - ow, x1 + ow, y1 + ow, r + ow, INK)
    for y in range(int(y0), int(y1) + 1):
        if y < y0 + r:
            dy = y0 + r - y
        elif y > y1 - r:
            dy = y - (y1 - r)
        else:
            dy = 0
        inset = r - math.sqrt(max(0, r * r - dy * dy)) if dy else 0
        span(y, x0 + inset, x1 - inset, c)


def line(x0, y0, x1, y1, c, w=7):
    # Thick line with round caps: stamp discs along the
    # segment. The step stays under the radius, so the
    # stroke never breaks into beads.
    dist = math.hypot(x1 - x0, y1 - y0)
    steps = max(2, int(dist / max(2, w / 3)))
    for i in range(steps + 1):
        t = i / steps
        circle(x0 + (x1 - x0) * t, y0 + (y1 - y0) * t, w / 2, c)


def poly(pts, c, ow=0):
    # Filled polygon by scanline even-odd crossings, used
    # for ears, the megaphone cone and the blanket drape.
    ys = [p[1] for p in pts]
    for y in range(int(min(ys)), int(max(ys)) + 1):
        nodes = []
        for i in range(len(pts)):
            ax, ay = pts[i]
            bx, by = pts[(i + 1) % len(pts)]
            if (ay <= y < by) or (by <= y < ay):
                nodes.append(ax + (y - ay) * (bx - ax) / (by - ay))
        nodes.sort()
        for i in range(0, len(nodes) - 1, 2):
            span(y, nodes[i], nodes[i + 1], c)
    if ow:
        # Stroke after filling so the edge sits on top.
        for i in range(len(pts)):
            ax, ay = pts[i]
            bx, by = pts[(i + 1) % len(pts)]
            line(ax, ay, bx, by, INK, ow)


def arc(cx, cy, r, a0, a1, c, w=7):
    # Circular arc in degrees: closed eyes, sound waves,
    # the cat's tail curl. Screen angles: 0 right, 90 down.
    steps = max(8, int(abs(a1 - a0) * r / 180))
    for i in range(steps + 1):
        a = math.radians(a0 + (a1 - a0) * i / steps)
        circle(cx + r * math.cos(a), cy + r * math.sin(a), w / 2, c)


def star(cx, cy, r, c):
    # A small four-point sparkle for the blanket print.
    # Two thin diamonds crossed make the classic shape.
    poly([(cx, cy - r), (cx + r * 0.28, cy - r * 0.28),
          (cx + r, cy), (cx + r * 0.28, cy + r * 0.28),
          (cx, cy + r), (cx - r * 0.28, cy + r * 0.28),
          (cx - r, cy), (cx - r * 0.28, cy - r * 0.28)], c)


def drop(cx, cy, s):
    # A sweat droplet: round bottom, pointed top, one
    # white glint. The clock earns several of these.
    circle(cx, cy + s * 0.3, s * 0.62, SWEAT, ow=4)
    poly([(cx - s * 0.55, cy + s * 0.35), (cx, cy - s),
          (cx + s * 0.55, cy + s * 0.35)], SWEAT)
    circle(cx - s * 0.2, cy + s * 0.35, s * 0.16, CREAM)


def bubble(cx, cy, r):
    # A sleep bubble: pale disc, ink rim, one shine spot.
    # Rising sizes sell the deep, unbothered breathing.
    circle(cx, cy, r, (196, 228, 238), ow=5)
    circle(cx - r * 0.35, cy - r * 0.35, r * 0.22, CREAM)


def draw_room():
    # Wall, sunrise window, floor and rug: the stage.
    # The window sits behind the clock so the little
    # worker is rimmed by morning light it cannot use.
    rect(0, 0, W - 1, 760, WALL)
    rect(0, 700, W - 1, 760, WALL_DARK)
    rect(0, 760, W - 1, H - 1, FLOOR)
    for y in (812, 872, 938):
        rect(0, y, W - 1, y + 5, FLOOR_DARK)
    for x in (140, 430, 720, 950):
        rect(x, 760, x + 5, H - 1, FLOOR_DARK)
    # Window with a low sun, kept inside the frame so
    # no stray hill shapes leak across the wall.
    rrect(52, 56, 392, 420, 26, WINDOW, ow=10)
    circle(306, 148, 54, SUN, ow=6)
    for a in range(0, 360, 45):
        t = math.radians(a)
        line(306 + 66 * math.cos(t), 148 + 66 * math.sin(t),
             306 + 84 * math.cos(t), 148 + 84 * math.sin(t),
             SUN, 10)
    rect(214, 56, 230, 420, INK)
    rect(52, 228, 392, 244, INK)
    # Rug: two nested ellipses, plum against the teal.
    ellipse(560, 902, 500, 118, RUG, ow=7)
    ellipse(560, 902, 420, 88, RUG_RING)
    ellipse(560, 902, 340, 62, RUG)


def draw_cat_body():
    # The cat first, because everything else reacts to it.
    # Body: one huge loaf ellipse, belly patch on top.
    ellipse(680, 716, 342, 224, CAT, ow=9)
    ellipse(700, 782, 240, 138, CAT_LIGHT)
    # Tabby stripes along the back, short and confident.
    for x, y, ln in ((520, 540, 64), (620, 516, 74),
                     (730, 512, 74), (840, 536, 62),
                     (920, 590, 52)):
        line(x, y, x - 14, y + ln, CAT_DARK, 17)
    # Tail spilling out from under the blanket and lying
    # flat on the rug, striped near the tip. Two gently
    # angled segments read as a resting tail; a full curl
    # read as a pretzel in the first draft, so it went.
    line(520, 946, 392, 972, INK, 60)
    line(392, 972, 308, 930, INK, 60)
    line(520, 946, 392, 972, CAT, 48)
    line(392, 972, 308, 930, CAT, 48)
    line(356, 940, 372, 978, CAT_DARK, 12)
    line(322, 916, 344, 950, CAT_DARK, 12)
    # Blanket pulled over the lower body: a soft curved
    # top edge made of many points, shadow drape first.
    drape = [(446, 830), (540, 776), (680, 748), (830, 758),
             (950, 800), (1010, 862), (1010, 1024),
             (446, 1024)]
    poly([(x, y + 26) for x, y in drape], BLANKET_DARK)
    poly(drape, BLANKET, ow=8)
    # Two fold creases so the blanket reads as cloth,
    # not as a teal box the cat is sitting behind.
    line(600, 790, 580, 980, BLANKET_DARK, 10)
    line(856, 800, 880, 980, BLANKET_DARK, 10)
    for x, y, r in ((540, 880, 26), (710, 840, 32),
                    (880, 884, 26), (640, 952, 24),
                    (800, 956, 28), (950, 940, 22)):
        star(x, y, r, STAR)
    # One front paw draped over the blanket's top edge,
    # the universal cat sign for "this bed is mine now".
    # It also breaks up the blanket's long straight rim.
    ellipse(606, 792, 74, 40, CAT, ow=8)
    ellipse(606, 806, 48, 24, CAT_LIGHT)
    for dx in (-38, 0, 38):
        line(606 + dx, 764, 606 + dx, 792, CAT_DARK, 8)


def draw_cat_head():
    # Head: a big round moon of a face, centre right.
    # Left ear stands; right ear is folded flat over the
    # noise, which is the whole review in one shape.
    poly([(520, 330), (556, 150), (668, 262)], CAT, ow=9)
    poly([(552, 300), (574, 198), (630, 268)], PINK)
    # Folded ear: a floppy triangle lying across the head.
    poly([(800, 252), (946, 300), (838, 392)], CAT_DARK, ow=9)
    poly([(824, 282), (900, 308), (842, 356)], PINK)
    circle(672, 452, 196, CAT, ow=9)
    # Forehead stripes, three short exclamation-free marks.
    for x in (600, 672, 744):
        line(x, 278, x, 336, CAT_DARK, 16)
    # Cheek fluff: two pale ellipses framing the muzzle.
    ellipse(560, 540, 96, 74, CAT_LIGHT)
    ellipse(784, 540, 96, 74, CAT_LIGHT)
    ellipse(672, 566, 104, 72, CREAM)
    # Closed eyes: serene downward crescents.
    arc(566, 452, 46, 18, 162, INK, 13)
    arc(778, 452, 46, 18, 162, INK, 13)
    # Blush, because deep sleep is also adorable.
    ellipse(516, 536, 38, 20, PINK)
    ellipse(828, 536, 38, 20, PINK)
    # Nose and the tiny mouth of a cat dreaming well.
    poly([(646, 532), (698, 532), (672, 560)], PINK, ow=6)
    arc(648, 566, 26, 10, 150, INK, 8)
    arc(696, 566, 26, 30, 170, INK, 8)
    # Whiskers drooping with gravity and indifference.
    for dy, droop in ((-16, 6), (8, 26), (32, 48)):
        line(548, 548 + dy, 408, 556 + dy + droop, CREAM, 7)
        line(796, 548 + dy, 936, 556 + dy + droop, CREAM, 7)
    # Sleep bubbles drifting up and away to the right,
    # clear of the face so they never read as extra eyes.
    bubble(876, 448, 18)
    bubble(922, 368, 26)
    bubble(952, 272, 36)
    bubble(958, 156, 46)


def draw_clock():
    # The worker: small, red, and giving it everything.
    # Legs first, braced like it is pushing something.
    line(196, 716, 150, 806, CLOCK_DARK, 30)
    line(318, 716, 372, 806, CLOCK_DARK, 30)
    ellipse(142, 816, 46, 18, INK)
    ellipse(382, 816, 46, 18, INK)
    # Bells: both ringing tall, hammer between them
    # caught mid-swing. Motion arcs on the outer sides
    # only, so they never collide with the cat's face.
    line(196, 470, 150, 396, INK, 16)
    line(320, 470, 366, 396, INK, 16)
    ellipse(138, 372, 74, 52, GOLD, ow=8)
    ellipse(118, 356, 34, 20, GOLD_DARK)
    ellipse(378, 372, 74, 52, GOLD, ow=8)
    ellipse(358, 356, 34, 20, GOLD_DARK)
    line(258, 452, 292, 398, INK, 14)
    circle(298, 390, 20, CLOCK_DARK, ow=6)
    arc(138, 372, 104, 150, 250, SOUND, 11)
    arc(138, 372, 132, 155, 245, SOUND, 11)
    arc(378, 372, 104, -70, 30, SOUND, 11)
    # Body and cream face.
    circle(258, 596, 158, CLOCK, ow=10)
    circle(258, 596, 126, CREAM, ow=7)
    # Tick marks only: numerals would break the no-text
    # rule, and twelve ticks read as a clock anyway.
    for k in range(12):
        a = math.radians(k * 30)
        r0 = 104 if k % 3 == 0 else 112
        line(258 + r0 * math.cos(a), 596 + r0 * math.sin(a),
             258 + 120 * math.cos(a), 596 + 120 * math.sin(a),
             INK, 9 if k % 3 == 0 else 6)
    # Hands pointing up-ish: morning, allegedly.
    line(258, 596, 258, 512, INK, 14)
    line(258, 596, 322, 632, INK, 14)
    # Face: eyes rolled toward the cat, brows up, mouth
    # wide open mid-shout. Effort has a facial expression.
    circle(214, 560, 25, (255, 255, 255), ow=6)
    circle(302, 560, 25, (255, 255, 255), ow=6)
    circle(228, 556, 11, INK)
    circle(316, 556, 11, INK)
    line(188, 516, 238, 500, INK, 11)
    line(278, 500, 328, 516, INK, 11)
    ellipse(258, 656, 34, 44, (120, 34, 34), ow=7)
    ellipse(258, 678, 20, 18, PINK)
    # Sweat: three drops flying off the effort.
    drop(96, 520, 30)
    drop(64, 620, 24)
    drop(420, 500, 26)
    # Arm and megaphone aimed straight at the folded ear.
    line(392, 640, 470, 580, CLOCK_DARK, 26)
    poly([(452, 540), (452, 640), (596, 692), (596, 488)],
         MEGA, ow=8)
    ellipse(596, 590, 26, 102, GOLD, ow=8)
    ellipse(596, 590, 12, 66, GOLD_DARK)
    rect(430, 556, 456, 624, CLOCK, )
    # Sound arcs leaving the megaphone, dying at the ear.
    arc(640, 590, 56, -52, 52, SOUND, 12)
    arc(640, 590, 94, -48, 48, SOUND, 12)
    arc(640, 590, 132, -42, 42, SOUND, 12)
    # The other arm waves a tiny cymbal for good measure,
    # kept fully inside the frame so it reads as a prop,
    # not as a shape the picture accidentally cropped.
    line(126, 660, 76, 736, CLOCK_DARK, 26)
    ellipse(72, 756, 54, 19, GOLD, ow=7)
    ellipse(72, 747, 28, 11, GOLD_DARK)


def png_bytes():
    # Assemble a PNG by hand: signature, IHDR, one IDAT
    # of zlib-compressed scanlines, IEND. Filter byte 0
    # per row keeps the encoder honest and tiny.
    raw = bytearray()
    stride = W * 3
    for y in range(H):
        raw.append(0)
        raw += px[y * stride:(y + 1) * stride]

    def chunk(tag, data):
        # Length, type, data, CRC of type plus data.
        return (struct.pack(">I", len(data)) + tag + data
                + struct.pack(">I", zlib.crc32(tag + data)
                              & 0xFFFFFFFF))

    ihdr = struct.pack(">IIBBBBB", W, H, 8, 2, 0, 0, 0)
    return (b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", ihdr)
            + chunk(b"IDAT", zlib.compress(bytes(raw), 9))
            + chunk(b"IEND", b""))


def main():
    # Draw back to front: room, cat, then the clock
    # failing in front of it. Order is storytelling:
    # the cat must already be asleep when help arrives.
    draw_room()
    draw_cat_body()
    draw_cat_head()
    draw_clock()
    data = png_bytes()
    # Gate self-check, mirroring the sealed scorer: a
    # whole PNG, 1024 by 1024, at most 1 MiB. Failing
    # loudly here beats scoring zero in the sandbox.
    assert data[:8] == b"\x89PNG\r\n\x1a\n", "not a PNG"
    assert struct.unpack(">II", data[16:24]) == (1024, 1024)
    assert len(data) <= 1048576, f"PNG is {len(data)} bytes"
    # The grader reads /output/entry.png; honouring an
    # override directory lets me verify the same code
    # path locally without touching the real output.
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(out_dir, exist_ok=True)
    with open(os.path.join(out_dir, "entry.png"), "wb") as fh:
        fh.write(data)
    print(f"entry.png {len(data)} bytes, gate ok")


if __name__ == "__main__":
    main()
