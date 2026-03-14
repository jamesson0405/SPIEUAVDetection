import argparse
import yaml
from src.pipeline.orchestrator import run_pipeline

def load_yaml(path: str) -> dict:
    with open(path, "r", encoding="utf-8") as f:
        return yaml.safe_load(f)

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--input", required=True, help="Local input image path")
    parser.add_argument("--weather", required=True, choices=["fog", "snow", "rain"])
    parser.add_argument("--with-drone", action="store_true")
    args = parser.parse_args()

    prompts = load_yaml("config/prompts.yaml")
    settings = load_yaml("config/settings.yaml")["defaults"]

    weather_prompt = prompts["weather"][args.weather]
    drone_prompt = prompts["drone"]["default"]

    result = run_pipeline(
        input_image_path=args.input,
        weather=args.weather,
        weather_prompt=weather_prompt,
        drone_prompt=drone_prompt,
        model_name=settings["model_name"],
        duration=settings["duration"],
        aspect_ratio=settings["aspect_ratio"],
        with_drone=args.with_drone
    )

    print("Pipeline completed.")
    print(result)

if __name__ == "__main__":
    main()