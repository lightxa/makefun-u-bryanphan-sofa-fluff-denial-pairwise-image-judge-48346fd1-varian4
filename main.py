#!/usr/bin/env python3
"""King of Nothing Happened: a golden retriever in a fluff cape and crown,
enthroned on the exploded sofa cushion, issuing a royal decree of innocence.
Pure stdlib, deterministic, 1024x1024 PNG."""
import math, os, random, struct, zlib

W = H = 1024
px = bytearray(W * H * 3)

def C(hexs):
    return tuple(int(hexs[i:i+2], 16) for i in (0, 2, 4))

def setp(x, y, col):
    if 0 <= x < W and 0 <= y < H:
        i = (y * W + x) * 3
        px[i:i+3] = bytes(col)

def blend(x, y, col, a):
    if 0 <= x < W and 0 <= y < H:
        i = (y * W + x) * 3
        for k in range(3):
            px[i+k] = int(px[i+k] * (1-a) + col[k] * a)

def rect(x0, y0, x1, y1, col):
    for y in range(max(0,int(y0)), min(H,int(y1))):
        row = y * W * 3
        for x in range(max(0,int(x0)), min(W,int(x1))):
            i = row + x*3; px[i:i+3] = bytes(col)

def ellipse(cx, cy, rx, ry, col, a=1.0):
    for y in range(int(cy-ry), int(cy+ry)+1):
        if not (0 <= y < H): continue
        t = (y-cy)/ry
        if abs(t) > 1: continue
        dx = rx * math.sqrt(1-t*t)
        for x in range(int(cx-dx), int(cx+dx)+1):
            if a >= 1: setp(x, y, col)
            else: blend(x, y, col, a)

def circle(cx, cy, r, col, a=1.0):
    ellipse(cx, cy, r, r, col, a)

def poly(pts, col, a=1.0):
    ys = [p[1] for p in pts]
    for y in range(int(min(ys)), int(max(ys))+1):
        nodes = []
        n = len(pts)
        for i in range(n):
            x1,y1 = pts[i]; x2,y2 = pts[(i+1)%n]
            if (y1 <= y < y2) or (y2 <= y < y1):
                nodes.append(x1 + (y-y1)*(x2-x1)/(y2-y1))
        nodes.sort()
        for i in range(0, len(nodes)-1, 2):
            for x in range(int(nodes[i]), int(nodes[i+1])+1):
                if a >= 1: setp(x, y, col)
                else: blend(x, y, col, a)

def line(x1, y1, x2, y2, w, col):
    steps = int(max(abs(x2-x1), abs(y2-y1))) + 1
    for s in range(steps+1):
        t = s/steps
        circle(x1+(x2-x1)*t, y1+(y2-y1)*t, w/2, col)

def rrect(x0, y0, x1, y1, r, col):
    rect(x0+r, y0, x1-r, y1, col); rect(x0, y0+r, x1, y1-r, col)
    for cx, cy in [(x0+r,y0+r),(x1-r,y0+r),(x0+r,y1-r),(x1-r,y1-r)]:
        circle(cx, cy, r, col)

def outline_ellipse(cx, cy, rx, ry, w, col):
    for deg in range(0, 3600):
        t = math.radians(deg/10)
        circle(cx+rx*math.cos(t), cy+ry*math.sin(t), w/2, col)

