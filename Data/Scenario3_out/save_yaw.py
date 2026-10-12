"""Calculate yaw from quaternion orientation data in a ROS-exported CSV."""

import argparse
import csv
import math
from pathlib import Path


def save_yaw(input_path: Path, output_path: Path) -> int:
    with input_path.open(newline="") as input_file:
        reader = csv.DictReader(input_file)
        required_columns = {"elapsed time", "timestamp", "topic", "value"}
        if not reader.fieldnames or not required_columns.issubset(reader.fieldnames):
            missing = required_columns - set(reader.fieldnames or [])
            raise ValueError(f"Missing required CSV columns: {', '.join(sorted(missing))}")

        components = {component: [] for component in ("x", "y", "z", "w")}
        for row_number, row in enumerate(reader, start=2):
            component = row["topic"].rsplit(".", maxsplit=1)[-1]
            if component not in {"x", "y", "z", "w"}:
                raise ValueError(
                    f"Row {row_number} is not a quaternion component: {row['topic']}"
                )
            try:
                value = float(row["value"])
            except ValueError as error:
                raise ValueError(f"Invalid value on row {row_number}: {row['value']}") from error
            components[component].append((row["elapsed time"], row["timestamp"], value))

        sample_counts = {component: len(values) for component, values in components.items()}
        if len(set(sample_counts.values())) != 1:
            raise ValueError(f"Quaternion component counts do not match: {sample_counts}")

        rows = []
        for x_sample, y_sample, z_sample, w_sample in zip(
            components["x"], components["y"], components["z"], components["w"]
        ):
            elapsed, timestamp, x = x_sample
            y = y_sample[2]
            z = z_sample[2]
            w = w_sample[2]
            yaw = math.atan2(2 * (w * z + x * y), 1 - 2 * (y * y + z * z))
            rows.append((elapsed, timestamp, yaw))

    with output_path.open("w", newline="") as output_file:
        writer = csv.writer(output_file)
        writer.writerow(("elapsed", "timestamp", "yaw"))
        writer.writerows(rows)

    return len(rows)


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Calculate yaw from quaternion components in a ROS-exported CSV."
    )
    parser.add_argument("input", type=Path, help="Input ROS-exported CSV")
    parser.add_argument("output", type=Path, help="Output CSV containing yaw values")
    args = parser.parse_args()

    row_count = save_yaw(args.input, args.output)
    print(f"Wrote {row_count} yaw values to {args.output}")


if __name__ == "__main__":
    main()