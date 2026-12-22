"""Assembly only: 1,004 frames, two synchronous views, live camera LCD, audio and captions."""

from graphics import *
from story import CUTS, TAKES, take_name, schedule, W, H, shot, point
import core
import numpy as np
import subprocess, os, shutil, sys, math
from pathlib import Path


def ffmpeg():
    if os.getenv("V2_FFMPEG"):
        return os.environ["V2_FFMPEG"]
    if shutil.which("ffmpeg"):
        return shutil.which("ffmpeg")
    import imageio_ffmpeg

    return imageio_ffmpeg.get_ffmpeg_exe()


def filename(n, l, f):
    return root / "build" / f"frames{W}" / take_name(n, l) / f"{f:04}.png"


def lcd(im, n, l, f):
    # The LCD follows the four projected corners of the moving camera prop.
    if not ((l == "BOTTOM" and n <= 10) or (l == "TOP" and n == 10 and f < 620)):
        return
    cam, ang, ev, items, displays = shot(n, l, f)
    for label, m, w, h in displays:
        if not (label.startswith("rec") or label == "vlog"):
            continue
        if n == 10 and l == "BOTTOM" and f >= 635:
            continue
        pts = [
            core.pixel(point(m, x * w, y * h))
            for x, y in [(-0.5, 0.5), (0.5, 0.5), (0.5, -0.5), (-0.5, -0.5)]
        ]
        part = ImageOps.fit(im.crop((0, 0, W, int(im.height * 0.79))), (256, 158))
        d = ImageDraw.Draw(part)
        d.ellipse((5, 5, 20, 20), fill="#fe2828")
        txt(d, 25, 12, "REC", 16, "white")
        M = []
        b = []
        for (x, y), (u, v) in zip(pts, [(0, 0), (256, 0), (256, 158), (0, 158)]):
            M += [[x, y, 1, 0, 0, 0, -u * x, -u * y], [0, 0, 0, x, y, 1, -v * x, -v * y]]
            b += [u, v]
        warp = part.convert("RGBA").transform(
            im.size, Image.Transform.PERSPECTIVE, np.linalg.solve(M, b).tolist(), Image.Resampling.BICUBIC
        )
        im.paste(warp, (0, 0), warp)


def decorate(im, f):
    k = W / 720
    if 834 <= f < 876:
        im = im.point(lambda v: int(v * 0.789))
    d = ImageDraw.Draw(im)

    def xy(*a):
        return tuple(round(z * k) for z in a)

    def say(x, y, s, sz, color="white", stroke=4, limit=654):
        while d.textlength(s, font=font(sz * k)) > limit * k:
            sz -= 1
        d.text(
            xy(x, y),
            s,
            anchor="mm",
            font=font(sz * k),
            fill=color,
            stroke_width=round(stroke * k),
            stroke_fill="#170e1d",
        )

    if 648 <= f <= 686:
        pose, ang, ev, items, displays = shot(11, "BOTTOM", f)
        label, m, width, height = displays[0]
        # The pointer is anchored to the laptop screen through the camera move.
        u = min(1.0, (f - 648) / 14)
        u = u * u * (3 - 2 * u)
        x, y = core.pixel(point(m, width * (0.117 + 0.2 * u), height * (-0.29 + 0.285 * u)))
        y += H // 2
        r = k * (0.68 if f in (662, 663) else 0.84)
        if 663 <= f < 671:
            q = (f - 661) * 3.0 * k
            d.ellipse((x-q, y-q, x+q, y+q),outline="white",width=max(1,round(k*2)))
        pointer = [(0,0),(5,32),(12,25),(19,38),(26,34),(19,22),(30,22)]
        d.polygon([(round(x+i*r),round(y+j*r)) for i,j in pointer],fill="white",outline="#151821",width=max(1,round(k*2)))
    if f < 194:
        say(360, 124, "POV: They laugh at your 0 subs", 42, "white", 4, 634)
    if 329 <= f < 343 or 674 <= f < 705:
        a = f - (329 if f < 343 else 674)
        say(257 + 7 * sin(a * 0.21), 173 - 1.46 * a, "Z z z", 44, "#fffbe4", 2)
    if 834 <= f < 876:
        for j, msg in enumerate(
            ["I subbed!", "That pancake!", "47 tries!", "I subbed!", "That pancake!", "47 tries!"]
        ):
            u = (f - 835 - j * 3) / 22
            if not 0 < u < 1:
                continue
            s = 1 if j % 2 else -1
            x = 360 + s * (524 - 334 * sin(u * pi))
            y = 203 + j * 107 - 65 * u
            d.rounded_rectangle(xy(x - 130, y - 31, x + 130, y + 31), radius=int(14 * k), fill="#fffdf5")
            d.ellipse(xy(x - 117, y - 19, x - 79, y + 19), fill=["#169a80", "#ba54be", "#d37c21"][j % 3])
            txt(d, *xy(x - 71, y), msg, 22 * k, "#222431", "lm", 183 * k)
        q = min(1, (f - 833) / 4)
        w = 181 * q
        d.rounded_rectangle(
            xy(360 - w, 888, 360 + w, 975),
            radius=int(44 * k),
            fill="#e90a0a",
            outline="white",
            width=max(1, int(5 * k)),
        )
        if q > 0.8:
            d.polygon([xy(213, 909), xy(213, 954), xy(249, 931)], "white")
            txt(d, *xy(379, 930), "SUBSCRIBE", 39 * k, "white", "mm", 240 * k)
        d.rounded_rectangle(xy(194, 992, 524, 1004), radius=4, fill="white")
        d.rounded_rectangle(xy(194, 992, 195 + 325 * (f - 834) / 42, 1004), radius=4, fill="#ff2217")
        y = 1043 + sin(f * 0.42) * 10
        d.polygon(
            [
                xy(271, y),
                xy(304, y),
                xy(304, y + 41),
                xy(331, y + 41),
                xy(288, y + 85),
                xy(245, y + 41),
                xy(271, y + 41),
            ],
            fill="#ff1921",
            outline="white",
            width=int(3 * k),
        )
        x = 470
        y = 941 + 10 * sin(0.43 * f)
        r = 13 + ((f - 834) % 12) * 4
        d.ellipse(xy(x - r, y - r, x + r, y + r), outline="#fff2ce", width=max(1, int(3 * k)))
        pts = [
            (0, 0),
            (12, -1),
            (16, 34),
            (48, 39),
            (54, 72),
            (36, 94),
            (5, 94),
            (-25, 52),
            (-14, 42),
            (-2, 51),
        ]
        d.polygon(
            [xy(x + a, y + b) for a, b in pts], fill="white", outline="#0c1427", width=max(2, int(4 * k))
        )
    if 876 <= f < 905:
        a = f - 876
        if a < 4:
            im = Image.blend(im, Image.new("RGB", im.size, "white"), 0.51 * (1 - a / 4))
        if a < 26:
            fire = Image.new("RGBA", im.size)
            fx = ImageDraw.Draw(fire)
            for sign in (-1, 1):
                for i, c in enumerate(["#ff4c00", "#ffbd31", "#fffacd"]):
                    x = 0 if sign == 1 else 720
                    pts = [xy(x, y) for y in [1280, 320]]
                    for y in range(325, 1311, 20):
                        h = (
                            (0.63 + 0.23 * sin(y * 0.02 + 0.62 * a) + 0.12 * sin(y * 0.073 + a))
                            * (y - 320)
                            / 920
                        )
                        pts.append(xy(x + sign * (168 - 36 * i) * h * (1 - a / 26), y))
                    fx.polygon(pts, fill=c)
            im = Image.alpha_composite(
                im.convert("RGBA"), fire.filter(ImageFilter.GaussianBlur(8 * k))
            ).convert("RGB")
        if a < 10:
            d = ImageDraw.Draw(im)
            say(360, 621, "1,000,000", 65 + 10 * a, "#ff3b2e", 6, 980)
    return im


