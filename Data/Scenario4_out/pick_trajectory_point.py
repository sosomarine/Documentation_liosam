#!/usr/bin/env python3
"""Interactively inspect covariance and XY trajectory CSV points."""

import argparse
import csv
from pathlib import Path

import matplotlib.pyplot as plt


def read_csv(path: Path) -> list[dict[str, str]]:
    with path.open(newline="") as csv_file:
        rows = list(csv.DictReader(csv_file))
    if not rows:
        raise ValueError(f"No data rows found in {path}")
    return rows


def numeric_series(
    rows: list[dict[str, str]], time_column: str, value_column: str
) -> tuple[list[float], list[float], list[int]]:
    times = []
    values = []
    row_indices = []
    for index, row in enumerate(rows):
        if not row.get(time_column) or not row.get(value_column):
            continue
        times.append(float(row[time_column]))
        values.append(float(row[value_column]))
        row_indices.append(index)
    if not times:
        raise ValueError(f"No numeric values found for {time_column}/{value_column}")
    return times, values, row_indices


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Click a covariance or XY trajectory point to inspect its CSV row."
    )
    parser.add_argument(
        "covariance_csv",
        nargs="?",
        type=Path,
        default=Path(__file__).with_name("cov_xyz.csv"),
        help="Covariance CSV file (default: cov_xyz.csv)",
    )
    parser.add_argument(
        "position_csv",
        nargs="?",
        type=Path,
        default=Path(__file__).with_name("pos_xy.csv"),
        help="XY position CSV file (default: pos_xy.csv)",
    )
    args = parser.parse_args()

    try:
        covariance_rows = read_csv(args.covariance_csv)
        position_rows = read_csv(args.position_csv)
        covariance_time, covariance_x, covariance_x_rows = numeric_series(
            covariance_rows, "t_cov_x", "cov_x"
        )
        covariance_y_time, covariance_y, covariance_y_rows = numeric_series(
            covariance_rows, "t_cov_y", "cov_y"
        )
        covariance_z_time, covariance_z, covariance_z_rows = numeric_series(
            covariance_rows, "t_cov_z", "cov_z"
        )
        covariance_values = {"cov_x": covariance_x, "cov_y": covariance_y, "cov_z": covariance_z}
        position_x_time, position_x_liosam, position_x_liosam_rows = numeric_series(
            position_rows, "t_pose_x_liosam", "pose_x_liosam"
        )
        position_y_time, position_y_liosam, position_y_liosam_rows = numeric_series(
            position_rows, "t_pose_y_liosam", "pose_y_liosam"
        )
        position_x_gps, position_x_gps_values, position_x_gps_rows = numeric_series(
            position_rows, "t_pose_x_gps", "pose_x_gps"
        )
        position_y_gps, position_y_gps_values, position_y_gps_rows = numeric_series(
            position_rows, "t_pose_y_gps", "pose_y_gps"
        )
    except ValueError as error:
        parser.error(f"CSV values must contain numbers: {error}")
    except KeyError as error:
        parser.error(f"Missing expected column: {error}")

    figure, (covariance_axis, position_x_axis, position_y_axis) = plt.subplots(
        1, 3, figsize=(19, 6)
    )
    covariance_colors = {"cov_x": "#176b87", "cov_y": "#d1495b", "cov_z": "#edae49"}
    covariance_times = {
        "cov_x": covariance_time,
        "cov_y": covariance_y_time,
        "cov_z": covariance_z_time,
    }
    for name, values in covariance_values.items():
        covariance_axis.plot(
            covariance_times[name],
            values,
            marker="o",
            markersize=3,
            linewidth=1,
            label=name,
            color=covariance_colors[name],
        )
    covariance_axis.set_xlabel("time")
    covariance_axis.set_ylabel("covariance")
    covariance_axis.set_title("Covariances")
    covariance_axis.legend()
    covariance_axis.grid(True, alpha=0.25)

    position_x_axis.plot(position_x_gps, position_x_gps_values, color="#edae49", label="pos x GPS")
    position_x_axis.scatter(position_x_gps, position_x_gps_values, color="#edae49", s=10)
    position_x_axis.plot(position_x_time, position_x_liosam, color="#176b87", label="pos x LIO-SAM")
    position_x_axis.scatter(position_x_time, position_x_liosam, color="#176b87", s=10)
    position_x_axis.set_xlabel("time")
    position_x_axis.set_ylabel("pos x")
    position_x_axis.set_title("Position X")
    position_x_axis.legend()
    position_x_axis.grid(True, alpha=0.25)

    position_y_axis.plot(position_y_gps, position_y_gps_values, color="#edae49", label="pos y GPS")
    position_y_axis.scatter(position_y_gps, position_y_gps_values, color="#edae49", s=10)
    position_y_axis.plot(position_y_time, position_y_liosam, color="#d1495b", label="pos y LIO-SAM")
    position_y_axis.scatter(position_y_time, position_y_liosam, color="#d1495b", s=10)
    position_y_axis.set_xlabel("time")
    position_y_axis.set_ylabel("pos y")
    position_y_axis.set_title("Position Y")
    position_y_axis.legend()
    position_y_axis.grid(True, alpha=0.25)
    figure.tight_layout()

    covariance_marker, = covariance_axis.plot([], [], "o", color="#d1495b", markersize=8, zorder=3)
    position_x_marker_gps, = position_x_axis.plot(
        [], [], "o", color="#edae49", markersize=8, zorder=3
    )
    position_x_marker_liosam, = position_x_axis.plot(
        [], [], "o", color="#176b87", markersize=8, zorder=3
    )
    position_y_marker_gps, = position_y_axis.plot(
        [], [], "o", color="#edae49", markersize=8, zorder=3
    )
    position_y_marker_liosam, = position_y_axis.plot(
        [], [], "o", color="#d1495b", markersize=8, zorder=3
    )
    annotations = {
        axis: axis.annotate(
            "",
            xy=(0, 0),
            xytext=(12, 12),
            textcoords="offset points",
            bbox={"boxstyle": "round", "fc": "white", "ec": "#d1495b", "alpha": 0.95},
            arrowprops={"arrowstyle": "->", "color": "#d1495b"},
        )
        for axis in (covariance_axis, position_x_axis, position_y_axis)
    }
    for annotation in annotations.values():
        annotation.set_visible(False)

    def on_click(event) -> None:
        if event.inaxes not in (covariance_axis, position_x_axis, position_y_axis):
            return
        if event.xdata is None or event.ydata is None:
            return

        if event.inaxes is covariance_axis:
            index = min(
                range(len(covariance_time)),
                key=lambda candidate: abs(covariance_time[candidate] - event.xdata),
            )
            row = covariance_rows[covariance_x_rows[index]]
            position_index = min(
                range(len(position_x_time)),
                key=lambda candidate: abs(position_x_time[candidate] - covariance_time[index]),
            )
            covariance_marker.set_data(
                [covariance_time[index]], [covariance_values["cov_x"][index]]
            )
            annotation = annotations[covariance_axis]
            annotation.xy = (covariance_time[index], covariance_values["cov_x"][index])
            details = [
                f"cov x: {row['cov_x']}",
                f"cov y: {row['cov_y']}",
                f"cov z: {row['cov_z']}",
                f"pos x: {position_rows[position_x_liosam_rows[position_index]]['pose_x_liosam']}",
                f"pos y: {position_rows[position_y_liosam_rows[position_index]]['pose_y_liosam']}",
            ]
        elif event.inaxes is position_x_axis:
            index = min(
                range(len(position_x_time)),
                key=lambda candidate: abs(position_x_time[candidate] - event.xdata),
            )
            row = position_rows[position_x_liosam_rows[index]]
            gps_index = min(
                range(len(position_x_gps)),
                key=lambda candidate: abs(position_x_gps[candidate] - position_x_time[index]),
            )
            position_x_marker_gps.set_data([position_x_gps[index]], [position_x_gps_values[index]])
            position_x_marker_liosam.set_data([position_x_time[index]], [position_x_liosam[index]])
            annotation = annotations[position_x_axis]
            annotation.xy = (position_x_time[index], position_x_liosam[index])
            details = [
                f"pos x GPS: {position_x_gps_values[gps_index]}",
                f"pos x LIO-SAM: {row['pose_x_liosam']}",
                f"time: {row['t_pose_x_liosam']}",
            ]
        else:
            index = min(
                range(len(position_y_time)),
                key=lambda candidate: abs(position_y_time[candidate] - event.xdata),
            )
            row = position_rows[position_y_liosam_rows[index]]
            gps_index = min(
                range(len(position_y_gps)),
                key=lambda candidate: abs(position_y_gps[candidate] - position_y_time[index]),
            )
            position_y_marker_gps.set_data([position_y_gps[index]], [position_y_gps_values[index]])
            position_y_marker_liosam.set_data([position_y_time[index]], [position_y_liosam[index]])
            annotation = annotations[position_y_axis]
            annotation.xy = (position_y_time[index], position_y_liosam[index])
            details = [
                f"pos y GPS: {position_y_gps_values[gps_index]}",
                f"pos y LIO-SAM: {row['pose_y_liosam']}",
                f"time: {row['t_pose_y_liosam']}",
            ]

        annotation.set_text("row: " + str(index) + "\n" + "\n".join(details))
        annotation.set_visible(True)
        print("Selected row:")
        for column, value in row.items():
            print(f"  {column}: {value}")
        figure.canvas.draw_idle()

    figure.canvas.mpl_connect("button_press_event", on_click)
    plt.show()


if __name__ == "__main__":
    main()