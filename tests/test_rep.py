import numpy as np
from nasm_ohs.rep import find_rep_bottoms

def test_rep_bottoms_detects_two_minima():
    # signal with two clear minima
    y = np.array([10,9,8,9,10, 10,9,7,9,10], dtype=float)
    bottoms = find_rep_bottoms(y, min_dist=3, prom_thresh=1.5)
    assert len(bottoms) == 2
    assert bottoms[0] == 2
    assert bottoms[1] == 7
