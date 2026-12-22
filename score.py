import wave, numpy as np
from pathlib import Path

R = 48000
L = 1004 * 1600
music = np.zeros((L, 2))
fx = music.copy()
rng = np.random.default_rng(6763)
pi = np.pi


def axis(d):
    return np.arange(round(R * d)) / R


def put(at, x, pan=0, bus=fx):
    a = round(at * R)
    n = min(len(x), L - a)
    if n > 0:
        bus[a : a + n] += x[:n, None] * np.sqrt([1 - pan, 1 + pan])


def noise(t, lo, hi):
    f = np.fft.rfftfreq(len(t), 1 / R)
    x = np.fft.irfft(np.fft.rfft(rng.standard_normal(len(t))) * ((f >= lo) & (f <= hi)), n=len(t))
    return x / (np.std(x) + 0.000001)


def pitch(n):
    return 440 * 2 ** ((n - 69) / 12)


def pluck(at, n, v, d=1.1, pan=0, kind=0, bus=music):
    t = axis(d)
    f = pitch(n)
    x = t * 2 * pi * f
    if kind == 0:
        w = (
            np.sin(x)
            + 0.41 * np.sin(x * 2.003) * np.exp(-6 * t)
            + 0.21 * np.sin(x * 3.007) * np.exp(-8 * t)
            + 0.13 * np.sin(4.027 * x) * np.exp(-9 * t)
        ) * 0.78 + 0.22 * np.sin(x * 1.003)
    if kind == 1:
        w = np.sin(x + 0.75 * np.exp(-14 * t) * np.sin(2.005 * x)) + 0.36 * np.sin(x * 3.98) * np.exp(-13 * t)
    if kind == 2:
        w = np.sin(x) + 0.34 * np.sin(2 * x) + 0.16 * np.sin(3 * x)
    if kind == 3:
        w = (
            np.sin(x)
            + 0.31 * np.sin(2.008 * x)
            + 0.18 * np.sin(3.002 * x)
            + 0.21 * np.sin(5.544 * x) * np.exp(-7 * t)
        )
    w *= (
        np.minimum(t / (0.007 if kind != 1 else 0.002), 1)
        * np.exp(-t * (4.3 if kind != 2 else 2.75) / d)
        * np.minimum((d - t) * 42, 1)
    )
    put(at, w * v, pan, bus)


def glide(at, f, g, d, vol, pan=0):
    t = axis(d)
    p = 2 * pi * (f * t + (g - f) * t * t / (2 * d))
    put(at, vol * (np.sin(p) + 0.177 * np.sin(2 * p)) * np.sin(pi * t / d) ** 1.1, pan)


def sweep(at, d=0.32, v=0.045):
    t = axis(d)
    w = v * noise(t, 365, 3900) * np.sin(pi * t / d) ** 2
    put(at, w, -0.53)
    put(at + 0.008, w, 0.62)


def kick(at, v):
    t = axis(0.32)
    w = np.sin(2 * pi * (51 * t + 2.16 * (1 - np.exp(-45 * t)))) * np.exp(-t * 14) + noise(
        t, 1300, 4900
    ) * 0.085 * np.exp(-t * 145)
    put(at, w * v, 0, music)


def hat(at, v):
    t = axis(0.127)
    put(at, v * noise(t, 7200, 15700) * np.exp(-t * 54), rng.uniform(-0.4, 0.4), music)


def snap(at, v):
    t = axis(0.21)
    w = noise(t, 980, 9200) * np.exp(-t * 24)
    for i in [0, 0.008, 0.019]:
        put(at + i, w * v * 0.46, rng.uniform(-0.32, 0.32), music)
    put(at, 0.83 * v * np.sin(2 * pi * 201 * t) * np.exp(-t * 39), 0, music)


def bounce(at, v=1, rim=False):
    t = axis(0.47)
    x = 2 * pi * (117 * t + 0.29 * (1 - np.exp(-45 * t)))
    w = (
        0.48 * np.sin(x) * np.exp(-t * 23)
        + 0.18 * np.sin(x * 1.71) * np.exp(-t * 21)
        + 0.18 * noise(t, 91, 785) * np.exp(-t * 37)
        + 0.11 * noise(t, 1000, 4200) * np.exp(-t * 103)
    )
    if rim:
        for f in (626, 935, 1492, 2023, 2882):
            w += 0.049 * np.sin(2 * pi * f * t) * np.exp(-t * 10)
    put(at, w * v)


