"""Draw an interpretive architectural plate directly from model dimensions."""

from math import sin, cos, tau, pi
from functools import lru_cache
from PIL import Image, ImageDraw, ImageFont
import vaults as roof
from plunge import tanks
from gallery import CENTRE, FIRST, RUN, PITCH

W, H = 1664, 1000
k = 2
ink = "#143e40"
pale = "#f6f3e9"
quiet = "#526f68"
rust = "#b7512d"
tint = "#e9d3b5"
stone = "#e9e6da"
sky = "#b6ded7"
blue = "#76b6b1"
rule = "#a6b5a7"
clay = "#d09664"
im = Image.new("RGB", (k * W, k * H), pale)
d = ImageDraw.Draw(im)


def coord(p):
    return tuple(round(x * k) for x in p)


def line(pts, col=ink, w=1.5):
    d.line([coord(i) for i in pts], fill=col, width=round(k * w), joint="curve")


def rect(p, q, col, outline=None, w=1.5, r=0):
    d.rounded_rectangle([coord(p), coord(q)], round(r * k), col, outline, width=round(k * w))


def poly(pts, col, outline=ink, w=1.5):
    d.polygon([coord(i) for i in pts], fill=col)
    if outline:
        line(pts + [pts[0]], outline, w)


@lru_cache(None)
def font(size, style):
    if style == "mono":
        return ImageFont.truetype("DejaVuSansMono.ttf", size * k)
    f = "Serif" if style == "title" else "Sans"
    weight = "Bold" if style in ["title", "bold"] else "Regular"
    return ImageFont.truetype(
        f"/usr/share/fonts/opentype/noto/Noto{f}CJK-{weight}.ttc", size * k, index=2
    )


def text(x, y, s, size=21, col=ink, style="", anchor="lm"):
    d.text(coord((x, y)), s, font=font(size, style), anchor=anchor, fill=col)


def dot(x, y, r, col=ink):
    d.ellipse([coord((x - r, y - r)), coord((x + r, y + r))], fill=col)


def marker(x, y, s, col=ink):
    dot(x, y, 16, col)
    text(x, y - 1, s, 18, pale, "mono", "mm")


def divider(y):
    line([(58, y), (W - 58, y)], ink, 2)


divider(44)
text(62, 112, "玻璃大厅的七座泳池", 54, ink, "title")
text(1599, 93, "S U T R O   B A T H S    /    1 8 9 6", 23, rust, "mono", "rm")
text(1599, 137, "旧金山   ·   复原模型图解", 23, ink, "", "rm")
divider(181)
text(63, 222, "A    泳池大厅平面", 25, ink, "bold")
text(1041, 222, "B    屋架横剖面", 25, ink, "bold")
line([(1000, 201), (1000, 888)], rule, 1)
S = 8.35


def p(x, y):
    return (523 + y * S, 573 + x * S)


def box(x, y, X, Y, fill, outline=ink, w=1.4, r=0):
    rect(p(x, y), p(X, Y), fill, outline, w, r)


def seg(x, y, X, Y, c=ink, w=1.25):
    line([p(x, y), p(X, Y)], c, w)


def label(x, y, s, col=ink, n=19):
    text(*p(x, y), s, n, col, "", "mm")


def mark(x, y, s, col=ink):
    marker(*p(x, y), s, col)


label(-39.7, 0, "西  ·  太平洋", quiet, 18)
text(879, 223, "北", 18, ink, "", "mm")
line([(909, 223), (964, 223)], ink, 2)
poly([(965, 223), (948, 217), (948, 229)], ink)
box(-36, -roof.END, 36, roof.END, stone, ink, 2.5)
box(-34.2, -47.6, -13.35, 44.1, sky)
for j in range(-31, -15, 3):
    line([p(j + 0.10 * sin(0.6 * t + j), t) for t in range(-46, 44)], blue, 0.7)
mark(-23.9, -11.8, "1")
label(-23.9, 2.4, "临海长池", ink, 23)
for j, (lo, hi) in enumerate(tanks):
    pts = [p(-10.7, lo), p(-10.7, hi)]
    if j == 4:
        pts += [p(7.5, hi), p(10.85, hi - 3.35)]
    else:
        pts.append(p(10.85, hi))
    if j in [1, 2, 3]:
        yr = (lo + hi) / 2
        pts.extend(
            [p(10.85, yr + 1.72), p(10.1, yr + 1.72), p(10.1, yr - 1.72), p(10.85, yr - 1.72)]
        )
    poly(pts + [p(10.85, lo)], sky)
    mark(-1.25, (lo + hi) * 0.5, str(j + 2))
