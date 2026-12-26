"""Small signs, labels and machine fronts, and where they sit in the shared pictures. All names are made up.

Every sign of every building is packed into three square pictures of 512 px: signs_a (posters and notices), signs_b (painted
boards and machine fronts) and signs_lit (things with a lamp inside, material SignLit). building_skins.py draws them,
buildings_parts.place() puts one on a wall; both ask pack() where it lies, so nothing has to be lined up by hand.
item(name, width, height in metres, ground colour, art...). art runs from the top left, in fractions of the sign; text size is
cap height in metres; dots = pixels per metre."""

GEO, CLAR, ROCK, NARROW, IMPACT, BRUSH, COPPER, DIN, ARIAL, GILL = (
    "Georgia Bold.ttf", "SuperClarendon.ttc", "Rockwell.ttc", "Arial Narrow Bold.ttf", "Impact.ttf", "Brush Script.ttf",
    "Copperplate.ttc", "DIN Condensed Bold.ttf", "Arial Bold.ttf", "Futura.ttc",
)
RED, CREAM, WHITE, BLACK, BLUE, GREEN, YELLOW, STEEL, NAVY = (
    (164, 34, 30), (238, 228, 200), (238, 238, 232), (26, 26, 28), (32, 74, 138), (34, 84, 58), (232, 190, 58), (150, 152, 152), (28, 40, 78),
)


SIGNS = {}


def item(name, w, h, ground, *art, sheet="a", dots=150, **k):
    SIGNS[name] = dict(name=name, size=(w, h), ground=ground, art=list(art), sheet=sheet, dots=dots, **k)


def T(x, y, size, body, col, face=ARIAL, room=0.92):
    return ("text", x, y, size, body, col, face, room)


def R(a, b, c, d, col):
    return ("rect", a, b, c, d, col)


def poster(name, w, h, ground, top, big, foot, ink=WHITE, band=RED, **k):
    item(name, w, h, ground, R(0, 0, 1, 0.24, band), T(0.5, 0.12, h * 0.10, top, WHITE, NARROW), T(0.5, 0.52, h * 0.24, big, ink, IMPACT), T(0.5, 0.86, h * 0.08, foot, ink, NARROW), **k)


def hours(name, w=0.30, h=0.40, **k):
    rows = [("MON - FRI", "8 - 5:30"), ("SAT", "8 - 4"), ("SUN", "CLOSED")]
    art = [R(0.03, 0.02, 0.97, 0.98, WHITE), R(0.03, 0.02, 0.97, 0.24, RED), T(0.5, 0.13, 0.038, "STORE HOURS", WHITE, NARROW)]
    for i, (a, c) in enumerate(rows):
        art += [T(0.29, 0.40 + i * 0.2, 0.026, a, BLACK, NARROW, 0.42), T(0.74, 0.40 + i * 0.2, 0.026, c, BLACK, NARROW, 0.40)]
    item(name, w, h, RED, *art, **k)


def soda_machine(name, w=0.82, h=1.80):
    art = [R(0, 0, 1, 1, (150, 28, 26)), R(0.04, 0.03, 0.96, 0.62, (176, 30, 28)), ("oval", 0.10, 0.08, 0.90, 0.36, CREAM), T(0.5, 0.17, 0.10, "Falls", (150, 28, 26), BRUSH, 0.6), T(0.5, 0.275, 0.060, "COLA", (150, 28, 26), ROCK, 0.5)]
    art += [T(0.5, 0.45, 0.055, "ICE COLD", CREAM, NARROW), T(0.5, 0.54, 0.045, "50¢", CREAM, IMPACT)]
    for i, c in enumerate([(150, 28, 26), (214, 206, 180), (40, 92, 60), (196, 116, 40), (86, 50, 34), (60, 88, 140)]):
        art += [R(0.10, 0.655 + i * 0.034, 0.56, 0.682 + i * 0.034, c)]
    art += [R(0.68, 0.655, 0.90, 0.80, STEEL), R(0.74, 0.675, 0.84, 0.69, BLACK), R(0.74, 0.72, 0.80, 0.76, BLACK), R(0.12, 0.885, 0.88, 0.965, (18, 18, 19))]
    item(name, w, h, RED, *art, wear=0.18, sheet="lit", dots=125)


