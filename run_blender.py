"""Blender 4.3+. Default action CHECK is data-only. No auto-executing code in the blend."""

import os, sys, argparse, subprocess, shutil, runpy, time, traceback
from pathlib import Path

ROOT = Path(__file__).resolve().parent
os.chdir(ROOT)
sys.path[:0] = [str(ROOT), str(ROOT / "vendor")]
ap = argparse.ArgumentParser()
ap.add_argument(
    "mode", choices=["check", "build", "prepare", "final", "frames", "assemble"], default="check", nargs="?"
)
ap.add_argument("--project", type=Path, default=ROOT / "SUB_V2.blend")
ap.add_argument("--device", choices=["CPU", "AUTO"], default="CPU")
ap.add_argument("--width", type=int, choices=[540, 720, 1080], default=1080)
ap.add_argument("--samples", type=int, default=32)
ap.add_argument("--from-frame", type=int, default=0)
ap.add_argument("--to-frame", type=int, default=1003)
ap.add_argument("--fresh", action="store_true")
args = ap.parse_args(sys.argv[sys.argv.index("--") + 1 :] if "--" in sys.argv else [])
os.environ["V2_WIDTH"] = str(args.width)
os.environ["V2_SAMPLES"] = str(args.samples)
from blender_scene import *


def dependencies():
    required = []
    try:
        import PIL.Image
    except ImportError:
        required += ["Pillow>=10,<13"]
    if not shutil.which("ffmpeg") and not os.environ.get("V2_FFMPEG"):
        try:
            import imageio_ffmpeg
        except ImportError:
            required += ["imageio-ffmpeg>=0.5,<1"]
    if required:
        from importlib import invalidate_caches

        py = sys.executable
        if "blender" in Path(py).name.lower():
            raise RuntimeError(
                "Install Pillow and imageio-ffmpeg in the vendor directory using the bundled Python. See README_VI.txt."
            )
        if subprocess.call([py, "-m", "pip", "--version"]):
            subprocess.check_call([py, "-m", "ensurepip", "--user"])
        subprocess.check_call(
            [py, "-m", "pip", "install", "--only-binary=:all:", "--target", str(ROOT / "vendor"), *required]
        )
        invalidate_caches()
    from finish import ffmpeg

    assert Path(ffmpeg()).is_file()


def device():
    if args.device == "CPU":
        return "CPU"
    try:
        prefs = bpy.context.preferences.addons["cycles"].preferences
        for gpu in ["OPTIX", "CUDA", "METAL", "HIP", "ONEAPI"]:
            try:
                prefs.compute_device_type = gpu
                prefs.get_devices()
                if any(d.type == gpu for d in prefs.devices):
                    for d in prefs.devices:
                        d.use = d.type == gpu
                    print("Cycles", gpu, flush=True)
                    return "GPU"
            except Exception:
                continue
    except Exception as exc:
        print("CPU fallback", exc)
    return "CPU"


def activate(s, f):
    bpy.context.window.scene = s
    # Trigger first depsgraph evaluation before sampling the actual frame.
    s.frame_set(f + 1)
    s.view_layers[0].update()
    s.frame_set(f)
    s.view_layers[0].update()


def save(path):
    bpy.context.preferences.filepaths.save_version = 0
    try:
        bpy.context.preferences.filepaths.file_preview_type = "NONE"
    except Exception:
        pass
    bpy.ops.wm.save_as_mainfile(filepath=str(path), compress=True, relative_remap=True)


