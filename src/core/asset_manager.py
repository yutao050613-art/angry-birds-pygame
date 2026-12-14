"""Asset manager with graceful fallback rendering and synthesized SFX."""

from __future__ import annotations

import array
import math
from pathlib import Path
from typing import Optional

import pygame

from settings import (
    BIRD_SPECS,
    GROUND_GRASS,
    GROUND_GRASS_DARK,
    GROUND_SOIL,
    GROUND_Y,
    IMAGES_DIR,
    MATERIAL_SPECS,
    PIG_SPECS,
    SCREEN_HEIGHT,
    SCREEN_WIDTH,
    SKY_BOTTOM,
    SKY_TOP,
    SOUNDS_DIR,
)


class AssetManager:
    """Loads external images/sounds with try-except and renders crisp fallbacks."""

    def __init__(
        self,
        images_dir: Path | str = IMAGES_DIR,
        sounds_dir: Path | str = SOUNDS_DIR,
    ) -> None:
        self.images_dir = Path(images_dir)
        self.sounds_dir = Path(sounds_dir)
        self._image_cache: dict[tuple, pygame.Surface] = {}
        self._themed_bg_cache: dict[str, object] = {}
        self._sound_cache: dict[str, Optional[pygame.mixer.Sound]] = {}
        self._font_cache: dict[tuple[int, bool], pygame.font.Font] = {}
        self.audio_available = False
        self.muted = False
        self.sfx_volume = 0.7
        self.bgm_volume = 0.4
        self._init_audio()

    def _init_audio(self) -> None:
        try:
            if not pygame.mixer.get_init():
                pygame.mixer.init(frequency=22050, size=-16, channels=1, buffer=512)
            self.audio_available = True
        except pygame.error:
            self.audio_available = False

    def set_volumes(self, bgm_volume: float, sfx_volume: float, muted: bool) -> None:
        self.bgm_volume = max(0.0, min(1.0, bgm_volume))
        self.sfx_volume = max(0.0, min(1.0, sfx_volume))
        self.muted = muted
        effective_sfx = 0.0 if muted else self.sfx_volume
        for snd in self._sound_cache.values():
            if snd is not None:
                try:
                    snd.set_volume(effective_sfx)
                except pygame.error:
                    pass

    def get_font(self, size: int, bold: bool = False) -> pygame.font.Font:
        key = (size, bold)
        if key in self._font_cache:
            return self._font_cache[key]

        font: Optional[pygame.font.Font] = None
        # Prefer direct Windows CJK font files first (avoids pygame sysfont win32 registry TypeError)
        direct_candidates = [
            Path("C:/Windows/Fonts/msyhbd.ttc") if bold else Path("C:/Windows/Fonts/msyh.ttc"),
            Path("C:/Windows/Fonts/msyh.ttc"),
            Path("C:/Windows/Fonts/simhei.ttf"),
            Path("C:/Windows/Fonts/Dengb.ttf") if bold else Path("C:/Windows/Fonts/Deng.ttf"),
            Path("C:/Windows/Fonts/simsun.ttc"),
        ]
        for font_path in direct_candidates:
            if font_path.exists():
                try:
                    font = pygame.font.Font(str(font_path), size)
                    break
                except (pygame.error, OSError):
                    continue

        if font is None:
            for name in ("microsoftyahei", "simhei", "dengxian", "pingfangsc", "arial"):
                try:
                    matched = pygame.font.match_font(name, bold=bold)
                    if matched:
                        font = pygame.font.Font(matched, size)
                        break
                except (pygame.error, OSError, TypeError):
                    continue

        if font is None:
            font = pygame.font.Font(None, size)
        self._font_cache[key] = font
        return font

    def _load_external_image(
        self, filename: str, size: tuple[int, int]
    ) -> Optional[pygame.Surface]:
        path = self.images_dir / filename
        if not path.exists():
            return None
        try:
            img = pygame.image.load(str(path))
            if pygame.display.get_surface() is not None:
                img = img.convert_alpha()
            return pygame.transform.smoothscale(img, size)
        except (pygame.error, OSError, ValueError):
            return None

    def get_themed_background(self, theme_key: str = "plains"):
        if theme_key not in self._themed_bg_cache:
            from src.core.background import ThemedBackground
            self._themed_bg_cache[theme_key] = ThemedBackground(theme_key, self)
        return self._themed_bg_cache[theme_key]

    def get_background(self, theme_key: str = "plains") -> pygame.Surface:
        key = ("background", theme_key, SCREEN_WIDTH, SCREEN_HEIGHT)
        if key in self._image_cache:
            return self._image_cache[key]

        if theme_key == "plains":
            ext = self._load_external_image("background.png", (SCREEN_WIDTH, SCREEN_HEIGHT))
            if ext is not None:
                self._image_cache[key] = ext
                return ext

        from src.core.background import ThemedBackground
        bg = ThemedBackground(theme_key, self)
        surf = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT))
        bg.draw(surf)
        self._image_cache[key] = surf
        return surf

    @staticmethod
    def _shade_color(color: tuple[int, int, int], delta: int) -> tuple[int, int, int]:
        return (
            max(0, min(255, color[0] + delta)),
            max(0, min(255, color[1] + delta)),
            max(0, min(255, color[2] + delta)),
        )

    def get_bird_surface(self, bird_type: str, radius: int, blink: bool = False) -> pygame.Surface:
        key = ("bird", bird_type, radius, blink)
        if key in self._image_cache:
            return self._image_cache[key]

        size = (radius * 2 + 12, radius * 2 + 12)
        ext = self._load_external_image(f"bird_{bird_type}.png", size)
        if ext is not None:
            self._image_cache[key] = ext
            return ext

        surf = pygame.Surface(size, pygame.SRCALPHA)
        cx, cy = size[0] // 2, size[1] // 2
        spec = BIRD_SPECS.get(bird_type, BIRD_SPECS["red"])
        base_color = spec["color"]
        dark_col = self._shade_color(base_color, -45)
        light_col = self._shade_color(base_color, 36)

        if bird_type == "yellow":
            # Triangular speedy silhouette with shading & specular highlight
            pts = [(cx + radius + 2, cy + 4), (cx - radius + 2, cy + radius - 2), (cx - radius + 2, cy - radius + 2), (cx + 2, cy - radius + 1)]
            pygame.draw.polygon(surf, dark_col, pts)
            inner_pts = [(cx + radius - 1, cy + 3), (cx - radius + 4, cy + radius - 4), (cx - radius + 4, cy - radius + 4), (cx + 1, cy - radius + 3)]
            pygame.draw.polygon(surf, base_color, inner_pts)
            pygame.draw.polygon(surf, light_col, [(cx - 4, cy - radius + 5), (cx - radius + 6, cy - radius + 6), (cx - radius + 6, cy - 2), (cx + 2, cy - 5)])
            pygame.draw.ellipse(surf, (252, 238, 165), (cx - 9, cy + 3, 20, 11))
            pygame.draw.polygon(surf, (38, 30, 18), pts, 2)
            pygame.draw.polygon(surf, (45, 40, 30), [(cx - 4, cy - radius + 2), (cx - 12, cy - radius - 4), (cx + 2, cy - radius - 1)])
        elif bird_type == "black":
            # Round bomb body + gradient + fuse
            pygame.draw.line(surf, (95, 70, 48), (cx, cy - radius + 2), (cx + 4, cy - radius - 5), 3)
            pygame.draw.circle(surf, (255, 195, 65), (cx + 5, cy - radius - 5), 5)
            pygame.draw.circle(surf, (255, 115, 35), (cx + 5, cy - radius - 5), 3)
            pygame.draw.circle(surf, dark_col, (cx, cy), radius)
            pygame.draw.circle(surf, base_color, (cx - 1, cy - 1), radius - 2)
            pygame.draw.circle(surf, light_col, (cx - 4, cy - 4), int(radius * 0.65))
            pygame.draw.circle(surf, (112, 116, 128), (cx, cy + 6), int(radius * 0.52))
            pygame.draw.ellipse(surf, (150, 156, 170), (cx - 10, cy - radius + 4, 14, 7))
            pygame.draw.circle(surf, (18, 18, 22), (cx, cy), radius, 2)
        else:
            # Red bird round body + radial shading + crest + tail
            pygame.draw.polygon(surf, (32, 28, 30), [(cx - radius + 2, cy), (cx - radius - 5, cy - 5), (cx - radius - 4, cy + 4)])
            pygame.draw.circle(surf, dark_col, (cx, cy), radius)
            pygame.draw.circle(surf, base_color, (cx - 1, cy - 1), radius - 2)
            pygame.draw.circle(surf, light_col, (cx - 4, cy - 5), int(radius * 0.62))
            pygame.draw.ellipse(surf, (246, 222, 196), (cx - 9, cy + 3, 20, 13))
            pygame.draw.ellipse(surf, (255, 168, 168), (cx - 10, cy - radius + 5, 12, 6))
            pygame.draw.ellipse(surf, base_color, (cx - 4, cy - radius - 4, 10, 8))
            pygame.draw.circle(surf, (92, 16, 16), (cx, cy), radius, 2)

        # Eyes + angry eyebrows + beak
        if blink:
            pygame.draw.line(surf, (25, 20, 20), (cx + 1, cy - 3), (cx + 8, cy - 2), 2)
            pygame.draw.line(surf, (25, 20, 20), (cx + 10, cy - 2), (cx + 16, cy - 3), 2)
        else:
            pygame.draw.circle(surf, (255, 255, 255), (cx + 4, cy - 3), 5)
            pygame.draw.circle(surf, (255, 255, 255), (cx + 12, cy - 3), 5)
            pygame.draw.circle(surf, (20, 20, 24), (cx + 5, cy - 3), 2)
            pygame.draw.circle(surf, (20, 20, 24), (cx + 13, cy - 3), 2)
            pygame.draw.circle(surf, (255, 255, 255), (cx + 6, cy - 4), 1)
            pygame.draw.circle(surf, (255, 255, 255), (cx + 14, cy - 4), 1)
        pygame.draw.line(surf, (25, 20, 20), (cx - 1, cy - 10), (cx + 8, cy - 6), 3)
        pygame.draw.line(surf, (25, 20, 20), (cx + 16, cy - 10), (cx + 8, cy - 6), 3)
        pygame.draw.polygon(
            surf,
            (248, 174, 38),
            [(cx + 8, cy + 1), (cx + 21, cy + 5), (cx + 8, cy + 9)],
        )
        pygame.draw.polygon(
            surf,
            (168, 96, 12),
            [(cx + 8, cy + 1), (cx + 21, cy + 5), (cx + 8, cy + 9)],
            1,
        )

        self._image_cache[key] = surf
        return surf

    def get_pig_surface(
        self, pig_type: str, radius: int, damaged: bool = False, blink: bool = False
    ) -> pygame.Surface:
        key = ("pig", pig_type, radius, damaged, blink)
        if key in self._image_cache:
            return self._image_cache[key]

        suffix = "_damaged" if damaged else ""
        size = (radius * 2 + 8, radius * 2 + 12)
        ext = self._load_external_image(f"pig_{pig_type}{suffix}.png", size)
        if ext is not None:
            self._image_cache[key] = ext
            return ext

        surf = pygame.Surface(size, pygame.SRCALPHA)
        cx, cy = size[0] // 2, size[1] // 2 + 2

        # Ears
        pygame.draw.circle(surf, (108, 194, 68), (cx - radius + 5, cy - radius + 7), 6)
        pygame.draw.circle(surf, (62, 128, 38), (cx - radius + 5, cy - radius + 7), 6, 1)
        pygame.draw.circle(surf, (108, 194, 68), (cx + radius - 5, cy - radius + 7), 6)
        pygame.draw.circle(surf, (62, 128, 38), (cx + radius - 5, cy - radius + 7), 6, 1)

        # Gradient body + top-left highlight
        pygame.draw.circle(surf, (94, 176, 56), (cx, cy), radius)
        pygame.draw.circle(surf, (122, 212, 78), (cx - 1, cy - 1), radius - 2)
        pygame.draw.circle(surf, (148, 230, 102), (cx - 4, cy - 4), int(radius * 0.62))
        pygame.draw.ellipse(surf, (186, 245, 148), (cx - 10, cy - radius + 5, 14, 6))
        pygame.draw.circle(surf, (56, 118, 34), (cx, cy), radius, 2)

        # Eyes
        for ex in (cx - 8, cx + 8):
            if blink:
                pygame.draw.line(surf, (38, 72, 24), (ex - 4, cy - 3), (ex + 4, cy - 3), 2)
            else:
                pygame.draw.circle(surf, (255, 255, 255), (ex, cy - 4), 5)
                pygame.draw.circle(surf, (20, 24, 20), (ex, cy - 4), 2)
                pygame.draw.circle(surf, (255, 255, 255), (ex + 1, cy - 5), 1)
            if damaged:
                pygame.draw.line(surf, (105, 44, 118), (ex - 5, cy + 2), (ex + 5, cy + 2), 2)

        # Snout
        pygame.draw.ellipse(surf, (164, 236, 116), (cx - 8, cy - 1, 16, 12))
        pygame.draw.ellipse(surf, (62, 128, 38), (cx - 8, cy - 1, 16, 12), 1)
        pygame.draw.circle(surf, (42, 86, 26), (cx - 3, cy + 5), 2)
        pygame.draw.circle(surf, (42, 86, 26), (cx + 3, cy + 5), 2)

        # Accessories by pig type
        if pig_type == "helmet":
            pygame.draw.arc(surf, (192, 204, 216), (cx - radius, cy - radius - 2, radius * 2, radius + 4), 0.1, math.pi - 0.1, 7)
            pygame.draw.arc(surf, (118, 128, 140), (cx - radius, cy - radius - 2, radius * 2, radius + 4), 0.1, math.pi - 0.1, 2)
        elif pig_type == "king":
            crown = [
                (cx - 13, cy - radius + 4),
                (cx - 10, cy - radius - 7),
                (cx - 4, cy - radius),
                (cx, cy - radius - 9),
                (cx + 4, cy - radius),
                (cx + 10, cy - radius - 7),
                (cx + 13, cy - radius + 4),
            ]
            pygame.draw.polygon(surf, (255, 214, 52), crown)
            pygame.draw.polygon(surf, (175, 125, 15), crown, 2)
            pygame.draw.circle(surf, (220, 46, 56), (cx, cy - radius + 1), 2)

        if damaged:
            pygame.draw.line(surf, (120, 48, 92), (cx - 11, cy - 11), (cx - 5, cy - 7), 2)

        self._image_cache[key] = surf
        return surf

    def get_block_surface(
        self, material: str, width: int, height: int, damaged: bool = False
    ) -> pygame.Surface:
        key = ("block", material, width, height, damaged)
        if key in self._image_cache:
            return self._image_cache[key]

        suffix = "_damaged" if damaged else "_intact"
        ext = self._load_external_image(f"{material}{suffix}.png", (width, height))
        if ext is not None:
            self._image_cache[key] = ext
            return ext

        spec = MATERIAL_SPECS.get(material, MATERIAL_SPECS["wood"])
        surf = pygame.Surface((width, height), pygame.SRCALPHA)
        base_color = spec["color"]
        border_color = spec["border"]

        # Vertical gradient fill
        top_col = self._shade_color(base_color, 22)
        bot_col = self._shade_color(base_color, -22)
        inner = pygame.Surface((width, height), pygame.SRCALPHA)
        for y in range(height):
            t = y / max(1, height - 1)
            col = (
                int(top_col[0] + (bot_col[0] - top_col[0]) * t),
                int(top_col[1] + (bot_col[1] - top_col[1]) * t),
                int(top_col[2] + (bot_col[2] - top_col[2]) * t),
            )
            pygame.draw.line(inner, col, (0, y), (width, y))
        mask = pygame.Surface((width, height), pygame.SRCALPHA)
        pygame.draw.rect(mask, (255, 255, 255, 255), (0, 0, width, height), border_radius=3)
        inner.blit(mask, (0, 0), special_flags=pygame.BLEND_RGBA_MIN)
        surf.blit(inner, (0, 0))

        # Top/left highlight bevel + bottom/right shadow bevel
        hi = self._shade_color(base_color, 44)
        sh = self._shade_color(base_color, -38)
        pygame.draw.line(surf, hi, (2, 2), (width - 3, 2), 2)
        pygame.draw.line(surf, hi, (2, 2), (2, height - 3), 2)
        pygame.draw.line(surf, sh, (2, height - 3), (width - 3, height - 3), 2)
        pygame.draw.line(surf, sh, (width - 3, 2), (width - 3, height - 3), 2)

        if material == "wood":
            grain = (146, 90, 36)
            if width >= height:
                for gy in range(6, height - 4, 7):
                    pygame.draw.line(surf, grain, (5, gy), (width - 5, gy), 1)
            else:
                for gx in range(6, width - 4, 7):
                    pygame.draw.line(surf, grain, (gx, 5), (gx, height - 5), 1)
        elif material == "ice":
            pygame.draw.line(surf, (235, 252, 255), (5, 5), (min(width - 5, 26), min(height - 5, 26)), 2)
            pygame.draw.line(surf, (220, 246, 255), (12, 4), (min(width - 4, 30), min(height - 4, 22)), 1)
            pygame.draw.rect(surf, (205, 242, 255), (3, 3, width - 6, height - 6), 1, border_radius=2)
        elif material == "stone":
            for sx in range(9, width - 5, 14):
                for sy in range(9, height - 5, 14):
                    pygame.draw.circle(surf, (104, 108, 116), (sx, sy), 2)
                    pygame.draw.circle(surf, (166, 172, 182), (sx - 1, sy - 1), 1)

        pygame.draw.rect(surf, border_color, (0, 0, width, height), 2, border_radius=3)

        if damaged:
            crack_color = (45, 35, 30) if material != "ice" else (245, 252, 255)
            mx, my = width // 2, height // 2
            pygame.draw.lines(
                surf,
                crack_color,
                False,
                [(max(2, mx - 10), max(2, my - 8)), (mx, my), (min(width - 2, mx + 9), min(height - 2, my + 7))],
                2,
            )
            pygame.draw.line(surf, crack_color, (mx, my), (max(2, mx - 6), min(height - 2, my + 8)), 2)

        self._image_cache[key] = surf
        return surf

    def play_sound(self, name: str) -> None:
        if not self.audio_available or self.muted:
            return
        snd = self._get_sound(name)
        if snd is not None:
            try:
                snd.set_volume(self.sfx_volume)
                snd.play()
            except pygame.error:
                pass

    def _get_sound(self, name: str) -> Optional[pygame.mixer.Sound]:
        if name in self._sound_cache:
            return self._sound_cache[name]

        snd: Optional[pygame.mixer.Sound] = None
        for ext in (".wav", ".ogg"):
            path = self.sounds_dir / f"{name}{ext}"
            if path.exists():
                try:
                    snd = pygame.mixer.Sound(str(path))
                    break
                except (pygame.error, OSError):
                    snd = None

        if snd is None:
            snd = self._synthesize_sound(name)

        self._sound_cache[name] = snd
        return snd

    def _synthesize_sound(self, name: str) -> Optional[pygame.mixer.Sound]:
        """Generate lightweight procedural SFX when external audio files are absent."""
        if not self.audio_available:
            return None
        sample_rate = 22050
        presets = {
            "launch": (260.0, 520.0, 0.16, "sine", 0.35),
            "hit_wood": (180.0, 95.0, 0.10, "square", 0.25),
            "hit_ice": (740.0, 420.0, 0.11, "sine", 0.25),
            "hit_stone": (130.0, 75.0, 0.12, "square", 0.28),
            "pig_pop": (420.0, 760.0, 0.14, "sine", 0.32),
            "bird_skill": (480.0, 920.0, 0.15, "sine", 0.32),
            "explosion": (150.0, 42.0, 0.32, "noise", 0.45),
            "win": (523.0, 784.0, 0.35, "sine", 0.32),
            "lose": (330.0, 165.0, 0.35, "sine", 0.28),
            "click": (620.0, 620.0, 0.05, "sine", 0.20),
        }
        f0, f1, dur, wave, amp = presets.get(name, (400.0, 400.0, 0.08, "sine", 0.2))
        n_samples = int(sample_rate * dur)
        buf = array.array("h")
        phase = 0.0
        for i in range(n_samples):
            t = i / max(1, n_samples - 1)
            env = (1.0 - t) ** 1.4
            freq = f0 + (f1 - f0) * t
            phase += 2.0 * math.pi * freq / sample_rate
            if wave == "square":
                val = 1.0 if math.sin(phase) >= 0 else -1.0
            elif wave == "noise":
                # Deterministic pseudo-noise modulated by low-frequency boom
                val = 0.6 * math.sin(phase) + 0.4 * math.sin(i * 1.73 + i * i * 0.01)
            else:
                val = math.sin(phase)
            sample = int(max(-32767, min(32767, val * env * amp * 32767)))
            buf.append(sample)

        try:
            return pygame.mixer.Sound(buffer=buf.tobytes())
        except pygame.error:
            return None
