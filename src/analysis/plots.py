from pathlib import Path
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.ticker as ticker


def plot_confidence_over_time(all_stats: list[dict], output_dir: str) -> None:
    """Plot per-frame top confidence score over time for each video."""
    out = Path(output_dir)
    out.mkdir(parents=True, exist_ok=True)

    for s in all_stats:
        scores = s["frame_scores"]
        fps = s["fps"]
        timestamps = [i / fps for i in range(len(scores))]
        video_name = Path(s["video"]).stem

        fig, ax = plt.subplots(figsize=(10, 3))
        ax.plot(timestamps, scores, linewidth=0.8, color="steelblue")
        ax.axhline(s["conf_threshold"], color="red", linewidth=0.8,
                   linestyle="--", label=f"threshold ({s['conf_threshold']})")
        ax.set_xlabel("Time (s)")
        ax.set_ylabel("Top confidence")
        ax.set_ylim(0, 1.05)
        ax.set_title(f"{video_name}  —  detection rate: {s['detection_rate']:.1%}  "
                     f"mean conf: {s['mean_confidence']:.3f}")
        ax.legend(fontsize=8)
        ax.yaxis.set_major_formatter(ticker.PercentFormatter(xmax=1))
        fig.tight_layout()
        fig.savefig(out / f"{video_name}_confidence.png", dpi=150)
        plt.close(fig)


def plot_summary_bar(all_stats: list[dict], output_dir: str) -> None:
    """Bar chart comparing mean confidence and detection rate across videos."""
    out = Path(output_dir)
    out.mkdir(parents=True, exist_ok=True)

    labels = [Path(s["video"]).stem for s in all_stats]
    conf = [s["mean_confidence"] for s in all_stats]
    rate = [s["detection_rate"] for s in all_stats]

    x = range(len(labels))
    fig, ax1 = plt.subplots(figsize=(10, 4))

    bars = ax1.bar(x, conf, width=0.4, align="center", color="steelblue",
                   label="Mean confidence")
    ax1.set_ylabel("Mean confidence")
    ax1.set_ylim(0, 1.05)
    ax1.yaxis.set_major_formatter(ticker.PercentFormatter(xmax=1))

    ax2 = ax1.twinx()
    ax2.plot(x, rate, marker="o", color="tomato", linewidth=1.5,
             label="Detection rate")
    ax2.set_ylabel("Detection rate")
    ax2.set_ylim(0, 1.05)
    ax2.yaxis.set_major_formatter(ticker.PercentFormatter(xmax=1))

    ax1.set_xticks(list(x))
    ax1.set_xticklabels(labels, rotation=30, ha="right")
    ax1.set_title("Per-video detection summary (RT-DETRv2)")

    lines1, labels1 = ax1.get_legend_handles_labels()
    lines2, labels2 = ax2.get_legend_handles_labels()
    ax1.legend(lines1 + lines2, labels1 + labels2, loc="lower right", fontsize=8)

    fig.tight_layout()
    fig.savefig(out / "summary_bar.png", dpi=150)
    plt.close(fig)