def build_source():
    all_scenes()
    for p in sorted(ROOT.glob("*.py")):
        data = bpy.data.texts.new(p.name)
        data.write(p.read_text(encoding="utf-8"))
        data.cursor_set(0)
        data.use_module = False
        data.use_fake_user = True
    data = bpy.data.texts.new("V2 - LOCKED.txt")
    data.write((ROOT / "reference/EVERY-RULES-02.txt").read_text(encoding="utf8"))
    data.use_fake_user = True
    for im in bpy.data.images:
        if im.source == "FILE" and im.filepath:
            im.pack()
    for n, l in TAKES:
        sc = bpy.data.scenes[take_name(n, l)]
        activate(sc, sc.frame_start)
        sc.render.filepath = "//build/raw/" + sc.name + "/"
    activate(bpy.data.scenes[take_name(1, "FULL")], 0)
    area = max(bpy.context.screen.areas, key=lambda a: a.width * a.height)
    area.type = "TEXT_EDITOR"
    area.spaces.active.text = bpy.data.texts["START_HERE.py"]
    area.spaces.active.show_line_numbers = True
    area.spaces.active.show_word_wrap = True
    save(args.project)


def load_source():
    if not args.project.is_file():
        raise FileNotFoundError(str(args.project))
    bpy.ops.wm.open_mainfile(filepath=str(args.project.resolve()), load_ui=False, use_scripts=False)
    os.chdir(ROOT)
    for n, l in TAKES:
        s = bpy.data.scenes[take_name(n, l)]
        assert s.frame_start == CUTS[n - 1] and s.frame_end == CUTS[n] - 1 and s.camera
        s.render.resolution_x = W
        s.render.resolution_y = H if l == "FULL" else H // 2
        s.render.resolution_percentage = 100
        s.render.fps = 30
        s.render.fps_base = 1
        s.cycles.samples = args.samples
        import _cycles
        s.cycles.use_denoising = bool(getattr(_cycles, "with_openimagedenoise", True))


def png(s, path):
    path.parent.mkdir(exist_ok=True, parents=True)
    tmp = path.with_name(path.stem + ".pending.png")
    s.render.filepath = str(tmp)
    if "FINISHED" not in bpy.ops.render.render(write_still=True, scene=s.name):
        raise RuntimeError("Render cancelled: " + s.name)
    if not tmp.is_file():
        raise FileNotFoundError(tmp)
    os.replace(tmp, path)


def prepare():
    from graphics import prepare as make_displays

    # Derive thumbnails from the current cast.
    snap = CACHE / "snap"
    snap.mkdir(exist_ok=True, parents=True)
    captures = {
        "jax": (4, "FULL", 150),
        "zoe": (2, "FULL", 73),
        "theo": (2, "FULL", 73),
        "shot": (6, "BOTTOM", 327),
        "cookie": (7, "BOTTOM", 348),
        "pancake": (10, "BOTTOM", 626),
        "park": (7, "TOP", 390),
        "game": (5, "TOP", 214),
        "vlog": (10, "TOP", 581),
    }
    for j, f in enumerate([209, 324, 350, 472, 534, 606], 5):
        captures["rec" + str(j)] = (j, "BOTTOM", f)
    for key, (n, l, f) in captures.items():
        dest = snap / (key + ".png")
        if dest.is_file() and not args.fresh:
            continue
        s = bpy.data.scenes[take_name(n, l)]
        activate(s, f)
        oldcam = s.camera
        oldres = (s.render.resolution_x, s.render.resolution_y, s.cycles.samples, s.render.filepath)
        s.cycles.samples = min(6, args.samples)
        s.render.resolution_x = 540
        s.render.resolution_y = 480
        if key in ("jax", "zoe", "theo"):
            s.render.resolution_y = 540
            actor = next(
                o
                for o in s.objects
                if o.type == "MESH"
                and o.data.name.startswith(key + " Head")
                and not o.evaluated_get(s.view_layers[0].depsgraph).hide_render
            )
            target = actor.evaluated_get(s.view_layers[0].depsgraph).matrix_world.translation.copy()
            target.z += 0.116
            cd = bpy.data.cameras.new("ID camera")
            cc = add_obj(s, "ID camera", cd)
            s.camera = cc
            cc.location = target + Vector((0, -2.07, -0.035))
            cc.rotation_quaternion = (target - cc.location).to_track_quat("-Z", "Y")
            cd.sensor_fit = "VERTICAL"
            cd.lens = 25
            cd.clip_start = 1.1
            cd.sensor_height = 27
        png(s, dest)
        if s.camera != oldcam:
            s.camera = oldcam
            bpy.data.objects.remove(cc, do_unlink=True)
            bpy.data.cameras.remove(cd)
        s.render.resolution_x, s.render.resolution_y, s.cycles.samples, s.render.filepath = oldres
        s.frame_set(s.frame_start)
    make_displays([m.name[8:] for m in bpy.data.materials if m.name.startswith("DISPLAY ")])
    attach_screens()
    for im in bpy.data.images:
        if im.source == "FILE" and im.filepath and not im.packed_file:
            im.pack()
    for n, l in TAKES:
        s = bpy.data.scenes[take_name(n, l)]
        s.frame_set(s.frame_start)
        s.render.filepath = "//raw/" + s.name + "/"
    activate(bpy.data.scenes[take_name(1, "FULL")], 0)
    if not any(a.type == "TEXT_EDITOR" for a in bpy.context.screen.areas):
        area = max(bpy.context.screen.areas, key=lambda a: a.width * a.height)
        area.type = "TEXT_EDITOR"
        area.spaces.active.text = bpy.data.texts["START_HERE.py"]
    save(CACHE / "READY.blend")