def ice_chest(name, w=1.5, h=1.55):
    snow = (232, 242, 248)
    art = [R(0, 0, 1, 1, (214, 220, 222)), R(0, 0, 1, 0.34, (44, 104, 168))]
    art += [T(0.5, 0.17, 0.22, "ICE", snow, IMPACT)]
    art += [("oval", a, 0.255, a + 0.2, 0.42, (214, 220, 222)) for a in (-0.05, 0.12, 0.28, 0.45, 0.62, 0.80)]
    art += [R(0.495, 0.40, 0.505, 0.98, (90, 96, 98)), R(0.02, 0.39, 0.98, 0.40, (120, 126, 128)), R(0.40, 0.62, 0.47, 0.66, STEEL), R(0.53, 0.62, 0.60, 0.66, STEEL)]
    art += [T(0.25, 0.80, 0.055, "8 LB BAG", (44, 104, 168), NARROW, 0.4), T(0.75, 0.80, 0.055, "PAY INSIDE", (160, 34, 30), NARROW, 0.4)]
    item(name, w, h, WHITE, *art, wear=0.2, sheet="b", dots=80)


def pump_face(name, w, h, grade, price, tone):
    """Register head, brand panel and lower door of a mechanical pump, from the top down."""
    art = [R(0, 0, 1, 1, (206, 204, 194)), R(0.05, 0.02, 0.95, 0.30, (16, 16, 17))]
    for i, (t, d) in enumerate((("THIS SALE $", "12.40"), ("GALLONS", f"{12.40 / float(price):.1f}"), ("PRICE PER GALLON", price))):
        y = 0.065 + i * 0.085
        art += [T(0.26, y, 0.018, t, WHITE, NARROW, 0.36), R(0.50, y - 0.030, 0.90, y + 0.030, (232, 230, 218)), T(0.70, y, 0.050, d, BLACK, DIN, 0.36)]
        art += [R(0.50 + 0.1 * k, y - 0.030, 0.503 + 0.1 * k, y + 0.030, (60, 60, 60)) for k in range(1, 4)]
    art += [R(0, 0.315, 1, 0.33, STEEL), R(0, 0.33, 1, 0.56, tone), T(0.5, 0.405, 0.085, "PELL", WHITE, CLAR, 0.7), T(0.5, 0.50, 0.040, grade, WHITE, NARROW, 0.8), R(0, 0.56, 1, 0.572, STEEL)]
    art += [R(0.08, 0.62, 0.92, 0.94, (190, 188, 178)), R(0.10, 0.635, 0.90, 0.925, (212, 210, 200)), R(0.44, 0.76, 0.56, 0.78, STEEL), T(0.5, 0.67, 0.022, "NO SMOKING - STOP ENGINE", RED, NARROW, 0.7), T(0.5, 0.87, 0.016, "INSPECTED CORBIN CO. WEIGHTS & MEASURES", BLACK, NARROW, 0.7)]
    item(name, w, h, WHITE, *art, wear=0.2, sheet="lit", dots=150)


def prices(name, w, h, rows, **k):
    n = len(rows)
    art = [R(0, 0, 1, 1, (40, 40, 42))]
    for i, (g, p, c) in enumerate(rows):
        a, b = (i + 0.03) / n, (i + 0.97) / n
        m = (a + b) / 2
        art += [R(0.015, a, 0.985, b, WHITE), R(0.015, a, 0.42, b, c), T(0.22, m, h / n * 0.30, g, WHITE, NARROW, 0.37), T(0.655, m, h / n * 0.62, p, BLACK, DIN, 0.40), T(0.925, m - 0.10 / n, h / n * 0.26, "9", BLACK, DIN, 0.1), R(0.89, m + 0.06 / n, 0.96, m + 0.09 / n, BLACK), T(0.925, m + 0.24 / n, h / n * 0.20, "10", BLACK, DIN, 0.1)]
    item(name, w, h, WHITE, *art, **k)