FONT = {
 'A':["01110","10001","10001","11111","10001","10001","10001"],
 'C':["01110","10001","10000","10000","10000","10001","01110"],
 'D':["11110","10001","10001","10001","10001","10001","11110"],
 'E':["11111","10000","10000","11110","10000","10000","11111"],
 'G':["01110","10001","10000","10111","10001","10001","01111"],
 'H':["10001","10001","10001","11111","10001","10001","10001"],
 'I':["01110","00100","00100","00100","00100","00100","01110"],
 'K':["10001","10010","10100","11000","10100","10010","10001"],
 'L':["10000","10000","10000","10000","10000","10000","11111"],
 'N':["10001","11001","10101","10011","10001","10001","10001"],
 'O':["01110","10001","10001","10001","10001","10001","01110"],
 'P':["11110","10001","10001","11110","10000","10000","10000"],
 'R':["11110","10001","10001","11110","10100","10010","10001"],
 'S':["01111","10000","10000","01110","00001","00001","11110"],
 'T':["11111","00100","00100","00100","00100","00100","00100"],
 'Y':["10001","10001","01010","00100","00100","00100","00100"],
 ':':["00000","00110","00110","00000","00110","00110","00000"],
 ' ':["00000"]*7,
}
def text(cx, cy, s, scale, col):
    w = len(s)*6*scale - scale
    x = cx - w/2
    for ch in s:
        g = FONT.get(ch, FONT[' '])
        for r in range(7):
            for c in range(5):
                if g[r][c] == '1':
                    rect(x+c*scale, cy+r*scale, x+(c+1)*scale, cy+(r+1)*scale, col)
        x += 6*scale

def fluff(cx, cy, r, rng, base="ffffff", shade="d9e6f2"):
    # cluster of overlapping puffs = one readable cloud of stuffing
    for _ in range(9):
        a = rng.uniform(0, 6.28); d = rng.uniform(0, r*0.55)
        circle(cx+math.cos(a)*d, cy+math.sin(a)*d*0.7, rng.uniform(r*0.35, r*0.6), C(shade))
    for _ in range(9):
        a = rng.uniform(0, 6.28); d = rng.uniform(0, r*0.5)
        circle(cx+math.cos(a)*d, cy+math.sin(a)*d*0.7-4, rng.uniform(r*0.3, r*0.55), C(base))

