import math
import random
import re
from functools import lru_cache
from pathlib import Path

from PIL import Image, ImageSequence
from PIL.ImageQt import ImageQt

from PyQt6.QtCore import QElapsedTimer, QPoint, QPointF, QPropertyAnimation, QRect, QRectF, Qt, QTimer, pyqtSignal
from PyQt6.QtGui import QColor, QFont, QImage, QImageReader, QKeySequence, QLinearGradient, QPainter, QPainterPath, QPixmap, QPolygon, QRadialGradient, QRegion, QTextDocument
from PyQt6.QtWidgets import (
    QApplication, QFrame, QGraphicsOpacityEffect, QHBoxLayout, QLabel, QMenu, QPushButton, QTextBrowser,
    QScrollArea, QSizePolicy, QTextEdit, QVBoxLayout, QWidget,
)
from character_art import paint_full_sprite, starfield


SPRITE_ROOT = Path(__file__).resolve().parent / "assets" / "sprites"
SPRITE_FPS = 24
SPRITE_FADE_MS = 250


@lru_cache(maxsize=64)
def sprite_frame(path):
    return QImage(str(path)).convertToFormat(QImage.Format.Format_ARGB32_Premultiplied)


@lru_cache(maxsize=2)
def gif_frames(path):
    with Image.open(path) as animation:
        return tuple(
            ImageQt(frame.convert("RGBA")).convertToFormat(QImage.Format.Format_ARGB32_Premultiplied)
            for frame in ImageSequence.Iterator(animation)
        )


