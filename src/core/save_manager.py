"""JSON persistence manager for level progress, high scores, and audio settings."""

from __future__ import annotations

import json
from copy import deepcopy
from pathlib import Path
from typing import Any

from levels import TOTAL_LEVELS, get_levels_for_world
from settings import SAVE_FILE_PATH


DEFAULT_SAVE_DATA: dict[str, Any] = {
    "unlocked_level": 1,
    "bgm_volume": 0.4,
    "sfx_volume": 0.7,
    "muted": False,
    "levels": {str(i): {"high_score": 0, "stars": 0} for i in range(1, TOTAL_LEVELS + 1)},
}


class SaveManager:
    """Handles safe loading and saving of player progress and settings."""

    def __init__(self, file_path: Path | str = SAVE_FILE_PATH) -> None:
        self.file_path = Path(file_path)
        self.data: dict[str, Any] = deepcopy(DEFAULT_SAVE_DATA)
        self.load()

    def load(self) -> dict[str, Any]:
        """Load save file from disk, recovering gracefully if missing or corrupted."""
        if not self.file_path.exists():
            self.data = deepcopy(DEFAULT_SAVE_DATA)
            self.save()
            return self.data

        try:
            raw_text = self.file_path.read_text(encoding="utf-8")
            parsed = json.loads(raw_text)
            if not isinstance(parsed, dict):
                raise ValueError("Save root must be a JSON object")
            self.data = self._merge_with_defaults(parsed)
        except (OSError, json.JSONDecodeError, ValueError, TypeError):
            # Fall back to safe defaults without crashing the game
            self.data = deepcopy(DEFAULT_SAVE_DATA)
            self.save()
        return self.data

    def _merge_with_defaults(self, parsed: dict[str, Any]) -> dict[str, Any]:
        merged = deepcopy(DEFAULT_SAVE_DATA)
        try:
            unlocked = int(parsed.get("unlocked_level", 1))
            merged["unlocked_level"] = max(1, unlocked)
        except (ValueError, TypeError):
            pass

        for vol_key in ("bgm_volume", "sfx_volume"):
            try:
                val = float(parsed.get(vol_key, merged[vol_key]))
                merged[vol_key] = max(0.0, min(1.0, val))
            except (ValueError, TypeError):
                pass

        if isinstance(parsed.get("muted"), bool):
            merged["muted"] = parsed["muted"]

        levels_raw = parsed.get("levels", {})
        if isinstance(levels_raw, dict):
            for lvl_id, default_stats in merged["levels"].items():
                entry = levels_raw.get(lvl_id)
                if isinstance(entry, dict):
                    try:
                        high_score = max(0, int(entry.get("high_score", 0)))
                        stars = max(0, min(3, int(entry.get("stars", 0))))
                        merged["levels"][lvl_id] = {
                            "high_score": high_score,
                            "stars": stars,
                        }
                    except (ValueError, TypeError):
                        merged["levels"][lvl_id] = deepcopy(default_stats)
        return merged

    def save(self) -> bool:
        """Persist current data to disk safely."""
        try:
            self.file_path.parent.mkdir(parents=True, exist_ok=True)
            serialized = json.dumps(self.data, ensure_ascii=False, indent=2)
            self.file_path.write_text(serialized, encoding="utf-8")
            return True
        except OSError:
            return False

    def is_level_unlocked(self, level_id: int) -> bool:
        return level_id <= int(self.data.get("unlocked_level", 1))

    def is_world_unlocked(self, world_id: int) -> bool:
        first_level_id = (world_id - 1) * 3 + 1
        return self.is_level_unlocked(first_level_id)

    def get_level_stats(self, level_id: int) -> dict[str, int]:
        levels = self.data.get("levels", {})
        entry = levels.get(str(level_id), {"high_score": 0, "stars": 0})
        return {
            "high_score": int(entry.get("high_score", 0)),
            "stars": int(entry.get("stars", 0)),
        }

    def get_world_stars(self, world_id: int) -> tuple[int, int]:
        world_levels = get_levels_for_world(world_id)
        earned = sum(self.get_level_stats(lvl["id"])["stars"] for lvl in world_levels)
        return earned, len(world_levels) * 3

    def get_total_stars(self) -> int:
        levels = self.data.get("levels", {})
        return sum(int(item.get("stars", 0)) for item in levels.values())

    def get_max_stars(self) -> int:
        return TOTAL_LEVELS * 3

    def record_level_win(
        self, level_id: int, score: int, stars: int, total_levels: int
    ) -> bool:
        """Update high score, stars, and unlock next level; returns True if new record."""
        key = str(level_id)
        levels = self.data.setdefault("levels", {})
        current = levels.setdefault(key, {"high_score": 0, "stars": 0})

        is_new_record = score > int(current.get("high_score", 0))
        if is_new_record:
            current["high_score"] = int(score)
        current["stars"] = max(int(current.get("stars", 0)), max(0, min(3, int(stars))))

        next_unlock = min(total_levels, level_id + 1)
        if next_unlock > int(self.data.get("unlocked_level", 1)):
            self.data["unlocked_level"] = next_unlock

        self.save()
        return is_new_record

    def set_audio_settings(
        self, bgm_volume: float | None = None, sfx_volume: float | None = None, muted: bool | None = None
    ) -> None:
        if bgm_volume is not None:
            self.data["bgm_volume"] = max(0.0, min(1.0, float(bgm_volume)))
        if sfx_volume is not None:
            self.data["sfx_volume"] = max(0.0, min(1.0, float(sfx_volume)))
        if muted is not None:
            self.data["muted"] = bool(muted)
        self.save()

    def reset_progress(self) -> None:
        audio_backup = {
            "bgm_volume": self.data.get("bgm_volume", 0.4),
            "sfx_volume": self.data.get("sfx_volume", 0.7),
            "muted": self.data.get("muted", False),
        }
        self.data = deepcopy(DEFAULT_SAVE_DATA)
        self.data.update(audio_backup)
        self.save()
