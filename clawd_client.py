"""
Clawd on Desk HTTP API client.

The Clawd pet exposes a simple HTTP API on localhost:23333.
Valid states: idle, thinking, working, error, sleeping, attention,
              juggling, sweeping, carrying, notification
"""

import json
import urllib.request
import urllib.error
from typing import Optional

CLAWD_URL = "http://127.0.0.1:23333/state"

# Known valid states for the Clawd pet
VALID_STATES = {
    "idle", "thinking", "working", "error", "sleeping",
    "attention", "juggling", "sweeping", "carrying", "notification",
}


def get_state() -> dict:
    """Query the current state of the Clawd pet."""
    try:
        req = urllib.request.Request(CLAWD_URL, method="GET")
        with urllib.request.urlopen(req, timeout=3) as resp:
            data = json.loads(resp.read().decode())
        return data
    except (urllib.error.URLError, json.JSONDecodeError, OSError):
        return {"ok": False, "error": "connection failed"}


def set_state(state: str, **kwargs) -> bool:
    """
    Send a state change to the Clawd pet.

    Args:
        state: One of the valid states (idle, working, attention, etc.)
        **kwargs: Additional fields to pass (hint, source, message, etc.)

    Returns:
        True if the state was accepted, False otherwise.
    """
    if state not in VALID_STATES:
        print(f"[clawd] Warning: '{state}' is not a known valid state")
        # Still send it — API may accept unknown states in future

    body = {"state": state, **kwargs}

    try:
        data = json.dumps(body).encode("utf-8")
        req = urllib.request.Request(
            CLAWD_URL,
            data=data,
            method="POST",
            headers={"Content-Type": "application/json"},
        )
        with urllib.request.urlopen(req, timeout=3) as resp:
            result_text = resp.read().decode().strip()
        # API returns plain "ok" on success (not JSON)
        ok = result_text == "ok"
        if ok:
            print(f"[clawd] State set to '{state}'")
        else:
            print(f"[clawd] Failed to set state '{state}': {result_text}")
        return ok
    except (urllib.error.URLError, json.JSONDecodeError, OSError) as e:
        print(f"[clawd] Connection error: {e}")
        return False


def is_connected() -> bool:
    """Check if the Clawd pet is running and reachable."""
    result = get_state()
    return result.get("ok", False)
