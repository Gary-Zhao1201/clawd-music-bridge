#!/usr/bin/env python
"""
Apple Music -> Clawd on Desk bridge v2.

Monitors Apple Music playback and shows the Clawd pet's headphones-groove
animation while music is playing.

Key insight: Clawd theme maps `juggling` state → headphones-groove SVG.
`juggling` is NOT a oneshot (no auto-return) and NOT in autoReturn timers,
so the animation persists until we explicitly switch back to idle.

Recovery: When Claude works, Clawd's working session takes priority over
juggling (same priority=4, but working came later). After Claude finishes,
Clawd resolves to idle since our juggling was set directly (bypassed session
management). To recover, we re-send juggling EVERY poll during playback.
Clawd's internal setState deduplicates when already showing juggling, so
this is cheap — but it guarantees recovery when Clawd drops to idle.

Usage:
    python music_monitor.py              # foreground with log output
    pythonw music_monitor.py             # background (Windows, no console)
"""

import time
import sys
import os

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from clawd_client import set_state, is_connected
from media_detector import get_now_playing

# ---------------------------------------------------------------------------
# Configuration
# ---------------------------------------------------------------------------

POLL_INTERVAL = 2           # seconds between checks
# "juggling" state maps to headphones-groove SVG in Clawd theme.
# Priority=4 (same as working), NOT oneshot, NOT in autoReturn.
HEADPHONES_STATE = "juggling"
HEADPHONES_SVG = "clawd-headphones-groove.svg"

# Log suppression: during steady playback, only log every N seconds
# to avoid spamming the console. State changes always log.
LOG_INTERVAL = 30           # seconds between heartbeat logs


def log(msg: str) -> None:
    ts = time.strftime("%H:%M:%S")
    safe = msg.encode("ascii", errors="replace").decode("ascii")
    print(f"[{ts}] {safe}", flush=True)


def main() -> None:
    log("=== Apple Music -> Clawd bridge v3 ===")

    if not is_connected():
        log("WARNING: Clawd pet not reachable on http://127.0.0.1:23333")
        log("Make sure Clawd on Desk is running.")
    else:
        log("Clawd pet connected [OK]")

    was_playing = False
    last_log_time = 0.0
    last_position = 0.0

    while True:
        try:
            music = get_now_playing()
        except Exception as e:
            log(f"Error detecting media: {e}")
            music = None

        if music is not None and music.is_pause_enabled:
            # Track position changes as extra confirmation
            if music.position_sec != last_position:
                last_position = music.position_sec

            if not was_playing:
                song = f"{music.title} -- {music.artist}" if music.title else "(unknown)"
                log(f"[PLAY] {song}")
                was_playing = True

            # Re-send juggling EVERY poll during playback.
            # - If Clawd is already showing juggling: setState deduplicates (cheap no-op)
            # - If Clawd dropped to idle (e.g. Claude finished working): this recovers it
            # Use svg param so the override survives Clawd's session resolution.
            set_state(HEADPHONES_STATE, svg=HEADPHONES_SVG)

            # Periodic heartbeat log
            if time.time() - last_log_time >= LOG_INTERVAL:
                song = f"{music.title} -- {music.artist}" if music.title else "(unknown)"
                log(f"[MUSIC] {song}")
                last_log_time = time.time()

        else:
            if was_playing:
                log("[STOP] Music stopped, returning to idle")
                set_state("idle")
                was_playing = False
                last_position = 0.0
                last_log_time = 0.0

        time.sleep(POLL_INTERVAL)


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        log("Bridge stopped by user.")