def assemble():
    output = root / "output"
    output.mkdir(exist_ok=True)
    target = output / f"SUB_V2_{W}x{H}.mp4"
    fn = ffmpeg()
    cmd = [
        fn,
        "-y",
        "-v",
        "error",
        "-f",
        "rawvideo",
        "-pix_fmt",
        "rgb24",
        "-s",
        f"{W}x{H}",
        "-r",
        "30",
        "-i",
        "-",
        "-i",
        str(root / "build/mix.wav"),
        "-map",
        "0:v",
        "-map",
        "1:a",
        "-vf",
        "scale=in_range=pc:out_range=tv:out_color_matrix=bt709,format=yuv420p",
        "-c:v",
        "libx264",
        "-preset",
        "medium",
        "-crf",
        "16",
        "-colorspace",
        "bt709",
        "-color_trc",
        "bt709",
        "-color_primaries",
        "bt709",
        "-af",
        "loudnorm=I=-14:TP=-1.5:LRA=9",
        "-ar",
        "48000",
        "-c:a",
        "aac",
        "-b:a",
        "192k",
        "-movflags",
        "+faststart",
        str(target),
    ]
    p = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    try:
        for n in range(1, 19):
            for f in schedule(n):
                im = Image.new("RGB", (W, H))
                for l in (["TOP", "BOTTOM"] if 5 <= n <= 11 else ["FULL"]):
                    with Image.open(filename(n, l, f)) as src:
                        part = src.convert("RGB")
                    assert part.size == (W, H if l == "FULL" else H // 2)
                    lcd(part, n, l, f)
                    im.paste(part, (0, H // 2 if l == "BOTTOM" else 0))
                if 5 <= n <= 11:
                    h = W // 180
                    ImageDraw.Draw(im).rectangle((0, H // 2 - h, W, H // 2 + h - 1), "white")
                p.stdin.write(decorate(im, f).tobytes())
    finally:
        p.stdin.close()
        result = p.wait()
    if result:
        raise RuntimeError("FFmpeg returned " + str(result))
    subprocess.run(
        [
            fn,
            "-v",
            "error",
            "-xerror",
            "-i",
            str(target),
            "-map",
            "0:v:0",
            "-map",
            "0:a:0",
            "-f",
            "null",
            "-",
        ],
        check=True,
    )
    fp = shutil.which("ffprobe")
    if fp:
        import json

        info = json.loads(
            subprocess.check_output([fp, "-v", "error", "-show_streams", "-of", "json", str(target)])
        )
        v = next(v for v in info["streams"] if v["codec_type"] == "video")
        assert (
            int(v["nb_frames"]) == 1004
            and v["width"] == W
            and v["height"] == H
            and v["r_frame_rate"] == "30/1"
        )
        assert any(s["codec_type"] == "audio" for s in info["streams"])
    print("MP4:", target, flush=True)
