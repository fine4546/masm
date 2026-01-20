import numpy as np
from nasm_ohs.filtering import hampel_filter, savgol_filter_simple

def test_hampel_removes_spike():
    x = np.array([1,1,1,50,1,1,1], dtype=float)
    y = hampel_filter(x, window_size=5, n_sigmas=3.0)
    assert y[3] != 50
    assert abs(y[3]-1) < 1e-6

def test_savgol_keeps_length():
    x = np.linspace(0, 1, 31)
    y = savgol_filter_simple(x, window=9, poly=3)
    assert len(x) == len(y)