GRADES = [("REGULAR", "1.09", RED), ("PLUS", "1.19", BLUE), ("SUPER", "1.27", GREEN), ("DIESEL", "1.15", (70, 70, 72))]
TIN = (222, 218, 204)
SHOP_BLUE, PLUM = (28, 62, 116), (120, 40, 70)

# ---------------------------------------------------------------- notices and posters
hours("hours")
item("window", 0.30, 0.40, NAVY, R(0.03, 0.02, 0.97, 0.98, WHITE), R(0.03, 0.02, 0.97, 0.24, NAVY), T(0.5, 0.13, 0.034, "WINDOW HOURS", WHITE, NARROW), T(0.5, 0.38, 0.030, "MON - FRI", BLACK, NARROW), T(0.5, 0.52, 0.030, "8 - 5", BLACK, NARROW), T(0.5, 0.72, 0.030, "SAT", BLACK, NARROW), T(0.5, 0.86, 0.030, "8 - 12", BLACK, NARROW))
item("clerk", 0.42, 0.34, (30, 32, 34), T(0.5, 0.20, 0.050, "TOWN CLERK", CREAM, GEO), T(0.5, 0.42, 0.034, "ASSESSOR", CREAM, GEO), T(0.5, 0.60, 0.034, "JUSTICE COURT", CREAM, GEO), T(0.5, 0.84, 0.030, "MON - THU  9 - 4", CREAM, NARROW))
poster("seed", 0.46, 0.62, (232, 214, 150), "SEED & FEED", "50 LB", "LAWN MIX 14.95", (70, 58, 30), GREEN)
poster("paint", 0.46, 0.62, WHITE, "PAINT SALE", "2 FOR 1", "INTERIOR FLAT GAL.", NAVY)
item("keys", 0.50, 0.34, YELLOW, T(0.5, 0.34, 0.09, "KEYS", BLACK, IMPACT), T(0.5, 0.74, 0.055, "MADE HERE", BLACK, NARROW))
item("pull", 0.12, 0.06, BLACK, T(0.5, 0.5, 0.030, "PULL", WHITE, NARROW), dots=200)
poster("film", 0.46, 0.60, YELLOW, "FILM DEVELOPED", "1 DAY", "24 EXP. 4.99", BLACK)
poster("cards", 0.50, 0.60, WHITE, "GREETING CARDS", "HALF OFF", "SELECTED STYLES", PLUM, PLUM)
item("rx", 0.42, 0.42, WHITE, T(0.5, 0.42, 0.20, "Rx", BLUE, GEO), T(0.5, 0.84, 0.035, "WE FILL ALL PLANS", BLUE, NARROW))
item("rent", 1.10, 0.74, CREAM, R(0.03, 0.05, 0.97, 0.95, (182, 40, 34)), T(0.5, 0.30, 0.17, "FOR RENT", WHITE, IMPACT), T(0.5, 0.62, 0.060, "STORE - 900 SQ FT - HEAT INCL.", WHITE, NARROW), T(0.5, 0.82, 0.075, "CALL 555-0142", YELLOW, NARROW), dots=110)
item("haircuts", 0.50, 0.62, WHITE, R(0.04, 0.03, 0.96, 0.97, CREAM), T(0.5, 0.14, 0.050, "HAIRCUTS", RED, ROCK), T(0.5, 0.36, 0.036, "MEN  7.00", BLACK, NARROW), T(0.5, 0.52, 0.036, "BOYS  5.50", BLACK, NARROW), T(0.5, 0.68, 0.036, "SHAVE  6.00", BLACK, NARROW), T(0.5, 0.86, 0.030, "WALK IN", RED, NARROW))
item("band", 0.42, 0.50, WHITE, R(0.04, 0.04, 0.96, 0.96, (240, 226, 120)), T(0.5, 0.18, 0.045, "FRI & SAT", BLACK, IMPACT), T(0.5, 0.44, 0.060, "LIVE MUSIC", RED, IMPACT), T(0.5, 0.68, 0.036, "THE GRADY BROS.", BLACK, NARROW), T(0.5, 0.86, 0.030, "NO COVER", BLACK, NARROW))
poster("milk", 0.52, 0.64, WHITE, "VALLEY FARMS", "2.29", "2% MILK GALLON", BLUE, BLUE)
poster("coffee", 0.52, 0.64, (92, 54, 34), "FRESH COFFEE", "59¢", "ANY SIZE - ALL DAY", CREAM)
poster("bait", 0.52, 0.64, YELLOW, "LIVE BAIT", "WORMS", "CRAWLERS & SHINERS", BLACK, GREEN)
poster("lotto", 0.52, 0.34, (240, 240, 236), "NUMBERS GAME", "PLAY HERE", "TODAY BY 7:20", (120, 40, 120), (120, 40, 120))
item("tires", 0.36, 0.52, WHITE, R(0.05, 0.03, 0.95, 0.97, SHOP_BLUE), T(0.5, 0.20, 0.055, "TIRES", WHITE, IMPACT), T(0.5, 0.42, 0.040, "LUBE & OIL", WHITE, NARROW), T(0.5, 0.60, 0.040, "INSPECTIONS", WHITE, NARROW), T(0.5, 0.82, 0.045, "MON - FRI", YELLOW, NARROW))
item("air", 0.30, 0.40, RED, T(0.5, 0.28, 0.12, "AIR", WHITE, IMPACT), T(0.5, 0.66, 0.06, "25¢", YELLOW, IMPACT), T(0.5, 0.88, 0.024, "QUARTERS ONLY", WHITE, NARROW))
item("phone", 0.34, 0.60, (54, 60, 66), R(0, 0, 1, 0.22, (40, 92, 160)), T(0.5, 0.11, 0.055, "PHONE", WHITE, ARIAL), R(0.12, 0.30, 0.40, 0.90, (18, 18, 20)), R(0.50, 0.32, 0.90, 0.64, STEEL), *[R(0.54 + 0.12 * i, 0.36 + 0.07 * j, 0.62 + 0.12 * i, 0.40 + 0.07 * j, (230, 230, 228)) for i in range(3) for j in range(4)], R(0.55, 0.74, 0.85, 0.86, BLACK))
item("paper", 0.42, 0.52, (30, 74, 130), R(0.08, 0.06, 0.92, 0.22, WHITE), T(0.5, 0.14, 0.038, "CORBIN COUNTY GAZETTE", BLACK, GEO, 0.8), R(0.10, 0.30, 0.90, 0.86, (222, 220, 210)), T(0.5, 0.38, 0.026, "BRIDGE VOTE TONIGHT", BLACK, NARROW, 0.7), R(0.14, 0.46, 0.50, 0.80, (120, 120, 118)), R(0.54, 0.46, 0.86, 0.80, (176, 174, 166)))
item("oil", 0.62, 0.30, YELLOW, T(0.5, 0.36, 0.09, "MOTOR OIL", BLACK, IMPACT), T(0.5, 0.76, 0.05, "10W-30   99¢ QT", RED, NARROW))
item("mail", 0.60, 0.40, (30, 58, 110), T(0.5, 0.36, 0.10, "U.S. MAIL", WHITE, ARIAL), T(0.5, 0.74, 0.045, "PICKUP 4:30 PM", WHITE, NARROW), dots=110)
item("noparking", 0.40, 0.55, WHITE, T(0.5, 0.26, 0.11, "NO", RED, ARIAL), T(0.5, 0.52, 0.070, "PARKING", RED, NARROW), T(0.5, 0.78, 0.045, "FIRE LANE", RED, NARROW), dots=110)
item("danger", 0.60, 0.42, WHITE, R(0.03, 0.05, 0.97, 0.38, RED), T(0.5, 0.21, 0.10, "DANGER", WHITE, IMPACT), T(0.5, 0.56, 0.062, "KEEP OUT", BLACK, ARIAL), T(0.5, 0.80, 0.045, "HARD HAT AREA", BLACK, NARROW), dots=110)
item("office", 0.60, 0.20, (40, 66, 52), T(0.5, 0.5, 0.10, "OFFICE", CREAM, ROCK), dots=110)
item("corn", 1.10, 0.42, (238, 230, 200), T(0.5, 0.36, 0.17, "SWEET CORN", GREEN, IMPACT), T(0.5, 0.78, 0.09, "PICKED TODAY  12 / 2.50", RED, NARROW), dots=100)
item("eggs", 0.70, 0.34, (238, 230, 200), T(0.5, 0.38, 0.13, "EGGS", RED, IMPACT), T(0.5, 0.78, 0.07, "1.25 DOZ", BLACK, NARROW), dots=100)
item("honesty", 0.34, 0.24, WHITE, T(0.5, 0.34, 0.06, "PAY HERE", RED, IMPACT), T(0.5, 0.72, 0.034, "PLEASE BE HONEST", BLACK, NARROW))
item("syrup", 0.90, 0.60, (238, 230, 206), T(0.5, 0.24, 0.10, "PURE", (110, 56, 26), ROCK), T(0.5, 0.52, 0.15, "MAPLE SYRUP", RED, IMPACT), T(0.5, 0.82, 0.065, "QT  9.50   GAL  32.00", BLACK, NARROW), dots=100)
item("menu", 0.90, 0.70, WHITE, R(0.02, 0.02, 0.98, 0.18, RED), T(0.5, 0.10, 0.065, "MENU", WHITE, IMPACT), *[T(0.33, 0.30 + 0.13 * i, 0.044, a, BLACK, NARROW, 0.55) for i, a in enumerate(("HOT DOG", "HAMBURGER", "FRIES", "CONE", "SHAKE"))], *[T(0.82, 0.30 + 0.13 * i, 0.044, a, RED, NARROW, 0.25) for i, a in enumerate(("1.25", "1.75", "1.10", ".95", "1.60"))], dots=125)
item("services", 1.30, 0.95, (30, 32, 34), T(0.5, 0.14, 0.085, "SUNDAY SERVICE 10 AM", WHITE, NARROW), T(0.5, 0.36, 0.085, "SUPPER SAT 5 TO 7", WHITE, NARROW), T(0.5, 0.60, 0.085, "ALL ARE WELCOME", WHITE, NARROW), T(0.5, 0.84, 0.060, "REV. A. WHITBECK", WHITE, NARROW), dots=75)
poster("special", 0.70, 0.90, WHITE, "THIS WEEK", "79¢ LB", "FRESH CHICKEN LEGS", RED, BLUE, dots=95)
poster("soap", 0.70, 0.90, YELLOW, "SAVE", "3 FOR 5", "LAUNDRY SOAP 42 OZ", BLACK, RED, dots=95)
item("trespass", 0.36, 0.36, YELLOW, T(0.5, 0.28, 0.07, "POSTED", BLACK, IMPACT), T(0.5, 0.58, 0.045, "PRIVATE", BLACK, NARROW), T(0.5, 0.80, 0.045, "PROPERTY", BLACK, NARROW), dots=110)
item("show", 0.70, 1.02, (36, 30, 44), R(0.05, 0.035, 0.95, 0.965, (206, 128, 58)), ("oval", 0.20, 0.10, 0.80, 0.52, (238, 204, 120)), R(0.05, 0.44, 0.95, 0.70, (44, 60, 78)), T(0.5, 0.56, 0.13, "LAST FERRY", CREAM, IMPACT), T(0.5, 0.83, 0.05, "NOW SHOWING", (36, 30, 44), NARROW), dots=95)
for n in range(1, 11):  # room and bay numbers
    item(f"no{n}", 0.16, 0.16, (40, 42, 44), T(0.5, 0.5, 0.10, str(n), WHITE, ARIAL, 0.8), dots=160)

