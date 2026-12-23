"""Draw the entry image: a cat who clearly did not knock over that mug.

One square 1024x1024 picture, drawn programmatically with PIL (rendered
at 2x and downscaled for smooth edges): BISCUIT the huge grey tabby sits
perfectly upright on the kitchen counter at 7:42, wearing her most
convincing innocent face and looking pointedly away from the tipped
"NOT ME" mug, the glossy coffee spill, the five brown paw prints
leading straight to her one suspiciously coffee-wet paw, and the drip
still falling from it. The gag reads in one glance. Writes entry.png
to the output directory (and beside this file, so the committed
picture matches the generated one).
"""

import math
import os

from PIL import Image, ImageDraw, ImageFont

SIZE = 1024
SS = 2  # supersampling factor; final image is downscaled to SIZE
OUTPUT_DIR = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")

INK = (38, 32, 40)
CREAM = (255, 246, 226)
WALL_TOP = (250, 214, 168)
WALL_BOT = (252, 234, 196)
TILE = (238, 198, 152)
WOOD = (168, 108, 62)
WOOD_DARK = (128, 78, 42)
WOOD_LIGHT = (196, 138, 84)
FUR = (148, 156, 172)
FUR_DARK = (104, 112, 134)
FUR_DEEP = (78, 86, 108)
FUR_CREAM = (246, 238, 224)
PINK = (244, 150, 164)
RED = (214, 62, 58)
RED_DARK = (168, 42, 44)
TEAL = (22, 140, 140)
TEAL_DARK = (14, 102, 108)
COFFEE = (84, 46, 24)
COFFEE_DARK = (56, 30, 16)
COFFEE_LIGHT = (138, 84, 42)
GOLD = (244, 190, 72)

FONT_PATHS = [
    "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
    "/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf",
]


def font(size):
    for path in FONT_PATHS:
        if os.path.exists(path):
            return ImageFont.truetype(path, int(size * SS))
    try:
        return ImageFont.load_default(size=int(size * SS))
    except TypeError:
        return ImageFont.load_default()


class Canvas:
    """Thin wrapper: draw in 1024-space, render at SS x for smoothness."""

    def __init__(self, bg):
        self.img = Image.new("RGB", (SIZE * SS, SIZE * SS), bg)
        self.d = ImageDraw.Draw(self.img, "RGBA")

    @staticmethod
    def _box(b):
        return [v * SS for v in b]

    @staticmethod
    def _pts(p):
        if p and isinstance(p[0], (list, tuple)):
            return [(x * SS, y * SS) for x, y in p]
        return [v * SS for v in p]

    def ellipse(self, b, **kw):
        if "width" in kw:
            kw["width"] = max(1, int(kw["width"] * SS))
        self.d.ellipse(self._box(b), **kw)

    def rect(self, b, **kw):
        if "width" in kw:
            kw["width"] = max(1, int(kw["width"] * SS))
        self.d.rectangle(self._box(b), **kw)

    def rrect(self, b, radius, **kw):
        if "width" in kw:
            kw["width"] = max(1, int(kw["width"] * SS))
        self.d.rounded_rectangle(self._box(b), radius * SS, **kw)

    def line(self, p, **kw):
        if "width" in kw:
            kw["width"] = max(1, int(kw["width"] * SS))
        kw.setdefault("joint", "curve")
        self.d.line(self._pts(p), **kw)

    def poly(self, p, **kw):
        if "width" in kw:
            kw["width"] = max(1, int(kw["width"] * SS))
        self.d.polygon(self._pts(p), **kw)

    def arc(self, b, start, end, **kw):
        if "width" in kw:
            kw["width"] = max(1, int(kw["width"] * SS))
        outline = kw.pop("outline", None)
        if outline is not None and "fill" not in kw:
            kw["fill"] = outline
        self.d.arc(self._box(b), start, end, **kw)

    def pieslice(self, b, start, end, **kw):
        if "width" in kw:
            kw["width"] = max(1, int(kw["width"] * SS))
        self.d.pieslice(self._box(b), start, end, **kw)

    def chord(self, b, start, end, **kw):
        if "width" in kw:
            kw["width"] = max(1, int(kw["width"] * SS))
        self.d.chord(self._box(b), start, end, **kw)

    def text(self, xy, s, size, fill, anchor="mm"):
        self.d.text((xy[0] * SS, xy[1] * SS), s, font=font(size),
                    fill=fill, anchor=anchor)

    def finish(self):
        return self.img.resize((SIZE, SIZE), Image.LANCZOS)


