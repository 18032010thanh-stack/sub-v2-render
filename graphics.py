"""On the render machine only. Build display textures from supplied Studio frames."""

from pathlib import Path
from functools import lru_cache
from PIL import Image, ImageDraw, ImageFont, ImageOps, ImageFilter
import math
from math import sin, cos, pi

root = Path(__file__).resolve().parent
ref = root / "reference" / "phones"
store = root / "build" / "studio"
snap = root / "build" / "snap"
dark = "#181413"
paper = "#f2e2d1"
gray = "#6a5d55"


@lru_cache(None)
def font(sz, bold=True):
    if bold:
        return ImageFont.truetype(str(root / "assets/fonts/Montserrat-800.ttf"), max(1, int(sz)))
    try:
        return ImageFont.truetype("arial.ttf", int(sz))
    except OSError:
        try:
            return ImageFont.truetype("DejaVuSans.ttf", int(sz))
        except OSError:
            return ImageFont.truetype(str(root / "assets/fonts/Montserrat-800.ttf"), int(sz))


def txt(d, x, y, msg, size, c=dark, anchor="lm", limit=1e4, bold=True):
    msg = str(msg)
    while size > 6 and d.textlength(msg, font=font(size, bold)) > limit:
        size -= 1
    d.text((int(x), int(y)), msg, fill=c, font=font(size, bold), anchor=anchor)


def photo(label):
    with Image.open(snap / (label + ".png")) as im:
        return im.convert("RGB")


def fit(im, img, rect, rounding=0, focus=(0.5, 0.5)):
    x, y, w, h = rect
    crop = ImageOps.fit(img, (w, h), Image.Resampling.LANCZOS, centering=focus)
    mask = Image.new("L", (w, h))
    ImageDraw.Draw(mask).rounded_rectangle((0, 0, w - 1, h - 1), radius=rounding, fill=255)
    im.paste(crop, (x, y), mask)


