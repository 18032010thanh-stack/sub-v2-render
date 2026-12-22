"""Locked edit: cut boundaries use zero-based 30 fps source frame numbers."""

from sets import *

CUTS = (0, 51, 86, 132, 194, 269, 343, 418, 492, 567, 642, 705, 745, 802, 834, 876, 929, 961, 1004)
TITLES = (
    "Zero",
    "Show_off",
    "Comparison",
    "Decision",
    "Lemon",
    "Ping_pong",
    "Magic",
    "Stack",
    "Flip_47",
    "Pancake",
    "Upload",
    "Small_gains",
    "Hidden",
    "Loading",
    "Support",
    "One_million",
    "Shock",
    "Run",
)
TAKES = [(n, l) for n in range(1, 19) for l in (("TOP", "BOTTOM") if 5 <= n <= 11 else ("FULL",))]


def take_name(n, l):
    return f"{n:02}_{TITLES[n-1]}_{l}"


def schedule(n):
    return range(CUTS[n - 1], CUTS[n])


def frames(t, *pairs):
    if t <= pairs[0][0]:
        return np.asarray(pairs[0][1], float)
    for (a, p), (b, q) in zip(pairs, pairs[1:]):
        if t <= b:
            return mix(p, q, smooth(a, b, t))
    return np.asarray(pairs[-1][1], float)


def hallway_extras(t, far=False):
    for i, name in enumerate(["ben", "mia", "kai"]):
        s = 1 if i % 2 else -1
        character(
            name,
            T(s * (4.07 + 0.21 * i), 0.048 * abs(sin(11 * t + i)), -12 - i * 3 - (4 if far else 0) + t * 0.94)
            @ Y(-s * 0.55),
            t + i,
            turn=0.12 * sin(t * 4),
            stride=0.46 * sin(11 * t + i),
        )


def up_phone(who, m, t, label, side, amount=1, face="grin", shout=False, fall=None, stride=0, nod=0):
    x = side * (0.84 if not shout else 0.86)
    y = 2.08 + 1.34 * amount + 0.055 * sin(6 * t)
    arms = [None, None]
    arms[0 if side < 0 else 1] = (1.12 * side, y - 0.28, 1.49)
    if shout:
        arms[1 if side < 0 else 0] = (-0.86 * side, 2.87 + 0.14 * sin(t * 10), 1.11)
    if fall is not None:
        arms = [(-0.71, 2.83, 1.14), (0.71, 2.83, 1.14)]
    character(who, m, t, face, turn=-side * 0.079, nod=nod, tilt=0.047 * sin(6 * t), arms=arms, stride=stride)
    p = m @ T(x, y, 1.64) @ Z(0.038 * sin(5 * t)) @ Y(-side * 0.08)
    if fall is not None:
        a = sat(fall / 0.48)
        h = 3.42 - 3.26 * a * a + 0.173 * max(0, sin((fall - 0.48) * 27)) * exp(-max(0, fall - 0.48) * 11)
        p = (
            m
            @ T(x + side * 0.47 * a, h, 1.64 + 1.13 * a)
            @ Y(0.64 * a * side)
            @ X(-1.57 * a)
            @ Z(-0.35 * a * side)
        )
    phone(p, label, 1.36 if shout or fall is not None or face=="shock" else 1.14)


def pair(t, late=False, shock=False):
    for i, (who, side) in enumerate([("zoe", -1), ("theo", 1)]):
        u = t - 0.076 * i
        m = T(side * 1.986, 0.06 * abs(sin(t * 11)) if late else 0, (t - 0.26) * 1.08 if late else 0)
        if shock:
            m = T(side * 1.988, 0.092 * sin(sat(u / 0.37) * pi), -0.22 * pop(u, 0.16))
        up_phone(
            who,
            m,
            t,
            (["zoe2", "theo2"] if late or shock else ["zoe", "theo"])[i],
            side,
            1 if shock else 0.31 + 0.69 * pop(u, -0.037, "rarm"),
            ("shock" if u > 0.142 else "grin") if shock else "grin",
            not shock,
            max(0, u - 0.19) if shock and u > 0.19 else None,
            0.36 * sin(t * 11) if late else 0,
        )


def hero_show(m, t, label, y=2.8, face="sad", nod=0.1, turn=0, stride=0):
    character(
        "jax",
        m,
        t,
        face,
        nod,
        turn,
        0.024 * sin(t * 6),
        [(-0.74, y - 0.42, 1.38), (0.74, y - 0.42, 1.38)],
        stride,
    )
    phone(m @ T(0, y, 1.73) @ X(-0.03) @ Z(0.014 * sin(t * 5)), label, 1.35)


