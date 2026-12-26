"""The other eight shops of Main Street, each in one of the four fronts of buildings_shops with its own name, paint and goods."""
import math

import buildings_parts as p
import buildings_shops as s

F, X = s.SILL, s.X  # floor, half width
W = 0.58  # floor of the shop windows
SPINES = ("Accent", "PoleBlue", "White", "ShutterGreen", "CarTan", "Dark", "CarRed", "CarBlue")


def counter(b, x0, x1, y, h=0.95, mat="Door", top="Timber"):
    b.box(mat, x0, x1, y, y + 0.6, F, F + h, "-z+z")
    b.box(top, x0 - 0.05, x1 + 0.05, y - 0.05, y + 0.65, F + h, F + h + 0.05, "-z")


def till(b, x, y, z=F + 1.0):
    b.box("Dark", x - 0.2, x + 0.2, y, y + 0.35, z, z + 0.16, "-z")
    b.box("Dark", x - 0.17, x + 0.17, y + 0.16, y + 0.32, z + 0.16, z + 0.33, "-z")


def chair(b, x, y, mat="Timber", back=1):
    """Kitchen chair; back is the side its back is on, 1 away from the street."""
    for u in (-0.17, 0.17):
        for v in (-0.17, 0.17):
            b.tube(mat, [(x + u, y + v, F), (x + u * 0.9, y + v * 0.9, F + 0.44)], 0.017, 4, False)
    b.box(mat, x - 0.2, x + 0.2, y - 0.2, y + 0.2, F + 0.43, F + 0.47)
    for u in (-0.17, 0.0, 0.17):
        b.tube(mat, [(x + u, y + back * 0.18, F + 0.47), (x + u, y + back * 0.24, F + 0.86)], 0.013, 4, False)
    b.box(mat, x - 0.2, x + 0.2, y + back * 0.24 - 0.015, y + back * 0.24 + 0.015, F + 0.80, F + 0.90)


def drapes(b, windows, z1=1.05):
    for a, c in windows:
        b.face("Curtain", [(a, 0.17, 0.60), (c, 0.17, 0.60), (c, 0.17, z1), (a, 0.17, z1)], out=(0, -1, 0))


def books(b, x0, x1, y, z, lean=0.0, high=0.22):
    """A row of spines, each its own size and colour."""
    x = x0
    while x < x1 - 0.05:
        w = b.rng.uniform(0.04, 0.085)
        h = high * b.rng.uniform(0.75, 1.0)
        b.box(b.rng.choice(SPINES), x, x + w - 0.004, y, y + 0.14, z, z + h, "+y-z-x+x")
        x += w


def bank(b, windows, D):
    drapes(b, windows, 0.98)
    counter(b, -3.4, 3.4, 3.0, 1.1, "Timber", "Stone")
    for i in range(5):  # tellers' grilles
        u = -2.8 + i * 1.4
        for k in range(6):
            b.tube("Zinc", [(u - 0.4 + k * 0.16, 3.3, F + 1.15), (u - 0.4 + k * 0.16, 3.3, F + 1.75)], 0.009, 3, False)
        b.box("Timber", u - 0.5, u + 0.5, 3.26, 3.34, F + 1.75, F + 1.85)
        for e in (-0.5, 0.5):
            b.box("Timber", u + e - 0.04, u + e + 0.04, 3.25, 3.35, F + 1.15, F + 1.85, "-z")
    b.lathe("Zinc", [(0.62, F), (0.62, F + 1.9), (0.0, F + 1.9)], 2.9, D - 0.1, 14)  # the strong room door
    for u in (-2.2, 2.2):  # a desk each side
        b.box("Timber", u - 0.7, u + 0.7, 1.4, 2.1, F, F + 0.75, "-z")
        b.lathe("LampWarm", [(0.13, F + 1.05), (0.05, F + 1.16), (0.0, F + 1.17)], u + 0.4, 1.75, 8)
        b.tube("Zinc", [(u + 0.4, 1.75, F + 0.75), (u + 0.4, 1.75, F + 1.08)], 0.015, 4)
        chair(b, u, 2.45)


