from pathlib import Path
import requests

def ensure_dir(path: str) -> None:
    Path(path).mkdir(parents=True, exist_ok=True)

def download_file(url: str, output_path: str) -> None:
    response = requests.get(url, timeout=120)
    response.raise_for_status()

    with open(output_path, "wb") as f:
        f.write(response.content)