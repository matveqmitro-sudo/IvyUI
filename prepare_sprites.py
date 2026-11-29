"""Build RGBA animation frames from the five IvyUI source clips."""

from pathlib import Path

import cv2
import numpy as np
from PIL import Image, ImageChops


ASSETS = Path(__file__).resolve().parent / "assets"
SOURCES = {
    "idle": "Hailuo_Video_confident*.mp4",
    "blush": "Hailuo_Video_shy*.mp4",
    "pout": "vidu-video-3572966632066129.mp4",
    "wave": "vidu-video-3572961334756263.mp4",
    "work": "PixVerse_V6_Image*.mp4",
}
EXCLUSIONS = {
    "idle": ((.74, .963, 1, 1),),
    "blush": ((.70, .84, 1, 1),),
    "pout": ((.84, .95, 1, 1), (.29, .115, .41, .168)),
    "wave": ((.84, .95, 1, 1), (.20, .069, .367, .145)),
    "work": ((.65, 0, 1, .098), (.728, .148, .88, .22)),
}
HEIGHT = 640
CARD = (265, 400)
FPS = 24
KERNEL = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (5, 5))


def extract(frame, emotion):
    width = round(frame.shape[1] * HEIGHT / frame.shape[0])
    frame = cv2.resize(frame, (width, HEIGHT), interpolation=cv2.INTER_AREA)
    bands = np.concatenate((frame[:, :12], frame[:, -12:]), axis=1)
    background = np.median(bands, axis=1).astype(np.float32)
    background = cv2.GaussianBlur(background, (1, 31), 0)[:, None, :]
    pixels = frame.astype(np.float32)
    delta = np.max(np.abs(pixels - background), axis=2)
    allowed = np.ones(delta.shape, dtype=np.uint8)
    for left, top, right, bottom in EXCLUSIONS[emotion]:
        allowed[round(top * HEIGHT):round(bottom * HEIGHT),
                round(left * width):round(right * width)] = 0

    seed = (delta > 9).astype(np.uint8) * allowed
    joined = cv2.morphologyEx(seed, cv2.MORPH_CLOSE, KERNEL) * allowed
    count, labels, stats, centers = cv2.connectedComponentsWithStats(joined)
    candidates = [i for i in range(1, count) if abs(centers[i, 0] / width - .5) < .25]
    if not candidates:
        raise ValueError(f"No central component for {emotion}")
    component = max(candidates, key=lambda i: stats[i, cv2.CC_STAT_AREA])
    mask = (labels == component).astype(np.uint8)
    contours, _ = cv2.findContours(mask, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
    cv2.drawContours(mask, contours, -1, 1, cv2.FILLED)
    distance = cv2.distanceTransform(mask, cv2.DIST_L2, 5)
    lower_body = np.clip((np.arange(HEIGHT)[:, None] / HEIGHT - .58) / .16, 0, 1)
    feather_width = 17 - 15 * lower_body
    core = np.clip((distance - 1) / feather_width, 0, 1).astype(np.float32)
    vicinity = cv2.dilate(mask, KERNEL).astype(np.float32)
    edge = np.clip((delta - 5) / 56, 0, 1) * vicinity
    alpha = cv2.GaussianBlur(np.maximum(edge, core) * allowed, (7, 7), 1.2) * allowed
    foreground = (pixels - (1 - alpha[:, :, None]) * background) / np.maximum(alpha[:, :, None], .025)
    rgba = np.dstack((np.clip(foreground[:, :, ::-1], 0, 255), alpha * 255))
    return Image.fromarray(rgba.astype(np.uint8))


def frames(path, emotion):
    capture = cv2.VideoCapture(str(path))
    source_fps = capture.get(cv2.CAP_PROP_FPS)
    if not source_fps:
        capture.release()
        raise ValueError(f"Cannot open {path}")
    index = output = 0
    try:
        while True:
            ok, frame = capture.read()
            if not ok:
                break
            while round(output * source_fps / FPS) == index:
                yield extract(frame, emotion)
                output += 1
            index += 1
    finally:
        capture.release()


def export_gif(frame_dir):
    frames = []
    for path in sorted(frame_dir.glob("[0-9][0-9][0-9][0-9].png")):
        with Image.open(path) as source:
            rgba = source.convert("RGBA").resize((212, 320), Image.Resampling.LANCZOS)
        opaque = rgba.getchannel("A").point(lambda alpha: 255 if alpha >= 96 else 0)
        rgb = Image.new("RGB", rgba.size)
        rgb.paste(rgba.convert("RGB"), mask=opaque)
        frame = rgb.quantize(colors=127, dither=Image.Dither.NONE)
        frame.paste(127, mask=ImageChops.invert(opaque))
        frames.append(frame)
    durations = [10 * (round((i + 1) * 100 / FPS) - round(i * 100 / FPS))
                 for i in range(len(frames))]
    target = frame_dir.with_suffix(".gif")
    frames[0].save(target, save_all=True, append_images=frames[1:], duration=durations,
                   loop=0, transparency=127, disposal=2, optimize=False)


def build(emotion, source):
    images = list(frames(source, emotion))
    if not images:
        raise ValueError(f"No decoded frames in {source}")
    boxes = np.array([image.getchannel("A").getbbox() for image in images])
    left, top = boxes[:, :2].min(axis=0)
    right, bottom = boxes[:, 2:].max(axis=0)
    cropped = emotion in {"work", "wave"}
    anchor = HEIGHT if cropped else bottom
    baseline = CARD[1] if cropped else CARD[1] - 12
    scale = min((CARD[0] - 8) / (right - left), (baseline - 12) / (anchor - top))
    size = (round((right - left) * scale), round((anchor - top) * scale))
    offset = ((CARD[0] - size[0]) // 2, baseline - size[1])
    target = ASSETS / "sprites" / emotion
    target.mkdir(parents=True, exist_ok=True)
    for index, image in enumerate(images):
        sprite = image.crop((left, top, right, anchor)).resize(size, Image.Resampling.LANCZOS)
        card = Image.new("RGBA", CARD)
        card.paste(sprite, offset)
        card.save(target / f"{index:04d}.png")
    for old in target.glob("[0-9][0-9][0-9][0-9].png"):
        if int(old.stem) >= len(images):
            old.unlink()
    export_gif(target)
    print(f"{emotion}: {len(images)} frames at {FPS} FPS, {CARD}, baseline {baseline}", flush=True)


if __name__ == "__main__":
    for name, pattern in SOURCES.items():
        matches = list(ASSETS.glob(pattern)) or list((ASSETS / "sprites").glob(pattern))
        source, = matches
        build(name, source)
