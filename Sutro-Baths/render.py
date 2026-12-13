"""Offline master. Python 3.11+, ffmpeg with libx264, OpenGL 3.3 via EGL."""

import argparse, subprocess, time
from pathlib import Path
from functools import lru_cache
from PIL import Image, ImageFont, ImageDraw, ImageFilter
from engine import Renderer
import world

cards = [
    (3, 11, "萨特罗浴场", "S U T R O    B A T H S       /       SAN FRANCISCO"),
    (13, 21, "一八九六年春", "SPRING   1896      ·      AN  ARCHITECTURAL  RECONSTRUCTION"),
    (42, 50, "七座泳池，一片海", "SIX  SALT WATER  TANKS    /    ONE  FRESH WATER  PLUNGE"),
    (
        145,
        154,
        "一九六六年，火灾焚毁了余下的建筑。",
        "1966      /      FIRE  DESTROYED  THE  REMAINING  STRUCTURE",
    ),
    (159, 165.5, "遗址示意", "AN  INTERPRETATION  OF  THE  RUINS"),
    (170, 177, "潮声依旧", "THE  TIDE  RETURNS"),
]


@lru_cache(12)
def caption(w, cn, en):
    s = w / 1280
    family = "Serif" if world.historic else "Sans"
    font = ImageFont.truetype(
        "/usr/share/fonts/opentype/noto/Noto" + family + "CJK-Regular.ttc", round(39 * s), index=2
    )
    sub = ImageFont.truetype("DejaVuSans.ttf", round(15 * s))
    canvas = Image.new("RGBA", (int(w * 0.64), round(142 * s)))
    d = ImageDraw.Draw(canvas)
    d.text((round(32 * s), round(55 * s)), cn, font=font, fill="#fffcf3", anchor="lm")
    d.text((round(34 * s), round(103 * s)), en, font=sub, fill="#fff2d5", anchor="lm")
    d.rectangle(tuple(round(i * s) for i in (9, 37, 11, 108)), fill="#efbd74")
    shadow = Image.new("RGBA", canvas.size, (10, 15, 24, 0))
    shadow.putalpha(
        canvas.getchannel("A")
        .filter(ImageFilter.MaxFilter(5))
        .filter(ImageFilter.GaussianBlur(4 * s))
    )
    return Image.alpha_composite(shadow, canvas)


def letter(im, t):
    for a, b, cn, en in cards:
        if a < t < b:
            k = min(1, (t - a) / 0.9, (b - t) / 0.9)
            alpha = k * k * (3 - 2 * k)
            card = caption(im.width, cn, en)
            im.paste(
                card,
                (int(im.width * 0.055), int(im.height * (0.727 + 0.014 * (1 - alpha)))),
                card.getchannel("A").point(lambda x: round(x * alpha)),
            )
    return im


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--width", type=int, default=1280)
    p.add_argument("--fps", type=int, default=24)
    p.add_argument("--start", type=float, default=0)
    p.add_argument("--end", type=float, default=180)
    p.add_argument("--audio", default="score.wav")
    p.add_argument("--output", default="film.mp4")
    p.add_argument("--clean", action="store_true")
    args = p.parse_args()
    if not Path(args.audio).exists():
        p.error("Run python score.py or specify --audio first.")
    w = args.width
    h = round(w * 9 / 32) * 2
    fps = args.fps
    r = Renderer(world, w, h)
    n = round((args.end - args.start) * fps)
    cmd = [
        "ffmpeg",
        "-loglevel",
        "error",
        "-y",
        "-f",
        "rawvideo",
        "-pix_fmt",
        "rgb24",
        "-s",
        f"{w}x{h}",
        "-r",
        str(fps),
        "-i",
        "-",
        "-ss",
        str(args.start),
        "-i",
        args.audio,
        "-c:v",
        "libx264",
        "-preset",
        "veryfast",
        "-threads",
        "2",
        "-crf",
        "17",
        "-pix_fmt",
        "yuv420p",
        "-c:a",
        "aac",
        "-b:a",
        "224k",
        "-t",
        str(n / fps),
        "-movflags",
        "+faststart",
        args.output,
    ]
    t0 = time.monotonic()
    with subprocess.Popen(cmd, stdin=subprocess.PIPE) as enc:
        for j in range(n):
            t = args.start + j / fps
            im = r.frame(t, 1 / fps)
            if not args.clean:
                letter(im, t)
            enc.stdin.write(im.tobytes())
            if (j + 1) % (fps * 3) == 0:
                print(f"{t:.2f} s   {(j + 1) / (time.monotonic() - t0):.2f} fps", flush=True)
    if enc.returncode:
        raise SystemExit(enc.returncode)


if __name__ == "__main__":
    main()