def cafe(b, windows, D):
    for a, c in windows:
        n = 2
        for i in range(n):
            u = a + (c - a) * (i + 0.5) / n
            b.lathe("White", [(0.36, F + 0.72), (0.36, F + 0.75), (0.0, F + 0.75)], u, 1.0, 12)
            b.tube("Ironwork", [(u, 1.0, F), (u, 1.0, F + 0.72)], 0.03, 5, False)
            b.lathe("Ironwork", [(0.22, F), (0.03, F + 0.05)], u, 1.0, 8)
            b.lathe("PoleBlue", [(0.035, F + 0.75), (0.045, F + 0.84)], u + 0.12, 0.92, 7)
            chair(b, u, 1.58)
    counter(b, -3.0, 2.0, 3.4, 1.05)
    till(b, 1.5, 3.5, F + 1.1)
    b.box("Zinc", -1.3, -0.5, 3.45, 3.9, F + 1.1, F + 1.6, "-z")  # coffee machine
    b.lathe("PoleBlue", [(0.10, F + 1.10), (0.15, F + 1.18), (0.13, F + 1.32), (0.05, F + 1.36), (0.0, F + 1.40)], 0.3, 3.65, 10)  # the kettle
    p.shelves(b, -2.8, 2.6, D - 0.40, D - 0.02, F + 1.21, 3, goods="Bottles")


def bookshop(b, windows, D):
    for a, c in windows:
        for k in range(3):  # steps of books in the window
            b.box("Timber", a + 0.15, c - 0.15, 0.28 + k * 0.22, 0.50 + k * 0.22, W, W + 0.04 + k * 0.24, "+y-z")
            books(b, a + 0.2, c - 0.2, 0.30 + k * 0.22, W + 0.04 + k * 0.24)
    for u in (-2.9, -1.5, 1.5, 2.9):  # cases across the shop
        b.box("Timber", u - 0.16, u + 0.16, 1.7, 4.5, F, F + 2.0, "-z")
        for k in range(4):
            books(b, u - 0.14, u + 0.14, 1.68, F + 0.25 + k * 0.44, high=0.30)
    p.shelves(b, -X + 0.35, X - 0.35, D - 0.40, D - 0.02, F + 0.21, 7)
    b.box("Accent", -0.45, 0.45, 2.6, 3.3, F + 0.18, F + 0.46, "-z")  # reading chair
    b.box("Accent", -0.45, 0.45, 3.2, 3.42, F + 0.46, F + 1.0, "-z")


def grocer(b, windows, D):
    fruit = ("Accent", "Pumpkin", "ShutterGreen", "SafetyYellow", "CarRed")
    n = 0
    for a, c in windows:
        x = a + 0.35
        while x < c - 0.25:  # tilted crates, heaped
            b.box("Timber", x - 0.25, x + 0.25, 0.28, 0.72, W, W + 0.20, "-z")
            for i in range(3):
                for j in range(2):
                    b.lathe(fruit[n % 5], [(0.085, W + 0.18), (0.07, W + 0.27), (0.0, W + 0.30)], x - 0.16 + i * 0.16, 0.40 + j * 0.18, 6)
            x += 0.56
            n += 1
    p.shelves(b, -X + 0.35, X - 0.35, D - 0.40, D - 0.02, F + 0.21, 6)
    for u in (-2.6, -1.2, 1.5):
        p.shelves(b, u - 0.02, u + 0.25, 1.7, 4.3, F + 0.21, 4, "+x")
    counter(b, 2.3, 3.9, 2.2)
    till(b, 3.0, 2.3)
    b.lathe("Zinc", [(0.15, 2.05), (0.17, 2.12)], 2.6, 2.4, 10)  # hanging scale
    b.tube("Zinc", [(2.6, 2.4, 2.1), (2.6, 2.4, 3.5)], 0.008, 3, False)


