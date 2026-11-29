import math
import random
from functools import lru_cache

from PyQt6.QtCore import QPoint, QRect, Qt
from PyQt6.QtGui import QColor, QImage, QPainter, QPen, QPolygon


WIDTH, HEIGHT = 80, 112


@lru_cache(maxsize=1)
def starfield():
    scene = QImage(WIDTH, HEIGHT, QImage.Format.Format_RGB32)
    palette = tuple(map(QColor, ("#0d1023", "#151630", "#1c1b3a", "#242044", "#2c2550")))
    rng = random.Random(71)
    for y in range(HEIGHT):
        for x in range(WIDTH):
            cloud = 4.8 - math.hypot((x - 13 - y * .46) / 8, (y - 45) / 16)
            cloud += .38 * ((x + y) % 2) + rng.uniform(-.25, .25)
            scene.setPixelColor(x, y, palette[min(4, max(0, int(cloud)))])
    painter = QPainter(scene)
    for _ in range(122):
        x, y = rng.randrange(2, WIDTH - 2), rng.randrange(2, HEIGHT - 2)
        painter.setPen(rng.choice(palette[2:] + (QColor("#645889"), QColor("#8477ae"))))
        painter.drawPoint(x, y)
    for x, y in ((10, 37), (66, 11), (68, 69), (13, 88), (60, 94)):
        painter.setPen(QColor("#655788"))
        painter.drawLine(x - 2, y, x + 2, y)
        painter.drawLine(x, y - 2, x, y + 2)
        painter.setPen(QColor("#d3bfeb"))
        painter.drawPoint(x, y)
    painter.setPen(Qt.PenStyle.NoPen)
    painter.setBrush(QColor("#887cb1"))
    painter.drawEllipse(10, 10, 16, 16)
    painter.setBrush(QColor("#282244"))
    painter.drawEllipse(14, 7, 15, 15)
    painter.setBrush(QColor("#211b37"))
    painter.drawEllipse(21, 103, 40, 6)
    painter.setBrush(QColor("#382c52"))
    painter.drawEllipse(29, 104, 25, 3)
    painter.end()
    return scene