def hidden(t, label, close):
    m = T(-1.91, 0, 0) @ Y(pi)
    character("jax", m, t, arms=[(-2.37, 2.94, -1.09), None], turn=0.1)
    phone(T(0.01, 1.824, 1.46), label, 1.31)
    for i, (who, s) in enumerate([("zoe", -1), ("theo", 1)]):
        z = -6.96 + 3.42 * smooth(0.042, 1.45, t)
        up_phone(
            who,
            T(1.51 + s * 1.98, 0.05 * abs(sin(t * 11)), z),
            t,
            ["zoe2", "theo2"][i],
            1,
            0.14 + 0.86 * pop(t, 0.386 + 0.14 * i),
            "grin",
            True,
            stride=0.49 * sin(t * 11) * (1 - smooth(1.18, 1.46, t)),
        )
    # The foreground hand sits at the upper-right corner, clear of the ring.


def full(n, f, t, u):
    hallway()
    if n in (1, 2, 3, 4, 12, 18):
        hallway_extras(t)
    if n == 1:
        k = 1 - (1 - sat(t / 0.623)) ** 2
        m = T(
            0.27 * (1 - k),
            (0.2 * abs(sin(t * 10)) - 0.17 * sin(sat(t / 0.51) * pi)) * (1 - k),
            -2.76 * (1 - k),
        )
        y = 1.95 + 0.401 * pop(t, 0, "rarm")
        hero_show(
            m,
            t,
            "jax",
            y,
            "sad",
            0.07 + 0.18 * smooth(0.51, 0.97, t) - 0.206 * smooth(1.1, 1.41, t),
            0.54 * pop(t, 1.26, "head"),
            0.47 * sin(10 * t) * (1 - k),
        )
        return draw((0.19 - 0.26 * u, 3.45, 7.83 - 0.31 * sin(pi * u)), (0, 3.02 + 0.38 * u, 0.24), 49)
    if n in (2, 12, 17):
        pair(t, n == 12, n == 17)
        zoom = (1.55 if n != 17 else 0.84) * (1 - exp(-t * 4.6))
        return draw(
            (0.28 * sin(t * 2), 3.37, 18.28 - zoom + (t * 0.84 if n == 12 else 0)),
            (0, 3.01 + 0.15 * u, 0),
            49,
        )
    if n == 3:
        hero_show(
            T(-3.89, 0.01, 0.48),
            t,
            "jax",
            2.74 - 0.33 * pop(t, 0.51),
            "sad",
            0.13 + 0.22 * pop(t, 0.41),
            0.21 * (1 - u),
        )
        up_phone("zoe", T(0.08, 0, 0) @ Y(-0.14), t, "zoe", 1, 0.7 + 0.23 * sin(3 * t), "happy", True)
        up_phone("theo", T(4.02, 0, -0.66), t, "theo", 1, 1, "grin")
        return draw((1.47 - u, 4.87, 24.59 - u * 0.94), (0, 2.89, 0), 49)
    if n == 4:
        for i, (who, s) in enumerate([("zoe", -1), ("theo", 1)]):
            character(
                who,
                T(s * 2.36, 0.05 * abs(sin(t * 11 + i)), -3.6 - t * 1.33) @ Y(s * pi),
                t,
                stride=0.42 * sin(t * 11 + i),
            )
        a = smooth(0, 0.46, t)
        q = pop(t, 1.21, "rarm")
        character(
            "jax",
            I,
            t,
            "sad" if t < 0.49 else "smile" if t < 1.04 else "angry",
            0.28 * (1 - pop(t, 0.5, "head")) - 0.11 * q,
            0.104 * (1 - u),
            0,
            [(-0.75 + 0.29 * q, 2.45 + 1.02 * q, 1.19), (0.84 + 0.81 * a, 2.55 - 0.62 * a, 1.12 - 0.84 * a)],
        )
        phone(T(0.93 * a, 2.79 - 1.64 * a, 1.69 - 0.96 * a) @ Y(a * 1.53), "jax", 1.12)
        return draw((-0.71 + 0.91 * u, 3.15, 8.61 - 2.43 * u), (0, 3.61 + 0.23 * u, 0), 51)
    if n in (13, 14, 15):
        x = (f - 745) / 30
        p = smooth(802, 810, f)
        val = [0, 5, 13, 21, 29, 36, 43, 50, 56, 61, 67, 71, 76, 80, 84, 87, 90, 92, 94, 96, 97, 98, 98, 99][
            max(0, min(f - 810, 23))
        ]
        hidden(x, "ring" + str(val), p)
        eye = mix(
            (0.25 - 0.18 * min(1, x / 1.9), 4.04, 16.6 - min(x, 1.9)),
            (0.02 + 0.039 * sin(t * 2), 1.836, 5.51 - 0.126 * smooth(810, 875, f)),
            p,
        )
        look = mix((0.94, 3.13, -1), (0.01, 1.824, 1.46), p)
        return draw(eye, look, 48)
    if n == 16:
        k = 1 - (1 - sat(t / 0.242)) ** 3
        y = 3.33 + 0.24 * pop(t, 0.01)
        character("jax", T(1.03, 0, -0.05), t, "grin", -0.03, -0.22, 0, [(-0.99, y - 0.75, 1.54), None])
        phone(T(-0.329, y, 1.78) @ Y(0.572 * (1 - k)) @ Z(-0.137 * (1 - k)), "jax2", 1.52)
        return draw((-0.41 + 0.414 * k, 3.87, 8.26 - 1.13 * k - 0.13 * u), (-0.15, 3.565, 1.5), 49)
    for i, (who, s) in enumerate([("zoe", -1), ("theo", 1)]):
        p = t * 21 + i * pi
        v = 0.59 * sin(p)
        character(
            who,
            T(s * (1.916 + 2.48 * u), 0.134 * abs(sin(p)), 7.41 * u),
            t,
            "shock",
            0.056 * sin(p),
            0.145 * s,
            0.068 * sin(p),
            [(-1.62, 4.28 + v, 1.01), (1.62, 4.28 - v, 1.01)],
            0.72 * sin(p),
            lean=0.11,
        )
    hero_show(T(0, 0, -5.52), t, "jax2", 2.68, "smile", 0)
    return draw((0, 5.83, 16.05 + u * 1.27), (0, 2.487, -1), 47)


