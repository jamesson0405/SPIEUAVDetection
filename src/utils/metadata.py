import json
from datetime import datetime

def save_metadata(metadata: dict, output_path: str) -> None:
    metadata["saved_at"] = datetime.utcnow().isoformat() + "Z"
    with open(output_path, "w", encoding="utf-8") as f:
        json.dump(metadata, f, indent=2)