"""Locked edit: cut boundaries use zero-based 30 fps source frame numbers."""

from sets import *

CUTS = (0, 51, 86, 132, 194, 269, 343, 418, 492, 567, 642, 705, 745, 802, 834, 876, 929, 961, 1004)
TITLES = (
    "Zero",
    "Show_off",
    "Comparison",
    "Decision",
    "Sour_candy",
    "Funnel_shot",
    "Coin_through_cup",
    "Two_color_stack",
    "Coaster_flip",
    "Waffle_relay",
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
    if l == "TOP" and 5 <= n <= 10:
        title = ("Lemon", "Ping_pong", "Magic", "Stack", "Flip_47", "Pancake")[n - 5]
    else:
        title = TITLES[n - 1]
    return f"{n:02}_{title}_{l}"


def schedule(n):
    return range(CUTS[n - 1], CUTS[n])


def frames(t, *pairs):
    if t <= pairs[0][0]:
        return np.asarray(pairs[0][1], float)
    for (a, p), (b, q) in zip(pairs, pairs[1:]):
        if t <= b:
            return mix(p, q, smooth(a, b, t))
    return np.asarray(pairs[-1][1], float)


@static
def storefront():
    B(0, -0.13, 0, 70, 0.26, 52, "434e60", fx=7)
    B(0, 0.024, -6.8, 42, 0.13, 10.0, "8997a5", fx=6)
    B(0, 0.14, -1.6, 42, 0.24, 0.31, "b0b3b4")
    B(0, 5.8, -4.9, 31, 12, 0.9, "ad674e", fx=8)
    B(0, 3.25, -4.28, 10.2, 7.0, 0.32, "233849")
    for i in range(30):
        B(0, 0.28 + i * 0.221, -4.04, 9.55, 0.164, 0.13, "567080" if i % 2 else "6c8592")
    for x in (-5.25, 5.25):
        B(x, 3.4, -3.99, 0.65, 7.4, 0.50, "d3bb9c")
    for x in (-8.05, 8.05):
        B(x, 3.9, -4.02, 4.9, 5.1, 0.3, "264d61")
        B(x, 4.0, -3.82, 0.16, 4.85, 0.12, "e9c8a0")
        B(x, 4.28, -3.82, 4.75, 0.13, 0.12, "e9c8a0")
    B(0, 6.51, -3.54, 11.6, 0.25, 1.32, "173a49")
    for j in range(22):
        box(T((j - 10.5) * 0.54, 6.84, -3.37) @ X(0.29), (0, 0, 0),
            (0.55, 0.21, 1.49), ("f2bc85", "bb554a")[j % 2])
    for x in (-4.5, 4.5):
        B(x, 5.91, -3.73, 0.46, 0.36, 0.22, "ffe4b1", fx=1)
    for x in (-5.95, 5.95):
        cyl(I, (x, 0.71, -1.28), 0.17, 1.40, "dfa646")
        cyl(I, (x, 0.91, -1.28), 0.175, 0.12, "242d3d")


def opening(t, u):
    # All three faces are visible from the first frame.
    hero_show(T(0.15, 0, 1.06), t, "jax", 2.37 - 0.37 * smooth(0.64, 1.46, t),
              "sad", 0.05 + 0.28 * smooth(0.61, 1.42, t), -0.20 + 0.28 * u)
    for who, side, delay in (("zoe", -1, 0.0), ("theo", 1, 0.16)):
        chuckle = (0.5 + 0.5 * sin((t-delay) * 15)) * (1 - 0.30 * u)
        m = T(side * (2.90 - 0.23 * pop(t, 0.34 + delay)), 0.075 * chuckle, -0.65) @ Y(-side * 0.23)
        character(who, m, t, "happy" if chuckle > 0.58 else "grin",
                  -0.10 + 0.19 * chuckle, -side * 0.21, side * 0.14 * chuckle,
                  [(-0.68, 3.48, 1.49), (0.68, 3.07, 1.37)],
                  lean=0.08 + 0.12 * chuckle)
    return draw((0.17 - 0.30 * u, 3.74, 15.45 - 0.61 * u), (0, 2.99, 0.08), 49)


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
    if n <= 4:
        storefront()
    else:
        hallway()
    if n == 1:
        return opening(t, u)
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
        phone(T(-0.329, y, 1.78) @ Y(0.572 * (1 - k)) @ Z(-0.137 * (1 - k)), "live", 1.52)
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


def waffle(m, size):
    m = m @ scale(size)
    box(m, (0, 0, 0), (1.43, .19, 1.37), "b86a35", .13)
    box(m, (0, .08, 0), (1.35, .11, 1.29), "ebac5d", .10)
    for j in range(5):
        for k in range(5):
            box(m, ((j - 2) * .232, .138, (k - 2) * .222), (.16, .014, .15), "bb713b", .014)


def bottom(n, f, t, u):
    if n == 11:
        studio("home")
        # reverse over-shoulder camera: front of laptop faces lens, actor looks at it
        B(-0.65, 3.996, 1.357, 4.67, 2.734, 0.193, ink, 0.09)
        screen(T(-0.65, 3.996, 1.462), 4.48, 2.512, "uploaded" if f >= 676 else "upload")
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
        # A timed sour candy face challenge at the original kitchen bench.
        timer = max(0, 2 - int(max(0, t - 0.42) / 0.61))
        sign(T(2.47, 3.57, 1.67), 1.58, 1.04, "sour" + str(timer))
        q = smooth(0.15, 0.62, t)
        candy = mix((-1.03, 2.98, 1.61), (-0.037, 4.226, 0.953), q)
        if t < 0.64:
            box(T(*candy) @ Z(-0.32 + 0.65 * q), (0, 0, 0), (0.52, 0.32, 0.43), "93df35", 0.15)
        cyl(I, (-1.94, 2.62, 1.80), 0.73, 0.12, "d99cf2")
        for j in range(5):
            box(T(-1.94 + 0.43 * sin(j * 2), 2.75, 1.8 + 0.44 * cos(j * 2)) @ Y(j),
                (0, 0, 0), (0.34, 0.21, 0.31), ("aeee4c", "dcfa84")[j % 2], 0.1)
        wince = smooth(1.62, 1.74, t)
        a = [candy + [-0.28, -0.2, -0.14] if t < 0.66 else
             (-1.28 + 0.55 * wince, 2.94 + 1.15 * wince, 0.95),
             (1.25 - 0.55 * wince, 2.91 + 1.18 * wince, 0.94)]
        face = "smug" if t < 0.63 else "neutral" if t < 1.65 else "cry"
        nod = -0.34 * pop(t, 1.68, "head")
        tilt = 0.22 * wince * sin(t * 19)
    elif n == 6:
        # Bank a ping-pong ball off the slanted board and into a funnel.
        cam = (1.58 - 0.45 * u, 4.79, 10.28)
        aim = (0.05, 3.28, 1.15)
        dx = -1.32
        box(T(0.3, 2.98, 1.91) @ Z(0.35), (0, 0, 0), (1.63, 0.15, 1.83), "168d94", 0.08)
        box(I, (0.30, 2.70, 1.87), (0.38, 0.34, 0.86), "126572", 0.04)
        for j in range(8):
            ring(T(2.22, 2.76 + j * 0.11, 1.71), (0, 0, 0),
                 0.26 + 0.065 * j, 0.10, "ff7563", n=20, th=0.095)
        cyl(I, (2.22, 2.57, 1.71), 0.62, 0.13, "614270")
        k = t % 1.12
        win = t > 1.12
        ball = frames(k, (0.0, (-1.31, 3.47, 1.6)), (.22, (-0.77, 3.88, 1.68)),
                      (.41, (0.35, 3.20, 1.86)), (.62, (1.33, 4.18, 1.76)),
                      (.84, (2.22 if win else 2.89, 3.59, 1.71)),
                      (1.0, (2.22 if win else 3.35, 2.78, 1.71)))
        if not win or k < 0.94:
            orb(I, ball, 0.40, "fff2c9")
        a[1] = (1.26 + .59 * pop(k, .20), 3.17 + .77 * pop(k, .20), 1.28)
        if t > 2.11:
            a[0] = (-1.08, 4.56, 0.89)
        face = "grin" if t > 2.05 else "worried"
    elif n == 7:
        # The first coin misses; the next appears through the clear cup.
        cam = (0.55 - 0.74 * u, 4.68, 9.68)
        aim = (0, 3.30, 1.55)
        cx, cz = 0.35, 1.94
        cyl(I, (cx, 2.64, cz), 0.85, 0.12, "954eff")
        cyl(I, (cx, 2.71, cz), 0.66, 0.055, "ede3ff")
        for y, radius in [(2.79, 0.50), (3.54, 0.64)]:
            ring(T(cx, y, cz), (0, 0, 0), radius, .07, "a7dff9", th=.055, n=24)
        for j in range(8):
            a0 = j * pi / 4
            stick(I, (cx + .5*cos(a0), 2.79, cz + .5*sin(a0)),
                  (cx + .64*cos(a0), 3.54, cz + .64*sin(a0)), .019, "8bc9ec")
        coin = frames(t, (0, (-1.29, 3.93, 2.04)), (.27, (.17, 3.86, 2.09)),
                      (.61, (-.54, 2.78, 2.12)), (.94, (-.62, 3.60, 2.12)),
                      (1.25, (.35, 3.91, 2.06)), (1.51, (.35, 3.52, 2.03)),
                      (1.70, (.35, 2.82, 2.03)))
        cyl(T(*coin) @ X(1.22 + t * 1.7), (0, 0, 0), .235, .094, "ffcc55")
        a = [(coin[0] - .36, coin[1] + .21, coin[2] - .21), (1.12, 3.20, 1.38)]
        face = "shock" if .48 < t < .8 else "smile" if t > 1.68 else "talk"
        nod = .14 + .33 * pop(t, 1.70, "head")
    elif n == 8:
        # Follow the two-colour pattern, recover a falling cup, then collect the stack.
        cam = (0.18 - 0.30 * u, 4.46, 10.54)
        aim = (0.15, 3.26, 1.52)
        sign(T(2.80, 3.62, 1.20), 1.72, 1.10, "pattern")
        a = [(-1.43, 2.915, 1.377), (1.52, 2.768, 1.38)]
        dx = .35
        for j in range(6):
            side = -1 if j % 2 == 0 else 1
            put = smooth(.12 + .13*j, .47 + .16*j, t)
            collect = smooth(1.70 + .07*(5-j), 2.02 + .065*(5-j), t)
            p = mix((side*1.64, 2.58 + .18*(2-j//2), 1.6),
                    (-1.70 + .68*j, 2.58, 1.85), put)
            p = mix(p, (1.28, 2.58 + .16*j, 1.75), collect)
            wobble = sin(pi * smooth(1.03, 1.59, t)) if j == 4 else 0
            p += [0.41*wobble, .59*sin(pi*put) + .54*sin(pi*collect), .02]
            cup(T(*p) @ Z(-.93 * wobble), ("fd6860", "52d3de")[j % 2], .68)
            if 0 < put < 1 or 0 < collect < 1 or wobble > .20:
                a[int(side > 0)] = p + [.38*side, .34, -.37]
        face = "grin" if t > 2.27 else "shock" if 1.09 < t < 1.57 else "angry"
    elif n == 9:
        cam = (-0.69 + 0.61*u, 4.06, 10.43)
        aim = (0.13, 3.53, 1.47)
        target = T(.66, 2.62, 1.79)
        cyl(target, (0, 0, 0), .80, .16, "df6453")
        cyl(target, (0, .09, 0), .61, .05, "ffe084")
        sign(T(2.49, 3.44, 1.34), 1.70, 1.03, "landing")
        k = sat((t - .48) / .94)
        theta = -2*pi*k + .39*sin(max(0,t-1.42)*25)*exp(-max(0,t-1.42)*6)
        p = V(-1.06 + 1.72*k, 3.47 + 2.15*4*k*(1-k) + .065*k, 1.79)
        bottle(T(*p) @ Z(theta) @ T(0, -.79, 0))
        cheers = pop(t, 1.79, "rarm")
        a = [(-1.31, p[1] if t < .48 else 3.08+1.38*cheers, 1.19),
             (1.31, 2.94+1.46*cheers, 1.19)]
        nod = .10 - .24*sin(pi*k)
        face = "happy" if t > 1.75 else "worried"
    elif n == 10:
        cam = (.43 - .42*u, 4.28, 10.13)
        aim = (0, 3.71, 1.42)
        angle = 43
        for x in (-1.42, 1.37):
            cyl(I, (x, 2.64, 1.86), 1.06, .13, "eff8fb")
            ring(T(x, 2.72, 1.86), (0,0,0), .94, .06, "a1cde2", th=.09, n=24)
        hand = frames(t, (0, (-1.24, 3.02, 1.46)), (.44, (-1.06, 3.37, 1.48)),
                      (.92, (.40, 3.20, 1.42)), (1.40, (1.06, 3.37, 1.46)),
                      (1.88, (.64, 3.42, 1.51)))
        spatula = T(*hand) @ Z(.42 * sin(t * 3.7))
        box(spatula, (.45, 0, 0), (1.20,.13,.15), "414e6d", .05)
        box(spatula, (1.07, .015, .11), (.69,.10,.67), "778a9b", .08)
        a = [(-1.31, 2.77, .94), hand]
        waffle(T(*frames(t, (0, (-1.42, 2.78, 1.86)), (.43, (-.99, 3.60, 1.82)),
                        (.91, (1.35, 2.80, 1.86)))), .78)
        fly = smooth(1.62, 2.44, t)
        position = mix((1.31, 2.85, 1.88), np.asarray(cam) + [0, -.08, -.34], fly)
        position[1] += .76 * sin(pi*fly)
        waffle(T(*position) @ X(1.47 * fly) @ Z(.35 * sin(pi * fly)), 1.18)
        face = "shock" if t > 1.77 else "smile"
    character("jax", T(dx, 0, 0), t, face, nod, turn, tilt, a, lean=lean)
    camera(-1.61 if n in (6, 7, 8, 9) else 1.56, 2.323, 3.839, "rec" + str(n), 0.058, 0.672)
    return draw(cam, aim, angle, 0.069, True)


def shot(n, layer, f):
    assert f in schedule(n)
    t = (f - CUTS[n - 1]) / 30
    u = (f - CUTS[n - 1]) / (CUTS[n] - CUTS[n - 1])
    return {"TOP": top, "BOTTOM": bottom, "FULL": full}[layer](n, f, t, u)
