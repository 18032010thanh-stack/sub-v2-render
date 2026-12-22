"""Town Story V2 scene data. No graphics calls here. Units in studs; Y is up."""

import numpy as np, random, sys, os, json
from pathlib import Path
from math import *
from functools import lru_cache

V = lambda *x: np.array(x, float)


def unit(v):
    return v / np.linalg.norm(v)


def T(x=0, y=0, z=0):
    a = np.eye(4)
    a[:3, 3] = x, y, z
    return a


def rot(i, j, r):
    a = np.eye(4)
    a[i, i] = a[j, j] = cos(r)
    a[i, j] = -sin(r)
    a[j, i] = sin(r)
    return a


X = lambda r: rot(1, 2, r)
Y = lambda r: rot(2, 0, r)
Z = lambda r: rot(0, 1, r)


def view(cam, tgt):
    z = unit(np.array(cam) - tgt)
    x = unit(np.cross([0, 1, 0], z))
    y = np.cross(z, x)
    m = T()
    m[:3, :3] = x, y, z
    return m @ T(*-np.array(cam))


def proj(fov):
    q = 1 / tan(radians(fov) * 0.5)
    return np.array([[q * hh / W, 0, 0, 0], [0, q, 0, 0], [0, 0, -1.002, -0.12], [0, 0, -1, 0]])


W = int(os.environ.get("V2_WIDTH", 1080))
H = W * 16 // 9
hh = H
objects = {k: [] for k in ["cube", "soft", "orb", "cyl"]}
cmds = []
screen_log = []
I = T()


def add(kind, m, p, size, c, r=0, fx=0):
    a = m.copy()
    a[:3, 3] += m[:3, :3] @ p
    objects[kind].append((a, tuple(size), c, r, fx))


def box(m, p, s, c, r=0, fx=0):
    add("soft" if r else "cube", m, p, s, c, r, fx)


def orb(m, p, s, c, fx=0):
    add("orb", m, p, (s, s, s) if isinstance(s, (int, float)) else s, c, 0, fx)


def cyl(m, p, r, h, c, fx=0):
    add("cyl", m, p, (r * 2, h, r * 2), c, 0, fx)


def stick(m, p, q, r, c):
    p = np.array(p)
    q = np.array(q)
    v = q - p
    h = np.linalg.norm(v)
    v /= h
    a = T(*((p + q) / 2))
    x = unit(np.cross(v, [0, 0, 1] if abs(v[2]) < 0.95 else [1, 0, 0]))
    a[:3, :3] = np.stack((x, v, np.cross(x, v)), axis=1)
    cyl(m @ a, (0, 0, 0), r, h, c)


def sat(x):
    return max(0, min(1, x))


def ease(x):
    x = sat(x)
    return x * x * (3 - 2 * x)


def mix(a, b, u):
    return np.array(a) * (1 - u) + np.array(b) * u


navy = "202541"
cream = "fff4d9"
gold = "ffbe28"
teal = "00b8ac"
red = "ff4932"


def ring(m, p, r, h, c, n=40, th=0.03, arc=2 * pi):
    for i in range(n):
        a = arc * (i + 0.5) / n
        box(m @ T(*p) @ Y(a), (0, 0, r), (r * arc / n * 1.09, h, th), c)


def scale(x, y=None, z=None):
    return np.diag([x, y if y is not None else x, z if z is not None else x, 1.0])


def screen(m, w, h, label):
    screen_log.append((label, m, w, h))
    cmds.append(("panel", label, m, (w, h), None))


@lru_cache(None)
def rig(who):
    d = Path("assets/avatars_classic", who)
    a = json.loads((d / "avatar.json").read_text(encoding="utf8"))
    # Clear the sight line below the fringe while keeping the supplied hair and UVs.
    if who in ("jax","zoe","theo"):
        hair=a["accessories"][0]
        for v in hair["verts"]:
            x,y,z=v
            fac=smooth(0.32,0.60,-z)*(1-smooth(0.38,0.59,abs(x)))*(1-smooth(0.18,0.82,y))
            v[1]+=fac*{"jax":0.224,"zoe":0.34,"theo":0.30}[who]
    return {**a["parts"], **{"acc" + str(i): v for i, v in enumerate(a["accessories"])}}


