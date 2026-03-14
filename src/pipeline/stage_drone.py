def run_drone_stage_stub(previous_result: dict, drone_prompt: str) -> dict:
    return {
        "status": "stub",
        "message": "Drone stage not implemented yet. Fill this in once you confirm Kling video modification / reference-to-video endpoint details.",
        "previous_result": previous_result,
        "drone_prompt": drone_prompt
    }