def ping(at, nn):
    for i, n in enumerate(nn):
        pluck(at + 0.093 * i, n, 0.118, 0.79, -0.16 + i * 0.13, 3, fx)


# Original score. Each two-second bar moves by one chord.
chords = [
    [45, 52, 60, 64, 71],
    [41, 48, 57, 60, 64],
    [48, 55, 59, 64, 67],
    [43, 50, 57, 59, 62],
    [45, 52, 55, 60, 64],
    [41, 48, 55, 60, 64],
    [38, 45, 53, 57, 64],
    [40, 47, 56, 59, 62],
    [41, 48, 57, 60, 64],
    [43, 50, 57, 62, 67],
    [43, 50, 59, 62, 67],
    [48, 55, 60, 64, 67],
    [43, 50, 59, 62, 69],
    [45, 52, 60, 64, 67],
    [41, 48, 55, 60, 69],
    [43, 50, 59, 62, 69],
    [48, 55, 60, 64, 67],
]
mel = [
    [76, 0, 72, 71],
    [69, 0, 67, 64],
    [67, 72, 76, 79],
    [74, 71, 69, 67],
    [72, 0, 76, 72],
    [69, 72, 76, 79],
    [77, 76, 74, 69],
    [68, 0, 0, 0],
    [69, 0, 72, 76],
    [74, 79, 81, 0],
    [0, 0, 0, 79],
    [84, 83, 79, 76],
    [74, 76, 79, 83],
    [84, 79, 76, 72],
    [77, 76, 72, 69],
    [71, 74, 79, 83],
    [84, 0, 0, 0],
]
for j, ch in enumerate(chords):
    a = j * 2
    energy = 0.66 if j < 2 or 7 <= j <= 8 else 1
    if j == 10:
        energy = 0.24
    for i, n in enumerate(ch):
        pluck(a + i * 0.023, n, 0.052 * energy, 2.65 if j != 16 else 1.5, (i - 2) * 0.17)
    if j not in (7, 10):
        pluck(a, ch[0] - 12, 0.107 * energy, 1.78, 0, 2)
        if j < 16:
            pluck(a + 1.254, ch[1] - 12, 0.074 * energy, 0.72, 0, 2)
        for i, n in enumerate([2, 3, 1, 4]):
            if j == 16:
                break
            pluck(a + 0.25 + i * 0.5, ch[n] + 12, 0.031 * energy, 0.56, (-1) ** i * 0.51, 1)
    for i, n in enumerate(mel[j]):
        if n:
            pluck(
                a + i * 0.5,
                n,
                0.078 * (1 if j == 10 else energy),
                0.81 if j != 16 else 1.48,
                -0.13,
                1 if j < 11 else 0,
            )
    if j in (0, 1, 7, 8, 10, 16):
        continue
    for k in [0, 0.75, 1.5] if j % 2 == 0 else [0, 1, 1.25]:
        if a + k <= 19.25 or a + k > 21.5:
            kick(a + k, 0.164)
    for k in [0.5, 1.5]:
        if a + k < 19.5 or a + k > 21.5:
            snap(a + k, 0.073)
    for i in range(8):
        if a + i / 4 < 19.5 or a + i / 4 > 21.5:
            hat(a + i / 4, 0.022 if i % 2 == 1 else 0.013)
for i in range(8):
    hat(18.5 + i * 0.123, 0.016 + 0.003 * i)


# All timings belong to the approved cut. Source samples are mono 48 kHz PCM.
def sample(at, label, g=0.14, pan=0, speed=1):
    with wave.open(str(Path("assets/sfx", label + ".wav")), "rb") as w:
        x = np.frombuffer(w.readframes(w.getnframes()), dtype="<i2").astype(float)
    x = x / (max(1.0, np.abs(x).max()))
    if speed != 1:
        x = np.interp(np.arange(0, len(x), speed), np.arange(len(x)), x)
    put(at, x * g, pan)


def noise_burst(at, lo, hi, d, g):
    t = axis(d)
    put(at, noise(t, lo, hi) * np.exp(-7 * t / d) * g)


def laughter(at):
    for j in range(3):
        glide(at + j * 0.169, 555 - j * 32, 334 - j * 23, 0.134, 0.067, 0.29)