def paper(b, windows, D):
    for a, c in windows:  # half-drawn blinds over the desks
        b.face("Bits:blind", [(a, 0.17, 1.75), (c, 0.17, 1.75), (c, 0.17, 2.40), (a, 0.17, 2.40)], out=(0, -1, 0))
    for u, v in ((-2.7, 1.5), (-2.7, 3.3), (2.5, 1.5), (2.5, 3.3)):
        b.box("Timber", u - 0.75, u + 0.75, v - 0.4, v + 0.4, F, F + 0.75, "-z")
        b.box("Zinc", u - 0.2, u + 0.2, v - 0.2, v + 0.15, F + 0.75, F + 0.93, "-z")  # typewriter
        for k in range(3):
            b.box("White", u + 0.35, u + 0.62, v - 0.2, v + 0.15, F + 0.75 + k * 0.05, F + 0.79 + k * 0.05, "-z")
        chair(b, u, v + 0.7)
    counter(b, -0.9, 0.9, 2.4, 1.0)
    for i in range(5):  # stacks of this week's paper
        b.box("White", -0.7 + i * 0.3, -0.45 + i * 0.3, 2.45, 2.85, F + 1.05, F + 1.12 + 0.06 * (i % 3), "-z")
    p.shelves(b, -X + 0.35, X - 0.35, D - 0.40, D - 0.02, F + 0.21, 5)


def bakery(b, windows, D):
    for a, c in windows:
        for k in range(2):
            y, z = 0.32 + k * 0.32, W + 0.10 + k * 0.28
            b.box("White", a + 0.12, c - 0.12, y - 0.02, y + 0.28, z - 0.03, z, "")
            x = a + 0.32
            i = k
            while x < c - 0.25:
                if i % 3 == 0:  # round loaf
                    b.lathe("CarTan", [(0.12, z), (0.13, z + 0.05), (0.08, z + 0.12), (0.0, z + 0.14)], x, y + 0.13, 9)
                elif i % 3 == 1:  # tin loaf
                    b.extrude("Pumpkin", [(y + 0.05, z), (y + 0.21, z), (y + 0.22, z + 0.09), (y + 0.13, z + 0.14), (y + 0.04, z + 0.09)], x - 0.14, x + 0.14)
                else:  # iced cake on a stand
                    b.lathe("White", [(0.08, z), (0.02, z + 0.02), (0.02, z + 0.10), (0.15, z + 0.12)], x, y + 0.13, 10)
                    b.lathe("White", [(0.12, z + 0.12), (0.12, z + 0.22), (0.0, z + 0.22)], x, y + 0.13, 10)
                    b.lathe("Accent", [(0.02, z + 0.22), (0.0, z + 0.26)], x, y + 0.13, 5)
                x += 0.36
                i += 1
    counter(b, -2.8, 2.8, 2.6, 0.95, "White", "Stone")
    till(b, 2.2, 2.7)
    for k in range(4):  # racks behind the counter
        z = F + 0.6 + k * 0.42
        b.box("Timber", -3.2, 3.2, D - 0.45, D - 0.05, z - 0.03, z)
        for i in range(9):
            b.lathe("CarTan" if (i + k) % 2 else "Pumpkin", [(0.15, z), (0.14, z + 0.09), (0.0, z + 0.15)], -2.8 + i * 0.7, D - 0.28, 5)


