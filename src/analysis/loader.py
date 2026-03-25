import json
from pathlib import Path


def load_json_results(json_dir: str) -> list[dict]:
    """Load all JSON detection output files from a directory."""
    results = []
    for path in sorted(Path(json_dir).glob("*.json")):
        with open(path) as f:
            results.append(json.load(f))
    return results
