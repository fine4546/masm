from __future__ import annotations
import numpy as np

def angle_between(v1: np.ndarray, v2: np.ndarray, eps: float = 1e-9) -> np.ndarray:
    dot = np.sum(v1 * v2, axis=-1)
    n1 = np.linalg.norm(v1, axis=-1)
    n2 = np.linalg.norm(v2, axis=-1)
    cos = dot / (n1 * n2 + eps)
    cos = np.clip(cos, -1.0, 1.0)
    return np.degrees(np.arccos(cos))

def hampel_filter(x: np.ndarray, window_size: int = 7, n_sigmas: float = 3.0) -> np.ndarray:
    """
    Hampel filter (median + MAD) for spike removal.

    특이 케이스(MAD=0): 데이터가 plateau(동일값 반복)인 경우가 많으면 MAD가 0이 될 수 있습니다.
    이때는 window를 정렬한 뒤 양끝값을 제거한 'trimmed' 표본의 표준편차로 scale을 추정합니다.
    """
    x = np.asarray(x, dtype=float)
    n = len(x)
    k = window_size // 2
    y = x.copy()
    eps = 1e-9

    for i in range(n):
        start = max(0, i - k)
        end = min(n, i + k + 1)
        window = x[start:end]
        window = window[np.isfinite(window)]
        if len(window) == 0:
            continue

        med = np.nanmedian(window)
        abs_dev = np.abs(window - med)
        mad = np.nanmedian(abs_dev)

        if not np.isfinite(mad) or mad < eps:
            vals = np.sort(window)
            if len(vals) >= 5:
                trimmed = vals[1:-1]
            elif len(vals) >= 3:
                trimmed = vals[1:-1]
            else:
                trimmed = vals
            sigma = float(np.nanstd(trimmed))
            if not np.isfinite(sigma) or sigma < eps:
                # plateau + spike 같은 경우, sigma가 0이 될 수 있으므로 아주 작은 값으로 고정
                sigma = 1.0
        else:
            sigma = 1.4826 * mad

        if np.abs(x[i] - med) > n_sigmas * sigma:
            y[i] = med

    return y

def savgol_filter_simple(x: np.ndarray, window: int = 9, poly: int = 3) -> np.ndarray:
    """
    SciPy 없이도 동작하도록 만든 간단 SG 스무딩(형태 보존 목적).
    """
    x = np.asarray(x, dtype=float)
    n = len(x)
    if window % 2 == 0:
        window += 1
    if window < poly + 2:
        window = poly + 2
        if window % 2 == 0:
            window += 1
    if window > n:
        return x.copy()

    half = window // 2
    t = np.arange(-half, half + 1, dtype=float)
    A = np.vander(t, N=poly + 1, increasing=True)
    ATA = np.linalg.pinv(A.T @ A)
    coeff = (ATA @ A.T)[0]

    padded = np.r_[x[half:0:-1], x, x[-2:-half - 2:-1]]
    y = np.convolve(padded, coeff[::-1], mode="valid")
    return y

def kalman_smooth_posvel(z: np.ndarray, r_scale: float = 4.0, q_scale: float = 0.02) -> np.ndarray:
    """
    1D Kalman filter (pos-vel). heavy 노이즈에서만 사용.
    """
    z = np.asarray(z, dtype=float)
    n = len(z)
    dt = 1.0
    F = np.array([[1, dt], [0, 1]], dtype=float)
    H = np.array([[1, 0]], dtype=float)

    dz = np.diff(z)
    base = np.nanpercentile(np.abs(dz), 90)
    r = (base ** 2 + 1e-6) * r_scale
    q = (base ** 2 + 1e-6) * q_scale
    Q = q * np.array([[dt ** 4 / 4, dt ** 3 / 2], [dt ** 3 / 2, dt ** 2]], dtype=float)
    R = np.array([[r]], dtype=float)

    x = np.array([z[0], 0.0], dtype=float)
    P = np.eye(2) * r
    xs = np.zeros((n, 2), dtype=float)

    for i in range(n):
        if i > 0:
            x = F @ x
            P = F @ P @ F.T + Q

        zi = z[i]
        if np.isfinite(zi):
            y = zi - (H @ x)[0]
            S = H @ P @ H.T + R
            K = P @ H.T @ np.linalg.inv(S)
            x = x + (K[:, 0] * y)
            P = (np.eye(2) - K @ H) @ P

        xs[i] = x

    return xs[:, 0]

def adaptive_filter_series(x: np.ndarray, noise_level: str) -> np.ndarray:
    """
    noise_level:
      - 'mild'  : 가벼운 스파이크 제거 + SG
      - 'heavy' : 강한 스파이크 제거 + Kalman + SG
    """
    x = np.asarray(x, dtype=float)
    if noise_level == "mild":
        y = hampel_filter(x, window_size=7, n_sigmas=4.0)
        y = savgol_filter_simple(y, window=9, poly=3)
        return y
    y = hampel_filter(x, window_size=9, n_sigmas=3.0)
    y = kalman_smooth_posvel(y, r_scale=4.0, q_scale=0.02)
    y = savgol_filter_simple(y, window=11, poly=3)
    return y

def noise_score(df, cols: list[str]) -> float:
    scores = []
    for c in cols:
        x = df[c].to_numpy(dtype=float)
        dx = np.diff(x)
        amp = np.nanpercentile(np.abs(x - np.nanmedian(x)), 90) + 1e-9
        jitter = np.nanpercentile(np.abs(dx), 90)
        scores.append(jitter / amp)
    return float(np.nanmedian(scores))

def classify_noise(df, cols: list[str], thresh: float = 0.35) -> tuple[str, float]:
    s = noise_score(df, cols)
    return ("heavy" if s >= thresh else "mild"), s
