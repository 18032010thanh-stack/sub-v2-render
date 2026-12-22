"""Check geometry, labels and the edit without drawing or encoding any image."""

import os
from pathlib import Path

os.chdir(Path(__file__).resolve().parent)
from story import *
import core


def check():
    assert sum(map(lambda x: len(schedule(x)), range(1, 19))) == 1004
    assert len(TAKES) == 25
    stats = []
    for n, l in TAKES:
        labels = set()
        bounds = []
        sizes = []
        mouth = []
        for f in schedule(n):
            eye, fov, light, items, displays = shot(n, l, f)
            assert np.isfinite(eye).all() and abs(np.linalg.det(eye[:3, :3]) - 1) < 1e-6
            assert np.isfinite(np.asarray([m for _, _, m, _, _ in items])).all()
            for k, key, m, size, face in items:
                if k == "cast" and face:
                    if face != "smile":
                        assert Path("assets/generated/faces_classic", face + ".png").exists()
                    if key[0] in ("jax", "zoe", "theo"):
                        mouth.append(core.pixel(point(m, 0, -0.219, 0.591)) / [core.W, core.hh])
            for label, m, w, h in displays:
                labels.add(label)
                if label.startswith("rec"):
                    continue
                p = [
                    core.pixel(point(m, x * w, y * h, 0)) / [core.W, core.hh]
                    for x in [-0.5, 0.5]
                    for y in [-0.5, 0.5]
                ]
                bounds.extend(p)
                sizes.append(np.ptp(p, axis=0))
            if n == 11 and l == "BOTTOM":
                assert displays[0][0] == ("upload" if f < 663 else "uploaded")
            if n == 14 and f in [810, 817, 824, 833]:
                assert ("ring" + str({810: 0, 817: 50, 824: 84, 833: 99}[f])) in labels
            if n < 16:
                assert "jax2" not in labels

        def lim(b):
            return np.round([np.min(b, axis=0), np.max(b, axis=0)], 2).tolist() if b else ""

        print(take_name(n, l), lim(bounds), lim(mouth), len(labels))
        stats.append((n, l, len(schedule(n))))
    assert sum(i[2] for i in stats) == 1515


if __name__ == "__main__":
    check()