class PixelIvy(QWidget):
    REACTIONS = {"blush": (5500, 1), "deny": (3500, 2), "pout": (7000, 3)}

    def __init__(self):
        super().__init__()
        self.setCursor(Qt.CursorShape.PointingHandCursor)
        self.frame = 0
        self.wait_frames = 0
        self.working = False
        self.graphics = "pixel"
        self.emotion = None
        self.elapsed = QElapsedTimer()
        self.elapsed.start()
        self.reaction_started = 0
        self.wave_until = 0
        self.sprite_clips = {
            name: sorted((SPRITE_ROOT / name).glob("[0-9][0-9][0-9][0-9].png"))
            for name in ("idle", "work", "wave", "blush", "pout")
        }
        for name, frames in self.sprite_clips.items():
            animation = SPRITE_ROOT / f"{name}.gif"
            if not frames and animation.is_file():
                self.sprite_clips[name] = animation
        self.sprite_state = None
        self.sprite_started = 0
        self.sprite_previous = None
        self.timer = QTimer(self, interval=60)
        self.timer.setTimerType(Qt.TimerType.PreciseTimer)
        self.timer.timeout.connect(self.advance)

    def showEvent(self, event):
        super().showEvent(event)
        self.timer.start()

    def hideEvent(self, event):
        self.timer.stop()
        super().hideEvent(event)

    def advance(self):
        now = self.elapsed.elapsed()
        self.frame += 1
        self.wait_frames += not self.working and not self.emotion and now >= self.wave_until
        if self.emotion and now - self.reaction_started >= self.REACTIONS[self.emotion][0]:
            self.emotion = None
        self.update()

    def set_graphics(self, graphics):
        self.graphics = graphics
        self.wait_frames = 0
        self.sprite_state = None
        self.sprite_previous = None
        interval = 16 if all(self.sprite_clips.values()) else 33
        self.timer.setInterval(interval if graphics == "full" else 60)
        self.update()

    def react(self, emotion):
        now = self.elapsed.elapsed()
        if self.emotion:
            duration, priority = self.REACTIONS[self.emotion]
            if now - self.reaction_started < duration and priority > self.REACTIONS[emotion][1]:
                return
        self.emotion = emotion
        self.reaction_started = now
        if self.graphics == "full":
            self.wave_until = 0
        self.wait_frames = 0
        self.update()

    def set_working(self, working):
        if self.working != working:
            self.working = working
            self.wait_frames = 0
            self.update()

    def wave(self):
        if self.graphics == "full":
            self.emotion = None
        self.wave_until = self.elapsed.elapsed() + 1440
        self.wait_frames = 0
        self.update()

    def mousePressEvent(self, event):
        if event.button() == Qt.MouseButton.LeftButton:
            self.wave()
            event.accept()
        else:
            super().mousePressEvent(event)

    def current_sprite(self, now):
        frames = self.sprite_clips[self.sprite_state]
        from_gif = isinstance(frames, Path)
        if from_gif:
            frames = gif_frames(frames)
        tick = (now - self.sprite_started) * SPRITE_FPS // 1000
        last = len(frames) - 1
        tick %= max(1, 2 * last)
        frame = frames[min(tick, 2 * last - tick)]
        current = frame if from_gif else sprite_frame(frame)
        progress = min(1, (now - self.sprite_started) / SPRITE_FADE_MS)
        if self.sprite_previous is None or progress >= 1:
            self.sprite_previous = None
            return current

        blended = QImage(current.size(), QImage.Format.Format_ARGB32_Premultiplied)
        blended.fill(Qt.GlobalColor.transparent)
        painter = QPainter(blended)
        painter.setCompositionMode(QPainter.CompositionMode.CompositionMode_Plus)
        painter.setOpacity(1 - progress)
        painter.drawImage(0, 0, self.sprite_previous)
        painter.setOpacity(progress)
        painter.drawImage(0, 0, current)
        painter.end()
        return blended

    def paint_animation(self, painter, state, now):
        if self.sprite_state != state:
            self.sprite_previous = self.current_sprite(now) if self.sprite_state else None
            self.sprite_state = state
            self.sprite_started = now
        painter.drawImage(self.rect(), starfield())
        painter.setRenderHint(QPainter.RenderHint.SmoothPixmapTransform)
        painter.drawImage(self.rect(), self.current_sprite(now))

    def paintEvent(self, event):
        painter = QPainter(self)
        now = self.elapsed.elapsed()
        age = now - self.reaction_started
        emotion = self.emotion
        if emotion and age >= self.REACTIONS[emotion][0]:
            emotion = None
        wave = now < self.wave_until and not emotion
        work = self.working and not wave and not emotion
        if self.graphics == "full":
            if all(self.sprite_clips.values()):
                state = {"deny": "pout"}.get(emotion, emotion) or ("wave" if wave else "work" if work else "idle")
                self.paint_animation(painter, state, now)
                return
            strength = min(1, age / 300, (self.REACTIONS[emotion][0] - age) / 350) if emotion else 0
            paint_full_sprite(painter, self.rect(), now / 1000, age / 1000, emotion, strength,
                              wave, work, self.wait_frames * self.timer.interval() / 1000)
            return
        painter.setPen(QColor("#45406d"))
        painter.setBrush(QColor("#0d1226"))
        painter.drawRoundedRect(self.rect().adjusted(0, 0, -1, -1), 8, 8)
        sprite = QImage(64, 64, QImage.Format.Format_ARGB32_Premultiplied)
        sprite.fill(Qt.GlobalColor.transparent)
        pixels = QPainter(sprite)

        def block(x, y, width, height, color):
            pixels.fillRect(x, y, width, height, QColor(color))

        def shape(color, *points):
            pixels.setPen(Qt.PenStyle.NoPen)
            pixels.setBrush(QColor(color))
            pixels.drawPolygon(QPolygon([QPoint(x, y) for x, y in points]))

        def strand(color, *points):
            pixels.setPen(QColor(color))
            pixels.drawPolyline(QPolygon([QPoint(x, y) for x, y in points]))

        for index, (x, y) in enumerate(((5, 11), (11, 24), (14, 5), (55, 9),
                                        (59, 25), (7, 39), (56, 48), (11, 52))):
            tint = "#a695df" if (self.frame // 9 + index) % 5 == 0 else "#524677"
            block(x, y, 1, 1, tint)
        for x, y in ((11, 16), (52, 32)):
            block(x - 1, y, 3, 1, "#675893")
            block(x, y - 1, 1, 3, "#675893")
            block(x, y, 1, 1, "#c1adf0")
        block(18, 61, 29, 1, "#252143")
        block(23, 60, 19, 1, "#39305d")

        breath = round(0.5 + 0.5 * math.sin(self.frame * math.tau / 48))
        step = self.wait_frames % 48
        tap = int(not wave and not work and not emotion and self.wait_frames > 90 and step in (0, 1, 5, 6))

        shade, skin, light = "#a67d80", "#d0a69d", "#eed1bf"
        black, fabric, trim = "#15121c", "#282132", "#554357"
        hair, mid, sheen = "#221c24", "#3b2c35", "#59444b"
        block(25, 51, 4, 7, shade)
        block(35, 51, 4, 7 - tap, skin)
        shape(black, (25, 55), (29, 55), (29, 60), (22, 60), (22, 58))
        shape(black, (35, 55 - tap), (39, 55 - tap), (42, 58 - tap), (42, 60 - tap), (35, 60 - tap))
        block(23, 58, 3, 1, trim)
        block(38, 58 - tap, 3, 1, trim)
        shape(black, (24, 43), (39, 43), (44, 53), (41, 55), (23, 55), (20, 53))
        shape(fabric, (25, 44), (36, 44), (41, 52), (36, 54), (23, 53))
        for x in (24, 29, 35, 39):
            strand(trim, (32, 44), (x, 52), (x, 53))
        strand("#684d63", (22, 52), (26, 53), (38, 53), (42, 52))

        pixels.translate(0, -breath)
        shape(hair, (20, 19), (44, 18), (46, 37), (48, 44), (44, 50),
              (39, 50), (35, 39), (27, 39), (23, 50), (16, 50), (19, 41), (17, 32))
        shape(mid, (20, 23), (24, 25), (22, 40), (17, 48), (19, 36))
        shape(mid, (40, 25), (44, 24), (44, 37), (47, 44), (42, 48), (43, 41))
        shape(skin, (28, 28), (35, 28), (36, 33), (41, 35), (38, 42),
              (24, 42), (22, 35), (27, 33))
        block(28, 30, 8, 3, black)
        strand(trim, (28, 31), (30, 32), (33, 31), (35, 32))
        beat = round(math.sin(self.frame * math.tau / (12 if work else 50)))
        shape(shade, (23, 34), (20, 35), (19, 40), (20, 46 + beat), (23, 46 + beat), (23, 39))
        block(21, 44 + beat, 2, 2, skin)
        if wave:
            wrist = round(2 * math.sin(now / 90))
            shape(shade, (39, 35), (44, 37), (47, 35), (48 + wrist, 28),
                  (51 + wrist, 29), (50, 37), (46, 41), (40, 40))
            shape(light, (48 + wrist, 30), (46 + wrist, 26), (47 + wrist, 24),
                  (49 + wrist, 26), (50 + wrist, 22), (52 + wrist, 23), (52 + wrist, 28),
                  (51 + wrist, 30))
        elif emotion == "deny":
            wrist = round(3 * math.sin(age / 105))
            shape(shade, (39, 35), (44, 37), (49 + wrist, 34), (51 + wrist, 37),
                  (46, 42), (40, 41))
            shape(light, (48 + wrist, 35), (48 + wrist, 31), (51 + wrist, 30),
                  (54 + wrist, 32), (53 + wrist, 36), (50 + wrist, 37))
        elif work:
            shape(skin, (40, 34), (43, 35), (44, 41 - beat), (38, 45 - beat),
                  (33, 44 - beat), (34, 42 - beat), (40, 40 - beat))
            block(24, 44 + beat, 5, 2, skin)
        else:
            shape(shade, (40, 34), (43, 35), (44, 41), (43, 46 - beat), (40, 46 - beat), (40, 39))
            block(41, 44 - beat, 2, 2, skin)
        shape(black, (24, 34), (26, 35), (26, 38), (30, 39), (33, 38),
              (37, 38), (38, 34), (40, 35), (39, 45), (24, 45))
        shape(fabric, (25, 39), (30, 41), (33, 39), (38, 40), (36, 45), (25, 44))
        strand(trim, (25, 39), (27, 39), (30, 41), (34, 39), (38, 39))
        block(31, 41, 2, 1, "#7a586e")

        if emotion == "pout":
            shape(black, (21, 38), (25, 39), (39, 43), (38, 47), (23, 43))
            shape(mid, (43, 38), (39, 39), (25, 43), (26, 46), (41, 43))
            block(36, 43, 3, 2, skin)
            block(25, 43, 3, 2, light)

        if emotion == "deny":
            pixels.translate(round(3 * math.sin(age / 175)), 0)
        elif emotion in ("blush", "pout"):
            pixels.translate(-2 if emotion == "blush" else 3, 1)

        shape(hair, (18, 15), (20, 9), (25, 5), (33, 4), (40, 6), (46, 12),
              (47, 21), (44, 28), (39, 31), (23, 31), (17, 25))
        shape(shade, (25, 12), (36, 12), (42, 18), (40, 25), (36, 29),
              (30, 30), (25, 27), (22, 23), (22, 18))
        shape(light, (28, 10), (34, 11), (39, 16), (38, 24), (35, 27),
              (30, 28), (25, 25), (23, 22), (24, 17))
        block(28, 22, 3, 1, "#c18e89")
        block(26, 23, 2, 1, "#bb8284")
        block(27, 24, 3, 1, "#9f656f")
        block(28, 25, 2, 1, "#cc9296")
        shape(black, (21, 16), (26, 14), (34, 15), (42, 18), (41, 23),
              (36, 22), (29, 19), (24, 19), (21, 21))
        strand(trim, (22, 17), (27, 15), (32, 16), (38, 18), (41, 20))
        strand("#40333f", (23, 20), (26, 18), (30, 18), (35, 20), (39, 22))
        for x, y in ((24, 17), (27, 16), (30, 17), (33, 17), (36, 19), (39, 20)):
            block(x, y, 1, 1, "#85707d")
            block(x + 1, y + 1, 1, 1, trim)
        if self.frame % 79 in (74, 75, 76):
            strand("#63515e", (25, 18), (28, 18))
            strand("#63515e", (34, 20), (37, 21))
        else:
            block(26, 17, 1, 1, "#b29ca5")
            block(34, 18, 1, 1, "#a08a97")

        shape(hair, (29, 6), (28, 11), (23, 16), (21, 23), (22, 29),
              (21, 39), (17, 45), (17, 32), (16, 24), (17, 15), (22, 8))
        shape(hair, (33, 5), (40, 7), (45, 12), (46, 20), (44, 30),
              (46, 38), (45, 46), (42, 49), (42, 40), (39, 33), (39, 24),
              (41, 20), (36, 16), (34, 12))
        strand(mid, (27, 7), (22, 11), (19, 17), (18, 26), (20, 32), (19, 40))
        strand(sheen, (25, 9), (22, 12), (20, 16), (19, 21))
        strand("#765962", (23, 12), (21, 15), (20, 18))
        strand(mid, (29, 7), (27, 11), (24, 14))
        strand(mid, (35, 7), (37, 13), (42, 17), (43, 23), (41, 30),
               (42, 36), (44, 42), (43, 46))
        strand(sheen, (37, 8), (40, 11), (42, 14), (44, 20))
        strand("#765962", (40, 11), (42, 13), (43, 16))
        strand(sheen, (42, 29), (43, 35), (45, 39))
        if emotion == "blush":
            block(24, 23, 4, 2, "#df859c")
            block(34, 24, 4, 2, "#df859c")
            block(25, 23, 2, 1, "#f3a6b3")
            block(35, 24, 2, 1, "#f3a6b3")
        elif emotion == "pout":
            block(24, 24, 4, 2, "#e5b2a4")
            block(35, 24, 3, 2, "#e5b2a4")
            strand("#914f63", (30, 26), (32, 25), (34, 26))
        pixels.end()

        scale = max(1, min(self.width(), self.height() - 4) // 64)
        side = 64 * scale
        painter.drawImage(QRect((self.width() - side) // 2, (self.height() - side) // 2, side, side), sprite)


class MenuButton(QPushButton):
    selection_changed = pyqtSignal()

    def __init__(self, text, value):
        super().__init__()
        self.options = QMenu(self)
        self.add_option(text, value)
        self.select(text, value)
        self.setMenu(self.options)

    def add_option(self, text, value):
        if any(action.data() == value for action in self.options.actions()):
            return
        action = self.options.addAction(text)
        action.setData(value)
        action.triggered.connect(lambda: self.select(action.text(), value))

    def select(self, text, value):
        changed = hasattr(self, "value") and value != self.value
        self.value = value
        self.setText(f"{text} ▾")
        if changed:
            self.selection_changed.emit()


class Composer(QTextEdit):
    def __init__(self, send, attach, attach_image):
        super().__init__()
        self.send = send
        self.attach = attach
        self.attach_image = attach_image
        self.setPlaceholderText("Напиши Айви…")
        self.setAcceptRichText(False)
        self.setMinimumHeight(75)
        self.setMaximumHeight(110)

    def keyPressEvent(self, event):
        if event.matches(QKeySequence.StandardKey.Paste):
            image = QApplication.clipboard().image()
            if not image.isNull():
                self.attach_image(image)
                event.accept()
                return
        if event.key() in (Qt.Key.Key_Return, Qt.Key.Key_Enter):
            if event.modifiers() & Qt.KeyboardModifier.ShiftModifier:
                super().keyPressEvent(event)
            else:
                self.send()
            return
        super().keyPressEvent(event)

    def canInsertFromMimeData(self, data):
        return data.hasImage() or data.hasUrls() or super().canInsertFromMimeData(data)

    def insertFromMimeData(self, data):
        paths = [url.toLocalFile() for url in data.urls() if url.isLocalFile()]
        if paths:
            self.attach(paths)
        elif data.hasImage():
            image = data.imageData()
            if isinstance(image, QPixmap):
                image = image.toImage()
            if isinstance(image, QImage) and not image.isNull():
                self.attach_image(image)
        else:
            super().insertFromMimeData(data)


class MessageText(QTextBrowser):
    def __init__(self, text, markdown):
        super().__init__()
        self.setOpenLinks(False)
        self.setSizePolicy(QSizePolicy.Policy.Preferred, QSizePolicy.Policy.Fixed)
        self.setFrameShape(QFrame.Shape.NoFrame)
        self.setVerticalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
        self.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
        self.document().setDocumentMargin(2)
        self.document().documentLayout().documentSizeChanged.connect(self.fit)
        self.set_content(text, markdown)
        QTimer.singleShot(0, self.fit)

    def set_content(self, text, markdown):
        if markdown:
            self.document().setMarkdown(
                text,
                QTextDocument.MarkdownFeature.MarkdownDialectGitHub
                | QTextDocument.MarkdownFeature.MarkdownNoHTML,
            )
        else:
            self.setPlainText(text)

    def loadResource(self, resource_type, url):
        return None

    def fit(self, *_):
        self.setFixedHeight(math.ceil(self.document().size().height()) + 4)

    def resizeEvent(self, event):
        super().resizeEvent(event)
        self.fit()


def label(text, name=None):
    widget = QLabel(text)
    widget.setTextFormat(Qt.TextFormat.PlainText)
    if name:
        widget.setObjectName(name)
    return widget


class Starfield(QWidget):
    def __init__(self):
        super().__init__()
        self.setObjectName("background")
        rng = random.Random(83)
        colors = ("#f1f3ff", "#a5b4fc", "#c084fc")
        self.stars = [
            (rng.uniform(0.02, 0.98), rng.uniform(0.02, 0.98), rng.uniform(0.75, 1.75),
             rng.choice(colors), rng.uniform(0, math.tau), rng.uniform(0.7, 1.4))
            for _ in range(42)
        ]
        self.clock = QElapsedTimer()
        self.clock.start()
        self.timer = QTimer(self)
        self.timer.setInterval(50)
        self.timer.timeout.connect(self.twinkle)

    def showEvent(self, event):
        super().showEvent(event)
        self.timer.start()

    def hideEvent(self, event):
        self.timer.stop()
        super().hideEvent(event)

    def twinkle(self):
        if not self.window().isMinimized():
            region = QRegion()
            for x, y, *_ in self.stars:
                region |= QRegion(QRect(int(x * self.width()) - 7, int(y * self.height()) - 7, 15, 15))
            self.update(region)

    def paintEvent(self, event):
        painter = QPainter(self)
        painter.fillRect(event.rect(), QColor("#0b0e17"))
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)
        painter.setPen(Qt.PenStyle.NoPen)
        time = self.clock.elapsed() / 1000
        for x, y, radius, tint, phase, speed in self.stars:
            center = QPointF(x * self.width(), y * self.height())
            alpha = round(150 + 70 * math.sin(time * speed + phase))
            color = QColor(tint)
            glow_radius = radius * 3
            glow = QRadialGradient(center, glow_radius)
            color.setAlpha(alpha // 3)
            glow.setColorAt(0, color)
            color.setAlpha(0)
            glow.setColorAt(1, color)
            painter.setBrush(glow)
            painter.drawEllipse(center, glow_radius, glow_radius)
            color.setAlpha(alpha)
            painter.setBrush(color)
            painter.drawEllipse(center, radius, radius)


class OrbitMoon(QWidget):
    def __init__(self, size=32):
        super().__init__()
        self.setFixedSize(size, size)
        self.clock = QElapsedTimer()
        self.clock.start()
        self.timer = QTimer(self)
        self.timer.setTimerType(Qt.TimerType.PreciseTimer)
        self.timer.setInterval(16)
        self.timer.timeout.connect(self.update)

    def showEvent(self, event):
        super().showEvent(event)
        self.timer.start()

    def hideEvent(self, event):
        self.timer.stop()
        super().hideEvent(event)

    def paintEvent(self, event):
        seconds = self.clock.elapsed() / 1000
        pulse = (1 + math.sin(seconds * math.tau / 3.6)) / 2
        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)
        painter.scale(self.width() / 40, self.height() / 40)
        painter.translate(20, 20)
        painter.setPen(Qt.PenStyle.NoPen)

        def glow(center, radius, color):
            gradient = QRadialGradient(center, radius)
            gradient.setColorAt(0, color)
            soft = QColor(color)
            soft.setAlpha(color.alpha() // 4)
            gradient.setColorAt(0.65, soft)
            gradient.setColorAt(1, QColor(110, 145, 255, 0))
            painter.setBrush(gradient)
            painter.drawEllipse(center, radius, radius)

        satellites = (
            (seconds * 1.7, 15.5, 8, -27, 2.7, "#8bdcff"),
            (1.8 - seconds * 1.04, 12.5, 15, 26, 1.85, "#b899ff"),
        )
        for angle, width, height, tilt, size, tint in satellites:
            painter.save()
            painter.rotate(tilt)
            orbit = QPainterPath()
            orbit.addEllipse(QPointF(), width, height)
            color = QColor(tint)
            color.setAlpha(48)
            painter.strokePath(orbit, color)
            painter.restore()

        def draw_satellites(front):
            for angle, width, height, tilt, size, tint in satellites:
                if (math.sin(angle) >= 0) != front:
                    continue
                painter.save()
                painter.rotate(tilt)
                painter.translate(width * math.cos(angle), height * math.sin(angle))
                color = QColor(tint)
                color.setAlpha(180)
                glow(QPointF(), size * 1.65, color)
                star = QPainterPath()
                star.moveTo(0, -size)
                for point in range(1, 8):
                    bearing = point * math.pi / 4 - math.pi / 2
                    radius = size if point % 2 == 0 else size * 0.35
                    star.lineTo(radius * math.cos(bearing), radius * math.sin(bearing))
                star.closeSubpath()
                painter.setBrush(QColor(tint))
                painter.drawPath(star)
                painter.restore()

        glow(QPointF(-2, 1), 14 + pulse * 3, QColor(150, 100, 255, round(130 + pulse * 85)))
        draw_satellites(False)
        painter.save()
        scale = 0.94 + pulse * 0.12
        painter.scale(scale, scale)
        outer, inner = QPainterPath(), QPainterPath()
        outer.addEllipse(QPointF(-2, 0), 10, 10)
        inner.addEllipse(QPointF(2.5, -2.5), 8.8, 8.8)
        gradient = QLinearGradient(-9, 8, 5, -8)
        gradient.setColorAt(0, QColor("#ad7cff"))
        gradient.setColorAt(0.55, QColor("#c8b8ff"))
        gradient.setColorAt(1, QColor("#86dfff"))
        painter.setBrush(gradient)
        painter.drawPath(outer.subtracted(inner))
        painter.restore()
        draw_satellites(True)


class Welcome(QWidget):
    def __init__(self, parent):
        super().__init__(parent)
        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(8)
        self.setMinimumWidth(120)
        layout.addWidget(OrbitMoon(88), alignment=Qt.AlignmentFlag.AlignHCenter)
        self.index = 0
        self.phrases = ("",)
        self.caption = label("", "empty")
        self.caption.setWordWrap(True)
        self.caption.setSizePolicy(QSizePolicy.Policy.Ignored, QSizePolicy.Policy.Preferred)
        self.caption.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.addWidget(self.caption)
        self.opacity = QGraphicsOpacityEffect(self.caption)
        self.opacity.setOpacity(1)
        self.caption.setGraphicsEffect(self.opacity)
        self.fade = QPropertyAnimation(self.opacity, b"opacity", self)
        self.fade.setDuration(320)
        self.fade.finished.connect(self.advance_phrase)
        self.timer = QTimer(self)
        self.timer.setInterval(60000)
        self.timer.timeout.connect(lambda: self.fade_to(0))
        self.hide()

    def showEvent(self, event):
        super().showEvent(event)
        self.timer.start()

    def hideEvent(self, event):
        self.timer.stop()
        self.fade.stop()
        self.opacity.setOpacity(1)
        super().hideEvent(event)

    def fade_to(self, opacity):
        self.fade.setStartValue(self.opacity.opacity())
        self.fade.setEndValue(opacity)
        self.fade.start()

    def set_phrases(self, phrases):
        self.fade.stop()
        self.opacity.setOpacity(1)
        self.phrases = phrases
        self.index = 0
        self.caption.setText(phrases[0])
        self.updateGeometry()
        if self.isVisible():
            self.timer.start()

    def advance_phrase(self):
        if self.opacity.opacity() == 0:
            self.index = (self.index + 1) % len(self.phrases)
            self.caption.setText(self.phrases[self.index])
            self.updateGeometry()
            self.fade_to(1)


class ActivityIndicator(QWidget):
    def __init__(self, parent):
        super().__init__(parent)
        layout = QHBoxLayout(self)
        layout.setContentsMargins(1, 0, 0, 0)
        layout.setSpacing(5)
        layout.addWidget(OrbitMoon())
        self.caption = label("", "activity")
        self.caption.setWordWrap(True)
        layout.addWidget(self.caption, 1)
        self.hide()

    def show_stage(self, stage):
        self.caption.setText(stage)
        self.show()


def card():
    frame = QFrame()
    frame.setObjectName("card")
    frame.setSizePolicy(QSizePolicy.Policy.Preferred, QSizePolicy.Policy.Maximum)
    layout = QVBoxLayout(frame)
    layout.setContentsMargins(15, 10, 15, 10)
    layout.setSpacing(6)
    return frame, layout


FENCE = re.compile(r"(?ms)^ {0,3}((?:\x60{3,})|(?:~{3,}))([^\n]*)\n(.*?)^ {0,3}\1[ \t]*(?:\n|$)")


def message_button(icon, tooltip, action):
    widget = QPushButton(icon)
    widget.setObjectName("messageAction")
    widget.setFixedSize(28, 22)
    widget.setToolTip(tooltip)
    widget.setAccessibleName(tooltip)
    widget.clicked.connect(action)
    return widget


def copy_button(text, tr):
    def copy():
        QApplication.clipboard().setText(text)
        widget.setText("✓")
        reset.start(1000)

    widget = message_button("⧉", tr("Скопировать сообщение"), copy)
    reset = QTimer(widget)
    reset.setSingleShot(True)
    reset.timeout.connect(lambda: widget.setText("⧉"))

    return widget


QUOTE = re.compile(r"(?m)(?:^ {0,3}>[ \t]?[^\n]*(?:\n|$))+")


def prompt_from_answer(text):
    for block in FENCE.finditer(text):
        if block[3].strip():
            return block[3].strip()
    for block in QUOTE.finditer(text):
        quote = re.sub(r"(?m)^ {0,3}>[ \t]?", "", block[0]).strip()
        if quote:
            return quote
    return text.strip()


class MessageLane(QWidget):
    def __init__(self, content, bubble=None, *, outgoing=False):
        super().__init__()
        self.content = content
        self.bubble = bubble
        self.outgoing = outgoing or bubble is not None
        self.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Maximum)
        layout = QHBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        if self.outgoing:
            layout.addStretch(1)
        layout.addWidget(content, 4)
        if not self.outgoing:
            layout.addStretch(1)

    def resizeEvent(self, event):
        super().resizeEvent(event)
        available = event.size().width()
        width = max(1, int(available * 0.78) if not self.outgoing else min(580, available))
        self.content.setMaximumWidth(width)
        if self.bubble is not None:
            bubble_width = min(width, self.bubble.maximumWidth())
            self.bubble.setFixedHeight(self.bubble.heightForWidth(bubble_width))


def message_row(role, text, actions=(), *, attachments=(), tr=lambda value: value):
    row = QWidget()
    row.setSizePolicy(QSizePolicy.Policy.Preferred, QSizePolicy.Policy.Maximum)
    toolbar = QHBoxLayout()
    toolbar.setSpacing(6)
    if text:
        toolbar.addWidget(copy_button(text, tr))
    for action in actions:
        toolbar.addWidget(action)
    layout = QVBoxLayout(row)
    layout.setContentsMargins(0, 0, 0, 0)
    layout.setSpacing(5)
    if role == "user":
        bubble = label(text, "bubble")
        bubble.setAccessibleName(tr("Ты"))
        bubble.ensurePolished()
        bubble.setMaximumWidth(580)
        bubble.adjustSize()
        bubble.setMaximumWidth(bubble.width())
        bubble.setWordWrap(True)
        bubble.setTextInteractionFlags(Qt.TextInteractionFlag.TextSelectableByMouse)
        bubble_line = QHBoxLayout()
        bubble_line.addStretch()
        bubble_line.addWidget(bubble, 1)
        if text:
            layout.addLayout(bubble_line)
        if attachments:
            layout.addWidget(AttachmentStrip(attachments, tr))
        toolbar.insertStretch(0, 1)
        layout.addLayout(toolbar)
        return MessageLane(row, bubble if text else None, outgoing=True)

    toolbar.addStretch(1)
    if role != "assistant":
        layout.addWidget(label("Codex", "speaker"))
    position = 0
    for match in FENCE.finditer(text):
        before = text[position:match.start()].strip()
        if before:
            layout.addWidget(MessageText(before, True))
        code_toolbar = QHBoxLayout()
        language = match.group(2).strip()
        code_toolbar.addWidget(label(language or tr("Код"), "muted"), 1)
        copy = QPushButton(tr("Скопировать"))
        code = match.group(3).removesuffix("\n")
        copy.clicked.connect(lambda checked=False, value=code: QApplication.clipboard().setText(value))
        code_toolbar.addWidget(copy)
        layout.addLayout(code_toolbar)
        body = MessageText(code, False)
        body.setObjectName("code")
        body.setFont(QFont("Cascadia Mono", 10))
        layout.addWidget(body)
        position = match.end()
    if text[position:].strip():
        layout.addWidget(MessageText(text[position:].strip(), True))
    layout.addLayout(toolbar)
    return MessageLane(row)


def avatar(source, size):
    scale = QApplication.instance().devicePixelRatio()
    pixels = round(size * scale)
    result = QPixmap(pixels, pixels)
    result.fill(Qt.GlobalColor.transparent)
    painter = QPainter(result)
    painter.setRenderHint(QPainter.RenderHint.Antialiasing)
    clip = QPainterPath()
    clip.addEllipse(0, 0, pixels, pixels)
    painter.setClipPath(clip)
    painter.fillRect(0, 0, pixels, pixels, QColor("#513a80"))
    if not source.isNull():
        side = min(source.width(), source.height())
        square = source.copy((source.width() - side) // 2, (source.height() - side) // 2, side, side)
        painter.drawPixmap(0, 0, square.scaled(
            pixels, pixels, Qt.AspectRatioMode.KeepAspectRatio,
            Qt.TransformationMode.SmoothTransformation,
        ))
    painter.end()
    result.setDevicePixelRatio(scale)
    widget = QLabel()
    widget.setPixmap(result)
    return widget



IMAGE_FORMATS = {".png", ".jpg", ".jpeg", ".gif", ".webp", ".bmp"}
FILE_GROUPS = (
    ({"doc", "docx", "rtf"}, "▤", "#82b3ff"),
    ({"xls", "xlsx", "csv"}, "▦", "#79e0ae"),
    ({"pdf"}, "▧", "#ff9cae"),
    ({"zip", "rar", "7z", "tar", "gz"}, "▣", "#ffd08e"),
    ({"ps1", "bat", "cmd", "py", "js", "sh", "ts"}, "❯", "#c0a2ff"),
)


def attachment_thumbnail(path):
    if path.suffix.lower() not in IMAGE_FORMATS:
        return None
    reader = QImageReader(str(path))
    reader.setAutoTransform(True)
    source = reader.size()
    if source.isValid() and max(source.width(), source.height()) > 256:
        reader.setScaledSize(source.scaled(256, 256, Qt.AspectRatioMode.KeepAspectRatio))
    image = reader.read()
    if image.isNull():
        return None
    scale = QApplication.instance().devicePixelRatio()
    pixels = round(64 * scale)
    square = QPixmap.fromImage(image).scaled(
        pixels, pixels, Qt.AspectRatioMode.KeepAspectRatioByExpanding,
        Qt.TransformationMode.SmoothTransformation,
    )
    thumbnail = QPixmap(pixels, pixels)
    thumbnail.fill(Qt.GlobalColor.transparent)
    painter = QPainter(thumbnail)
    painter.setRenderHint(QPainter.RenderHint.Antialiasing)
    clip = QPainterPath()
    clip.addRoundedRect(QRectF(0, 0, pixels, pixels), 10 * scale, 10 * scale)
    painter.setClipPath(clip)
    painter.drawPixmap((pixels - square.width()) // 2, (pixels - square.height()) // 2, square)
    painter.end()
    thumbnail.setDevicePixelRatio(scale)
    return thumbnail


class AttachmentStrip(QScrollArea):
    def __init__(self, paths, tr, remove=None):
        super().__init__()
        self.setFrameShape(QFrame.Shape.NoFrame)
        self.setWidgetResizable(True)
        self.setVerticalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
        self.setFixedHeight(77)
        self.setAlignment(Qt.AlignmentFlag.AlignRight)
        self.viewport().setObjectName("scrollViewport")
        content = QWidget()
        layout = QHBoxLayout(content)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(7)
        if remove is None:
            layout.addStretch()
        for value in paths:
            path = Path(value)
            screenshot = path.parent.parent.name == "temp_clipboard" and path.name == "screenshot.png"
            name = tr("Снимок экрана") + ".png" if screenshot else path.name
            thumbnail = attachment_thumbnail(path)
            frame = QFrame()
            frame.setObjectName("attachmentCard")
            frame.setFixedSize(64 if thumbnail else 147, 64)
            frame.setToolTip(name)
            frame.setAccessibleName(name)
            if thumbnail:
                preview = QLabel(frame)
                preview.setPixmap(thumbnail)
                preview.setGeometry(0, 0, 64, 64)
            else:
                details = QHBoxLayout(frame)
                details.setContentsMargins(8, 4, 7, 4)
                details.setSpacing(6)
                extension = path.suffix[1:].lower()
                glyph, tint = next(
                    ((icon, color) for formats, icon, color in FILE_GROUPS if extension in formats),
                    ("◇", "#9db0d9"),
                )
                icon = label(glyph, "attachmentIcon")
                icon.setStyleSheet(f"color: {tint}")
                details.addWidget(icon)
                summary = QVBoxLayout()
                summary.setSpacing(3)
                badge = label(extension.upper()[:8] or tr("ФАЙЛ"), "attachmentBadge")
                badge.setStyleSheet(f"color: {tint}")
                summary.addWidget(badge, alignment=Qt.AlignmentFlag.AlignLeft)
                filename = label(name, "attachmentName")
                filename.setText(filename.fontMetrics().elidedText(name, Qt.TextElideMode.ElideMiddle, 85))
                summary.addWidget(filename)
                details.addLayout(summary, 1)
            if remove is not None:
                close = QPushButton("×", frame)
                close.setObjectName("attachmentClose")
                close.setGeometry(frame.width() - 22, 2, 20, 20)
                close.setToolTip(tr("Убрать вложение"))
                close.setAccessibleName(tr("Убрать вложение") + " " + name)
                close.clicked.connect(lambda checked=False, item=value: remove(item))
            layout.addWidget(frame, alignment=Qt.AlignmentFlag.AlignTop)
        if remove is not None:
            layout.addStretch()
        self.setWidget(content)
