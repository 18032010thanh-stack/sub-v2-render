"""Render the Sub-V2 motion preview from the original Blender scene data."""

import argparse
import os
from pathlib import Path
import sys
import time

import bpy

ROOT = Path(__file__).resolve().parent
os.chdir(ROOT)
sys.path[:0] = [str(ROOT), str(ROOT / "vendor")]
os.environ["V2_WIDTH"] = "540"

from blender_scene import build, CACHE, TEX
from graphics import art, font
from PIL import Image, ImageDraw
from story import CUTS, H, TAKES, W, schedule, shot, take_name

parser = argparse.ArgumentParser()
parser.add_argument("first", type=int)
parser.add_argument("last", type=int)
parser.add_argument("--probe", action="store_true")
args = parser.parse_args(sys.argv[sys.argv.index("--") + 1:])
assert 0 <= args.first <= args.last < CUTS[-1]


def count_at(frame):
    delta = frame - 876
    return 99_988 + delta + max(0, delta - 12) ** 2 // 18


def new_display(name):
    if name.startswith("sour"):
        image = Image.new("RGB", (432, 280), "#233d32")
        d = ImageDraw.Draw(image)
        d.text((216, 58), "SOUR", "#e1f398", font=font(46), anchor="mm")
        d.text((216, 163), name[-1], "white", font=font(140), anchor="mm")
        return image
    if name in ("pattern", "landing"):
        image = Image.new("RGB", (432, 280), "#172841")
        d = ImageDraw.Draw(image)
        if name == "pattern":
            for j in range(6):
                x = 39 + 59 * j
                d.polygon([(x, 89), (x + 52, 89), (x + 44, 166), (x + 8, 166)],
                          fill=("#fd6860", "#52d3de")[j % 2])
            d.text((216, 224), "MATCH THE COLORS", "white", font=font(31), anchor="mm")
        else:
            d.ellipse((158, 30, 274, 146), fill="#df6453")
            d.ellipse((184, 56, 248, 120), fill="#ffe084")
            d.text((216, 209), "LAND HERE", "white", font=font(42), anchor="mm")
        return image
    if name == "live":
        image = Image.new("RGB", (480, 960), "#112c2c")
        d = ImageDraw.Draw(image)
        d.rounded_rectangle((20, 36, 460, 917), 40, fill="#183738", outline="#73d5b5", width=5)
        d.ellipse((55, 68, 81, 94), fill="#9bffd7")
        d.text((101, 82), "LIVE STATS", "#aef2db", font=font(39), anchor="lm")
        d.text((240, 447), "Subscribers", "#aef2db", font=font(37), anchor="mm")
        return image
    if name.startswith("rec"):
        image = Image.new("RGB", (380, 234), "#131f2a")
        d = ImageDraw.Draw(image)
        for x,y,sx,sy in [(40,38,1,1), (340,38,-1,1), (40,196,1,-1), (340,196,-1,-1)]:
            d.line((x+sx*27,y,x,y,x,y+sy*22), fill="#aebdc6", width=3)
        d.ellipse((142, 102, 160, 120), fill="#f3575d")
        d.text((175, 111), "REC", "white", font=font(24), anchor="lm")
        return image
    return art(name)


def configure_textures():
    TEX.mkdir(parents=True, exist_ok=True)
    for mat in bpy.data.materials:
        if not mat.use_nodes:
            continue
        nodes = mat.node_tree.nodes
        if mat.name.startswith("DISPLAY "):
            name = mat.name[8:].split(".")[0]
            path = TEX / (name + ".png")
            if not path.exists():
                new_display(name).save(path)
            node = nodes["SCREEN"]
            node.image = bpy.data.images.load(str(path), check_existing=True)
            nodes.active = node
            continue
        if " Head " not in mat.name:
            continue
        node = next((item for item in nodes if item.type == "TEX_IMAGE"), None)
        if node is None:
            continue
        path = Path(bpy.path.abspath(node.image.filepath))
        if not path.exists():
            continue
        from core import rig
        who = mat.name.split()[0]
        color = tuple(round(255 * v) for v in rig(who)["Head"]["color"]) + (255,)
        sprite = Image.open(path).convert("RGBA")
        face = Image.new("RGBA", sprite.size, color)
        face.alpha_composite(sprite)
        dest = TEX / (mat.name.replace(" ", "_") + ".png")
        face.convert("RGB").save(dest)
        node.image = bpy.data.images.load(str(dest), check_existing=True)
        nodes.active = node


def changed(number, layer):
    return number <= 4 or (5 <= number <= 11 and layer == "BOTTOM") or number == 16


def render():
    assert os.environ.get("GITHUB_ACTIONS") == "true", "Run the preview render in GitHub Actions"
    bpy.ops.wm.open_mainfile(filepath=str(ROOT / "SUB_V2.blend"), load_ui=False, use_scripts=False)
    wanted = []
    for n, layer in TAKES:
        frames = [f for f in schedule(n) if args.first <= f <= args.last]
        if args.probe:
            frames = [f for f in frames if f in (0, 72, 241, 318, 393, 468, 539, 634, 639, 662, 676, 876, 888, 928)]
        if not frames:
            continue
        scene = build(n, layer) if changed(n, layer) else bpy.data.scenes[take_name(n, layer)]
        wanted.append((n, layer, scene, frames))
    configure_textures()
    for n, layer, scene, frames in wanted:
        for obj in list(scene.objects):
            if any(f" {who} " in obj.name for who in ("ben", "mia", "kai")):
                bpy.data.objects.remove(obj, do_unlink=True)
        bpy.context.window.scene = scene
        render = scene.render
        render.engine = "BLENDER_WORKBENCH"
        render.resolution_percentage = 100
        render.resolution_x, render.resolution_y = W, H if layer == "FULL" else H // 2
        render.image_settings.file_format = "PNG"
        render.image_settings.color_mode = "RGB"
        render.image_settings.compression = 9
        render.threads_mode = "FIXED"
        render.threads = 2
        scene.view_settings.view_transform = "Standard"
        shading = scene.display.shading
        shading.color_type = "TEXTURE"
        shading.light = "STUDIO"
        shading.studio_light = "paint.sl"
        shading.studiolight_rotate_z = 0.6
        shading.show_shadows = False
        shading.show_cavity = True
        shading.cavity_type = "WORLD"
        shading.cavity_ridge_factor = 0.63
        shading.cavity_valley_factor = 0.44
        scene.display.render_aa = "FXAA"
        folder = CACHE / "review_frames" / take_name(n, layer)
        folder.mkdir(parents=True, exist_ok=True)
        for f in frames:
            start = time.monotonic()
            scene.frame_set(f)
            render.filepath = str(folder / f"{f:04}.png")
            if "FINISHED" not in bpy.ops.render.render(write_still=True):
                raise RuntimeError(f"Render failed at {n} {layer} {f}")
            print(f"FRAME {n} {layer} {f} {time.monotonic()-start:.2f}s", flush=True)


if __name__ == "__main__":
    if args.probe and os.environ.get("GITHUB_ACTIONS") != "true":
        for n, layer in TAKES:
            for frame in schedule(n):
                shot(n, layer, frame)
        assert [count_at(frame) for frame in (876, 888, 928)] == [99988, 100000, 100128]
        print("Scene data and counter validated")
    else:
        render()