for at, k in [
    (0, 0),
    (1.66, 2),
    (4.42, 1),
    (6.42, 0),
    (8.947, 2),
    (11.39, 1),
    (13.918, 0),
    (16.358, 1),
    (18.879, 2),
    (21.36, 0),
    (23.45, 1),
    (26.754, 2),
    (29.11, 0),
    (32.01, 1),
]:
    sample(at, "whoosh_" + str(k), 0.081, speed=1.7)
for j, t in enumerate(
    [0, 0.209, 0.412, 23.58, 23.872, 24.14, 24.447, 24.87, 25.187, 25.504, 25.82, 26.113]
    + [32.055 + i * 0.113 for i in range(13)]
):
    sample(t, "step_tile_" + str(j % 6), 0.072 if t < 32 else 0.132, 0.31 * (-1) ** j)
for t in [1.988, 3.182, 12.91, 25.528]:
    laughter(t)
for t in [1.8, 1.934, 5.655, 7.731, 18.043, 24.064, 26.98]:
    sample(t, "ui_pop_0", 0.157, speed=1.23)
for t in [6.532, 6.876, 7.238, 7.401, 14.17, 16.032, 19.041, 20.661, 22.068, 27.921, 28.323, 28.786]:
    sample(t, "ui_toggle_0", 0.12)
for t in [
    0.14,
    3.33,
    4.791,
    5.54,
    7.68,
    10.554,
    12.328,
    12.574,
    17.007,
    20.568,
    21.598,
    22.364,
    26.225,
    29.156,
    31.259,
]:
    sample(t, "cloth_1", 0.089, speed=1.19)
noise_burst(7.137, 2400, 7200, 0.314, 0.107)
glide(7.365, 590, 178, 0.31, 0.115)
for i in range(6):
    sample(9 + i * 0.254, "metal_1", 0.046, -0.42, 2.25)
for t in [9.46, 9.847, 10.566, 10.96, 13.239, 15.619, 17.844, 17.96, 31.645, 31.714]:
    sample(t, "wood_knock_1", 0.139, speed=1.31)
for t in [10.966, 12.448, 16.066, 18.019, 22.10, 29.235]:
    sample(t, "ui_confirm_0", 0.116)
for t in [11.986, 13.011, 16.734, 17.938, 19.572]:
    sweep(t, 0.268, 0.049)
for j in range(6):
    sample(14.419 + 0.22 * j, "plate_" + str(j % 3), 0.084, -0.26 + 0.093 * j, 1.43)
for t in [16.63, 17.71, 18.538]:
    glide(t, 231, 387, 0.218, 0.034)
sample(19.533, "metal_2", 0.136)
sample(21.206, "hit_soft_2", 0.29)
sample(22.29, "bodyfall_1", 0.137)
glide(20.033, 243, 134, 0.515, 0.064)
for j in range(11):
    pluck(26.995 + 0.068 * j, 63 + j * 2, 0.043, 0.147, 0.1, 1, fx)
for j in range(6):
    sample(27.998 + j * 0.138, "ui_pop_1", 0.088, (-1) ** j * 0.4, 1 + 0.092 * j)
for t in [3.67, 27.875, 28.436, 28.931]:
    kick(t, 0.17)
ping(29.195, [72, 76, 79, 84, 91])
kick(29.204, 0.34)
sample(29.214, "punch_0", 0.172)
sweep(29.23, 0.86, 0.066)
glide(31.069, 751, 233, 0.249, 0.094)
for t in [31.633, 31.721]:
    sample(t, "metal_2", 0.148, speed=1.64)
ping(32.83, [79, 83, 84])
for bus in [music, fx]:
    for dt, amp in [(0.068, 0.06), (0.164, 0.049), (0.314, 0.052)]:
        off = int(R * dt)
        bus[off:] += bus[:-off, ::-1] * amp
env = np.interp(
    np.arange(L) / R,
    [0, 6.2, 6.54, 23.45, 26.7, 27.78, 29.16, 29.232, 33.15, 33.46],
    [0.88, 0.69, 1.02, 1, 0.81, 0.29, 0.23, 1.43, 1.41, 0],
)
out = np.tanh((music * env[:, None] + fx) * 1.66) * 30400.0
out *= np.minimum(1, np.arange(L)[::-1] / (R * 0.12))[:, None]
with wave.open("build/mix.wav", "wb") as w:
    w.setnchannels(2)
    w.setsampwidth(2)
    w.setframerate(R)
    w.writeframes(out.astype("<i2").tobytes())
