import argparse
import csv
import json
from pathlib import Path

from src.analysis.loader import load_json_results
from src.analysis.stats import per_video_stats, aggregate_stats
from src.analysis.plots import plot_confidence_over_time, plot_summary_bar


def save_csv(all_stats: list[dict], path: str) -> None:
    fields = [
        "video", "model", "fps", "total_frames", "detected_frames",
        "missed_frames", "detection_rate", "mean_confidence",
        "mean_confidence_detected_only", "min_confidence", "max_confidence",
        "stdev_confidence", "conf_threshold",
    ]
    with open(path, "w", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=fields)
        writer.writeheader()
        for s in all_stats:
            writer.writerow({k: s[k] for k in fields})


def print_table(all_stats: list[dict], agg: dict) -> None:
    header = f"{'Video':<20} {'Frames':>7} {'Detected':>9} {'Det.Rate':>9} {'MeanConf':>9} {'StdConf':>8}"
    print(header)
    print("-" * len(header))
    for s in all_stats:
        print(
            f"{s['video']:<20} {s['total_frames']:>7} {s['detected_frames']:>9} "
            f"{s['detection_rate']:>8.1%} {s['mean_confidence']:>9.4f} "
            f"{s['stdev_confidence']:>8.4f}"
        )
    print("-" * len(header))
    print(
        f"{'TOTAL / MEAN':<20} {agg['total_frames']:>7} {agg['total_detected']:>9} "
        f"{agg['overall_detection_rate']:>8.1%} {agg['mean_confidence_across_videos']:>9.4f} "
        f"{agg['stdev_confidence_across_videos']:>8.4f}"
    )


def main():
    parser = argparse.ArgumentParser(
        description="Analyze RT-DETRv2 JSON detection outputs."
    )
    parser.add_argument("--input", default="data/json_out", help="Directory of JSON output files (default: data/json_out)")
    parser.add_argument("--output", default="results", help="Output directory (default: results)")
    parser.add_argument("--no-plots", action="store_true", help="Skip plot generation")
    args = parser.parse_args()

    raw = load_json_results(args.input)
    if not raw:
        print(f"No JSON files found in: {args.input}")
        return

    all_stats = [per_video_stats(d) for d in raw]
    agg = aggregate_stats(all_stats)

    print_table(all_stats, agg)

    Path(args.output).mkdir(parents=True, exist_ok=True)

    csv_path = str(Path(args.output) / "detection_results.csv")
    save_csv(all_stats, csv_path)
    print(f"\nCSV saved: {csv_path}")

    agg_path = str(Path(args.output) / "aggregate.json")
    with open(agg_path, "w") as f:
        json.dump(agg, f, indent=2)
    print(f"Aggregate JSON saved: {agg_path}")

    if not args.no_plots:
        plots_dir = str(Path(args.output) / "plots")
        plot_confidence_over_time(all_stats, plots_dir)
        plot_summary_bar(all_stats, plots_dir)
        print(f"Plots saved: {plots_dir}/")


if __name__ == "__main__":
    main()
