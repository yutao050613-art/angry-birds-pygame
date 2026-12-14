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

    def get_background(self) -> pygame.Surface:
        key = ("background", SCREEN_WIDTH, SCREEN_HEIGHT)
        if key in self._image_cache:
            return self._image_cache[key]

        ext = self._load_external_image("background.png", (SCREEN_WIDTH, SCREEN_HEIGHT))
        if ext is not None:
            self._image_cache[key] = ext
            return ext

        surf = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT))
        # Sky vertical gradient
        for y in range(GROUND_Y):
            t = y / max(1, GROUND_Y)
            r = int(SKY_TOP[0] + (SKY_BOTTOM[0] - SKY_TOP[0]) * t)
            g = int(SKY_TOP[1] + (SKY_BOTTOM[1] - SKY_TOP[1]) * t)
            b = int(SKY_TOP[2] + (SKY_BOTTOM[2] - SKY_TOP[2]) * t)
            pygame.draw.line(surf, (r, g, b), (0, y), (SCREEN_WIDTH, y))

        # Distant rolling hills
        hill_points_far = [
            (0, GROUND_Y),
            (0, 505),
            (180, 465),
            (390, 515),
            (640, 445),
            (920, 495),
            (1140, 455),
            (1280, 485),
            (1280, GROUND_Y),
        ]
        pygame.draw.polygon(surf, (158, 214, 168), hill_points_far)

        hill_points_near = [
            (0, GROUND_Y),
            (0, 555),
            (220, 530),
            (480, 565),
            (760, 520),
            (1030, 558),
            (1280, 535),
            (1280, GROUND_Y),
        ]
        pygame.draw.polygon(surf, (124, 194, 118), hill_points_near)

        # Fluffy clouds
        for cx, cy, scale in [(190, 115, 1.0), (540, 85, 0.85), (960, 130, 1.15), (1160, 75, 0.7)]:
            for ox, oy, rad in [(-32, 8, 24), (0, -6, 32), (34, 6, 25), (0, 14, 24)]:
                pygame.draw.circle(
                    surf,
                    (250, 253, 255),
                    (int(cx + ox * scale), int(cy + oy * scale)),
                    int(rad * scale),
                )

        # Ground soil & grass
        pygame.draw.rect(surf, GROUND_SOIL, (0, GROUND_Y, SCREEN_WIDTH, SCREEN_HEIGHT - GROUND_Y))
        pygame.draw.rect(surf, GROUND_GRASS, (0, GROUND_Y, SCREEN_WIDTH, 22))
        pygame.draw.rect(surf, GROUND_GRASS_DARK, (0, GROUND_Y + 18, SCREEN_WIDTH, 6))
        for gx in range(0, SCREEN_WIDTH, 48):
            pygame.draw.circle(surf, GROUND_GRASS, (gx + 16, GROUND_Y + 2), 10)

        self._image_cache[key] = surf
        return surf

    def get_bird_surface(self, bird_type: str, radius: int) -> pygame.Surface:
        key = ("bird", bird_type, radius)
        if key in self._image_cache:
            return self._image_cache[key]

        size = (radius * 2 + 10, radius * 2 + 10)
        ext = self._load_external_image(f"bird_{bird_type}.png", size)
        if ext is not None:
            self._image_cache[key] = ext
            return ext

        surf = pygame.Surface(size, pygame.SRCALPHA)
        cx, cy = size[0] // 2, size[1] // 2
        spec = BIRD_SPECS.get(bird_type, BIRD_SPECS["red"])
        base_color = spec["color"]

        if bird_type == "yellow":
            # Triangular speedy silhouette
            pts = [(cx + radius + 2, cy + 4), (cx - radius + 2, cy + radius - 2), (cx - radius + 2, cy - radius + 2), (cx + 2, cy - radius + 1)]
            pygame.draw.polygon(surf, base_color, pts)
            pygame.draw.polygon(surf, (40, 32, 16), pts, 2)
            # Belly
            pygame.draw.ellipse(surf, (250, 234, 155), (cx - 8, cy + 2, 20, 12))
            # Crest
            pygame.draw.polygon(surf, (45, 40, 30), [(cx - 4, cy - radius + 2), (cx - 12, cy - radius - 3), (cx + 2, cy - radius - 1)])
        elif bird_type == "black":
            # Round bomb body + fuse
            pygame.draw.line(surf, (95, 70, 48), (cx, cy - radius + 2), (cx + 4, cy - radius - 5), 3)
            pygame.draw.circle(surf, (255, 165, 40), (cx + 5, cy - radius - 5), 4)
            pygame.draw.circle(surf, base_color, (cx, cy), radius)
            pygame.draw.circle(surf, (20, 20, 24), (cx, cy), radius, 2)
            pygame.draw.circle(surf, (105, 108, 118), (cx, cy + 6), int(radius * 0.55))
        else:
            # Red bird round body + crest + tail
            pygame.draw.polygon(surf, (32, 28, 30), [(cx - radius + 2, cy), (cx - radius - 5, cy - 5), (cx - radius - 4, cy + 4)])
            pygame.draw.circle(surf, base_color, (cx, cy), radius)
            pygame.draw.circle(surf, (125, 22, 22), (cx, cy), radius, 2)
            pygame.draw.ellipse(surf, (242, 212, 185), (cx - 9, cy + 3, 20, 13))
            pygame.draw.ellipse(surf, base_color, (cx - 4, cy - radius - 4, 10, 8))

        # Eyes + angry eyebrows + beak
        pygame.draw.circle(surf, (255, 255, 255), (cx + 4, cy - 3), 5)
        pygame.draw.circle(surf, (255, 255, 255), (cx + 12, cy - 3), 5)
        pygame.draw.circle(surf, (20, 20, 24), (cx + 5, cy - 3), 2)
        pygame.draw.circle(surf, (20, 20, 24), (cx + 13, cy - 3), 2)
        pygame.draw.line(surf, (25, 20, 20), (cx - 1, cy - 10), (cx + 8, cy - 6), 3)
        pygame.draw.line(surf, (25, 20, 20), (cx + 16, cy - 10), (cx + 8, cy - 6), 3)
        pygame.draw.polygon(
            surf,
            (245, 168, 35),
            [(cx + 8, cy + 1), (cx + 21, cy + 5), (cx + 8, cy + 9)],
        )

        self._image_cache[key] = surf
        return surf

    def get_pig_surface(self, pig_type: str, radius: int, damaged: bool = False) -> pygame.Surface:
        key = ("pig", pig_type, radius, damaged)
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
        pygame.draw.circle(surf, (112, 198, 72), (cx - radius + 5, cy - radius + 7), 6)
        pygame.draw.circle(surf, (112, 198, 72), (cx + radius - 5, cy - radius + 7), 6)

        # Body
        pygame.draw.circle(surf, (118, 208, 76), (cx, cy), radius)
        pygame.draw.circle(surf, (62, 128, 38), (cx, cy), radius, 2)

        # Eyes
        for ex in (cx - 8, cx + 8):
            pygame.draw.circle(surf, (255, 255, 255), (ex, cy - 4), 5)
            pygame.draw.circle(surf, (20, 24, 20), (ex, cy - 4), 2)
            if damaged:
                pygame.draw.line(surf, (90, 40, 110), (ex - 5, cy + 2), (ex + 5, cy + 2), 2)

        # Snout
        pygame.draw.ellipse(surf, (158, 232, 108), (cx - 8, cy - 1, 16, 12))
        pygame.draw.ellipse(surf, (62, 128, 38), (cx - 8, cy - 1, 16, 12), 1)
        pygame.draw.circle(surf, (42, 86, 26), (cx - 3, cy + 5), 2)
        pygame.draw.circle(surf, (42, 86, 26), (cx + 3, cy + 5), 2)

        # Accessories by pig type
        if pig_type == "helmet":
            pygame.draw.arc(surf, (175, 185, 195), (cx - radius, cy - radius - 2, radius * 2, radius + 4), 0.1, math.pi - 0.1, 6)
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
            pygame.draw.polygon(surf, (255, 210, 45), crown)
            pygame.draw.polygon(surf, (175, 125, 15), crown, 2)

        if damaged:
            # Band-aid / bruise mark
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

        pygame.draw.rect(surf, base_color, (0, 0, width, height), border_radius=3)
        if material == "wood":
            # Wood grain stripes
            grain = (156, 98, 42)
            if width >= height:
                for gy in range(5, height - 3, 7):
                    pygame.draw.line(surf, grain, (4, gy), (width - 4, gy), 1)
            else:
                for gx in range(5, width - 3, 7):
                    pygame.draw.line(surf, grain, (gx, 4), (gx, height - 4), 1)
        elif material == "ice":
            # Glossy diagonal sheen
            pygame.draw.line(surf, (225, 248, 255), (4, 4), (min(width - 4, 24), min(height - 4, 24)), 2)
            pygame.draw.rect(surf, (205, 242, 255), (2, 2, width - 4, height - 4), 1, border_radius=2)
        elif material == "stone":
            # Stone bevel and speckles
            pygame.draw.rect(surf, (166, 172, 180), (2, 2, width - 4, 3))
            for sx in range(8, width - 4, 14):
                for sy in range(8, height - 4, 14):
                    pygame.draw.circle(surf, (108, 112, 120), (sx, sy), 2)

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