box(3.42, -20.64, 10.62, -9.84, "#f8c297", rust, 1.5, 13)
mark(7.02, CENTRE, "7", rust)
for a, b in [(-51.26, CENTRE - 10.6), (CENTRE + 10.6, 51.26)]:
    box(13.7, a, 35.4, b, tint)
    for j in range(14):
        seg(14.4 + j * 1.47, a, 14.4 + j * 1.47, b, clay, 1)
    mid = (a + b) / 2
    box(21, mid - 6.7, 27.1, mid + 6.7, pale, None)
    label(24, mid, "看台")
box(13, CENTRE - 10.6, 36, CENTRE + 10.6, "#c4d1ae")
box(FIRST, CENTRE - 2.52, 36, CENTRE + 2.52, pale)
for j in range(4):
    for l in range(0, 16, 2):
        x = FIRST + j * PITCH + l * RUN / 16
        seg(x, CENTRE - 2.51, x, CENTRE + 2.51, quiet, 0.76)
    for s in [-1, 1]:
        dot(*p(15.5 + j * PITCH, CENTRE + 6 * s), 11, "#759875")
label(38.8, CENTRE, "东侧大楼梯", rust)
for x in [-36, -12, 12, 36]:
    for y in roof.ROWS:
        if x >= 12 and y == CENTRE:
            continue
        box(x - 0.4, y - 0.4, x + 0.4, y + 0.4, ink, None)
for a in [-2.91, 2.91]:
    box(11.6, CENTRE + a - 0.4, 12.4, CENTRE + a + 0.4, ink, None)
label(-1.96, -32.73, "池畔步道", quiet)
label(2.35, -32.73, "PROMENADE", quiet, 14)
# Section. Height and width use the same scale.
s = 7.43


def q(x, z):
    return 1324 + x * s, 504 - z * s


for x, h in roof.SECTIONS:
    pts = (
        [q(x - 12, h)]
        + [q(x + i, h + roof.bow(i)) for i in range(-11, -3)]
        + [q(x - 4, h + 5.12), q(x, h + 6.38), q(x + 4, h + 5.12)]
        + [q(x + i, h + roof.bow(i)) for i in range(4, 13)]
    )
    poly(pts + [q(x + 12, h - 3), q(x - 12, h - 3)], "#e4ece4", None)
    line(pts, ink, 2.5)
    rise = [-2.93, 0, 1.6, 2.16, 1.6, 0, -2.93]
    a = [q(x - 12 + 4 * j, h + v) for j, v in enumerate(rise)]
    b = [q(x - 12 + 4 * j, h + roof.bow(4 * j - 12)) for j in range(7)]
    line(a)
    line(b)
    for j in range(7):
        line([a[j], b[j]])
        if j < 6:
            line([b[j], a[j + 1]])
    for j in (2, 3):
        line([a[j], b[j + 1]])
    text(*q(x, h + 9.1), "24 m", 17, quiet, "mono", "mm")
for x, h in [(-36, 11.5), (-12, 11.5), (12, 17.2), (36, 17.2)]:
    line([q(x, 0), q(x, h)], ink, 3)
for x in (-24, 0):
    poly([q(x - 10.53, 0), q(x + 10.53, 0), q(x + 10.53, -2.59), q(x - 10.53, -2.59)], sky)
    text(*q(x, 4), "长池" if x == -24 else "短池", 19, ink, "", "mm")
poly(
    [q(13, 0), q(13, 3)]
    + [q(14 + i * 1.4, 3 + i * 0.59 + u) for i in range(16) for u in [0, 0.59]]
    + [q(36, 12.44), q(36, 0)],
    tint,
)
text(*q(23, 3), "看台", 17, ink, "", "mm")
line([q(-37, 0), q(37, 0)], ink, 2.3)
text(1043, 566, "临海两跨等高，东侧屋顶随看台抬升约 5.7 米。", 21)
line([(1040, 608), (1607, 608)], rule)
text(1041, 656, "从入口到海边", 24, ink, "bold")
for j, (no, sentence) in enumerate(
    [
        ("7", "大楼梯下方是独立的淡水池。"),
        ("2", "向北依次排开五座较短的海水池。"),
        ("1", "转向西面，沿着海侧长窗是最大的泳池。"),
    ]
):
    y = 722 + j * 66
    marker(1062, y, no, rust if j == 0 else ink)
    text(1099, y, sentence, 21)
divider(915)
text(
    64,
    955,
    "依据图 033、062–065、067 及历史照片绘制。图示尺寸取自复原模型，位置与细节含推测。",
    19,
    quiet,
)
text(1600, 955, "01   /   MODEL STUDY", 17, quiet, "mono", "rm")
im.resize((W, H), Image.Resampling.LANCZOS).save("plate.png")
