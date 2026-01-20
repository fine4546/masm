import numpy as np
import pandas as pd
from nasm_ohs.metrics import compute_frame_metrics

def test_knee_deviation_zero_on_straight_leg():
    # Create a synthetic frame sequence (10 frames identical)
    n=10
    data={}
    # points in x-y plane: hip-knee-ankle aligned
    for prefix, pt in {
        "l_hip": (0,2,0),
        "l_knee": (0,1,0),
        "l_ankle": (0,0,0),
        "r_hip": (1,2,0),
        "r_knee": (1,1,0),
        "r_ankle": (1,0,0),
        "waist": (0.5,2.5,0),
        "torso": (0.5,3.5,0),
    }.items():
        data[f"{prefix}_x"]=[pt[0]]*n
        data[f"{prefix}_y"]=[pt[1]]*n
        data[f"{prefix}_z"]=[pt[2]]*n
    df=pd.DataFrame(data)
    m=compute_frame_metrics(df)
    # deviation should be ~0
    assert np.all(np.abs(m["l_knee_dev"]) < 1e-2)
    assert np.all(np.abs(m["r_knee_dev"]) < 1e-2)