# ---------------------------------------------------------------- painted boards and machine fronts
ice_chest("ice")
item("ghost", 3.9, 2.70, (52, 60, 78), T(0.5, 0.17, 0.42, "BURDEN'S", (232, 224, 200), CLAR, 0.92), T(0.5, 0.50, 0.50, "FLOUR", (232, 208, 140), CLAR, 0.88), T(0.5, 0.80, 0.24, "MILLED AT PELL FALLS", (232, 224, 200), NARROW, 0.92), ghost=True, sheet="b", dots=56)
item("mills", 13.0, 1.5, (240, 236, 222), T(0.5, 0.5, 1.05, "PELL FALLS KNITTING CO.", (60, 52, 50), CLAR, 0.96), ghost=True, clear=True, sheet="b", dots=38)
item("tavern", 0.62, 0.92, (34, 54, 44), ("oval", 0.06, 0.04, 0.94, 0.96, (206, 170, 84)), ("oval", 0.10, 0.065, 0.90, 0.935, (30, 48, 40)), T(0.5, 0.26, 0.050, "THE", CREAM, GEO, 0.4), T(0.5, 0.45, 0.11, "FALLS", (222, 188, 100), CLAR, 0.70), T(0.5, 0.64, 0.065, "TAVERN", CREAM, GEO, 0.62), T(0.5, 0.80, 0.034, "EST. 1933", CREAM, GEO, 0.45), sheet="b", dots=140)
item("self", 1.10, 0.26, WHITE, R(0.01, 0.05, 0.99, 0.95, BLUE), T(0.5, 0.5, 0.12, "SELF SERVE", WHITE, NARROW), sheet="b", dots=110)
item("feed", 2.2, 1.1, (228, 206, 120), R(0.02, 0.04, 0.98, 0.96, (150, 40, 34)), T(0.5, 0.26, 0.20, "VALLEY FARMS", CREAM, CLAR), T(0.5, 0.58, 0.26, "FEEDS", (240, 212, 110), IMPACT), T(0.5, 0.85, 0.10, "DAIRY - POULTRY - HOG", CREAM, NARROW), sheet="b", dots=75, wear=0.25)
item("cola", 1.6, 0.8, (150, 28, 26), ("oval", 0.03, 0.06, 0.60, 0.94, CREAM), T(0.315, 0.40, 0.22, "Falls", (150, 28, 26), BRUSH, 0.45), T(0.315, 0.70, 0.13, "COLA", (150, 28, 26), ROCK, 0.4), T(0.80, 0.36, 0.13, "ICE", CREAM, IMPACT, 0.3), T(0.80, 0.66, 0.13, "COLD", CREAM, IMPACT, 0.32), sheet="b", dots=90, wear=0.2)
item("freight", 4.4, 0.9, (226, 222, 208), R(0, 0, 1, 0.12, (36, 70, 120)), R(0, 0.88, 1, 1, (36, 70, 120)), T(0.5, 0.40, 0.38, "TRI-COUNTY FREIGHT", (36, 70, 120), ARIAL, 0.94), T(0.5, 0.73, 0.14, "ALL DRIVERS REPORT TO WINDOW", BLACK, NARROW, 0.8), sheet="b", dots=58)
item("salvage", 3.6, 1.1, (222, 206, 150), T(0.5, 0.30, 0.34, "BODNAR", (150, 34, 28), IMPACT, 0.6), T(0.5, 0.64, 0.20, "AUTO SALVAGE", BLACK, ARIAL, 0.9), T(0.5, 0.88, 0.11, "USED PARTS - WE BUY WRECKS", BLACK, NARROW, 0.9), sheet="b", dots=62, wear=0.3)
item("highway", 3.8, 0.8, (34, 74, 54), R(0.01, 0.05, 0.99, 0.95, (40, 88, 64)), T(0.5, 0.34, 0.24, "CORBIN COUNTY", WHITE, ARIAL, 0.9), T(0.5, 0.71, 0.20, "HIGHWAY DEPARTMENT", WHITE, NARROW, 0.9), sheet="b", dots=62)
item("snacks", 3.0, 0.75, (238, 232, 212), R(0, 0, 1, 0.10, RED), R(0, 0.90, 1, 1, RED), T(0.5, 0.40, 0.32, "THE COLD SPOON", RED, BRUSH, 0.92), T(0.5, 0.77, 0.12, "ICE CREAM - BURGERS - SHAKES", BLUE, NARROW, 0.9), sheet="b", dots=75)
item("general", 5.2, 0.85, (56, 74, 62), R(0.008, 0.05, 0.992, 0.95, (62, 82, 70)), T(0.5, 0.52, 0.44, "DUNN'S GENERAL STORE", (232, 216, 168), CLAR, 0.95), sheet="b", dots=60)
item("fuel", 0.56, 0.80, (170, 34, 30), R(0.12, 0.06, 0.88, 0.40, (236, 232, 220)), T(0.5, 0.16, 0.07, "GALLONS", BLACK, NARROW, 0.6), T(0.5, 0.30, 0.09, "0 6.4", BLACK, DIN, 0.6), T(0.5, 0.60, 0.10, "PELL", WHITE, CLAR, 0.8), T(0.5, 0.82, 0.05, "REGULAR", WHITE, NARROW), sheet="b", dots=110)
item("school", 0.9, 0.5, (236, 232, 220), T(0.5, 0.34, 0.12, "DISTRICT NO. 4", BLACK, ROCK, 0.9), T(0.5, 0.72, 0.12, "1868", BLACK, ROCK, 0.6), sheet="b", dots=90)

