#!/usr/bin/env python3
"""Calculate yaw ATE and consecutive yaw RPE from quaternion orientations.

This is meaningful for planar motion where the robot's main rotation is around the
Z axis and roll/pitch are small or negligible. The script converts quaternions to
yaw using the standard Z-axis yaw formula and compares the angle trajectories.
"""

from __future__ import annotations

import argparse
from pathlib import Path

import numpy as np
import pandas as pd


ORIENTATION_NAMES = ("liosam", "gt", "gps")


def wrap_to_pi(angle: np.ndarray) -> np.ndarray:
    """Wrap an angle array into the interval [-pi, pi)."""
    return (np.asarray(angle, dtype=float) + np.pi) % (2.0 * np.pi) - np.pi


def unwrap_yaw(angle: np.ndarray) -> np.ndarray:
    """Unwrap an angle sequence to remove jumps across ±pi."""
    return np.unwrap(np.asarray(angle, dtype=float))


def quaternion_to_yaw(qx: np.ndarray, qy: np.ndarray, qz: np.ndarray, qw: np.ndarray) -> np.ndarray:
    """Convert quaternion components (x, y, z, w) to yaw around the Z axis."""
    qx = np.asarray(qx, dtype=float)
    qy = np.asarray(qy, dtype=float)
    qz = np.asarray(qz, dtype=float)
    qw = np.asarray(qw, dtype=float)
    return np.arctan2(
        2.0 * (qw * qz + qx * qy),
        1.0 - 2.0 * (qy * qy + qz * qz),
    )


def prepare_orientation_trajectory(
    data: pd.DataFrame,
    time_column: str,
    qx_column: str,
    qy_column: str,
    qz_column: str,
    qw_column: str,
) -> pd.DataFrame:
    """Return a time-sorted quaternion trajectory with yaw converted to radians."""
    trajectory = pd.DataFrame(
        {
            "time": pd.to_numeric(data[time_column], errors="coerce"),
            "qx": pd.to_numeric(data[qx_column], errors="coerce"),
            "qy": pd.to_numeric(data[qy_column], errors="coerce"),
            "qz": pd.to_numeric(data[qz_column], errors="coerce"),
            "qw": pd.to_numeric(data[qw_column], errors="coerce"),
        }
    )
    trajectory = trajectory.dropna().reset_index(drop=True)
    if trajectory.empty:
        raise ValueError(f"No valid quaternion samples found for columns {time_column}, {qx_column}, {qy_column}, {qz_column}, {qw_column}.")

    trajectory = trajectory.groupby("time", as_index=False).mean()
    trajectory = trajectory.sort_values("time").reset_index(drop=True)
    trajectory["yaw"] = quaternion_to_yaw(
        trajectory["qx"].to_numpy(),
        trajectory["qy"].to_numpy(),
        trajectory["qz"].to_numpy(),
        trajectory["qw"].to_numpy(),
    )
    trajectory["yaw_unwrapped"] = unwrap_yaw(trajectory["yaw"].to_numpy())
    return trajectory


def interpolate_yaw(trajectory: pd.DataFrame, query_times: np.ndarray, column: str = "yaw") -> np.ndarray:
    """Linearly interpolate yaw without extrapolating far outside the data range."""
    return np.interp(
        query_times,
        trajectory["time"].to_numpy(),
        trajectory[column].to_numpy(),
    )


def filter_large_yaw_jumps(trajectory: pd.DataFrame, max_jump_rad: float = 1.5) -> pd.DataFrame:
    """Remove rows that cause a discontinuity larger than max_jump_rad in unwrapped yaw."""
    if len(trajectory) < 2:
        return trajectory.copy()

    if "yaw_unwrapped" in trajectory.columns:
        unwrapped = trajectory["yaw_unwrapped"].to_numpy(dtype=float)
    else:
        unwrapped = unwrap_yaw(trajectory["yaw"].to_numpy(dtype=float))
    jumps = np.abs(np.diff(unwrapped))
    bad = np.zeros(len(trajectory), dtype=bool)
    bad[1:] = jumps > max_jump_rad
    bad[:-1] |= jumps > max_jump_rad
    return trajectory.loc[~bad].reset_index(drop=True)


def rmse(values: np.ndarray) -> float:
    return float(np.sqrt(np.mean(np.square(values))))


