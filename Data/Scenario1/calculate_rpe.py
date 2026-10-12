#!/usr/bin/env python3
"""Calculate 2D ATE and consecutive translational RPE."""

from __future__ import annotations

import argparse
from pathlib import Path

import numpy as np
import pandas as pd


TRAJECTORIES = {
    "liosam": "liosam",
    "gps": "gps",
    "gt": "gt",
}
AXES = ("x", "y")


def prepare_trajectory(data: pd.DataFrame, time_column: str, pose_column: str) -> pd.DataFrame:
    """Return finite, sorted samples with duplicate timestamps averaged."""
    trajectory = data[[time_column, pose_column]].copy()
    trajectory.columns = ["time", "position"]
    trajectory = trajectory.apply(pd.to_numeric, errors="coerce").dropna()
    trajectory = trajectory.groupby("time", as_index=False)["position"].mean()
    return trajectory.sort_values("time").reset_index(drop=True)


def interpolate(trajectory: pd.DataFrame, query_times: np.ndarray) -> np.ndarray:
    """Linearly interpolate a trajectory without extrapolating."""
    return np.interp(
        query_times,
        trajectory["time"].to_numpy(),
        trajectory["position"].to_numpy(),
    )


def rmse(errors: np.ndarray) -> float:
    return float(np.sqrt(np.mean(np.square(errors))))


def required_columns() -> set[str]:
    return {
        f"{prefix}_{axis}"
        for name in TRAJECTORIES
        for prefix in (f"t_{name}_pose", f"{name}_pose")
        for axis in AXES
    }


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("csv_file", type=Path, help="Input CSV containing the 2D trajectories")
    parser.add_argument(
        "--output",
        type=Path,
        default=None,
        help="Output CSV for interpolated positions and errors",
    )
    args = parser.parse_args()

    data = pd.read_csv(args.csv_file)
    missing_columns = required_columns() - set(data.columns)
    if missing_columns:
        raise ValueError(f"Missing required columns: {', '.join(sorted(missing_columns))}")

    trajectories = {
        name: {
            axis: prepare_trajectory(
                data,
                f"t_{name}_pose_{axis}",
                f"{name}_pose_{axis}",
            )
            for axis in AXES
        }
        for name in TRAJECTORIES
    }

    overlap_start = max(
        trajectory[axis]["time"].min()
        for trajectory in trajectories.values()
        for axis in AXES
    )
    overlap_end = min(
        trajectory[axis]["time"].max()
        for trajectory in trajectories.values()
        for axis in AXES
    )
    if overlap_start >= overlap_end:
        raise ValueError("The three trajectories have no common time interval.")

    reference = trajectories["liosam"]["x"]
    reference = reference[reference["time"].between(overlap_start, overlap_end)].copy()
    if reference.empty:
        raise ValueError("No LIO-SAM samples are inside the common time interval.")

    query_times = reference["time"].to_numpy()
    liosam_positions = {
        axis: interpolate(trajectories["liosam"][axis], query_times)
        for axis in AXES
    }
    for name in ("gps", "gt"):
        positions = {}
        for axis in AXES:
            positions[axis] = interpolate(
                trajectories[name][axis], query_times
            )
            reference[f"{name}_pose_{axis}_interpolated"] = positions[axis]
            reference[f"error_{name}_liosam_{axis}"] = (
                positions[axis] - liosam_positions[axis]
            )
        reference[f"error_{name}_liosam_norm"] = np.sqrt(
            np.square(reference[f"error_{name}_liosam_x"])
            + np.square(reference[f"error_{name}_liosam_y"])
        )
        for axis in AXES:
            relative_error = np.diff(positions[axis]) - np.diff(liosam_positions[axis])
            reference[f"rpe_translation_{name}_liosam_{axis}"] = np.concatenate(
                ([np.nan], relative_error)
            )
        reference[f"rpe_translation_{name}_liosam_norm"] = np.sqrt(
            np.square(reference[f"rpe_translation_{name}_liosam_x"])
            + np.square(reference[f"rpe_translation_{name}_liosam_y"])
        )

    output_file = args.output or args.csv_file.with_name(f"{args.csv_file.stem}_rpe_errors.csv")
    reference.to_csv(output_file, index=False)

    print(f"Common interval: [{overlap_start:.6f}, {overlap_end:.6f}] s")
    print(f"Compared samples: {len(reference)}")
    for name, label in (("gps", "GPS"), ("gt", "GT")):
        print(
            f"ATE {label}-LIO-SAM (2D RMSE): "
            f"{rmse(reference[f'error_{name}_liosam_norm'].to_numpy()):.6f} m"
        )
        print(
            f"  X RMSE: {rmse(reference[f'error_{name}_liosam_x'].to_numpy()):.6f} m"
        )
        print(
            f"  Y RMSE: {rmse(reference[f'error_{name}_liosam_y'].to_numpy()):.6f} m"
        )
        rpe = reference[f"rpe_translation_{name}_liosam_norm"].iloc[1:]
        max_rpe_index = rpe.idxmax()
        print(
            f"RPE translation {label}-LIO-SAM (consecutive, RMSE): "
            f"{rmse(rpe.to_numpy()):.6f} m"
        )
        print(
            f"RPE translation {label}-LIO-SAM (maximum): "
            f"{rpe.loc[max_rpe_index]:.6f} m at t={reference.loc[max_rpe_index, 'time']:.6f} s"
        )
    print(f"Errors written to: {output_file}")


if __name__ == "__main__":
    main()