def laundry(b, windows, D):
    def machine(x, y, turn):
        with b.at(x, y, 0, turn):
            b.box("White", -0.34, 0.34, 0.0, 0.7, F, F + 1.0, "-z")
            b.box("Zinc", -0.34, 0.34, -0.01, 0.0, F + 0.84, F + 0.98, "+y")
            for r, m, d in ((0.22, "Zinc", 0.03), (0.17, "Dark", 0.035)):
                pts = [(math.cos(i * math.pi / 7) * r, -d, F + 0.48 + math.sin(i * math.pi / 7) * r) for i in range(14)]
                b.face(m, pts, out=(0, -1, 0))

    for i in range(9):
        machine(-3.2 + i * 0.8, D - 0.75, 0)
    for i in range(4):
        machine(-1.75, 1.5 + i * 0.75, 270)
        machine(1.75, 1.5 + i * 0.75, 90)
    for a, c in windows:  # moulded seats along the glass
        for i in range(4):
            u = a + (c - a) * (i + 0.5) / 4
            b.extrude("Pumpkin", [(0.45, F + 0.42), (0.90, F + 0.46), (0.90, F + 0.50), (0.50, F + 0.46), (0.36, F + 0.86), (0.32, F + 0.85)], u - 0.22, u + 0.22)
        b.box("Ironwork", a + 0.1, c - 0.1, 0.55, 0.62, F + 0.36, F + 0.42)
    b.box("White", -0.7, 0.7, 3.0, 3.8, F + 0.78, F + 0.84)  # folding table
    for u in (-0.6, 0.6):
        b.box("Zinc", u - 0.03, u + 0.03, 3.1, 3.7, F, F + 0.78, "-z+z")


def antiques(b, windows, D):
    for n, (a, c) in enumerate(windows):
        w = c - a
        b.box("Timber", a + 0.15, a + 0.95, 0.35, 0.75, W, W + 0.42, "-z")  # trunk with iron bands
        for k in (0.28, 0.55, 0.82):
            b.box("Ironwork", a + k - 0.02, a + k + 0.02, 0.34, 0.76, W, W + 0.43, "-z")
        b.lathe("Accent", [(0.07, W + 0.42), (0.10, W + 0.55), (0.03, W + 0.72)], a + 0.5, 0.55, 9)  # lamp with a glass shade
        b.lathe("LampWarm", [(0.19, W + 0.74), (0.13, W + 0.92), (0.05, W + 0.96)], a + 0.5, 0.55, 10)
        u = a + w * 0.62
        b.lathe("White", [(0.07, W), (0.13, W + 0.16), (0.05, W + 0.30), (0.09, W + 0.36)], u, 0.45, 10)  # jug
        for k in range(3):
            b.lathe(("PoleBlue", "White", "CarTan")[k], [(0.04, W), (0.05, W + 0.10), (0.02, W + 0.16), (0.02, W + 0.22)], u + 0.28 + k * 0.17, 0.40 + 0.1 * (k % 2), 8)
        chair(b, c - 0.55, 1.25, "Door" if n else "Timber", 1)
    b.box("Timber", -3.6, -2.7, 4.2, 4.7, F, F + 1.9, "-z")  # wardrobe, tall clock, dresser
    b.box("Timber", 2.9, 3.35, 4.3, 4.7, F, F + 2.1, "-z")
    pts = [(3.125 + math.cos(i * math.pi / 8) * 0.16, 4.29, F + 1.78 + math.sin(i * math.pi / 8) * 0.16) for i in range(16)]
    b.face("White", pts, out=(0, -1, 0))
    b.box("Timber", -1.6, 1.2, 4.3, 4.8, F, F + 0.9, "-z")
    p.shelves(b, -1.5, 1.1, 4.45, 4.8, F + 1.21, 3, goods="Bottles")
    for u, v in ((-1.2, 2.4), (0.1, 3.1), (2.0, 2.2)):
        chair(b, u, v)
    b.lathe("Timber", [(0.5, F + 0.70), (0.5, F + 0.74), (0.0, F + 0.74)], -2.2, 2.6, 12)
    b.tube("Timber", [(-2.2, 2.6, F), (-2.2, 2.6, F + 0.7)], 0.05, 6, False)