def avatar(im, who, x, y, w):
    fit(im, photo(who), (x, y, w, w), w // 2)


profiles = {
    "jax": ("Tí", "0", "3", "0.1"),
    "zoe": ("Mây", "100", "1.2K", "41.3"),
    "theo": ("Bắp", "1,000", "8.4K", "310.5"),
    "jax2": ("Tí", "1,000,000", "89.4M", "4.1M"),
    "zoe2": ("Mây", "170", "1.9K", "66.0"),
    "theo2": ("Bắp", "1,204", "9.1K", "342.8"),
}


def studio(label):
    # F920 is the cleanest, largest of the Studio shots. Reuse actual header, labels and analytics cards.
    src = Image.open(ref / "13-1M.png").convert("RGB")
    im = src.crop((36, 45, 608, 1263))
    d = ImageDraw.Draw(im)

    def wipe(x, y, w, h):
        d.rectangle((x, y, x + w, y + h), fill=im.getpixel((x - 3, y + 5)))

    name, subs, views, watch = profiles[label]
    who = label.rstrip("2")
    wipe(194, 141, 358, 140)
    d.text(
        (205, 176),
        name,
        font=ImageFont.truetype(str(root / "assets/fonts/DejaVuSans-Bold.ttf"), 30),
        fill=dark,
        anchor="lm",
    )
    txt(d, 204, 237, subs, 57, limit=351)
    d.ellipse((21, 143, 191, 311),fill=paper)
    avatar(im, who, 27, 147, 159)
    d.rectangle((492, 50, 552, 117), fill=paper)
    avatar(im, who, 497, 55, 54)
    for x, s in [(44, views), (318, watch)]:
        wipe(x - 5, 478, 206, 67)
        txt(d, x, 510, s, 33)
    # Replace the occluded lower part with the unobstructed navigation from F000.
    nav = Image.open(ref / "01-0-sub.png").convert("RGB").crop((16, 434, 230, 475))
    d.rectangle((0, 1036, 571, 1217), fill=paper)
    im.paste(nav.resize((572, 109), Image.Resampling.LANCZOS), (0, 1109))
    d.rectangle((0, 1088, 571, 1113), fill=paper)
    d.rectangle((9, 645, 563, 1103), fill=paper)
    data = {
        "jax": [
            ("shot", "My first trick shot", "First 2 days"),
            ("cookie", "Cookie challenge", "4 days ago"),
        ],
        "jax2": [
            ("pancake", "6 challenges, 1 epic fail", "First 2 days"),
            ("shot", "My first trick shot", "4 days ago"),
        ],
        "zoe": [("park", "A day at the park", "First 3 days")],
        "theo": [("game", "Game night", "First 4 days")],
    }[label if who == "jax" else who]
    for j, (key, title, age) in enumerate(data):
        y = 653 + j * 222
        d.rounded_rectangle((17, y, 553, y + 207), 20, outline="#e0d0bf", width=2)
        fit(
            im,
            photo(key),
            (50, y + 18, 77, 134),
            8,
            {"shot": (0.622, 0.5), "cookie": (0.45, 0.5), "pancake": (0.4, 0.5)}.get(key, (0.5, 0.5)),
        )
        txt(d, 152, y + 48, title, 22, limit=380, bold=False)
        txt(d, 152, y + 89, age, 21, gray, bold=False)
        d.line((50, y + 155, 516, y + 155), fill="#dbcdbd")
        vals = {
            "jax": ("3", "0", "0"),
            "jax2": ("89.4M", "6.2M", "99+"),
            "zoe": ("1.2K", "87", "12"),
            "zoe2": ("1.9K", "123", "15"),
            "theo": ("8.4K", "412", "56"),
            "theo2": ("9.1K", "519", "72"),
        }[label]
        if j == 1:
            vals = ("3", "0", "0")
        for x, value in zip([49, 163, 273], vals):
            d.rounded_rectangle((x, y + 172, x + 14, y + 186), radius=3, outline=gray, width=2)
            txt(d, x + 20, y + 179, value, 17, bold=False)
    return im


def ring(p):
    im = Image.new("RGB", (572, 1218), paper)
    d = ImageDraw.Draw(im)
    header = Image.open(ref / "13-1M.png").convert("RGB").crop((51, 85, 235, 156))
    im.paste(header.resize((246, 95), Image.Resampling.LANCZOS), (16, 8))
    avatar(im, "jax", 152, 142, 268)
    txt(d, 286, 465, "Tí", 43, anchor="mm")
    d.ellipse((107, 546, 465, 904), outline="#decdbd", width=34)
    if p:
        d.arc((107, 546, 465, 904), -90, -90 + 3.6 * p, fill="#c00d14", width=34)
    txt(d, 286, 725, str(p) + "%", 66, anchor="mm")
    return im


def studio_header():
    return Image.open(ref / "13-1M.png").convert("RGB").crop((51,85,235,156)).resize((104,40),Image.Resampling.LANCZOS)


def upload(done):
    im = Image.new("RGB", (720, 404), paper)
    d = ImageDraw.Draw(im)
    src = Image.open(ref / "07-uploaded.png").convert("RGB")
    im.paste(studio_header(), (9, 10))
    d.line((0, 58, 719, 58), fill="#d7c5b7", width=2)
    d.line((156, 58, 156, 404), fill="#d7c5b7", width=2)
    avatar(im, "jax", 38, 83, 80)
    avatar(im, "jax", 657, 9, 36)
    txt(d, 79, 183, "Your channel", 14, gray, "mm")
    txt(d, 79, 208, "Tí", 20, dark, "mm")
    for j in range(5):
        d.rounded_rectangle((23, 243 + j * 29, 131, 254 + j * 29), 4, fill="#d9c5b8" if j != 1 else "#543f37")
    txt(d, 179, 89, "Upload video", 23)
    fit(im, photo("pancake"), (178, 124, 146, 257), 11, (0.4, 0.5))
    d.rounded_rectangle((349, 130, 698, 231), 14, fill="#10a541" if done else "#dd1818")
    txt(d, 524, 181, "UPLOADED!" if done else "UPLOAD", 39, "white", "mm")
    txt(d, 353, 267, "my_new_video.mp4", 20)
    txt(d, 353, 293, "Shorts  ·  0:34", 15, gray, bold=False)
    d.rounded_rectangle((353, 324, 695, 340), 7, fill="#18ab4c" if done else "#d0c4b9")
    txt(d, 353, 364, "Upload complete" if done else "Ready to upload", 17, gray)
    return im


def art(name):
    if name in profiles:
        return studio(name)
    if name.startswith("ring"):
        return ring(int(name[4:]))
    if name.startswith("upload"):
        return upload(name == "uploaded")
    if name == "try" or name.startswith("time"):
        im = Image.new("RGB", (500, 450 if name == "try" else 256), "#fff5e6")
        d = ImageDraw.Draw(im)
        if name == "try":
            txt(d, 250, 108, "TRY", 91, dark, "mm")
            txt(d, 250, 295, "47", 199, "#d51a18", "mm")
        else:
            v = int(name[4:])
            txt(d, 250, 94, f"00:{v//100:02}.{v%100:02}", 79, "#123748", "mm", 468)
            d.rounded_rectangle((160, 165, 340, 220), 12, fill="#099962" if v in (0, 186) else "#dd1722")
            txt(d, 250, 192, "START" if v in (0, 186) else "STOP", 29, "white", "mm")
        return im
    if name.startswith("rec") or name in ["off", "vlog"]:
        im = Image.new("RGB", (380, 234), "#101521")
        if name != "off":
            fit(im, photo(name), (0, 0, 380, 234))
            d = ImageDraw.Draw(im)
            d.ellipse((9, 10, 25, 26), fill="#ff1506")
            txt(d, 33, 18, "REC", 22, "white")
        return im
    raise ValueError(name)


def prepare(labels):
    store.mkdir(parents=True, exist_ok=True)
    for name in sorted(set(labels)):
        art(name).save(store / (name + ".png"))