def paint_full_sprite(painter, bounds, time, age, emotion, strength, wave, work, idle):
    painter.setRenderHint(QPainter.RenderHint.Antialiasing, False)
    painter.setRenderHint(QPainter.RenderHint.SmoothPixmapTransform, False)
    painter.fillRect(bounds, QColor("#0d1023"))
    scene = starfield().copy()
    pixels = QPainter(scene)
    pixels.setRenderHint(QPainter.RenderHint.Antialiasing, False)

    def shape(color, *points):
        pixels.setPen(Qt.PenStyle.NoPen)
        pixels.setBrush(QColor(color))
        pixels.drawPolygon(QPolygon([QPoint(x, y) for x, y in points]))

    def line(color, *points, width=1):
        pixels.setPen(QPen(QColor(color), width))
        pixels.drawPolyline(QPolygon([QPoint(x, y) for x, y in points]))

    def dot(x, y, color, w=1, h=1):
        pixels.fillRect(x, y, w, h, QColor(color))

    ink, fabric, lilac = "#100e1c", "#30243b", "#64506b"
    hair, strand, silver = "#211a2e", "#47364f", "#9c88a8"
    shadow, skin, light = "#a16c7f", "#d6a199", "#efc6ad"
    sway = round(1.5 * math.sin(time * 2.4))
    breath = round(.65 * math.sin(time * 3))
    tap_phase = idle % 3.7
    tap = int(idle > 5 and (.18 < tap_phase < .33 or .44 < tap_phase < .60))

    # Legs and stiletto shoes sit behind the moving skirt.
    for hip, knee, ankle, lift in ((34, 34, 32, 0), (46, 44, 47, 2 * tap)):
        shape(ink, (hip - 5, 66), (hip + 5, 66), (knee + 4, 85), (ankle + 3, 99 - lift),
              (ankle - 3, 100 - lift), (knee - 3, 89))
        shape(shadow, (hip - 4, 69), (hip + 4, 69), (knee + 3, 85),
              (ankle + 2, 98 - lift), (ankle - 2, 98 - lift), (knee - 2, 88))
        shape(skin, (hip - 3, 71), (hip + 2, 72), (knee + 1, 85),
              (ankle, 97 - lift), (ankle - 1, 95 - lift), (knee - 1, 86))
        line(light, (hip - 1, 75), (knee - 1, 84), (ankle, 92 - lift))
        pixels.save()
        pixels.translate(ankle, -lift)
        direction = -1 if hip < 40 else 1
        shape(ink, (-3, 96), (3, 96), (4 * direction, 100), (8 * direction, 103),
              (8 * direction, 105), (3 * direction, 105), (-direction, 102),
              (-2 * direction, 105), (-4 * direction, 105), (-4 * direction, 100))
        shape(fabric, (-2, 97), (2, 97), (3 * direction, 100), (7 * direction, 104),
              (4 * direction, 104), (-direction, 101), (-3 * direction, 104),
              (-3 * direction, 101))
        line(lilac, (-2, 97), (2, 97))
        line("#8e708c", (2 * direction, 100), (6 * direction, 103))
        line("#675171", (-3 * direction, 102), (-3 * direction, 104))
        pixels.restore()

    # Hair falls behind the shoulders and streams in staggered locks.
    shape(ink, (29, 17), (50, 15), (53, 25), (54 + sway, 39), (59 + sway, 58),
          (63 + sway, 62), (56 + sway, 65), (50, 60), (46, 66), (38, 57),
          (26 - sway, 64), (19 - sway, 61), (24, 53), (25, 34))
    shape(hair, (30, 19), (48, 18), (52, 27), (51, 37), (56 + sway, 54),
          (60 + sway, 61), (56 + sway, 62), (50, 56), (46, 63),
          (37, 54), (27 - sway, 62), (23 - sway, 60), (27, 45))
    for x, end, side in ((29, 26, -1), (32, 31, -1), (47, 48, 1), (50, 57, 1)):
        line(strand, (x, 28), (x - side, 38), (x + side, 47), (end + side * sway, 59))
        line("#65516e", (x, 32), (x - side, 37), (x, 43))
        line(silver, (x - side, 35), (x - side, 38))

    shape(ink, (33, 48), (46, 48), (49, 57), (57 + sway, 70), (59 + sway, 74),
          (52 + sway, 77), (39, 78), (27 + sway, 77), (21 + sway, 73), (30, 58))
    shape(fabric, (34, 50), (45, 50), (48, 58), (56 + sway, 73), (50 + sway, 75),
          (38, 76), (27 + sway, 75), (24 + sway, 72), (31, 58))
    for x, hem in ((34, 28), (37, 34), (40, 40), (43, 47), (46, 53)):
        shape("#49334d", (x, 54), (x, 62), (hem + sway, 75), (hem - 3 + sway, 74))
        line(lilac, (x, 56), (x, 61), (hem + sway, 74))
    line("#aa809c", (24 + sway, 73), (29 + sway, 75), (39, 76), (51 + sway, 75), (56 + sway, 73))
    for x in range(28, 54, 3):
        dot(x + sway, 76 if 34 <= x <= 47 else 75, "#856982")

    pixels.save()
    pixels.translate(0, breath)
    shape(shadow, (35, 25), (45, 25), (45, 29), (51, 34), (46, 43), (34, 43), (29, 34), (35, 30))
    shape(light, (36, 27), (43, 27), (43, 31), (48, 33), (45, 39), (35, 39), (32, 34), (36, 31))
    dot(35, 29, ink, 10, 2)
    dot(39, 30, "#ba91b4")
    shape(ink, (31, 33), (34, 32), (36, 37), (40, 39), (45, 36), (47, 32),
          (50, 34), (47, 41), (46, 47), (48, 53), (40, 55), (32, 53), (34, 46))
    shape(fabric, (34, 38), (40, 41), (46, 38), (45, 44), (45, 49), (46, 52), (40, 53), (34, 52), (36, 45))
    line(lilac, (35, 39), (37, 45), (36, 50), (34, 52))
    line("#825d78", (45, 39), (43, 45), (44, 50), (46, 52))
    for y in (42, 45, 48, 51):
        line("#ad829c", (38, y), (41, y + 1), (42, y))

    left, right = (27, 51), (52, 52)
    if work:
        beat = round(1.5 * math.sin(time * 15))
        left, right = (36, 47 + beat), (44, 47 - beat)
        shape("#544a68", (33, 45), (47, 45), (48, 50), (32, 50))
        line(silver, (34, 48), (46, 48))
    elif wave:
        right = (57 + round(3 * math.sin(time * 16)), 27)
    elif emotion == "deny":
        right = (52 + round((10 + 4 * math.sin(age * 13)) * strength), 52 - round(16 * strength))
    elif emotion == "pout":
        left = (27 + round(20 * strength), 51 - round(8 * strength))
        right = (52 - round(20 * strength), 52 - round(8 * strength))
    for shoulder, side, (x, y) in ((31, -1, left), (49, 1, right)):
        elbow = (shoulder + side * 4, 44 if y >= 38 else 40)
        line(ink, (shoulder, 35), elbow, (x, y), width=6)
        line(shadow, (shoulder, 35), elbow, (x, y), width=4)
        line(skin, (shoulder, 35), (elbow[0] - side, elbow[1]), (x, y), width=2)
        dot(x - 2, y - 1, shadow, 4, 3)
        dot(x - 1, y - 1, light, 2, 2)
        if side == 1 and y <= 38 and (wave or emotion == "deny"):
            line(light, (x - 1, y), (x - 2, y - 2), (x - 2, y - 4))
            line(skin, (x + 1, y), (x + 2, y - 3), (x + 2, y - 5))
            dot(x, y - 5, light, 1, 4)

    turn, drop = 0, 0
    if emotion == "deny":
        turn = round(3 * strength * math.sin(age * 10))
    elif emotion == "blush":
        turn, drop = -round(2 * strength), round(2 * strength)
    elif emotion == "pout":
        turn, drop = round(4 * strength), round(strength)
    pixels.translate(turn, drop)
    far_cheek = round(strength) if emotion == "pout" else 0
    shape(ink, (28, 15), (31, 10), (37, 7), (45, 8), (51, 13), (53, 20),
          (51, 29), (45, 33), (35, 32), (29, 27))
    shape(shadow, (32, 15), (46, 14), (50, 19), (50 + far_cheek, 25), (46, 30),
          (42 + far_cheek, 32), (37, 30), (32, 27), (30, 22))
    shape(light, (33, 16), (45, 15), (48, 20), (48 + far_cheek, 25), (44, 29),
          (41 + far_cheek, 30), (36, 28), (32, 25))
    if emotion == "blush":
        for x in (33, 44):
            dot(x, 24, "#ca7793", 4, 2)
            dot(x + 1, 24, "#e99ea6", 2)
    if emotion == "pout":
        dot(46, 25, "#e1a495", 3, 2)
        line("#9b526b", (42, 28), (43, 27), (45, 28))
    else:
        line("#a76a7b", (39, 28), (41, 29), (43, 28))

    # The blindfold and its scalloped lace stay attached in every head pose.
    shape("#100c17", (30, 18), (35, 17), (42, 18), (49, 18), (50, 22),
          (46, 24), (42, 23), (39, 24), (36, 23), (32, 24), (30, 22))
    line("#7e657e", (31, 19), (35, 18), (40, 19), (45, 19), (49, 19))
    for index, x in enumerate(range(32, 49, 2)):
        y = 20 + index % 2
        dot(x, y, "#574159")
        dot(x + 1, y + 1, "#35263c")

    shape(hair, (28, 16), (32, 11), (37, 8), (45, 9), (51, 14), (52, 22),
          (50, 31), (47, 37), (48, 28), (48, 19), (43, 15), (41, 12),
          (37, 16), (33, 18), (31, 23), (32, 30), (28, 35), (29, 27))
    line(strand, (30, 19), (33, 14), (39, 10))
    line(silver, (31, 17), (34, 14), (37, 12))
    line("#66506f", (44, 11), (48, 14), (50, 19), (50, 24), (49, 29))
    line(silver, (45, 12), (48, 15), (49, 18))
    dot(50, 24, "#bba0b7")
    pixels.restore()
    pixels.end()

    scale = max(1, min(bounds.width() // WIDTH, bounds.height() // HEIGHT))
    width, height = WIDTH * scale, HEIGHT * scale
    target = QRect(bounds.x() + (bounds.width() - width) // 2,
                   bounds.y() + (bounds.height() - height) // 2, width, height)
    painter.drawImage(target, scene)
