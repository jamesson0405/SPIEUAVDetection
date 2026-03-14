import shutil
from pathlib import Path

def enqueue_for_detector(video_path: str, queue_dir: str = "data/outputs/detector_queue") -> str:
    Path(queue_dir).mkdir(parents=True, exist_ok=True)
    destination = Path(queue_dir) / Path(video_path).name
    shutil.copy2(video_path, destination)
    return str(destination)