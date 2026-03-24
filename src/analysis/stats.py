import statistics


def per_video_stats(data: dict) -> dict:
    """Extract per-video detection accuracy and confidence statistics."""
    s = data["summary"]
    frames = data["frames"]

    scores = [f["top_score"] for f in frames if f["detected"]]
    no_detect_count = sum(1 for f in frames if not f["detected"])

    return {
        "video": data["video_name"],
        "model": data["model"],
        "fps": data["fps"],
        "total_frames": s["num_frames"],
        "detected_frames": s["num_detected_frames"],
        "missed_frames": no_detect_count,
        "detection_rate": s["detection_rate"],
        "mean_confidence": s["mean_top_score_all_frames"],
        "mean_confidence_detected_only": s["mean_top_score_detected_frames_only"],
        "min_confidence": min(scores) if scores else None,
        "max_confidence": max(scores) if scores else None,
        "stdev_confidence": statistics.stdev(scores) if len(scores) > 1 else 0.0,
        "conf_threshold": s["conf_threshold"],
        "frame_scores": [f["top_score"] if f["detected"] else 0.0 for f in frames],
    }


def aggregate_stats(all_stats: list[dict]) -> dict:
    """Compute dataset-level summary across all videos."""
    rates = [s["detection_rate"] for s in all_stats]
    means = [s["mean_confidence"] for s in all_stats]
    return {
        "num_videos": len(all_stats),
        "total_frames": sum(s["total_frames"] for s in all_stats),
        "total_detected": sum(s["detected_frames"] for s in all_stats),
        "overall_detection_rate": sum(s["detected_frames"] for s in all_stats)
            / sum(s["total_frames"] for s in all_stats),
        "mean_detection_rate": statistics.mean(rates),
        "mean_confidence_across_videos": statistics.mean(means),
        "stdev_detection_rate": statistics.stdev(rates) if len(rates) > 1 else 0.0,
        "stdev_confidence_across_videos": statistics.stdev(means) if len(means) > 1 else 0.0,
    }
