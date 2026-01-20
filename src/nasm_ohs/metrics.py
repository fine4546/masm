from __future__ import annotations
import numpy as np
import pandas as pd
from .filtering import angle_between

def compute_frame_metrics(df_filtered: pd.DataFrame) -> dict[str, np.ndarray]:
    def get_point(prefix: str) -> np.ndarray:
        return np.stack([
            df_filtered[f"{prefix}_x"].values.astype(float),
            df_filtered[f"{prefix}_y"].values.astype(float),
            df_filtered[f"{prefix}_z"].values.astype(float),
        ], axis=1)

    waist = get_point("waist")
    torso = get_point("torso")
    l_hip = get_point("l_hip")
    r_hip = get_point("r_hip")
    l_knee = get_point("l_knee")
    r_knee = get_point("r_knee")
    l_ankle = get_point("l_ankle")
    r_ankle = get_point("r_ankle")
    hip_mid = (l_hip + r_hip) / 2.0

    def knee_dev(hip: np.ndarray, knee: np.ndarray, ankle: np.ndarray, center_x: np.ndarray) -> np.ndarray:
        hip_xy = hip[:, [0, 1]]
        knee_xy = knee[:, [0, 1]]
        ankle_xy = ankle[:, [0, 1]]
        v1 = hip_xy - knee_xy
        v2 = ankle_xy - knee_xy
        theta = angle_between(v1, v2)
        dev = 180.0 - theta

        dy = (ankle_xy[:, 1] - hip_xy[:, 1])
        t = np.where(np.abs(dy) < 1e-6, 0.5, (knee_xy[:, 1] - hip_xy[:, 1]) / dy)
        x_line = hip_xy[:, 0] + t * (ankle_xy[:, 0] - hip_xy[:, 0])

        knee_to_center = knee_xy[:, 0] - center_x
        line_to_center = x_line - center_x
        inward = np.abs(knee_to_center) < np.abs(line_to_center)

        return np.where(inward, dev, -dev)

    center_x = hip_mid[:, 0]
    l_knee_dev = knee_dev(l_hip, l_knee, l_ankle, center_x)
    r_knee_dev = knee_dev(r_hip, r_knee, r_ankle, center_x)

    dy = torso[:, 1] - waist[:, 1]
    dz = torso[:, 2] - waist[:, 2]
    torso_pitch = np.degrees(np.arctan2(dz, dy + 1e-9))
    torso_lean = np.abs(torso_pitch)

    p = (waist - hip_mid)[:, [1, 2]]
    tvec = (torso - waist)[:, [1, 2]]
    # flip to make y positive for stability
    p = np.where(p[:, 0:1] < 0, -p, p)
    tvec = np.where(tvec[:, 0:1] < 0, -tvec, tvec)
    ang = angle_between(p, tvec)
    lumbar_curve = np.minimum(ang, 180.0 - ang)

    return {
        "waist_y": waist[:, 1],
        "l_knee_dev": l_knee_dev,
        "r_knee_dev": r_knee_dev,
        "torso_lean": torso_lean,
        "lumbar_curve": lumbar_curve,
    }
