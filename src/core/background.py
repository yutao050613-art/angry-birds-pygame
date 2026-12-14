"""Pre-rendered layered parallax & ambient themed backgrounds for the 4 worlds."""

from __future__ import annotations

import math
import random
from typing import TYPE_CHECKING, Any, Optional

import pygame

from settings import GROUND_Y, IMAGES_DIR, SCREEN_HEIGHT, SCREEN_WIDTH, SLING_POS
from src.core.themes import get_theme

if TYPE_CHECKING:
    from src.core.asset_manager import AssetManager

PARALLAX_PAD = 40  # Allows ±40px horizontal parallax shift without revealing edges


class ThemedBackground:
    """Renders cached sky/parallax/ground layers plus lightweight 60 FPS ambient motion."""

    def __init__(self, theme_key: str, assets: Optional[AssetManager] = None) -> None:
        self.theme_key = theme_key
        self.theme = get_theme(theme_key)
        self.assets = assets

        self.time = 0.0
        self.far_offset = 0.0
        self.near_offset = 0.0
        self._thumbnail_cache: dict[tuple[int, int], pygame.Surface] = {}

        self._external_sky: Optional[pygame.Surface] = self._try_load_external()
        self._sky_surf = self._build_sky_surface()
        self._far_surf = self._build_far_layer()
        self._near_surf = self._build_near_layer()
        self._ground_surf = self._build_ground_layer()

        self._clouds: list[dict[str, Any]] = self._init_clouds()
        self._stars: list[tuple[int, int, int, float, float]] = self._init_stars()
        self._snowflakes: list[list[float]] = self._init_snow()
        self._dust: list[list[float]] = self._init_dust()

    def _try_load_external(self) -> Optional[pygame.Surface]:
        images_dir = self.assets.images_dir if self.assets is not None else IMAGES_DIR
        path = images_dir / f"background_{self.theme_key}.png"
        if not path.exists():
            return None
        try:
            img = pygame.image.load(str(path))
            if pygame.display.get_surface() is not None:
                img = img.convert_alpha()
            return pygame.transform.smoothscale(img, (SCREEN_WIDTH, SCREEN_HEIGHT))
        except (pygame.error, OSError, ValueError):
            return None

    def _build_sky_surface(self) -> pygame.Surface:
        surf = pygame.Surface((SCREEN_WIDTH, GROUND_Y))
        top = self.theme["sky_top"]
        bot = self.theme["sky_bottom"]
        for y in range(GROUND_Y):
            t = y / max(1, GROUND_Y)
            r = int(top[0] + (bot[0] - top[0]) * t)
            g = int(top[1] + (bot[1] - top[1]) * t)
            b = int(top[2] + (bot[2] - top[2]) * t)
            pygame.draw.line(surf, (r, g, b), (0, y), (SCREEN_WIDTH, y))

        # Celestial body with soft multi-ring glow
        celestial = self.theme["celestial"]
        if celestial == "sun":
            cx, cy = 1040, 118
            self._draw_glow_disc(surf, (cx, cy), 44, (255, 240, 145), (255, 215, 80))
        elif celestial == "sunset_sun":
            cx, cy = 890, 260
            self._draw_glow_disc(surf, (cx, cy), 68, (255, 214, 120), (255, 138, 65))
        elif celestial == "pale_sun":
            cx, cy = 220, 128
            self._draw_glow_disc(surf, (cx, cy), 38, (252, 254, 255), (218, 236, 255))
        elif celestial == "moon":
            cx, cy = 1015, 118
            self._draw_glow_disc(surf, (cx, cy), 42, (254, 242, 168), (205, 188, 128))
            # Subtle craters
            pygame.draw.circle(surf, (232, 216, 136), (cx - 12, cy - 8), 8)
            pygame.draw.circle(surf, (232, 216, 136), (cx + 14, cy + 10), 6)
            pygame.draw.circle(surf, (232, 216, 136), (cx - 4, cy + 16), 4)

        return surf

    @staticmethod
    def _draw_glow_disc(
        surf: pygame.Surface,
        center: tuple[int, int],
        radius: int,
        core_color: tuple[int, int, int],
        glow_color: tuple[int, int, int],
    ) -> None:
        glow = pygame.Surface((radius * 5, radius * 5), pygame.SRCALPHA)
        gcx, gcy = glow.get_width() // 2, glow.get_height() // 2
        for ring_r, alpha in ((int(radius * 2.2), 28), (int(radius * 1.6), 52), (int(radius * 1.25), 88)):
            pygame.draw.circle(glow, (*glow_color, alpha), (gcx, gcy), ring_r)
        surf.blit(glow, (center[0] - gcx, center[1] - gcy))
        pygame.draw.circle(surf, core_color, center, radius)

    def _build_far_layer(self) -> pygame.Surface:
        w = SCREEN_WIDTH + PARALLAX_PAD * 2
        surf = pygame.Surface((w, GROUND_Y), pygame.SRCALPHA)
        col = self.theme["far_layer"]

        if self.theme_key == "plains":
            pts = [
                (0, GROUND_Y), (0, 500), (190, 452), (420, 512), (680, 440),
                (960, 495), (1180, 448), (w, 485), (w, GROUND_Y),
            ]
            pygame.draw.polygon(surf, col, pts)
        elif self.theme_key == "desert":
            # Soft dunes
            dunes = [
                (0, GROUND_Y), (0, 515), (240, 470), (510, 520), (790, 462),
                (1080, 510), (w, 478), (w, GROUND_Y),
            ]
            pygame.draw.polygon(surf, col, dunes)
            # Distant pyramids with sunlit & shaded faces
            for px, py, half_w, h in [(420, 512, 115, 145), (620, 520, 82, 102)]:
                apex = (px, py - h)
                left_base = (px - half_w, py)
                mid_base = (px + int(half_w * 0.12), py)
                right_base = (px + half_w, py)
                pygame.draw.polygon(surf, (196, 134, 96), [apex, left_base, mid_base])
                pygame.draw.polygon(surf, (138, 86, 82), [apex, mid_base, right_base])
        elif self.theme_key == "tundra":
            # Jagged snow-capped mountains
            peaks = [(130, 355, 220), (410, 315, 260), (740, 345, 240), (1050, 305, 280), (1290, 365, 200)]
            for px, py, half_w in peaks:
                base_y = GROUND_Y
                pygame.draw.polygon(surf, col, [(px, py), (px - half_w, base_y), (px, base_y)])
                pygame.draw.polygon(surf, (112, 138, 168), [(px, py), (px, base_y), (px + half_w, base_y)])
                # Snow cap
                cap_h = int((base_y - py) * 0.34)
                cap_w = int(half_w * 0.34)
                pygame.draw.polygon(
                    surf,
                    (244, 250, 255),
                    [
                        (px, py),
                        (px - cap_w, py + cap_h),
                        (px - cap_w // 3, py + cap_h - 10),
                        (px + cap_w // 4, py + cap_h + 6),
                        (px + cap_w, py + cap_h),
                    ],
                )
        else:  # night_castle
            pts = [
                (0, GROUND_Y), (0, 500), (220, 455), (460, 498), (740, 438),
                (1020, 488), (w, 452), (w, GROUND_Y),
            ]
            pygame.draw.polygon(surf, col, pts)
            # Castle silhouette in distance
            castle_col = (28, 30, 54)
            cx = 920
            pygame.draw.rect(surf, castle_col, (cx - 120, 410, 240, 210))
            for tx, tw, th in [(cx - 132, 42, 190), (cx - 26, 52, 235), (cx + 90, 42, 190)]:
                pygame.draw.rect(surf, castle_col, (tx, GROUND_Y - th, tw, th))
                pygame.draw.polygon(
                    surf,
                    (36, 32, 68),
                    [(tx - 6, GROUND_Y - th), (tx + tw // 2, GROUND_Y - th - 40), (tx + tw + 6, GROUND_Y - th)],
                )
            # Warm lit castle windows
            for wx, wy in [(cx - 116, 465), (cx - 10, 425), (cx + 105, 465), (cx - 55, 495), (cx + 45, 495)]:
                pygame.draw.rect(surf, (246, 206, 98), (wx, wy, 12, 18), border_radius=4)

        return surf

    def _build_near_layer(self) -> pygame.Surface:
        w = SCREEN_WIDTH + PARALLAX_PAD * 2
        surf = pygame.Surface((w, GROUND_Y), pygame.SRCALPHA)
        col = self.theme["near_layer"]

        if self.theme_key == "plains":
            pts = [
                (0, GROUND_Y), (0, 558), (240, 528), (520, 566),
                (820, 522), (1100, 556), (w, 535), (w, GROUND_Y),
            ]
            pygame.draw.polygon(surf, col, pts)
            # Cartoon rounded trees & flowers
            for tx, ty, sc in [(110, 560, 1.0), (495, 568, 0.85), (1245, 548, 1.05)]:
                pygame.draw.rect(surf, (118, 74, 40), (tx - 6, ty - 28 * sc, 12, 34 * sc))
                pygame.draw.circle(surf, (70, 148, 56), (tx, int(ty - 38 * sc)), int(24 * sc))
                pygame.draw.circle(surf, (92, 174, 72), (tx - 8, int(ty - 44 * sc)), int(16 * sc))
            for fx, fy, fc in [(280, 595, (255, 224, 92)), (335, 600, (255, 145, 165)), (660, 592, (255, 250, 210))]:
                pygame.draw.circle(surf, fc, (fx, fy), 4)
        elif self.theme_key == "desert":
            pts = [
                (0, GROUND_Y), (0, 568), (280, 540), (620, 574),
                (940, 542), (w, 562), (w, GROUND_Y),
            ]
            pygame.draw.polygon(surf, col, pts)
            # Saguaro cactuses
            for cx, cy, h in [(125, 578, 62), (560, 586, 52), (1255, 574, 68)]:
                c_col = (74, 134, 72)
                pygame.draw.rect(surf, c_col, (cx - 6, cy - h, 12, h), border_radius=5)
                pygame.draw.rect(surf, c_col, (cx - 20, cy - int(h * 0.65), 14, 9), border_radius=4)
                pygame.draw.rect(surf, c_col, (cx - 20, cy - int(h * 0.85), 9, int(h * 0.25)), border_radius=4)
                pygame.draw.rect(surf, c_col, (cx + 6, cy - int(h * 0.52), 14, 9), border_radius=4)
                pygame.draw.rect(surf, c_col, (cx + 12, cy - int(h * 0.78), 9, int(h * 0.30)), border_radius=4)
        elif self.theme_key == "tundra":
            pts = [
                (0, GROUND_Y), (0, 560), (260, 535), (560, 570),
                (890, 532), (1180, 562), (w, 540), (w, GROUND_Y),
            ]
            pygame.draw.polygon(surf, col, pts)
            # Snow-covered pine trees
            for tx, ty, sc in [(115, 565, 1.0), (470, 574, 0.85), (1240, 558, 1.1)]:
                pygame.draw.rect(surf, (88, 62, 46), (tx - 5, ty - 14, 10, 22))
                for layer in range(3):
                    ly = int(ty - 14 - layer * 18 * sc)
                    lw = int((26 - layer * 5) * sc)
                    lh = int(26 * sc)
                    pygame.draw.polygon(surf, (62, 110, 96), [(tx, ly - lh), (tx - lw, ly), (tx + lw, ly)])
                    pygame.draw.polygon(surf, (240, 248, 255), [(tx, ly - lh), (tx - lw // 2, ly - lh // 2), (tx + lw // 2, ly - lh // 2)])
        else:  # night_castle
            pts = [
                (0, GROUND_Y), (0, 568), (280, 545), (600, 575),
                (930, 542), (w, 565), (w, GROUND_Y),
            ]
            pygame.draw.polygon(surf, col, pts)
            # Wooden fence & glowing torch posts
            for fx in range(80, w - 60, 140):
                pygame.draw.rect(surf, (42, 34, 30), (fx, 575, 8, 45))
                if fx % 280 == 80:
                    pygame.draw.circle(surf, (255, 175, 55), (fx + 4, 570), 9)
                    pygame.draw.circle(surf, (255, 232, 140), (fx + 4, 570), 4)

        return surf

    def _build_ground_layer(self) -> pygame.Surface:
        h = SCREEN_HEIGHT - GROUND_Y
        surf = pygame.Surface((SCREEN_WIDTH, h))
        surf.fill(self.theme["ground_soil"])
        # Soil depth stripes & pebbles
        soil = self.theme["ground_soil"]
        darker_soil = tuple(max(0, c - 18) for c in soil)
        pygame.draw.rect(surf, darker_soil, (0, 44, SCREEN_WIDTH, h - 44))
        rng = random.Random(hash(self.theme_key) & 0xFFFF)
        for _ in range(42):
            px = rng.randint(10, SCREEN_WIDTH - 10)
            py = rng.randint(32, h - 10)
            pr = rng.randint(3, 7)
            pygame.draw.circle(surf, darker_soil, (px, py), pr)

        # Top surface strip
        pygame.draw.rect(surf, self.theme["ground_top"], (0, 0, SCREEN_WIDTH, 22))
        pygame.draw.rect(surf, self.theme["ground_top_dark"], (0, 18, SCREEN_WIDTH, 6))
        for gx in range(0, SCREEN_WIDTH, 48):
            pygame.draw.circle(surf, self.theme["ground_top"], (gx + 16, 2), 10)
        return surf

    def _init_clouds(self) -> list[dict[str, Any]]:
        if self.theme_key == "night_castle":
            return []
        cloud_tint = (250, 253, 255)
        alpha = 235
        if self.theme_key == "desert":
            cloud_tint = (255, 228, 206)
            alpha = 180
        elif self.theme_key == "tundra":
            cloud_tint = (242, 248, 255)
            alpha = 200

        configs = [(160, 108, 1.05, 14.0), (620, 78, 0.85, 9.5), (1040, 134, 1.15, 18.0)]
        if self.theme_key == "desert":
            configs = configs[:2]

        clouds = []
        for x, y, sc, speed in configs:
            csurf = pygame.Surface((int(140 * sc), int(75 * sc)), pygame.SRCALPHA)
            cx, cy = csurf.get_width() // 2, csurf.get_height() // 2
            for ox, oy, rad in [(-32, 8, 22), (0, -6, 30), (34, 6, 23), (0, 14, 22)]:
                pygame.draw.circle(
                    csurf,
                    (*cloud_tint, alpha),
                    (int(cx + ox * sc), int(cy + oy * sc)),
                    int(rad * sc),
                )
            clouds.append({"surf": csurf, "x": float(x), "y": float(y), "speed": speed})
        return clouds

    def _init_stars(self) -> list[tuple[int, int, int, float, float]]:
        if self.theme["ambient"] != "stars":
            return []
        rng = random.Random(2026)
        stars = []
        for _ in range(72):
            sx = rng.randint(15, SCREEN_WIDTH - 15)
            sy = rng.randint(15, GROUND_Y - 170)
            rad = rng.choice([1, 1, 2, 2])
            speed = rng.uniform(1.6, 4.2)
            phase = rng.uniform(0.0, 2.0 * math.pi)
            stars.append((sx, sy, rad, speed, phase))
        return stars

    def _init_snow(self) -> list[list[float]]:
        if self.theme["ambient"] != "snow":
            return []
        rng = random.Random(77)
        flakes = []
        for _ in range(70):
            flakes.append([
                rng.uniform(0.0, float(SCREEN_WIDTH)),
                rng.uniform(0.0, float(GROUND_Y)),
                rng.uniform(28.0, 62.0),  # fall speed
                rng.uniform(1.5, 3.2),    # radius
                rng.uniform(0.0, 2.0 * math.pi),
            ])
        return flakes

    def _init_dust(self) -> list[list[float]]:
        if self.theme["ambient"] != "dust":
            return []
        rng = random.Random(99)
        motes = []
        for _ in range(36):
            motes.append([
                rng.uniform(0.0, float(SCREEN_WIDTH)),
                rng.uniform(180.0, float(GROUND_Y - 20)),
                rng.uniform(24.0, 56.0),
                rng.uniform(-8.0, 8.0),
                rng.uniform(1.5, 3.0),
            ])
        return motes

    def update(self, dt: float, focus_x: Optional[float] = None) -> None:
        self.time += dt

        if focus_x is None:
            target_far, target_near = 0.0, 0.0
        else:
            dx = focus_x - SLING_POS[0]
            target_far = max(-PARALLAX_PAD, min(PARALLAX_PAD, -dx * 0.02))
            target_near = max(-PARALLAX_PAD, min(PARALLAX_PAD, -dx * 0.05))

        blend = min(1.0, dt * 6.0)
        self.far_offset += (target_far - self.far_offset) * blend
        self.near_offset += (target_near - self.near_offset) * blend

        for cl in self._clouds:
            cl["x"] += cl["speed"] * dt
            if cl["x"] > SCREEN_WIDTH + 90:
                cl["x"] = -cl["surf"].get_width() - 20

        for flake in self._snowflakes:
            flake[1] += flake[2] * dt
            flake[0] += math.sin(self.time * 1.8 + flake[4]) * 18.0 * dt
            if flake[1] > GROUND_Y:
                flake[1] = -6.0
                flake[0] = (flake[0] + 137.0) % SCREEN_WIDTH

        for mote in self._dust:
            mote[0] += mote[2] * dt
            mote[1] += mote[3] * dt
            if mote[0] > SCREEN_WIDTH + 10:
                mote[0] = -10.0
            if mote[1] < 160.0 or mote[1] > GROUND_Y - 12:
                mote[3] = -mote[3]

    def draw(self, screen: pygame.Surface) -> None:
        if self._external_sky is not None:
            screen.blit(self._external_sky, (0, 0))
        else:
            screen.blit(self._sky_surf, (0, 0))

        # Twinkling stars behind distant hills
        if self._stars:
            for sx, sy, rad, speed, phase in self._stars:
                brightness = 0.45 + 0.55 * (0.5 + 0.5 * math.sin(self.time * speed + phase))
                val = int(255 * brightness)
                pygame.draw.circle(screen, (val, val, min(255, val + 20)), (sx, sy), rad)

        # Drifting clouds
        for cl in self._clouds:
            screen.blit(cl["surf"], (int(cl["x"]), int(cl["y"])))

        if self._external_sky is None:
            screen.blit(self._far_surf, (int(-PARALLAX_PAD + self.far_offset), 0))
            screen.blit(self._near_surf, (int(-PARALLAX_PAD + self.near_offset), 0))
            screen.blit(self._ground_surf, (0, GROUND_Y))

        # Foreground ambient particles (snow / warm desert dust)
        for flake in self._snowflakes:
            pygame.draw.circle(screen, (250, 253, 255), (int(flake[0]), int(flake[1])), int(flake[3]))
        for mote in self._dust:
            pygame.draw.circle(screen, (255, 214, 152), (int(mote[0]), int(mote[1])), int(mote[4]))

    def render_thumbnail(self, size: tuple[int, int]) -> pygame.Surface:
        if size in self._thumbnail_cache:
            return self._thumbnail_cache[size]
        snap = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT))
        self.draw(snap)
        thumb = pygame.transform.smoothscale(snap, size)
        self._thumbnail_cache[size] = thumb
        return thumb