# ---------------------------------------------------------------- with a lamp inside
soda_machine("soda")
item("open", 0.60, 0.26, (26, 9, 9), T(0.5, 0.5, 0.15, "OPEN", (255, 88, 60), GILL), sheet="lit", dots=150)
item("lager", 0.70, 0.34, (12, 14, 30), T(0.5, 0.34, 0.12, "Old Corbin", (120, 190, 255), BRUSH, 0.86), T(0.5, 0.76, 0.06, "LAGER", (255, 210, 90), NARROW, 0.6), sheet="lit", dots=150)
item("drugs", 0.60, 2.55, SHOP_BLUE, R(0.05, 0.012, 0.95, 0.988, CREAM), R(0.10, 0.024, 0.90, 0.976, SHOP_BLUE), *[T(0.5, 0.13 + 0.185 * i, 0.27, c, CREAM, IMPACT, 0.62) for i, c in enumerate("DRUGS")], sheet="lit", dots=80)
pump_face("pump", 0.96, 1.62, "UNLEADED", "1.09", (150, 30, 28))
prices("prices", 1.70, 1.60, GRADES, sheet="lit", dots=100)
item("diner", 3.6, 0.72, (150, 30, 28), R(0.008, 0.04, 0.992, 0.96, (166, 34, 30)), T(0.5, 0.53, 0.40, "MISS PELL DINER", (255, 236, 190), BRUSH, 0.92), sheet="lit", dots=68)
item("motel", 2.3, 1.7, (24, 44, 62), ("oval", 0.72, 0.05, 0.94, 0.33, (250, 226, 150)), ("oval", 0.66, 0.02, 0.87, 0.28, (24, 44, 62)), T(0.36, 0.20, 0.27, "Pine Hollow", (255, 214, 120), BRUSH, 0.62), T(0.5, 0.53, 0.50, "MOTEL", (255, 120, 80), GILL, 0.88), R(0.10, 0.77, 0.90, 0.93, (12, 20, 26)), T(0.5, 0.85, 0.16, "VACANCY", (120, 255, 150), GILL, 0.7), sheet="lit", dots=78)
item("marquee", 4.4, 0.95, (244, 238, 218), T(0.5, 0.30, 0.30, "THE LAST FERRY", (30, 26, 28), DIN, 0.9), T(0.5, 0.73, 0.24, "NIGHTLY 7:00 & 9:10", (150, 28, 26), DIN, 0.86), sheet="lit", dots=62)
item("clock", 1.3, 1.3, (30, 30, 32), ("oval", 0.01, 0.01, 0.99, 0.99, (34, 34, 36)), ("oval", 0.05, 0.05, 0.95, 0.95, (240, 234, 214)), *[T(0.5 + 0.37 * a, 0.5 - 0.37 * c, 0.115, t, (26, 26, 28), GEO, 0.3) for a, c, t in ((0, 1, "XII"), (0.5, 0.866, "I"), (0.866, 0.5, "II"), (1, 0, "III"), (0.866, -0.5, "IV"), (0.5, -0.866, "V"), (0, -1, "VI"), (-0.5, -0.866, "VII"), (-0.866, -0.5, "VIII"), (-1, 0, "IX"), (-0.866, 0.5, "X"), (-0.5, 0.866, "XI"))], ("line", 0.5, 0.5, 0.70, 0.40, 0.045, (24, 24, 26)), ("line", 0.5, 0.5, 0.44, 0.17, 0.030, (24, 24, 26)), sheet="lit", dots=88)
item("eat", 0.75, 0.42, (20, 22, 40), T(0.5, 0.5, 0.26, "EAT", (255, 96, 70), GILL, 0.8), sheet="lit", dots=110)