def required_columns(name: str) -> list[str]:
    return [
        f"t_orient_{name}_x",
        f"orient_{name}_x",
        f"t_orient_{name}_y",
        f"orient_{name}_y",
        f"t_orient_{name}_z",
        f"orient_{name}_z",
        f"t_orient_{name}_w",
        f"orient_{name}_w",
    ]


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("csv_file", type=Path, help="Input CSV containing quaternion orientations")
    parser.add_argument(
        "--output",
        type=Path,
        default=None,
        help="Output CSV for interpolated yaw and error values",
    )
    parser.add_argument(
        "--reference",
        type=str,
        default="liosam",
        choices=("liosam", "gt", "gps"),
        help="Trajectory used as the yaw reference for ATE and RPE",
    )
    parser.add_argument(
        "--max-jump-rad",
        type=float,
        default=1.5,
        help="Remove GT yaw samples whose unwrapped jump exceeds this value in radians",
    )
    args = parser.parse_args()

    data = pd.read_csv(args.csv_file)

    available = {}
    for name in ORIENTATION_NAMES:
        cols = required_columns(name)
        if all(col in data.columns for col in cols):
            available[name] = prepare_orientation_trajectory(
                data,
                f"t_orient_{name}_x",
                f"orient_{name}_x",
                f"orient_{name}_y",
                f"orient_{name}_z",
                f"orient_{name}_w",
            )

    if "gt" in available:
        before = len(available["gt"])
        available["gt"] = filter_large_yaw_jumps(available["gt"], args.max_jump_rad)
        after = len(available["gt"])
        print(f"GT yaw jump filter: removed {before - after} samples (threshold={args.max_jump_rad:.3f} rad)")

    if not available:
        raise ValueError(
            "No supported quaternion orientation data found. Expected columns like "
            "t_orient_liosam_x, orient_liosam_x, ... or t_orient_gt_x, orient_gt_x, ..."
        )

    reference_name = args.reference if args.reference in available else next(iter(available))
    if reference_name not in available:
        raise ValueError(f"Reference {args.reference!r} is not available in the CSV.")

    print(f"Available yaw trajectories: {', '.join(sorted(available))}")
    print(f"Using {reference_name} as the reference for yaw ATE/RPE")

    for name, trajectory in available.items():
        if name == reference_name:
            continue

        overlap_start = max(available[reference_name]["time"].min(), trajectory["time"].min())
        overlap_end = min(available[reference_name]["time"].max(), trajectory["time"].max())
        if overlap_start >= overlap_end:
            print(f"Skipping {name}: no common time interval with {reference_name}.")
            continue

        ref_window = available[reference_name][
            available[reference_name]["time"].between(overlap_start, overlap_end)
        ].copy()
        cand_window = trajectory[trajectory["time"].between(overlap_start, overlap_end)].copy()
        if ref_window.empty or cand_window.empty:
            print(f"Skipping {name}: empty overlap window.")
            continue

        query_times = ref_window["time"].to_numpy()
        ref_yaw = interpolate_yaw(ref_window, query_times, "yaw_unwrapped")
        cand_yaw = interpolate_yaw(cand_window, query_times, "yaw_unwrapped")

        yaw_error = cand_yaw - ref_yaw
        yaw_diff_ref = np.diff(ref_yaw)
        yaw_diff_cand = np.diff(cand_yaw)
        rpe_yaw = yaw_diff_cand - yaw_diff_ref

        comparison = pd.DataFrame(
            {
                "time": query_times,
                f"{reference_name}_yaw_rad": ref_yaw,
                f"{name}_yaw_rad": cand_yaw,
                f"yaw_error_{name}_{reference_name}_rad": yaw_error,
                f"yaw_error_{name}_{reference_name}_deg": np.rad2deg(yaw_error),
            }
        )
        comparison[f"rpe_yaw_{name}_{reference_name}_rad"] = np.nan
        comparison[f"rpe_yaw_{name}_{reference_name}_deg"] = np.nan
        comparison.iloc[1:, comparison.columns.get_loc(f"rpe_yaw_{name}_{reference_name}_rad")] = rpe_yaw
        comparison.iloc[1:, comparison.columns.get_loc(f"rpe_yaw_{name}_{reference_name}_deg")] = np.rad2deg(rpe_yaw)

        output_file = args.output or args.csv_file.with_name(
            f"{args.csv_file.stem}_{reference_name}_yaw_ate_rpe.csv"
        )
        comparison.to_csv(output_file, index=False)

        ate_rmse = rmse(yaw_error)
        rpe_rmse = rmse(rpe_yaw)
        max_abs_yaw_error = float(np.max(np.abs(yaw_error)))
        max_abs_yaw_rpe = float(np.max(np.abs(rpe_yaw)))

        print(f"Comparison: {reference_name} vs {name}")
        print(f"  Common interval: [{overlap_start:.6f}, {overlap_end:.6f}] s")
        print(f"  Yaw ATE RMSE: {ate_rmse:.6f} rad ({np.rad2deg(ate_rmse):.3f} deg)")
        print(f"  Max absolute yaw error: {max_abs_yaw_error:.6f} rad ({np.rad2deg(max_abs_yaw_error):.3f} deg)")
        print(f"  Yaw RPE RMSE: {rpe_rmse:.6f} rad ({np.rad2deg(rpe_rmse):.3f} deg)")
        print(f"  Max absolute yaw RPE: {max_abs_yaw_rpe:.6f} rad ({np.rad2deg(max_abs_yaw_rpe):.3f} deg)")
        print(f"  Output written to: {output_file}")


if __name__ == "__main__":
    main()
