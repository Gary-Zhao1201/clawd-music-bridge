"""
Apple Music playback state detector for Windows.

Uses the WinRT SMTC API to detect whether Apple Music is actively playing.

Key insight: Apple Music on Windows always reports PlaybackStatus=Stopped (4),
so we use `controls.is_pause_enabled` as the playing indicator.
"""

import asyncio
from typing import Optional
from dataclasses import dataclass

APPLE_MUSIC_PREFIX = "AppleInc.AppleMusicWin_"


@dataclass
class MediaInfo:
    """Current media playback information."""

    app_name: str = ""
    title: str = ""
    artist: str = ""
    is_pause_enabled: bool = False
    position_sec: float = 0.0
    duration_sec: float = 0.0

    @property
    def is_playing(self) -> bool:
        """True when music is actively playing (can pause = currently playing)."""
        return self.is_pause_enabled


async def _get_media_info_async() -> Optional[MediaInfo]:
    """Async: query the Windows SMTC for current media session info."""
    try:
        from winrt.windows.media.control import (
            GlobalSystemMediaTransportControlsSessionManager,
        )

        sessions = await GlobalSystemMediaTransportControlsSessionManager.request_async()
        session = sessions.get_current_session()
        if session is None:
            return None

        source = session.source_app_user_model_id or ""

        # Controls tell us the real playback state
        info = session.get_playback_info()
        controls = info.controls

        # Get media properties
        try:
            props_result = await session.try_get_media_properties_async()
            title = props_result.title or ""
            artist = props_result.artist or ""
        except Exception:
            title = ""
            artist = ""

        # Timeline for position tracking
        try:
            timeline = session.get_timeline_properties()
            pos = timeline.position.total_seconds()
            dur = timeline.end_time.total_seconds()
        except Exception:
            pos = 0.0
            dur = 0.0

        return MediaInfo(
            app_name=source,
            title=title,
            artist=artist,
            is_pause_enabled=controls.is_pause_enabled,
            position_sec=pos,
            duration_sec=dur,
        )
    except Exception:
        return None


def get_now_playing() -> Optional[MediaInfo]:
    """
    Get Apple Music playback info. Returns None if Apple Music is not the
    active media source, or if no media session exists.
    """
    try:
        result = asyncio.run(_get_media_info_async())
    except Exception:
        return None

    if result is None:
        return None

    # Only react to Apple Music
    if APPLE_MUSIC_PREFIX in result.app_name:
        return result

    return None
