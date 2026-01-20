from __future__ import annotations
from dataclasses import dataclass
from pathlib import Path
import pandas as pd

@dataclass
class LoadedData:
    df: pd.DataFrame
    coord_cols: list[str]
    file_stem: str

def load_xlsx(path: str | Path) -> LoadedData:
    path = Path(path)
    df = pd.read_excel(path)
    if "waist_y" in df.columns:
        # Trim trailing NaN rows (sensor drop-out at the end)
        idx = df["waist_y"].last_valid_index()
        if idx is not None:
            df = df.loc[:idx].reset_index(drop=True)
    # Sort if timestamp exists and not monotonic
    if "timestamp" in df.columns and df["timestamp"].notna().any():
        ts = df["timestamp"].ffill().bfill()
        if not ts.is_monotonic_increasing:
            df = df.sort_values("timestamp").reset_index(drop=True)

    coord_cols = [c for c in df.columns if c != "timestamp"]
    # Fill small gaps by interpolation (keeps continuity without aggressive smoothing)
    df[coord_cols] = df[coord_cols].interpolate(method="linear", limit_direction="both")
    return LoadedData(df=df, coord_cols=coord_cols, file_stem=path.stem)
