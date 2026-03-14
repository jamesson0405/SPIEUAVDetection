from src.clients.kling_client import KlingClient

def run_weather_stage(
    input_image_path: str,
    weather_prompt: str,
    model_name: str,
    duration: int,
    aspect_ratio: str
) -> dict:
    client = KlingClient()
    task = client.create_image_to_video_task(
        image_path=input_image_path,
        prompt=weather_prompt,
        model_name=model_name,
        duration=duration,
        aspect_ratio=aspect_ratio
    )
    return task