def top(n, f, t, u):
    if n in (5, 6, 10, 11):
        bedroom()
    if n == 5:
        duvet(0)
        for i, (who, s) in enumerate([("zoe", -1), ("theo", 1)]):
            k = pop(t, 1.297) if i else 0
            x = 1.975 * s
            y = 1.7 - 0.51 * smooth(1.266, 1.55, t) if i else 1.7
            standing = i and t >= 1.37
            if standing:
                y = 0.15 * abs(sin(11 * t))
            m = T(x, y, 0.53 + 1.31 * smooth(1.20, 1.41, t) if i else 0.45)
            palms = 1.07 + 0.086 * sin(t * 19 + i) + (3.46 * k if i else -0.345 * pop(t, 1.29))
            if standing:
                palms += 0.797
            p = 0.46 + 0.08 * sin(16 * t)
            character(
                who,
                m,
                t,
                ("grin" if i else "worried") if t > 1.25 else "neutral",
                0.19 - 0.32 * k + (0.27 * pop(t, 1.31) if not i else 0),
                0,
                0.043 * sin(t * 10),
                [(-1.01, palms, 1.27), (1.01, palms, 1.27)],
                seat=not standing,
                shadow=False,
            )
            controller(m @ T(0, palms + 0.04, 1.556 - 0.98 * k) @ Z(0.081 * sin(15 * t)))
        return draw((0.35 - 0.5 * u, 4.38, 10.42 - 0.48 * u), (0, 3.27, 0.4), 46, 0.25, True)
    if n == 6:
        # Sleep on the left pillow, legs extending to the right.
        duvet()
        character(
            "zoe",
            T(1.14, 2.64, -0.595) @ X(-pi / 2) @ Z(pi / 2) @ Y(-0.06),
            t,
            "sleep",
            turn=-0.92,
            arms=[
                (-1.48, 2.22 - 0.57 * (pop(t, 1.76, "rarm") - pop(t, 2.051, "rarm")), 0.20 + 0.67 * (pop(t, 1.76, "rarm") - pop(t, 2.051, "rarm"))),
                (1.57, 2.31, 0.29),
            ],
            shadow=False,
        )
        character("theo", T(2.08, 0, 1.26) @ Y(-0.3), t, "sleep", nod=0.35, seat=True, shadow=False)
        alarm = T(-0.64, 2.493, 1.26) @ Z(0.205 * sin(41 * t) * (1 - smooth(1.78, 2.04, t)))
        cyl(alarm @ X(pi / 2), (0, 0, 0), 0.73, 0.3, red)
        cyl(alarm @ X(pi / 2), (0, 0.17, 0), 0.61, 0.039, white)
        for s in (-1, 1):
            orb(alarm, (s * 0.464, 0.63, 0.02), (0.48, 0.37, 0.366), red)
            stick(alarm, (s * 0.29, -0.56, 0), (s * 0.48, -0.837, 0.08), 0.066, ink)
        for a, d in [(1.134, 0.37), (0.643 - t * 3.1, 0.49)]:
            box(alarm @ Z(a), (0, d * 0.5, 0.215), (0.058, d, 0.031), ink)
        return draw((-0.6 + 0.54 * u, 6.55, 9.61 - 0.6 * u), (-0.51, 2.683, 0.01), 45, 0.369, True)
    if n == 7:
        park(True)
        k = pop(t, 1.43)
        for i, (who, s) in enumerate([("zoe", -1), ("theo", 1)]):
            m = T(1.941 * s, 1.71 + 0.041 * k * sin(t * 15), 0.15) @ Y(-s * 0.216)
            a = [(-1.51, 0.925, 1.15), (1.51, 0.925, 1.15)]
            if i:
                a[0] = (-1.535, 2.453, 1.27)
            mat = character(
                who,
                m,
                t,
                "grin" if t > 1.391 else "smile",
                0.236 - 0.459 * k,
                -s * 0.307,
                0.05 * sin(14 * t) * k,
                a,
                seat=True,
                lean=-0.113 * k,
                shadow=False,
            )
            for j, (part, side) in enumerate([("Right Leg", -1), ("Left Leg", 1)]):
                # leg pose updated in the shot data
                for b in range(len(cmds) - 1, -1, -1):
                    if cmds[b][1] == (who, part):
                        kind, key, mm, sz, fa = cmds[b]
                        cmds[b] = (
                            kind,
                            key,
                            mm @ T(0, 1, 0) @ X(0.18 * sin(t * 9 + j * 3 + i)) @ T(0, -1, 0),
                            sz,
                            fa,
                        )
                        break
        phone(T(0.08, 4.074, 1.73) @ Y(pi) @ X(0.123), None, 0.668)
        return draw((0.759 - 1.52 * u, 4.16, 10.72 - 0.51 * u), (0, 3.469, 0), 43, 0, True)
    if n == 8:
        plaza()
        character("zoe", T(-1.934, 0, 0), t, "grin", turn=0.23, arms=[None, (1.46, 3.995, 1.29)])
        up_phone("theo", T(1.983, 0, 0), t, "theo", 1, 0.53 + 0.62 * pop(t, 0.554, "rarm"), "grin")
        for i, w in enumerate(["ben", "mia", "kai"]):
            x = [-3.14, 0.03, 3.39][i]
            character(
                w,
                T(x, 0.27 * max(0, sin(t * 7 + i)), 2.344) @ Y(pi + x * 0.141) @ scale(0.56),
                t,
                "happy",
                nod=-0.287,
                arms=[(-2, 4.5 + 0.7 * sin(t * 7), 0.7), None],
            )
        return draw((-0.53 + 0.914 * u, 4.296, 12.39 - 0.39 * u), (0, 3.055, 0), 42, 0, True)
    if n == 9:
        park(False)
        a = 0.267 * cos(2 * pi * u)
        axle = T(0, 1.68, 0) @ Z(a)
        B(0, 0.71, 0, 1.27, 1.423, 1.66, blue, 0.12)
        cyl(T(0, 1.6, 0) @ X(pi / 2), (0, 0, 0), 0.44, 1.94, blue)
        box(axle, (0, 0, 0), (9.27, 0.265, 1.42), red, 0.083)
        for who, s in [("zoe", -1), ("theo", 1)]:
            base = axle @ T(3.289 * s, 0.171, 0) @ Z(-a * 0.75) @ Y(-s * 1.285)
            character(
                who,
                base,
                t,
                "happy",
                0.15,
                turn=s * 0.26,
                arms=[(-1, 1.14, 1.21), (1, 1.14, 1.21)],
                seat=True,
                shadow=False,
            )
            box(axle, (1.856 * s, 0.58, 0), (0.116, 1.24, 0.115), gold)
            box(axle, (s * 1.856, 1.151, 0), (0.214, 0.196, 2.357), gold)
        return draw((-0.79 + 1.53 * u, 3.798, 13.58 - 0.27 * u), (0, 2.998, 0), 43.9, 0, True)
    character(
        "zoe",
        T(-4.14 if n==11 else -3.54, 0, 1.16) @ Y(0.43),
        t,
        "sleep" if n == 11 else "smile",
        nod=0.187,
        seat=True,
        shadow=False,
    )
    if n == 10:
        duvet(0)
        k = pop(t, 0.921, "head")
        a = smooth(1.805, 2.349, t)
        hand = frames(
            t,
            (0, [2.06, 4.13, 0.51]),
            (0.2, [2.25, 4.67, 0.491]),
            (0.44, [1.31, 4.82, 0.73]),
            (0.68, [2.11, 4.32, 0.66]),
            (1, [1.21, 4.18, 0.93]),
            (1.5, [1.21, 4.18, 0.93]),
            (1.76, [1.929, 3.607, 1.149]),
            (2, [1.53, 2.06, 0.022]),
        )
        character(
            "theo",
            T(0.176, 0, 1.743) @ Y(0.398 + a * 2.66),
            t,
            "Yawn" if 0.93 < t < 1.638 else "neutral",
            -0.212 * k * (1 - a),
            arms=[(-0.51, 4.31, 0.958) if 0.96 < t < 1.5 else None, hand],
        )
        camera(2.514, 3.849, 2.636, "vlog" if t < 1.76 else "off", -0.482, 1.042)
        B(2.514, 1.245, 2.636, 0.129, 2.49, 0.126, ink)
        return draw((1.064 - 0.691 * u, 4.56, 11.8 - 0.694 * u), (0.419, 3.158, 1.16), 43, 0.289, True)
    k = smooth(0.118, 0.958, t)
    h = 2.644 * k + 1.396 * sin(pi * k)
    character(
        "theo",
        T(0.176 + 0.986 * k, h, 1.743 - 2.38 * k) @ X(-k * pi / 2) @ Z(k * pi / 2) @ Y(3.057 + 3.14 * k),
        t,
        "sleep" if k > 0.88 else "Yawn",
        turn=-0.96*k,
        arms=[(-1.5, 2.35, 0.31), (1.56, 2.51, 0.15)],
        shadow=False,
    )
    duvet(smooth(0.82, 1.267, t))
    return draw((0.524 - 0.56 * u, 6.74, 9.87 - 0.33 * u), (-0.44, 2.659, 0.31), 46, 0.376, True)