def scene():
    rng = random.Random(48346)
    # room
    rect(0, 0, W, 700, C("f7d9a8"))
    rect(0, 0, W, 120, C("f2c98d"))
    rect(0, 700, W, H, C("b06a3b"))
    for i in range(6):
        rect(0, 712+i*52, W, 716+i*52, C("96552e"))
    ellipse(512, 760, 470, 150, C("c94f4f"))          # rug
    ellipse(512, 760, 410, 122, C("e08a5a"))
    # crooked picture, knocked askew by the "accident"
    poly([(96,84),(292,58),(310,224),(114,252)], C("7a4a21"))
    poly([(116,100),(276,78),(290,208),(130,232)], C("bfe3ef"))
    circle(238, 118, 24, C("ffd94d")); poly([(130,232),(200,150),(252,232)], C("6aae6f"))
    poly([(736,66),(922,92),(906,248),(722,222)], C("7a4a21"))
    poly([(754,86),(902,106),(890,226),(742,208)], C("fdeec9"))
    ellipse(822, 156, 52, 34, C("e8a33d")); circle(866, 132, 26, C("e8a33d"))  # dog portrait
    circle(874, 128, 4, C("2b1c10")); ellipse(888, 142, 12, 8, C("2b1c10"))

    # ---- wrecked sofa behind the throne ----
    rrect(96, 352, 928, 640, 46, C("2e7f86"))          # back
    rrect(120, 376, 904, 560, 36, C("35969e"))
    line(512, 386, 512, 548, 10, C("2e7f86"))
    for bx in (300, 410, 614, 724):
        circle(bx, 452, 12, C("25666c"))
    rrect(64, 470, 218, 742, 44, C("2e7f86"))          # arms
    rrect(806, 470, 960, 742, 44, C("2e7f86"))
    ellipse(141, 486, 72, 34, C("3fa5ad")); ellipse(883, 486, 72, 34, C("3fa5ad"))
    rrect(196, 560, 828, 700, 30, C("35969e"))         # seat
    # torn seat holes with springs and stuffing erupting
    ellipse(300, 612, 92, 44, C("173f43")); ellipse(724, 612, 92, 44, C("173f43"))
    for sx, sy in [(268,600),(724,600)]:
        pts = [(sx-34+i*12, sy + (16 if i%2 else -16)) for i in range(7)]
        for i in range(len(pts)-1):
            line(pts[i][0], pts[i][1], pts[i+1][0], pts[i+1][1], 7, C("8d99a6"))
    fluff(300, 566, 62, rng); fluff(724, 566, 62, rng)
    fluff(150, 640, 54, rng); fluff(874, 640, 54, rng)
    # fallen ripped cushion on the floor
    poly([(70,792),(252,748),(292,846),(104,892)], C("35969e"))
    poly([(150,792),(226,776),(238,828),(162,846)], C("173f43"))
    fluff(196, 800, 48, rng)

    # ---- royal cape (behind dog, fluff-trimmed) ----
    poly([(512,452),(300,540),(196,856),(828,856),(724,540)], C("b81f2d"))
    poly([(512,452),(348,548),(286,856),(738,856),(676,548)], C("d42b3a"))
    for t in range(15):  # white fluff trim along cape hem
        x = 216 + t*42
        circle(x, 848 - abs(t-7)*4, 30, C("ffffff"))
        circle(x, 858 - abs(t-7)*4, 22, C("eef4fb"))

    # tail curving up from behind the cape, wagging, motion arcs
    for s in range(25):
        t = s/24
        x = 650 + 190*t
        y = 800 - 210*t*t
        circle(x, y, 26 - 6*t, C("d98a2b"))
    circle(842, 588, 30, C("f2b95c"))
    for r in (52, 80):
        for deg in range(-70, 10, 4):
            a = math.radians(deg)
            circle(842+r*math.cos(a), 588+r*math.sin(a), 6, C("8a5a20"))

    # ---- the king himself ----
    ellipse(512, 640, 158, 178, C("e8a33d"))           # body, chest out
    ellipse(512, 668, 104, 138, C("f7cf8a"))           # cream chest
    ellipse(404, 782, 62, 44, C("d98a2b"))             # haunches
    ellipse(620, 782, 62, 44, C("d98a2b"))
    # front leg planted proudly on the fluff
    line(448, 700, 438, 824, 58, C("e8a33d"))
    ellipse(436, 838, 48, 28, C("f2b95c"))
    for dx in (-24, 0, 24):
        line(436+dx, 824, 436+dx, 848, 6, C("b96f1e"))
    # raised paw: the royal wave
    line(596, 620, 706, 500, 56, C("e8a33d"))
    ellipse(722, 478, 46, 54, C("f2b95c"))
    ellipse(722, 492, 24, 20, C("c96f5a"))             # paw pad
    for dx, dy in [(-34,-34),(-12,-46),(12,-46),(34,-34)]:
        circle(722+dx, 478+dy, 13, C("c96f5a"))
    for r in (74, 104):                                 # wave arcs
        for deg in range(-96, -18, 4):
            a = math.radians(deg)
            circle(722+r*math.cos(a), 478+r*math.sin(a), 6, C("8a5a20"))
    # ears
    ellipse(392, 420, 52, 104, C("c4741f"))
    ellipse(632, 420, 52, 104, C("c4741f"))
    ellipse(398, 436, 30, 76, C("a85e18"))
    ellipse(626, 436, 30, 76, C("a85e18"))
    # head held high
    circle(512, 392, 132, C("f0ad45"))
    ellipse(512, 330, 104, 66, C("f7bd63"))
    ellipse(512, 462, 82, 58, C("fbe3b0"))             # muzzle
    ellipse(512, 432, 34, 24, C("2b1c10"))             # nose
    ellipse(500, 424, 12, 8, C("6b5138"))
    line(512, 454, 512, 478, 7, C("8a5a20"))
    # smug little smile, chin up
    for deg in range(18, 164, 4):
        a = math.radians(deg)
        circle(512+44*math.cos(a), 462+30*math.sin(a), 6, C("8a5a20"))
    ellipse(512, 502, 26, 16, C("f28ba8"))             # tongue tip
    # eyes glancing sideways: who, me?
    for ex in (456, 568):
        ellipse(ex, 382, 30, 34, C("ffffff"))
        circle(ex-13, 378, 15, C("2b1c10"))
        circle(ex-18, 372, 5, C("ffffff"))
        line(ex-30, 330, ex+26, 318, 11, C("a85e18"))  # raised innocent brows
    ellipse(420, 448, 30, 18, C("f28ba8"), 0.55)       # blush
    ellipse(604, 448, 30, 18, C("f28ba8"), 0.55)
    circle(560, 424, 13, C("ffffff"))                  # fluff stuck on cheek
    circle(574, 434, 10, C("ffffff"))

    # ---- crown, tilted, stuffed with fluff ----
    poly([(420,296),(428,196),(478,258),(512,178),(546,258),(596,196),(604,296)], C("f7c948"))
    poly([(420,296),(428,196),(478,258),(512,178),(512,296)], C("ffd94d"))
    rrect(414, 288, 610, 324, 14, C("e0a81e"))
    for cx, col in [(456,"d42b3a"),(512,"2e7f86"),(568,"d42b3a")]:
        circle(cx, 306, 13, C(col)); circle(cx-4, 302, 4, C("ffffff"))
    for cx, cy in [(428,192),(512,172),(596,192)]:
        circle(cx, cy, 15, C("f7c948"))
    fluff(512, 210, 34, rng)                            # fluff bursting from crown
    fluff(438, 252, 24, rng)

    # ---- fluff mountain throne + airborne evidence ----
    for cx, cy, r in [(180,884,86),(330,836,100),(512,852,116),(694,836,100),
                      (844,884,86),(256,918,80),(768,918,80),(512,922,96),
                      (120,800,58),(904,800,58),(420,884,84),(604,884,84)]:
        fluff(cx, cy, r, rng)
    for cx, cy, r in [(238,300,34),(796,282,38),(168,452,30),(862,438,32),
                      (320,168,26),(700,150,28),(512,96,24)]:
        fluff(cx, cy, r, rng)
    ellipse(436, 826, 50, 30, C("f2b95c"))             # planted paw atop the fluff
    for dx in (-24, 0, 24):
        line(436+dx, 810, 436+dx, 838, 6, C("b96f1e"))
    for _ in range(46):                                 # drifting bits
        circle(rng.uniform(40,984), rng.uniform(60,760), rng.uniform(4,11), C("ffffff"))

    # decree banner
    poly([(62,946),(150,922),(150,1002),(62,978)], C("8f1622"))
    poly([(962,946),(874,922),(874,1002),(962,978)], C("8f1622"))
    rrect(132, 918, 892, 1006, 18, C("b81f2d"))
    rrect(146, 930, 878, 994, 12, C("d42b3a"))
    text(512, 948, "ROYAL DECREE: NOTHING HAPPENED", 4, C("ffffff"))

def save():
    raw = b"".join(b"\x00" + bytes(px[y*W*3:(y+1)*W*3]) for y in range(H))
    def chunk(tag, data):
        c = struct.pack(">I", len(data)) + tag + data
        return c + struct.pack(">I", zlib.crc32(tag + data) & 0xffffffff)
    png = (b"\x89PNG\r\n\x1a\n"
           + chunk(b"IHDR", struct.pack(">IIBBBBB", W, H, 8, 2, 0, 0, 0))
           + chunk(b"IDAT", zlib.compress(raw, 9))
           + chunk(b"IEND", b""))
    out = "/output/entry.png"
    try:
        os.makedirs("/output", exist_ok=True)
    except OSError:
        out = "./entry.png"
    try:
        with open(out, "wb") as f:
            f.write(png)
    except OSError:
        with open("./entry.png", "wb") as f:
            f.write(png)

if __name__ == "__main__":
    scene()
    save()
