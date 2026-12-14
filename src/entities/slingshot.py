"""Slingshot aiming controller supporting both mouse drag and keyboard fine-tuning."""

from __future__ import annotations

import math
from typing import Optional

import pygame

from settings import (
    GRAVITY,
    GROUND_Y,
    LAUNCH_SPEED_SCALE,
    SLING_BAND,
    SLING_MAX_PULL,
    SLING_POS,
    SLING_WOOD,
)


class Slingshot:
    """Renders the Y-slingshot, rubber bands, aim trajectory preview, and handles input."""

    def __init__(self, anchor: tuple[int, int] = SLING_POS) -> None:
        self.anchor = (float(anchor[0]), float(anchor[1]))
        self.dragging = False
        self.keyboard_aimed = False
        self.aim_angle_deg = 38.0  # Launch angle above +X axis
        self.aim_power = 92.0  # Pull distance in pixels (0..SLING_MAX_PULL)
        self.pull_pos = self._polar_to_pull(self.aim_angle_deg, self.aim_power)

    def _polar_to_pull(self, angle_deg: float, power: float) -> tuple[float, float]:
        rad = math.radians(angle_deg)
        # Pull goes opposite to launch vector (down-left when launching up-right)
        px = self.anchor[0] - math.cos(rad) * power
        py = self.anchor[1] + math.sin(rad) * power
        return (px, py)

    def reset(self) -> None:
        self.dragging = False
        self.keyboard_aimed = False
        self.pull_pos = self.anchor

    def start_drag(self, mouse_pos: tuple[int, int]) -> bool:
        dist = math.hypot(mouse_pos[0] - self.anchor[0], mouse_pos[1] - self.anchor[1])
        if dist <= 78.0:
            self.dragging = True
            self.keyboard_aimed = False
            self.update_drag(mouse_pos)
            return True
        return False

    def update_drag(self, mouse_pos: tuple[int, int]) -> None:
        if not self.dragging:
            return
        dx = mouse_pos[0] - self.anchor[0]
        dy = mouse_pos[1] - self.anchor[1]
        dist = math.hypot(dx, dy)
        if dist > SLING_MAX_PULL:
            scale = SLING_MAX_PULL / dist
            dx *= scale
            dy *= scale
        # Prevent pulling below ground
        px = self.anchor[0] + dx
        py = min(float(GROUND_Y - 24), self.anchor[1] + dy)
        self.pull_pos = (px, py)

        # Sync polar state so keyboard can smoothly take over
        vx = self.anchor[0] - px
        vy = self.anchor[1] - py
        power = math.hypot(vx, vy)
        if power > 5.0:
            self.aim_power = min(SLING_MAX_PULL, power)
            self.aim_angle_deg = math.degrees(math.atan2(-vy, vx))

    def release_drag(self) -> Optional[tuple[float, float]]:
        if not self.dragging:
            return None
        self.dragging = False
        vel = self.get_launch_velocity()
        speed = math.hypot(vel[0], vel[1])
        if speed < 140.0:
            self.pull_pos = self.anchor
            return None
        self.pull_pos = self.anchor
        return vel

    def adjust_keyboard(self, delta_angle: float, delta_power: float) -> None:
        if self.dragging:
            return
        self.keyboard_aimed = True
        self.aim_angle_deg = max(-10.0, min(82.0, self.aim_angle_deg + delta_angle))
        self.aim_power = max(25.0, min(SLING_MAX_PULL, self.aim_power + delta_power))
        self.pull_pos = self._polar_to_pull(self.aim_angle_deg, self.aim_power)

    def launch_keyboard(self) -> tuple[float, float]:
        if not self.keyboard_aimed:
            self.keyboard_aimed = True
            self.pull_pos = self._polar_to_pull(self.aim_angle_deg, self.aim_power)
        vel = self.get_launch_velocity()
        self.keyboard_aimed = False
        self.pull_pos = self.anchor
        return vel

    def is_aiming(self) -> bool:
        return self.dragging or self.keyboard_aimed

    def get_bird_draw_pos(self) -> tuple[float, float]:
        return self.pull_pos if self.is_aiming() else self.anchor

    def get_launch_velocity(self) -> tuple[float, float]:
        vx = (self.anchor[0] - self.pull_pos[0]) * LAUNCH_SPEED_SCALE
        vy = (self.anchor[1] - self.pull_pos[1]) * LAUNCH_SPEED_SCALE
        return (vx, vy)

    def draw_back(self, screen: pygame.Surface) -> None:
        ax, ay = int(self.anchor[0]), int(self.anchor[1])
        # Base wooden post + back fork
        pygame.draw.line(screen, (95, 54, 24), (ax, GROUND_Y), (ax, ay + 36), 14)
        pygame.draw.line(screen, SLING_WOOD, (ax, ay + 38), (ax + 15, ay - 6), 11)

        if self.is_aiming():
            px, py = int(self.pull_pos[0]), int(self.pull_pos[1])
            pygame.draw.line(screen, SLING_BAND, (ax + 14, ay - 4), (px, py), 6)

    def draw_front(self, screen: pygame.Surface) -> None:
        ax, ay = int(self.anchor[0]), int(self.anchor[1])
        if self.is_aiming():
            px, py = int(self.pull_pos[0]), int(self.pull_pos[1])
            pygame.draw.line(screen, SLING_BAND, (ax - 14, ay - 2), (px, py), 6)
            pygame.draw.circle(screen, (42, 24, 14), (px, py), 8)
            self._draw_trajectory_preview(screen)
        else:
            pygame.draw.line(screen, SLING_BAND, (ax - 14, ay - 2), (ax + 14, ay - 4), 5)

        # Front wooden fork
        pygame.draw.line(screen, SLING_WOOD, (ax, ay + 38), (ax - 15, ay - 4), 11)

    def _draw_trajectory_preview(self, screen: pygame.Surface) -> None:
        vx, vy = self.get_launch_velocity()
        if math.hypot(vx, vy) < 120.0:
            return
        px, py = self.pull_pos
        gx, gy = GRAVITY
        # Show only the early arc (9 dots) so player still uses intuition
        for step in range(1, 10):
            t = step * 0.065
            tx = px + vx * t + 0.5 * gx * (t * t)
            ty = py + vy * t + 0.5 * gy * (t * t)
            if ty > GROUND_Y:
                break
            radius = max(2, 6 - step // 2)
            pygame.draw.circle(screen, (255, 255, 255), (int(tx), int(ty)), radius)
            pygame.draw.circle(screen, (50, 50, 60), (int(tx), int(ty)), radius, 1)
