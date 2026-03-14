import os
import time
import base64
import requests
from dotenv import load_dotenv
from src.utils.auth import generate_kling_token

load_dotenv()


class KlingClient:
    def __init__(self):
        self.base_url = os.getenv("KLING_BASE_URL", "https://api.klingai.com")
        self.session = requests.Session()

    def _headers(self) -> dict:
        token = generate_kling_token()
        return {
            "Authorization": f"Bearer {token}",
            "Content-Type": "application/json",
        }

    def encode_image_base64(self, image_path: str) -> str:
        with open(image_path, "rb") as f:
            return base64.b64encode(f.read()).decode("utf-8")

    def create_image_to_video_task(
        self,
        image_path: str,
        prompt: str,
        model_name: str = "kling-v2-1",
        duration: int = 5,
        aspect_ratio: str = "16:9",
    ) -> dict:
        endpoint = f"{self.base_url}/v1/videos/image2video"
        image_b64 = self.encode_image_base64(image_path)

        payload = {
            "model_name": model_name,
            "image": image_b64,
            "prompt": prompt,
            "duration": duration,
            "aspect_ratio": aspect_ratio,
        }

        backoff_seconds = [5, 10, 20, 40]

        for attempt, wait_time in enumerate(backoff_seconds, start=1):
            response = self.session.post(
                endpoint,
                headers=self._headers(),
                json=payload,
                timeout=60,
            )

            if response.status_code < 400:
                return response.json()

            print(f"[Kling create task] Attempt {attempt} failed: {response.status_code}")
            try:
                print(response.json())
            except Exception:
                print(response.text)

            if response.status_code == 429 and attempt < len(backoff_seconds):
                time.sleep(wait_time)
                continue

            response.raise_for_status()

        raise RuntimeError("Kling task creation failed after retries")

    def query_task(self, task_id: str) -> dict:
        endpoint = f"{self.base_url}/v1/videos/{task_id}"
        response = self.session.get(endpoint, headers=self._headers(), timeout=60)

        if response.status_code >= 400:
            print(f"[Kling query task] HTTP {response.status_code}")
            try:
                print(response.json())
            except Exception:
                print(response.text)

        response.raise_for_status()
        return response.json()

    def poll_until_complete(self, task_id: str, interval: int = 10, max_wait: int = 600) -> dict:
        waited = 0
        while waited < max_wait:
            result = self.query_task(task_id)
            status = str(result.get("status", "")).lower()

            if status in {"succeed", "success", "completed", "done"}:
                return result

            if status in {"failed", "error"}:
                raise RuntimeError(f"Kling task failed: {result}")

            time.sleep(interval)
            waited += interval

        raise TimeoutError("Timed out waiting for Kling task completion")