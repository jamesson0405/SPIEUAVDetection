from pathlib import Path
from src.pipeline.stage_weather import run_weather_stage
from src.pipeline.stage_drone import run_drone_stage_stub
from src.utils.files import ensure_dir, download_file
from src.utils.metadata import save_metadata
from src.clients.kling_client import KlingClient
from src.detector.enqueue import enqueue_for_detector

def run_pipeline(
    input_image_path: str,
    weather: str,
    weather_prompt: str,
    drone_prompt: str,
    model_name: str,
    duration: int,
    aspect_ratio: str,
    with_drone: bool
) -> dict:
    ensure_dir("data/outputs/intermediate")
    ensure_dir("data/outputs/final")
    ensure_dir("data/outputs/logs")

    weather_task = run_weather_stage(
        input_image_path=input_image_path,
        weather_prompt=weather_prompt,
        model_name=model_name,
        duration=duration,
        aspect_ratio=aspect_ratio
    )

    task_id = weather_task.get("task_id") or weather_task.get("id")
    if not task_id:
        raise ValueError(f"Could not find task id in response: {weather_task}")

    client = KlingClient()
    result = client.poll_until_complete(task_id)

    output_url = (
        result.get("video_url")
        or result.get("output_url")
        or result.get("data", {}).get("video_url")
    )
    if not output_url:
        raise ValueError(f"Could not find output video URL in result: {result}")

    base_name = Path(input_image_path).stem
    weather_video_path = f"data/outputs/intermediate/{base_name}_{weather}.mp4"
    download_file(output_url, weather_video_path)

    final_video_path = weather_video_path
    drone_stage_result = None

    if with_drone:
        drone_stage_result = run_drone_stage_stub(result, drone_prompt)

    detector_copy = enqueue_for_detector(final_video_path)

    metadata = {
        "input_image_path": input_image_path,
        "weather": weather,
        "weather_prompt": weather_prompt,
        "drone_prompt": drone_prompt,
        "model_name": model_name,
        "duration": duration,
        "aspect_ratio": aspect_ratio,
        "weather_task_response": weather_task,
        "weather_result": result,
        "drone_stage_result": drone_stage_result,
        "final_video_path": final_video_path,
        "detector_queue_path": detector_copy,
    }

    metadata_path = f"data/outputs/logs/{base_name}_{weather}.json"
    save_metadata(metadata, metadata_path)

    return {
        "final_video_path": final_video_path,
        "metadata_path": metadata_path,
        "detector_queue_path": detector_copy
    }