def cup(m, col=red, sz=1):
    m = m @ scale(sz)
    cyl(m, (0, 0.413, 0), 0.365, 0.827, col)
    cyl(m, (0, 0.825, 0), 0.404, 0.069, white)
    cyl(m, (0, 0.863, 0), 0.334, 0.017, "702333")
    for y in (0.08, 0.155, 0.23):
        cyl(m, (0, y, 0), 0.378, 0.037, col)


def cookie(m):
    cyl(m, (0, 0, 0), 0.434, 0.122, "efab51")
    for j in range(8):
        a = j * 2.4
        r = 0.112 + 0.029 * j
        orb(m, (r * sin(a), 0.063, r * cos(a)), 0.098, "673229")


def lemon(m):
    cyl(m @ X(pi / 2), (0, 0, 0), 0.461, 0.26, "ffd114")
    cyl(m @ X(pi / 2), (0, 0.139, 0), 0.403, 0.042, white)
    cyl(m @ X(pi / 2), (0, 0.168, 0), 0.365, 0.022, "ffdf23")
    for i in range(4):
        box(m @ Z(i * pi / 4), (0, 0, 0.185), (0.716, 0.029, 0.015), cream)
    orb(m, (0.387, 0.31, 0), (0.423, 0.18, 0.14), "75bf36")


