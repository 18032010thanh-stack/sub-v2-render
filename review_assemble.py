"""Compose the original split edit with the revised upload and subscriber reveal."""

from pathlib import Path
import argparse
import json
import os
import re
import shutil
import subprocess

os.environ["V2_WIDTH"] = "540"

import numpy as np
from PIL import Image, ImageDraw, ImageOps
from graphics import font
from story import CUTS, H, TAKES, W, schedule, shot, take_name
import core

FRAMES = Path("build/review_frames")
OUTPUT = Path("build/review-output")
OUTPUT.mkdir(parents=True, exist_ok=True)


def subscriber_count(frame):
    d = frame - 876
    return 99_988 + d + max(0, d - 12)**2 // 18


def panel(n, l, f, label):
    displays = shot(n, l, f)[4]
    for name, matrix, w, h in displays:
        if name == label:
            return matrix, w, h
    raise ValueError((n, l, f, label))


def xy(panel_info, u, v, y_offset=0):
    matrix, w, h = panel_info
    pos = core.pixel(core.point(matrix, (u - .5)*w, (.5 - v)*h))
    return pos + [0, y_offset]


def place_texture(image, tile, coordinates, box):
    left, top, right, bottom = box
    corners = [xy(coordinates, u, v) for u, v in [(left,top),(right,top),(right,bottom),(left,bottom)]]
    matrix, values = [], []
    for (x,y), (u,v) in zip(corners, [(0,0),(tile.width,0),tile.size,(0,tile.height)]):
        matrix.extend([[x,y,1,0,0,0,-u*x,-u*y], [0,0,0,x,y,1,-v*x,-v*y]])
        values.extend([u,v])
    warped = tile.transform(image.size, Image.Transform.PERSPECTIVE,
                            np.linalg.solve(matrix, values), Image.Resampling.BICUBIC)
    image.paste(warped, (0,0), warped)


