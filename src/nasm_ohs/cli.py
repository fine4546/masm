from __future__ import annotations
import argparse
from pathlib import Path
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt

from .io import load_xlsx
from .filtering import classify_noise, adaptive_filter_series
from .metrics import compute_frame_metrics
from .rep import find_rep_bottoms, segment_reps

KEY_COLS = []
for joint in ["waist","torso","l_knee","r_knee","l_ankle","r_ankle","l_hip","r_hip"]:
    for axis in ["x","y","z"]:
        KEY_COLS.append(f"{joint}_{axis}")

def analyze_one(path: Path, out_dir: Path) -> tuple[pd.DataFrame, pd.DataFrame]:
    loaded = load_xlsx(path)
    df = loaded.df
    noise_level, score = classify_noise(df, KEY_COLS)

    df_f = df.copy()
    for c in loaded.coord_cols:
        df_f[c] = adaptive_filter_series(df[c].values.astype(float), noise_level)

    m = compute_frame_metrics(df_f)
    y = m["waist_y"]
    amp = np.percentile(y, 95) - np.percentile(y, 5)
    prom_thresh = 0.20 * amp
    min_dist = max(25, int(0.08 * len(y)))
    bottoms = find_rep_bottoms(y, min_dist=min_dist, prom_thresh=prom_thresh)
    if len(bottoms) < 1:
        bottoms = [int(np.nanargmin(y))]
    reps = segment_reps(len(y), bottoms)

    # rep table
    rows = []
    for rep in reps:
        s, e, b = rep["start_frame"], rep["end_frame"], rep["bottom_frame"]
        sl = slice(s, e + 1)
        rows.append({
            "person": loaded.file_stem,
            "rep": rep["rep"],
            "start_frame": s,
            "bottom_frame": b,
            "end_frame": e,
            "l_knee_bottom_deg": float(m["l_knee_dev"][b]),
            "r_knee_bottom_deg": float(m["r_knee_dev"][b]),
            "torso_lean_peak_deg": float(np.nanmax(m["torso_lean"][sl])),
            "lumbar_curve_peak_deg": float(np.nanmax(m["lumbar_curve"][sl])),
            "noise_level": noise_level,
            "noise_score": score,
        })

    rep_df = pd.DataFrame(rows)
    person_dir = out_dir / f"person_{loaded.file_stem}"
    person_dir.mkdir(parents=True, exist_ok=True)
    rep_df.to_csv(person_dir / "rep_metrics.csv", index=False)

    # plots
    plt.figure()
    plt.plot(df["waist_y"].values.astype(float), label="raw")
    plt.plot(df_f["waist_y"].values.astype(float), label="filtered")
    for r in reps:
        plt.axvline(r["bottom_frame"], linestyle="--", linewidth=0.8)
    plt.title(f"{loaded.file_stem} waist_y raw vs filtered")
    plt.xlabel("frame"); plt.ylabel("waist_y")
    plt.legend(); plt.tight_layout()
    plt.savefig(person_dir / "waist_y_raw_vs_filtered.png", dpi=150)
    plt.close()

    return rep_df, pd.DataFrame([{
        "person": loaded.file_stem,
        "frames": len(df),
        "noise_level": noise_level,
        "noise_score": score,
        "n_reps": len(reps),
        "torso_lean_max_deg": float(np.nanmax(m["torso_lean"])),
        "lumbar_curve_max_deg": float(np.nanmax(m["lumbar_curve"])),
        "l_knee_inward_max_deg": float(np.nanmax(m["l_knee_dev"])),
        "r_knee_inward_max_deg": float(np.nanmax(m["r_knee_dev"])),
        "l_knee_outward_min_deg": float(np.nanmin(m["l_knee_dev"])),
        "r_knee_outward_min_deg": float(np.nanmin(m["r_knee_dev"])),
        "amp_waist_y": float(amp),
    }])

def main():
    p = argparse.ArgumentParser()
    p.add_argument("--inputs", nargs="+", required=True, help="xlsx files")
    p.add_argument("--out", required=True, help="output directory")
    args = p.parse_args()

    out_dir = Path(args.out)
    out_dir.mkdir(parents=True, exist_ok=True)

    rep_all = []
    sum_all = []
    for x in args.inputs:
        rep_df, sum_df = analyze_one(Path(x), out_dir)
        rep_all.append(rep_df)
        sum_all.append(sum_df)

    pd.concat(rep_all, ignore_index=True).to_csv(out_dir / "rep_metrics_all.csv", index=False)
    pd.concat(sum_all, ignore_index=True).to_csv(out_dir / "person_summaries.csv", index=False)

if __name__ == "__main__":
    main()