def bottle(m):
    cyl(m, (0, 0.607, 0), 0.341, 1.214, "8ad9fc")
    orb(m, (0, 1.16, 0), (0.671, 0.477, 0.671), "a6e6ff")
    cyl(m, (0, 0.542, 0), 0.346, 0.415, "117fd7")
    for v in (0.336, 0.729):
        cyl(m, (0, v, 0), 0.349, 0.058, cream)
    cyl(m, (0, 1.41, 0), 0.187, 0.211, "e4f5ff")
    cyl(m, (0, 1.57, 0), 0.205, 0.176, "226dd4")


def sign(m, w, h, label):
    box(m, (0, 0, 0), (w + 0.153, h + 0.16, 0.138), ink, 0.067)
    screen(m @ T(0, 0, 0.073), w, h, label)
    box(m, (0, -h * 0.61, -0.18), (0.222, h * 0.341, 0.24), ink, 0.048)


def bottom(n, f, t, u):
    if n == 11:
        studio("home")
        # reverse over-shoulder camera: front of laptop faces lens, actor looks at it
        B(-0.65, 3.996, 1.357, 4.67, 2.734, 0.193, ink, 0.09)
        screen(T(-0.65, 3.996, 1.462), 4.48, 2.512, "uploaded" if f >= 663 else "upload")
        B(-0.65, 2.634, 2.193, 4.719, 0.135, 1.824, "c5c9d8", 0.05)
        B(-0.65, 2.71, 2.148, 3.96, 0.045, 1.08, "263046")
        for j in range(4):
            B(-0.65, 2.737, 1.79 + j * 0.24, 3.83, 0.016, 0.027, "98a1b6")
        k = smooth(0.998, 1.547, t)
        character(
            "jax",
            T(2.334, 0, 3.993) @ Y(-2.592 * (1 - k)),
            t,
            "smile" if k > 0.47 else "neutral",
            nod=0.169 * (1 - k),
            arms=[None, (1.57, 2.799 + sin(t * 8) * 0.181, 1.59)] if t < 0.946 else (None, None),
        )
        return draw((-0.513 + 0.451 * u, 5.145, 11.36 + 0.504 * u), (0.251, 3.78, 1.22), 41, 0.13, True)
    studio({7: "magic", 8: "speed"}.get(n, "kitchen"))
    cam = (0.672 - 1.01 * u, 4.45, 9.689 - 0.295 * u)
    aim = (0, 3.608, 0.65)
    angle = 41
    a = [None, None]
    face = "neutral"
    nod = 0.094
    turn = 0
    tilt = 0
    dx = 0
    lean = 0
    if n == 5:
        q = smooth(0.268, 0.701, t)
        r = pop(t, 0.846, "head")
        p = mix((-0.931, 3.436, 1.51), (-0.124, 4.242, 0.866), q - 0.76 * smooth(1.019, 1.64, t))
        lemon(T(*p) @ Z(-0.38 + q * 0.398))
        face = "smug" if t < 0.557 else "talk" if t < 0.81 else "cry"
        nod = 0.096 - 0.39 * r + 0.26 * pop(t, 1.485)
        tilt = 0.187 * r * sin(t * 14)
        h = smooth(1.307, 2.17, t)
        mug = mix((1.936, 2.55, 1.52), (0.59, 3.668, 0.87), h)
        cup(T(*mug) @ Z(0.55 * h), "34bfdf")
        a = [p + [-0.349, -0.142, -0.231], mug + [0.238, 0.34, -0.23]]
        for j in range(3):
            orb(I, (-1.74 - 0.55 * j, 2.9, 2.11 - 0.405 * j), (0.74, 0.688, 0.776), "ffce09")
    if n == 6:
        cam = (2.32 - 0.766 * u, 4.731, 10.01)
        aim = (0.09, 3.439, 0.86)
        angle = 43
        dx = -1.166
        turn = 0.49
        nod = 0.147
        cup(T(2.19, 2.55, 1.774))
        for i in range(12):
            orb(I, (-3.05 + 0.47 * i, 0.175, 3.803 + 1.107 * abs(sin(4 * i))), 0.345, "ffac32")
        for i in [0, 1, 2]:
            orb(I, (-2.48 + i * 0.472, 2.726, 2.591 - 0.28 * cos(i * 5)), 0.339, "ffb527")
        k = t if t < 1.11 else t - 1.11
        win = t >= 1.11
        a[1] = frames(
            k,
            (0, (1.47, 3.42, 1.01)),
            (0.193, (1.31, 4.21, 0.67)),
            (0.33, (2.024, 3.01, 1.04)),
            (0.755, (2.019, 3.47, 1.17)),
            (1, (1.38, 3.143, 0.926)),
        )
        end = 2.19 if win else 1.731
        bouncex = 1.19 if win else 0.69
        if k < 0.266:
            p = np.array(a[1]) + [dx + 0.31, 0.16, 0.228]
        elif k < 0.491:
            b = sat((k - 0.266) / 0.225)
            p = mix((1.008, 3.79, 1.403), (bouncex, 2.724, 1.551), b)
            p[1] += 0.613 * b * (1 - b)
        else:
            b = (k - 0.491) / 0.383
            p = mix((bouncex, 2.724, 1.551), (end, 3.576, 1.774), b)
            p[1] += 4.62 * b * (1 - b)
            if b >= 1 and not win:
                p = V(end - 2 * (b - 1), 3.576 + (b - 1) * 0.92 - 2.64 * (b - 1) ** 2, 1.774)
        if not win or k < 0.929:
            orb(I, p, 0.35, "ff9c1b")
        face = "worried" if 0.872 < t < 1.268 else "grin" if t > 2.014 else "angry"
        if t > 2.014:
            a[0] = (-1.73, 4.796, 0.61)
    if n == 7:
        hat = T(0, 2.55, 1.653)
        cyl(hat, (0, 0.43, 0), 0.718, 0.86, "211933")
        cyl(hat, (0, 0.695, 0), 0.733, 0.177, "e04f40")
        cyl(hat, (0, 0.882, 0), 0.994, 0.117, ink)
        cyl(hat, (0, 0.948, 0), 0.644, 0.023, "090614")
        c = smooth(0.462, 0.75, t)
        fly = smooth(0.943, 1.33, t)
        if t < 0.495:
            p = frames(t, (0, (-0.83, 4.08, 1.52)), (0.25, (0, 4.063, 1.62)), (0.49, (0, 3.179, 1.64)))
            cookie(T(*p) @ X(pi * 0.5))
        a = [(-0.75, 3.8 - 0.69 * c, 1.44), (1.02 + fly, 4.151 - 0.576 * c + 0.83 * fly, 1.43)]
        if 0.29 < t < 1.41:
            m = T(2.72 * (1 - c) + fly * 4.85, 3.57 + fly * 1.5, 1.715) @ Z(fly * 0.75)
            box(m, (0, 0, 0), (2.31, 0.116, 1.96), "f62d71", 0.046)
            for i in range(8):
                box(
                    m,
                    (-1.025 + 0.29 * i, -0.391 + 0.094 * sin(i * 4), 0.914),
                    (0.305, 0.821, 0.119),
                    "e53465" if i % 2 else "ff4b80",
                    0.039,
                )
        nod = 0.11 + 0.477 * pop(t, 1.332, "head") - 0.387 * pop(t, 1.956, "head")
        face = "smile" if t < 1.71 else "shock"
        if t >= 1.235:
            v = sat((t - 1.498) / 0.394)
            cookie(T(-0.334, 5.491 - 0.613 * v * v, 0.226 + 0.692 * v) @ X(1.46 * v) @ Z(-0.34 * v))
    if n == 8:
        cam = (0.254 - 0.51 * u, 4.203, 11.17)
        aim = (0.41, 3.527, 1.26)
        elapsed = max(0, min(186, round((t - 0.232) * 100)))
        sign(T(3.058, 3.392, 1.323) @ Y(-0.137), 1.975, 1.022, "time" + str(elapsed))
        a = [(-1.43, 2.915, 1.377), (1.52, 2.768, 1.38)]
        for j in range(6):
            target = [(-0.84, 0), (0, 0), (0.84, 0), (-0.42, 1), (0.42, 1), (0, 2)][j]
            s = -1 if j % 2 == 0 else 1
            b = smooth(0.241 + 0.221 * j, 0.536 + 0.221 * j, t)
            p = mix(
                (s * 1.655, 2.571 + 0.146 * (2 - j // 2), 1.67),
                (target[0] - 0.654, 2.571 + 0.761 * target[1], 1.709),
                b,
            )
            p[1] += 0.531 * sin(pi * b)
            w = (
                0.292 * sin(23 * (t - 1.64)) * max(0, 1 - sat((t - 1.64) / 0.353))
                if t > 1.64 and j == 5
                else 0
            )
            cup(T(*p) @ Z(w), [teal, "ff6634", blue][j % 3], 0.874)
            if 0 < b < 1:
                a[int(s > 0)] = p + [0.282 * s, 0.412, -0.401]
        if 1.585 < t < 1.966:
            a[1] = (0.327, 4.274, 1.442)
        elif t > 1.96:
            a[1] = (1.429, 2.625, 1.48)
        face = "grin" if t >= 2.092 else "worried" if t > 1.636 else "angry"
        dx = 0.44
        turn = 0.431 * smooth(2.017, 2.176, t)
    if n == 9:
        cam = (-0.904 + 0.81 * u, 3.747, 10.416 - 0.334 * u)
        aim = (0.32, 3.652, 1.165)
        angle = 45
        sign(T(2.45, 3.55, 1.47) @ Y(-0.182), 1.483, 1.336, "try")
        bottle(T(-2.479, 2.91, 2.178) @ Z(1.57))
        bottle(T(2.81, 2.916, 2.533) @ Z(-1.57))
        k = sat((t - 0.59) / 0.846)
        b = pop(t, 1.551, "rarm")
        px = -1.19 + 0.75 * k
        py = 3.354 + 0.513 * sin(t * 5.322) if t < 0.59 else 3.353 + 1.622 * 4 * k * (1 - k)
        theta = -2 * pi * k + 0.186 * sin(max(0, t - 1.436) * 32) * exp(-max(0, t - 1.436) * 8)
        bottle(T(px, py, 1.719) @ Z(theta) @ T(0, -0.79, 0))
        a = [
            (-1.418, py if t < 0.608 else 3.382 + b * 1.494, 1.283 - b * 0.81),
            (1.443, 2.811 + b * 2.108, 1.217 - b * 0.93),
        ]
        turn = -0.187 + 0.251 * k
        nod = 0.104 - 0.31 * sin(k * pi)
        face = "happy" if t > 1.497 else "angry"
    if n == 10:
        cam = (0.24 - 0.194 * u, 4.263, 10.04)
        aim = (0, 3.928, 1.18)
        angle = 44
        q = pop(t, 0.566, "rarm") - 0.73 * pop(t, 1.119, "rarm")
        grip = T(-1.286, 3.068 + 0.55 * q, 1.451) @ Z(0.25 * q)
        box(grip, (0, 0, 0), (0.772, 0.813, 0.882), "e64234", 0.246)
        orb(grip, (0.293, 0.224, 0.21), (0.399, 0.41, 0.395), "e64234")
        box(grip, (0, -0.24, -0.346), (0.811, 0.252, 0.337), white, 0.1)
        a = [point(grip), (0.925, 3.02 + q * 0.74, 1.217)]
        pan = grip @ T(1.317, 0, 0.283)
        box(pan, (-0.997, 0, 0), (1.41, 0.167, 0.262), ink, 0.074)
        cyl(pan, (0, 0, 0), 0.965, 0.198, "3d4252")
        cyl(pan, (0, 0.103, 0), 0.895, 0.037, ink)
        k = sat((t - 0.67) / 1.743)
        loc = point(pan, 0, 0.221, 0)
        if t > 0.67:
            loc = mix((-0.06, 4.155, 1.734), np.asarray(cam) + [0, -0.034, -0.54], k**2.14)
            loc[1] += 1.205 * sin(2 * pi * min(k, 0.5)) + 0.188 * sin(k * pi)
            loc[0] -= 1.21 * sin(pi * k)
        pancake = T(*loc) @ X((pi * 2.5) * smooth(0, 0.84, k)) @ Y(0.26 * k)
        cyl(pancake, (0, 0, 0), 0.769, 0.161, "ad5522")
        cyl(pancake, (0, 0.076, 0), 0.748, 0.052, "ffbc55")
        cyl(pancake, (0, 0.108, 0), 0.569, 0.028, "df7f2c")
        box(pancake, (0.066, 0.15, 0.029), (0.414, 0.075, 0.346), "ffe072", 0.032)
        face = "shock" if t > 0.798 else "smile"
        turn = -0.214 * sin(k * pi)
        nod = -0.29 * sin(k * pi)
        dx = 0.336 * smooth(0.44, 1, t)
    character("jax", T(dx, 0, 0), t, face, nod, turn, tilt, a, lean=lean)
    camera(-1.61 if n in (6, 7, 8, 9) else 1.56, 2.323, 3.839, "rec" + str(n), 0.058, 0.672)
    return draw(cam, aim, angle, 0.069, True)


def shot(n, layer, f):
    assert f in schedule(n)
    t = (f - CUTS[n - 1]) / 30
    u = (f - CUTS[n - 1]) / (CUTS[n] - CUTS[n - 1])
    return {"TOP": top, "BOTTOM": bottom, "FULL": full}[layer](n, f, t, u)
