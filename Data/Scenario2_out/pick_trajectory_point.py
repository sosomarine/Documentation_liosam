#!/usr/bin/env python3
"""Interactively inspect points in a trajectory CSV file."""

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


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Click a trajectory plot to inspect the nearest CSV row."
    )
    parser.add_argument(
        "csv_file",
        nargs="?",
        type=Path,
        default=Path(__file__).with_name("trajectory_with_yaw.csv"),
        help="CSV file to inspect (default: trajectory_with_yaw.csv)",
    )
    parser.add_argument(
        "--x",
        default="time",
        help="Column for the horizontal axis (default: time)",
    )
    parser.add_argument(
        "--y",
        default="pose_y",
        help="Column for the vertical axis (default: pose_y)",
    )
    args = parser.parse_args()

    rows = read_csv(args.csv_file)
    columns = rows[0].keys()
    for column in (args.x, args.y):
        if column not in columns:
            available = ", ".join(columns)
            parser.error(f"Unknown column '{column}'. Available columns: {available}")

    try:
        x_values = [float(row[args.x]) for row in rows]
        y_values = [float(row[args.y]) for row in rows]
    except ValueError as error:
        parser.error(f"Selected columns must contain numbers: {error}")

    figure, axis = plt.subplots(figsize=(11, 6))
    axis.plot(x_values, y_values, color="#176b87", linewidth=1, alpha=0.7)
    axis.scatter(x_values, y_values, color="#176b87", s=10, alpha=0.65)
    axis.set_xlabel(args.x)
    axis.set_ylabel(args.y)
    axis.set_title("Click a point to inspect its CSV values")
    axis.grid(True, alpha=0.25)
    figure.tight_layout()

    marker, = axis.plot([], [], "o", color="#d1495b", markersize=8, zorder=3)
    annotation = axis.annotate(
        "",
        xy=(0, 0),
        xytext=(12, 12),
        textcoords="offset points",
        bbox={"boxstyle": "round", "fc": "white", "ec": "#d1495b", "alpha": 0.95},
        arrowprops={"arrowstyle": "->", "color": "#d1495b"},
    )
    annotation.set_visible(False)

    def on_click(event) -> None:
        if event.inaxes is not axis or event.xdata is None or event.ydata is None:
            return

        index = min(
            range(len(rows)),
            key=lambda candidate: (x_values[candidate] - event.xdata) ** 2
            + (y_values[candidate] - event.ydata) ** 2,
        )
        row = rows[index]
        marker.set_data([x_values[index]], [y_values[index]])
        annotation.xy = (x_values[index], y_values[index])
        annotation.set_text(
            f"row: {index}\n"
            f"{args.x}: {row[args.x]}\n"
            f"{args.y}: {row[args.y]}\n"
            f"time: {row.get('time', 'not available')}"
        )
        annotation.set_visible(True)
        print("Selected row:")
        for column, value in row.items():
            print(f"  {column}: {value}")
        figure.canvas.draw_idle()

    figure.canvas.mpl_connect("button_press_event", on_click)
    plt.show()


if __name__ == "__main__":
    main()