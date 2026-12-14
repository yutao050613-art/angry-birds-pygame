"""Particle effects and floating score popups."""

from __future__ import annotations

import math
import random

import pygame


class Particle(pygame.sprite.Sprite):
    """Lightweight visual particle (debris, feathers, sparks, shockwave ring)."""

    def __init__(
        self,
        pos: tuple[float, float],
        vel: tuple[float, float],
        color: tuple[int, int, int],
        size: int,
        lifetime: float,
        gravity: float = 420.0,
        ring: bool = False,
    ) -> None:
        super().__init__()
        self.x, self.y = float(pos[0]), float(pos[1])
        self.vx, self.vy = float(vel[0]), float(vel[1])
        self.color = color
        self.size = max(2, int(size))
        self.lifetime = max(0.05, float(lifetime))
        self.age = 0.0
        self.gravity = gravity
        self.ring = ring

        dim = self.size * 2 + 4
        self.image = pygame.Surface((dim, dim), pygame.SRCALPHA)
        self.rect = self.image.get_rect(center=(int(self.x), int(self.y)))
        self._redraw(1.0)

    def _redraw(self, alpha_ratio: float) -> None:
        alpha = max(0, min(255, int(255 * alpha_ratio)))
        if self.ring:
            cur_r = max(4, int(self.size * (1.0 - alpha_ratio * 0.75)))
            dim = cur_r * 2 + 6
            self.image = pygame.Surface((dim, dim), pygame.SRCALPHA)
            pygame.draw.circle(
                self.image, (*self.color, alpha), (dim // 2, dim // 2), cur_r, width=4
            )
            self.rect = self.image.get_rect(center=(int(self.x), int(self.y)))
        else:
            self.image.fill((0, 0, 0, 0))
            cx = self.image.get_width() // 2
            pygame.draw.circle(self.image, (*self.color, alpha), (cx, cx), self.size)

    def update(self, dt: float) -> None:
        self.age += dt
        if self.age >= self.lifetime:
            self.kill()
            return
        if not self.ring:
            self.vy += self.gravity * dt
            self.x += self.vx * dt
            self.y += self.vy * dt
        self._redraw(1.0 - self.age / self.lifetime)
        self.rect.center = (int(self.x), int(self.y))


class FloatingText(pygame.sprite.Sprite):
    """Score popup text that drifts upward and fades out."""

    def __init__(
        self,
        pos: tuple[float, float],
        text: str,
        font: pygame.font.Font,
        color: tuple[int, int, int] = (255, 224, 72),
        lifetime: float = 0.95,
    ) -> None:
        super().__init__()
        self.x, self.y = float(pos[0]), float(pos[1])
        self.lifetime = lifetime
        self.age = 0.0
        outline = font.render(text, True, (28, 28, 32))
        main = font.render(text, True, color)
        w, h = main.get_size()
        self.base_image = pygame.Surface((w + 4, h + 4), pygame.SRCALPHA)
        for ox, oy in ((-1, 0), (1, 0), (0, -1), (0, 1)):
            self.base_image.blit(outline, (2 + ox, 2 + oy))
        self.base_image.blit(main, (2, 2))
        self.image = self.base_image.copy()
        self.rect = self.image.get_rect(center=(int(self.x), int(self.y)))

    def update(self, dt: float) -> None:
        self.age += dt
        if self.age >= self.lifetime:
            self.kill()
            return
        self.y -= 48.0 * dt
        alpha = max(0, min(255, int(255 * (1.0 - self.age / self.lifetime))))
        self.image = self.base_image.copy()
        self.image.set_alpha(alpha)
        self.rect.center = (int(self.x), int(self.y))


class ParticleSystem:
    """Factory for burst effects and floating score labels."""

    def __init__(self, group: pygame.sprite.Group) -> None:
        self.group = group

    def emit_debris(
        self, pos: tuple[float, float], color: tuple[int, int, int], count: int = 10
    ) -> None:
        for _ in range(count):
            angle = random.uniform(0.0, 2.0 * math.pi)
            speed = random.uniform(70.0, 240.0)
            vel = (math.cos(angle) * speed, math.sin(angle) * speed - 60.0)
            self.group.add(
                Particle(
                    pos=pos,
                    vel=vel,
                    color=color,
                    size=random.randint(3, 6),
                    lifetime=random.uniform(0.35, 0.75),
                )
            )

    def emit_explosion(self, pos: tuple[float, float], radius: float) -> None:
        self.group.add(
            Particle(
                pos=pos,
                vel=(0.0, 0.0),
                color=(255, 195, 75),
                size=int(radius),
                lifetime=0.4,
                gravity=0.0,
                ring=True,
            )
        )
        for _ in range(28):
            angle = random.uniform(0.0, 2.0 * math.pi)
            speed = random.uniform(120.0, 420.0)
            color = random.choice([(255, 110, 35), (255, 200, 65), (70, 70, 78)])
            self.group.add(
                Particle(
                    pos=pos,
                    vel=(math.cos(angle) * speed, math.sin(angle) * speed),
                    color=color,
                    size=random.randint(4, 9),
                    lifetime=random.uniform(0.35, 0.8),
                    gravity=220.0,
                )
            )

    def emit_score_popup(
        self, pos: tuple[float, float], score: int, font: pygame.font.Font
    ) -> None:
        color = (145, 255, 120) if score >= 5000 else (255, 224, 72)
        self.group.add(FloatingText(pos, f"+{score}", font, color=color))