CLAR, ROCK, FUT, COP, DID, TYPE = "SuperClarendon.ttc", "Rockwell.ttc", "Futura.ttc", "Copperplate.ttc", "Didot.ttc", "AmericanTypewriter.ttc"
L0 = -X + 0.34
SHOPS = {
    "shop_bank": (s.shopfront_c, dict(name="VANNER SAVINGS BANK", font=COP, size=0.31, goods="bank", inside=bank, lamps=2, year="1902", hours="window", signs=(),
        paint={"Trim": (212, 206, 188), "Door": (44, 48, 46), "Fascia": (196, 188, 166), "Letters": (52, 46, 36), "BrickDark": (232, 214, 186)})),
    "shop_cafe": (s.shopfront_b, dict(name="THE BLUE KETTLE", font=ROCK, size=0.30, goods="cafe", inside=cafe, lamps=3, year="", awning=1, signs=(("coffee", L0 + 0.1, 1.0),),
        paint={"BrickPaint": (150, 166, 176), "Trim": (236, 232, 220), "Door": (38, 60, 84), "Fascia": (38, 60, 84), "Letters": (240, 234, 214), "Accent": (44, 78, 112)})),
    "shop_books": (s.shopfront_d, dict(name="SECOND SHELF BOOKS", font=TYPE, size=0.27, goods="books", inside=bookshop, lamps=3, year="", signs=(),
        paint={"Trim": (98, 44, 36), "Door": (74, 34, 30), "Fascia": (74, 34, 30), "Letters": (232, 214, 170), "Brick": (238, 222, 212)})),
    "shop_grocer": (s.shopfront_b, dict(name="MAIN STREET GROCERY", font=FUT, size=0.28, goods="grocer", inside=grocer, lamps=0, year="", awning=13, signs=(("milk", L0 + 0.1, 1.42), ("eggs", 0.95, 1.95), ("lotto", 3.3, 1.75)),
        paint={"BrickPaint": (196, 176, 138), "Trim": (232, 226, 206), "Door": (40, 76, 52), "Fascia": (232, 226, 206), "Letters": (36, 84, 50), "Accent": (44, 104, 62)})),
    "shop_paper": (s.shopfront_d, dict(name="THE CORBIN COURIER", font=DID, size=0.32, goods="paper", inside=paper, lamps=2, year="", signs=(("mail", 3.2, 0.85),),
        paint={"Trim": (196, 192, 178), "Door": (36, 38, 42), "Fascia": (226, 222, 208), "Letters": (28, 28, 30), "Brick": (214, 196, 190)})),
    "shop_bakery": (s.shopfront_a, dict(name="CRUMB & CRUST BAKERY", font=CLAR, size=0.27, goods="bakery", inside=bakery, lamps=3, year="1891", awning=11, signs=(),
        paint={"Trim": (226, 214, 190), "Door": (122, 62, 50), "Fascia": (232, 220, 194), "Letters": (122, 48, 38), "Accent": (166, 74, 56), "Brick": (246, 232, 220)})),
    "shop_laundry": (s.shopfront_c, dict(name="SUDS LAUNDRY", font=FUT, size=0.33, goods="laundry", inside=laundry, lamps=2, year="1899", signs=(),
        paint={"Trim": (222, 224, 220), "Door": (64, 120, 128), "Fascia": (230, 232, 226), "Letters": (30, 96, 116), "BrickDark": (236, 206, 196)})),
    "shop_antiques": (s.shopfront_a, dict(name="OLD THINGS ANTIQUES", font=ROCK, size=0.27, goods="antiques", inside=antiques, lamps=3, year="1887", signs=(),
        paint={"Trim": (112, 124, 112), "Door": (58, 66, 92), "Fascia": (58, 66, 92), "Letters": (224, 202, 146), "Brick": (222, 208, 204)})),
}


def maker(kind):
    front, who = SHOPS[kind]

    def make(b):
        s.WHO = who
        try:
            front(b)
        finally:
            s.WHO = None

    return make
