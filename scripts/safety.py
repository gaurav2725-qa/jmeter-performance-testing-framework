"""Shared safe defaults and load-limit validation."""

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SAFETY_FILE = ROOT / "config" / "safety.json"


def load_safety():
    with SAFETY_FILE.open(encoding="utf-8") as safety_file:
        return json.load(safety_file)


def validate_load(threads, duration_seconds, safety=None):
    safety = safety or load_safety()
    limits = safety["load"]
    if type(threads) is not int or not limits["min_threads"] <= threads <= limits["max_threads"]:
        raise ValueError(
            f"threads must be between {limits['min_threads']} and {limits['max_threads']}"
        )
    if type(duration_seconds) is not int or not limits["min_duration_seconds"] <= duration_seconds <= limits["max_duration_seconds"]:
        raise ValueError(
            "duration_seconds must be between "
            f"{limits['min_duration_seconds']} and {limits['max_duration_seconds']}"
        )