def lerp(a, b, t):
    return tuple(int(a[i] + (b[i] - a[i]) * t) for i in range(3))


def paw_print(c, cx, cy, scale, angle_deg, fill):
    """One paw print: main pad plus four toes, rotated by angle."""
    a = math.radians(angle_deg)
    ca, sa = math.cos(a), math.sin(a)

    def place(dx, dy, rx, ry):
        x = cx + (dx * ca - dy * sa) * scale
        y = cy + (dx * sa + dy * ca) * scale
        c.ellipse([x - rx * scale, y - ry * scale,
                   x + rx * scale, y + ry * scale], fill=fill)

    place(0, 6, 15, 12)
    for dx, dy in ((-20, -8), (-7, -15), (7, -15), (20, -8)):
        place(dx, dy, 7, 9)


def steam(c, cx, cy, h, phase):
    pts = []
    for i in range(41):
        t = i / 40.0
        pts.append((cx + 16 * math.sin(phase + t * 5.2), cy - h * t))
    c.line(pts, fill=(255, 255, 255, 170), width=9)


def draw_scene():
    c = Canvas(WALL_BOT)

    # --- Kitchen wall: warm gradient, faint tile grid -------------------
    for y in range(0, 700, 8):
        c.rect([0, y, SIZE, y + 8], fill=lerp(WALL_TOP, WALL_BOT, y / 700))
    for x in range(0, SIZE + 1, 128):
        c.line([x, 0, x, 700], fill=TILE, width=3)
    for y in range(0, 701, 116):
        c.line([0, y, SIZE, y], fill=TILE, width=3)

    # Framed fish picture, top left (the cat's alibi decor).
    c.rrect([36, 36, 236, 196], 14, fill=WOOD_DARK, outline=INK, width=5)
    c.rrect([54, 54, 218, 178], 8, fill=(196, 230, 238))
    c.ellipse([84, 92, 168, 140], fill=(84, 170, 220), outline=INK, width=4)
    c.poly([(164, 116), (198, 92), (198, 140)], fill=(84, 170, 220),
           outline=INK, width=4)
    c.ellipse([100, 106, 114, 120], fill=INK)
    for bx, by in ((76, 76), (96, 66), (188, 74)):
        c.ellipse([bx, by, bx + 14, by + 14], outline=(120, 190, 220), width=3)

    # --- Wall clock: 7:42, the exact minute of innocence ----------------
    c.ellipse([762, 44, 972, 254], fill=CREAM, outline=INK, width=8)
    c.ellipse([782, 64, 952, 234], outline=(220, 200, 170), width=4)
    for k in range(12):
        a = math.radians(k * 30)
        r1, r2 = (74, 86) if k % 3 == 0 else (80, 86)
        c.line([867 + r1 * math.sin(a), 149 - r1 * math.cos(a),
                867 + r2 * math.sin(a), 149 - r2 * math.cos(a)],
               fill=INK, width=6 if k % 3 == 0 else 3)
    # Minute hand on 42 minutes, hour hand just past 7.
    ma = math.radians(42 * 6)
    ha = math.radians((7 + 42 / 60.0) * 30)
    c.line([867, 149, 867 + 48 * math.sin(ha), 149 - 48 * math.cos(ha)],
           fill=INK, width=11)
    c.line([867, 149, 867 + 72 * math.sin(ma), 149 - 72 * math.cos(ma)],
           fill=RED, width=8)
    c.ellipse([855, 137, 879, 161], fill=INK)
    c.text((867, 206), "7:42", 34, RED_DARK)

    # --- Counter top ------------------------------------------------------
    c.rect([0, 700, SIZE, SIZE], fill=WOOD)
    c.rect([0, 700, SIZE, 722], fill=WOOD_LIGHT)
    c.line([0, 700, SIZE, 700], fill=INK, width=6)
    for y in (792, 884, 968):
        c.line([0, y, SIZE, y], fill=WOOD_DARK, width=5)
    for i in range(26):  # wood grain
        gy = 736 + (i * 37) % 268
        gx = (i * 173) % 900
        pts = [(gx + j * 14, gy + 3 * math.sin(j * 1.3 + i)) for j in range(9)]
        c.line(pts, fill=(150, 96, 54), width=3)

    # Soft shadows where cat and mug meet the counter.
    c.ellipse([96, 872, 660, 976], fill=(120, 74, 40, 130))
    c.ellipse([636, 820, 992, 918], fill=(120, 74, 40, 130))

    # --- The coffee spill (drawn before the cat's paws) ------------------
    spill = [(596, 884), (660, 842), (770, 830), (884, 846), (958, 888),
             (966, 936), (884, 972), (740, 980), (636, 956), (586, 922)]
    c.poly(spill, fill=COFFEE, outline=COFFEE_DARK, width=5)
    c.ellipse([660, 862, 860, 936], fill=COFFEE_LIGHT)
    c.ellipse([700, 876, 820, 922], fill=COFFEE)
    for sx, sy, sw in ((676, 880, 90), (806, 934, 110), (712, 944, 70)):
        c.arc([sx, sy, sx + sw, sy + 34], 15, 165,
              fill=(214, 160, 104), width=7)
    # Splash droplets flying off the puddle edge.
    for dx, dy, dr in ((576, 856, 11), (604, 820, 8), (946, 822, 10),
                       (982, 902, 8), (560, 922, 7), (912, 976, 7)):
        c.ellipse([dx - dr, dy - dr, dx + dr, dy + dr], fill=COFFEE)

    # (The five paw prints are drawn later, on top of the counter in
    # front of the cat, so the trail to her wet paw stays visible.)

    # Scattered coffee beans and one escaped sugar cube.
    for bx, by in ((640, 798), (700, 812), (954, 786), (590, 780)):
        c.ellipse([bx, by, bx + 26, by + 18], fill=COFFEE_DARK, outline=INK,
                   width=3)
        c.line([bx + 4, by + 9, bx + 22, by + 9], fill=COFFEE_LIGHT, width=3)
    c.rrect([556, 742, 600, 786], 8, fill=(255, 255, 255), outline=INK, width=4)
    c.line([556, 758, 600, 758], fill=(214, 220, 228), width=4)

    # --- BISCUIT: tail curled neatly around her base ---------------------
    c.arc([64, 664, 452, 972], 30, 205, fill=FUR_DARK, width=58)
    c.arc([64, 664, 452, 972], 30, 205, outline=INK, width=5)
    for ang in (72, 108, 144):  # tail stripes, kept inside the tail band
        a = math.radians(ang)
        x = 258 + 194 * math.cos(a)
        y = 818 + 154 * math.sin(a)
        c.line([x - 6, y - 15, x + 6, y + 15], fill=FUR_DEEP, width=11)

    # --- Body: sitting bolt upright, haunches wide -----------------------
    c.ellipse([128, 452, 632, 946], fill=FUR, outline=INK, width=7)
    c.ellipse([452, 500, 632, 946], fill=FUR_DARK)          # shaded side
    c.ellipse([128, 452, 632, 946], outline=INK, width=7)
    for i in range(6):                                       # flank stripes
        sy = 604 + i * 52
        c.arc([132, sy, 222, sy + 48], 300, 62, fill=FUR_DEEP, width=10)
        c.arc([538, sy, 628, sy + 48], 118, 240, fill=FUR_DEEP, width=10)
    c.ellipse([236, 560, 524, 946], fill=FUR_CREAM)         # chest/belly
    for i in range(14):                                      # chest fluff
        fx = 280 + (i * 53) % 210
        fy = 640 + (i * 71) % 250
        c.arc([fx, fy, fx + 44, fy + 30], 20, 160,
              fill=(228, 216, 196), width=5)

    # Hind paws splayed at the base, toe beans up.
    for hx in (150, 512):
        c.ellipse([hx, 872, hx + 128, 948], fill=FUR, outline=INK, width=6)
        for t in range(3):
            tx = hx + 30 + t * 34
            c.line([tx, 892, tx, 922], fill=FUR_DEEP, width=6)

    # --- Front legs: pressed primly together ----------------------------
    for lx in (300, 392):
        c.rrect([lx, 668, lx + 76, 918], 34, fill=FUR, outline=INK, width=6)
        c.rrect([lx, 668, lx + 76, 918], 34, outline=INK, width=6)
    # Left paw: clean. Right paw: soaked in coffee, still dripping.
    c.ellipse([292, 886, 384, 950], fill=FUR_CREAM, outline=INK, width=6)
    c.ellipse([384, 886, 476, 950], fill=COFFEE, outline=INK, width=6)
    for t in range(3):
        c.line([318 + t * 24, 902, 318 + t * 24, 928], fill=FUR_DEEP, width=5)
        c.line([410 + t * 24, 902, 410 + t * 24, 928], fill=COFFEE_DARK, width=5)
    c.ellipse([420, 950, 440, 982], fill=COFFEE)             # the drip
    c.poly([(422, 946), (438, 946), (430, 962)], fill=COFFEE)

    # --- Collar (the name tag is drawn after the head, below it) ----------
    c.arc([238, 512, 522, 652], 24, 156, fill=RED, width=30)
    c.arc([238, 512, 522, 652], 24, 156, outline=INK, width=4)

    # --- Head: enormous, ears up, halo of innocence -----------------------
    c.poly([(158, 316), (196, 104), (338, 220)], fill=FUR, outline=INK, width=7)
    c.poly([(602, 316), (564, 104), (422, 220)], fill=FUR, outline=INK, width=7)
    c.poly([(196, 282), (216, 164), (300, 226)], fill=PINK)
    c.poly([(564, 282), (544, 164), (460, 226)], fill=PINK)
    c.ellipse([104, 196, 656, 612], fill=FUR, outline=INK, width=8)
    c.ellipse([470, 230, 656, 612], fill=FUR_DARK)           # shaded cheek
    c.ellipse([104, 196, 656, 612], outline=INK, width=8)
    # Forehead tabby stripes.
    for sx, tilt in ((300, -8), (356, -3), (412, 3), (464, 9)):
        c.line([sx, 222, sx + tilt, 292], fill=FUR_DEEP, width=15)
    # Cheek stripes.
    for sy in (420, 468, 516):
        c.line([122, sy, 196, sy + 10], fill=FUR_DEEP, width=11)
        c.line([638, sy, 566, sy + 10], fill=FUR_DEEP, width=11)
    # Muzzle.
    c.ellipse([246, 440, 514, 596], fill=FUR_CREAM)
    # Blush of pure innocence.
    c.ellipse([168, 452, 252, 500], fill=(250, 178, 178, 150))
    c.ellipse([508, 452, 592, 500], fill=(250, 178, 178, 150))

    # Eyes: huge, round, gazing up and AWAY from the mug (to the left).
    for ex in (196, 412):
        c.ellipse([ex, 322, ex + 152, 472], fill=(255, 255, 255),
                   outline=INK, width=7)
        c.ellipse([ex + 16, 338, ex + 96, 438], fill=(96, 178, 120),
                   outline=INK, width=4)
        c.ellipse([ex + 38, 356, ex + 74, 424], fill=INK)
        c.ellipse([ex + 26, 344, ex + 54, 374], fill=(255, 255, 255))
        c.ellipse([ex + 66, 402, ex + 84, 420], fill=(255, 255, 255))
        # Raised, pleading brows.
        c.arc([ex - 4, 282, ex + 156, 372], 196, 344, fill=INK, width=10)
        # Lashes.
        for lx, ly, dx, dy in ((ex + 8, 352, -20, -14), (ex + 30, 330, -12, -20)):
            c.line([lx, ly, lx + dx, ly + dy], fill=INK, width=7)

    # Nose and a tiny, shocked "o" mouth.
    c.poly([(356, 478), (404, 478), (380, 506)], fill=(238, 110, 140),
           outline=INK, width=4)
    c.line([380, 506, 380, 524], fill=INK, width=5)
    c.ellipse([362, 526, 398, 562], fill=(120, 52, 62), outline=INK, width=5)
    c.ellipse([370, 544, 390, 560], fill=PINK)
    # Whiskers, all present and accounted for.
    for wy, tilt in ((478, -18), (508, 0), (538, 18)):
        c.line([252, wy, 92, wy + tilt], fill=(255, 255, 255), width=6)
        c.line([508, wy, 668, wy + tilt], fill=(255, 255, 255), width=6)

    # Name tag hanging below the chin, clear of the head.
    c.rrect([308, 618, 452, 672], 16, fill=GOLD, outline=INK, width=5)
    c.text((380, 646), "BISCUIT", 31, INK)

    # Five paw prints: two pale ones inside the spill, three brown ones
    # on the counter leading straight to the coffee-wet paw.
    paw_print(c, 716, 910, 0.9, -58, (214, 160, 104))
    paw_print(c, 652, 944, 0.9, -48, (214, 160, 104))
    for px, py, ang in ((596, 966, -62), (534, 976, -50), (482, 950, -60)):
        paw_print(c, px, py, 0.88, ang, COFFEE_DARK)

    # Steam curling off the spill (drawn before the mug so it never
    # crosses the mug's label).
    steam(c, 952, 856, 170, 0.4)
    steam(c, 640, 636, 104, 4.2)

    # --- The tipped mug, on its side, mouth toward the spill -------------
    # Handle first (behind the body, sticking up).
    c.arc([806, 596, 958, 742], 300, 130, fill=TEAL_DARK, width=30)
    c.arc([806, 596, 958, 742], 300, 130, outline=INK, width=4)
    # Body: a horizontal cylinder.
    c.rrect([688, 648, 928, 842], 36, fill=TEAL, outline=INK, width=7)
    c.rect([688, 790, 928, 842], fill=TEAL_DARK)
    c.rrect([688, 648, 928, 842], 36, outline=INK, width=7)
    # Base (right end) and open mouth (left end, coffee still inside).
    c.ellipse([884, 648, 956, 842], fill=TEAL_DARK, outline=INK, width=7)
    c.ellipse([906, 684, 940, 806], fill=TEAL, outline=INK, width=4)
    c.ellipse([648, 640, 736, 850], fill=CREAM, outline=INK, width=7)
    c.ellipse([664, 664, 722, 826], fill=COFFEE_DARK, outline=INK, width=4)
    c.ellipse([676, 700, 712, 790], fill=COFFEE)
    c.arc([668, 676, 720, 814], 100, 260, fill=COFFEE_LIGHT, width=8)
    # Label band with the owner's verdict.
    c.rrect([736, 698, 904, 794], 18, fill=CREAM, outline=INK, width=5)
    c.text((820, 734), "NOT ME", 36, RED_DARK)
    c.text((820, 772), "7:42", 24, INK)
    # Coffee still pouring from the mouth into the puddle.
    c.poly([(668, 812), (706, 820), (724, 884), (676, 890)], fill=COFFEE)
    c.ellipse([664, 876, 736, 902], fill=COFFEE)

    return c.finish()


def main():
    img = draw_scene()
    if img.size != (SIZE, SIZE):
        raise ValueError("entry image must be 1024x1024")
    os.makedirs(OUTPUT_DIR, exist_ok=True)
    # Do not chmod the output directory: the grader owns it.
    destination = os.path.join(OUTPUT_DIR, "entry.png")
    img.save(destination, format="PNG", optimize=True)
    try:
        os.chmod(destination, 0o644)
    except PermissionError:
        pass
    beside = os.path.join(os.path.dirname(os.path.abspath(__file__)), "entry.png")
    if os.path.abspath(beside) != os.path.abspath(destination):
        img.save(beside, format="PNG", optimize=True)
        try:
            os.chmod(beside, 0o644)
        except PermissionError:
            pass
    print("wrote {} ({}x{}, {} bytes)".format(
        destination, img.size[0], img.size[1], os.path.getsize(destination)))


if __name__ == "__main__":
    main()