SIDE = 512


def pack():
    """Where each sign lies: name -> (sheet, left, top, width, height) in pixels. Biggest first, each as high up as it will go."""
    where = {}
    for sheet in ("a", "b", "lit"):
        sky = [0] * SIDE  # how far down each column of pixels is filled
        some = [(s["name"], *(max(8, round(v * s["dots"])) for v in s["size"])) for s in SIGNS.values() if s["sheet"] == sheet]
        for name, w, h in sorted(some, key=lambda q: (-q[2], -q[1], q[0])):
            y, x = min((max(sky[x : x + w]), x) for x in range(0, SIDE - w + 1, 2))
            if y + h > SIDE:
                raise ValueError(f"signs_{sheet} is too full for {name}")
            where[name] = (f"signs_{sheet}", x, y, w, h)
            sky[x : x + w + 2] = [y + h + 2] * len(sky[x : x + w + 2])
    return where


# where the first buildings hang theirs: key -> (sign, left, bottom)
AT = {
    "shopfront_a": {"hours": ("hours", -0.40, 1.35), "seed": ("seed", -3.70, 1.02), "paint": ("paint", 3.20, 1.02), "keys": ("keys", 1.05, 1.92), "pull": ("pull", 0.10, 1.12)},
    "shopfront_b": {"hours": ("hours", -0.40, 1.35), "film": ("film", 3.05, 1.02), "cards": ("cards", -3.65, 1.02), "rx": ("rx", 0.90, 1.86)},
    "shopfront_c": {"rent": ("rent", -3.80, 1.20), "price": ("haircuts", 2.57, 1.05), "ghost": ("ghost", -5.90, 5.20)},
    "shopfront_d": {"open": ("open", 1.35, 1.78), "lager": ("lager", -2.36, 1.74), "band": ("band", 2.85, 1.66)},
    "gas_shop": {"ice": ("ice", 3.41, 0.14), "milk": ("milk", -2.64, 1.10), "coffee": ("coffee", -1.92, 1.96), "bait": ("bait", 2.47, 1.10), "lotto": ("lotto", -0.17, 1.96), "hours": ("hours", 1.05, 1.20), "bay": ("tires", -3.83, 1.62), "air": ("air", -7.4, 0.98), "phone": ("phone", 7.42, 1.10), "paper": ("paper", 6.19, 0.36), "soda": ("soda", 5.12, 0.14), "open": ("open", -0.78, 1.99)},
    "gas_canopy": {"prices": ("prices", -0.85, 2.02), "self": ("self", 1.05, 2.30), "oil": ("oil", 2.25, 0.40)},
}


if __name__ == "__main__":
    for n, w in pack().items():
        print(n, w)
