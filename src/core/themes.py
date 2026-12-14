"""Visual theme palettes and ambient configurations for the 4 game worlds."""

from __future__ import annotations

from typing import Any


THEMES: dict[str, dict[str, Any]] = {
    "plains": {
        "name": "青草平原",
        "sky_top": (94, 184, 242),
        "sky_bottom": (214, 241, 255),
        "far_layer": (146, 206, 162),
        "near_layer": (108, 184, 108),
        "ground_top": (92, 184, 68),
        "ground_top_dark": (66, 146, 46),
        "ground_soil": (122, 82, 48),
        "accent": (76, 175, 80),
        "panel_tint": (248, 242, 224),
        "ambient": "clouds",
        "celestial": "sun",
    },
    "desert": {
        "name": "落日沙漠",
        "sky_top": (240, 128, 66),
        "sky_bottom": (252, 198, 172),
        "far_layer": (152, 102, 118),
        "near_layer": (208, 142, 84),
        "ground_top": (235, 192, 108),
        "ground_top_dark": (198, 152, 74),
        "ground_soil": (166, 112, 58),
        "accent": (232, 124, 48),
        "panel_tint": (254, 240, 220),
        "ambient": "dust",
        "celestial": "sunset_sun",
    },
    "tundra": {
        "name": "冰雪冻原",
        "sky_top": (126, 178, 226),
        "sky_bottom": (232, 246, 255),
        "far_layer": (142, 168, 196),
        "near_layer": (176, 202, 224),
        "ground_top": (240, 248, 255),
        "ground_top_dark": (196, 222, 244),
        "ground_soil": (118, 142, 168),
        "accent": (66, 158, 224),
        "panel_tint": (238, 247, 255),
        "ambient": "snow",
        "celestial": "pale_sun",
    },
    "night_castle": {
        "name": "夜晚猪王城堡",
        "sky_top": (18, 28, 64),
        "sky_bottom": (74, 48, 112),
        "far_layer": (42, 46, 78),
        "near_layer": (32, 52, 58),
        "ground_top": (58, 104, 72),
        "ground_top_dark": (42, 76, 54),
        "ground_soil": (66, 68, 78),
        "accent": (156, 102, 224),
        "panel_tint": (236, 232, 248),
        "ambient": "stars",
        "celestial": "moon",
    },
}


def get_theme(theme_key: str) -> dict[str, Any]:
    """Return theme dictionary, falling back to 'plains' if unknown."""
    return THEMES.get(theme_key, THEMES["plains"])
