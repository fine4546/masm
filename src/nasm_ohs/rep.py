from __future__ import annotations
import numpy as np

def find_rep_bottoms(signal: np.ndarray, min_dist: int, prom_thresh: float) -> list[int]:
    y = np.asarray(signal, dtype=float)
    n = len(y)
    cand = np.where((y[1:-1] < y[:-2]) & (y[1:-1] < y[2:]))[0] + 1
    if len(cand) == 0:
        return []

    w = int(max(15, min(40, 0.05 * n)))
    good = []
    for i in cand:
        left = y[max(0, i - w):i]
        right = y[i + 1:min(n, i + w + 1)]
        if len(left) == 0 or len(right) == 0:
            continue
        prom = min(np.nanmax(left) - y[i], np.nanmax(right) - y[i])
        if prom >= prom_thresh:
            good.append((i, y[i]))

    if not good:
        return []

    # depth priority + distance constraint
    good_sorted = sorted(good, key=lambda t: t[1])  # smaller y = deeper
    selected: list[int] = []
    for i, _ in good_sorted:
        if all(abs(i - j) >= min_dist for j in selected):
            selected.append(i)

    return sorted(selected)

def segment_reps(n_frames: int, bottoms: list[int]) -> list[dict]:
    if not bottoms:
        return []
    bottoms = sorted(bottoms)
    bounds = [0]
    for a, b in zip(bottoms[:-1], bottoms[1:]):
        bounds.append((a + b) // 2)
    bounds.append(n_frames - 1)

    reps = []
    for r, b in enumerate(bottoms):
        start = bounds[r]
        end = bounds[r + 1]
        reps.append({"rep": r + 1, "start_frame": start, "bottom_frame": b, "end_frame": end})
    return reps