def character(
    who,
    base,
    t,
    face="smile",
    nod=0,
    turn=0,
    tilt=0,
    arms=(None, None),
    stride=0,
    seat=False,
    lean=0,
    breath=1,
    shadow=True,
):
    # base = feet transform. A seated actor has base.y equal to the height of the bench.
    phase = t * 4 + len(who)
    bob = sin(phase) * 0.028 * breath
    m = base @ T(0, (1.49 if seat else 3) + bob, 0)
    torso = m @ T(0, -1, 0) @ X(lean) @ T(0, 1, 0)
    head = torso @ T(0, 1, 0) @ Y(turn) @ X(nod + 0.018 * breath * sin(phase - 0.32)) @ Z(tilt) @ T(0, 0.5, 0)
    mat = {"Torso": torso, "Head": head}
    if shadow:
        cyl(base, (0, 0.012, 0), 0.93, 0.013, "939095" if not seat else "705248", 2)
    for idx, (s, name) in enumerate([(-1, "Right"), (1, "Left")]):
        legrot = -pi * 0.5 if seat else -s * stride
        mat[name + " Leg"] = m @ T(0.5 * s, -1, 0) @ X(legrot) @ T(0, -1, 0)
        point = arms[idx]
        if point is None:
            ar = (
                torso
                @ T(1.5 * s, 0.54, 0)
                @ X(s * stride * 0.89 - 0.035 * sin(phase))
                @ Z(0.042 * s)
                @ T(0, -0.54, 0)
            )
        else:
            # Rigid R6 arm pointed at the target, using its actual shoulder pivot.
            start = V(1.49 * s, 3.55 if not seat else 2.04, 0) + [0, bob, 0]
            end = np.array(point)
            up = unit(start - end)
            ref = V(1, 0, 0) if abs(up[0]) < 0.95 else V(0, 0, 1)
            forward = unit(np.cross(ref, up))
            right = unit(np.cross(up, forward))
            ar = T(*start)
            ar[:3, :3] = np.stack([right, up, forward], axis=1)
            ar = base @ ar @ T(0, -0.55, 0)
        mat[name + " Arm"] = ar

    for k in rig(who):
        cmds.append(("cast", (who, k), mat.get(k, head), (), face if k == "Head" else ""))
    return mat


sys.path.insert(0, str(Path("engine").resolve()))
from anim import Actor


@lru_cache(None)
def response(group):
    a = Actor("motion")
    ch = group + "." + ("nod" if group == "head" else "swing" if group == "rarm" else "pitch")
    a.key(0, {ch: 0})
    a.key(0.068, {ch: 1}, "linear")
    a.prepare(1)
    return a, ch


def pop(t, at, group="torso"):
    if t < at:
        return 0.0
    if t - at >= 0.65:
        return 1.0
    a, c = response(group)
    return a.sample(t - at)[c]


def smooth(a, b, t):
    return ease((t - a) / (b - a))


def point(m, x=0, y=0, z=0):
    return (m @ V(x, y, z, 1))[:3]


def pixel(p):
    a = VP @ V(*p, 1)
    return (a[:2] / a[3] * [0.5, -0.5] + 0.5) * [W, hh]


def draw(eye, look, fov=48, evening=0, half=False):
    global VP, hh
    hh = H // 2 if half else H
    camera = np.linalg.inv(view(eye, look))
    VP = proj(fov) @ view(eye, look)
    items = []
    for k, v in objects.items():
        for m, size, color, r, fx in v:
            items.append((k, (color, fx, round(r, 5)), m, size, None))
        v.clear()
    items += cmds
    cmds.clear()
    screens = screen_log.copy()
    screen_log.clear()
    return camera, fov, evening, items, screens