def render_frames():
    from finish import filename

    for n, l in TAKES:
        s = bpy.data.scenes[take_name(n, l)]
        todo = [
            f
            for f in schedule(n)
            if args.from_frame <= f <= args.to_frame and (args.fresh or not filename(n, l, f).exists())
        ]
        if not todo:
            continue
        activate(s, todo[0])
        s.render.use_persistent_data = True
        print("TAKE", s.name, len(todo), flush=True)
        for f in todo:
            s.frame_set(f)
            png(s, filename(n, l, f))
        s.render.use_persistent_data = False


def audit():
    from inspect_plan import check

    check()
    assert len(bpy.data.scenes) == len(TAKES)
    for img in bpy.data.images:
        if img.source == "FILE" and img.filepath:
            assert img.packed_file or Path(bpy.path.abspath(img.filepath)).is_file(), img.name
    for n, l in TAKES:
        s = bpy.data.scenes[take_name(n, l)]
        activate(s, s.frame_start)
        goal = shot(n, l, s.frame_start)
        expected = (A @ Matrix(goal[0].tolist())).translation
        assert (s.camera.matrix_world.translation - expected).length < 0.001, (
            s.name,
            s.camera.matrix_world.translation,
            expected,
        )
        assert len(s.objects) > 40
    labels = {m.name[8:] for m in bpy.data.materials if m.name.startswith("DISPLAY ")}
    assert {
        "jax",
        "jax2",
        "zoe",
        "zoe2",
        "theo",
        "theo2",
        "ring0",
        "ring50",
        "ring84",
        "ring99",
        "time186",
        "try",
        "upload",
        "uploaded",
        "vlog",
        "off",
    }.issubset(labels)
    assert {"rec" + str(i) for i in range(5, 11)}.issubset(labels)
    assert len(list((ROOT / "reference/phones").glob("*.png"))) == 13
    print("DATA CHECK OK | 18 cuts / 25 scenes / 1004 output frames. No rendering.", flush=True)


def execute():
    if args.mode == "build":
        build_source()
        return
    if args.mode != "assemble":
        load_source()
    if args.mode == "check":
        audit()
        return
    dependencies()
    CACHE.mkdir(exist_ok=True)
    if args.mode != "assemble":
        dev = device()
        for sc in bpy.data.scenes:
            sc.cycles.device = dev
        if args.mode == "prepare" or any(m.node_tree.nodes["SCREEN"].image is None for m in bpy.data.materials if m.name.startswith("DISPLAY ")):
            prepare()
        if args.mode == "prepare":
            return
        render_frames()
    if args.mode in ("assemble", "final"):
        runpy.run_path(str(ROOT / "score.py"))
        from finish import assemble

        assemble()


if __name__ == "__main__":
    execute()
    print("DONE", args.mode, flush=True)