def upload_pointer(image, frame):
    display = panel(11, "BOTTOM", frame, "uploaded" if frame >= 676 else "upload")
    u = min(1.0, (frame - 648) / 14)
    u = u*u*(3-2*u)
    x, y = xy(display, .52 + .208*u, .76 - .312*u, H // 2)
    d = ImageDraw.Draw(image)
    size = .77 if frame in (662,663) else 1
    coords = [(0,0),(2,20),(7,15),(12,22),(16,20),(11,13),(18,13)]
    if 662 <= frame <= 669:
        r = 5 + (frame-662)*1.55
        d.ellipse((x-r,y-r,x+r,y+r), outline="#ffe8a6", width=2)
    d.polygon([(x+a*size,y+b*size) for a,b in coords], fill="white", outline="#181c28", width=2)


def waffle_wipe():
    tile = Image.new("RGB", (W, H), "#e9a052")
    d = ImageDraw.Draw(tile)
    rng = np.random.default_rng(22)
    for x in range(-70, W+100, 126):
        for y in range(-40, H+100, 125):
            d.rounded_rectangle((x,y,x+101,y+100), 17, fill="#bc733b", outline="#f4b36a", width=7)
            d.rounded_rectangle((x+12,y+11,x+88,y+87), 13, fill="#aa6332")
    for _ in range(10000):
        x, y = rng.integers(0, W), rng.integers(0, H)
        rgb = tile.getpixel((int(x),int(y)))
        shift = int(rng.integers(-11,12))
        d.point((int(x),int(y)), tuple(min(255,max(0,c+shift)) for c in rgb))
    return tile.rotate(-9, resample=Image.Resampling.BICUBIC, fillcolor="#d68d48")


WAFFLE = waffle_wipe()


def compose(n, frame):
    if 639 <= frame <= 641:
        return WAFFLE.copy()
    image = Image.new("RGB", (W,H))
    layers = ("TOP", "BOTTOM") if 5 <= n <= 11 else ("FULL",)
    for layer in layers:
        path = FRAMES / take_name(n, layer) / f"{frame:04}.png"
        with Image.open(path) as source:
            expected = (W, H//2 if layer != "FULL" else H)
            if source.size != expected:
                raise ValueError((path, source.size))
            image.paste(source.convert("RGB"), (0,H//2 if layer == "BOTTOM" else 0))
    d = ImageDraw.Draw(image)
    if len(layers) == 2:
        d.rectangle((0, H//2-3, W, H//2+3), fill="#fff3e7")
    if n == 1:
        d.text((W//2, 106), "0 SUB", fill="white", font=font(59), anchor="mm",
               stroke_width=4, stroke_fill="#212237")
    if 329 <= frame < 343 or 674 <= frame < 705:
        a = frame - (329 if frame < 343 else 674)
        d.text((W//2+45, 126-a), "Z z z", fill="#fff5db", font=font(29), anchor="mm",
               stroke_width=2, stroke_fill="#30243a")
    if 648 <= frame <= 686:
        upload_pointer(image, frame)
    if 876 <= frame <= 928:
        display = panel(16, "FULL", frame, "live")
        tile = Image.new("RGBA", (410, 122), (0,0,0,0))
        out = ImageDraw.Draw(tile)
        out.text((205, 62), f"{subscriber_count(frame):,}", fill="#c6ffe7",
                 font=font(101), anchor="mm")
        place_texture(image, tile, display, (.045,.28,.955,.438))
    if n == 18:
        # Retain the result from the reveal when the phone comes back into view.
        display = panel(18, "FULL", frame, "jax2")
        tile = Image.new("RGBA", (450, 900), "#112c2c")
        screen = ImageDraw.Draw(tile)
        screen.rounded_rectangle((18, 34, 432, 866), 36, fill="#183738", outline="#73d5b5", width=5)
        screen.ellipse((51, 65, 76, 90), fill="#9bffd7")
        screen.text((94, 78), "LIVE STATS", "#aef2db", font=font(37), anchor="lm")
        screen.text((225, 332), f"{subscriber_count(928):,}", "#c6ffe7", font=font(91), anchor="mm")
        screen.text((225, 418), "Subscribers", "#aef2db", font=font(35), anchor="mm")
        place_texture(image, tile, display, (0,0,1,1))
    return image


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--probe", action="store_true")
    args = parser.parse_args()
    if args.probe:
        frames = [0,72,241,318,393,468,539,634,639,662,676,876,888,928]
        sheet = Image.new("RGB", (7*162,2*288))
        for i,f in enumerate(frames):
            n = next(n for n in range(1,19) if f < CUTS[n])
            picture = compose(n, f)
            picture.save(OUTPUT / f"proof-{f:04}.jpg", quality=95)
            sheet.paste(picture.resize((162,288), Image.Resampling.LANCZOS), ((i%7)*162,(i//7)*288))
        sheet.save(OUTPUT / "contact-sheet.jpg", quality=94)
        return
    assert sum(1 for _ in FRAMES.rglob("*.png")) == 1515
    target = OUTPUT / "Sub-V2-Preview-Video.mp4"
    ffmpeg = shutil.which("ffmpeg")
    if ffmpeg is None:
        from imageio_ffmpeg import get_ffmpeg_exe
        ffmpeg = get_ffmpeg_exe()
    args = [ffmpeg,"-hide_banner","-nostdin","-v","error","-y","-f","rawvideo","-pix_fmt","rgb24",
            "-s",f"{W}x{H}","-r","30","-i","-","-an","-c:v","libx264","-preset","fast",
            "-crf","19","-pix_fmt","yuv420p","-movflags","+faststart",str(target)]
    with subprocess.Popen(args, stdin=subprocess.PIPE) as encoder:
        assert encoder.stdin is not None
        for n in range(1,19):
            for frame in schedule(n):
                encoder.stdin.write(compose(n,frame).tobytes())
        encoder.stdin.close()
        if encoder.wait():
            raise RuntimeError("FFmpeg preview encoding failed")
    decoded = subprocess.run(
        [ffmpeg, "-nostdin", "-hide_banner", "-xerror", "-progress", "pipe:1",
         "-i", str(target), "-map", "0:v:0", "-f", "null", "-"],
        capture_output=True, text=True, check=True,
    )
    decoded_counts = re.findall(r"^frame=([0-9]+)$", decoded.stdout, re.MULTILINE)
    assert decoded_counts and int(decoded_counts[-1]) == CUTS[-1], decoded.stdout
    stream = next(line for line in decoded.stderr.splitlines() if "Video: h264" in line)
    assert f"{W}x{H}" in stream and "30 fps" in stream, stream
    report = {"width": W, "height": H, "fps": 30, "decoded_frames": int(decoded_counts[-1])}
    (OUTPUT / "probe.json").write_text(json.dumps(report, indent=2) + "\n")
    assert all(subscriber_count(f) < subscriber_count(f+1) for f in range(876,928))
    for f in (0, 662, 676, 876, 888, 928, 999):
        n = next(n for n in range(1,19) if f < CUTS[n])
        compose(n,f).save(OUTPUT / f"proof-{f:04}.jpg", quality=95)


if __name__ == "__main__":
    main()
