"""Bird hierarchy (Red, Yellow, Black) backed by Pymunk circular rigid bodies."""

from __future__ import annotations

import math
import random
from typing import Optional

import pygame
import pymunk

from settings import BIRD_SPECS, COLLISION_BIRD
from src.core.asset_manager import AssetManager


class Bird(pygame.sprite.Sprite):
    """Base class for all playable birds."""

    def __init__(self, bird_type: str, assets: AssetManager) -> None:
        super().__init__()
        self.bird_type = bird_type
        self.spec = BIRD_SPECS[bird_type]
        self.radius = int(self.spec["radius"])
        self.assets = assets

        self.base_image = assets.get_bird_surface(bird_type, self.radius, blink=False)
        self.blink_image = assets.get_bird_surface(bird_type, self.radius, blink=True)
        self.image = self.base_image.copy()
        self.rect = self.image.get_rect()

        self.body: Optional[pymunk.Body] = None
        self.shape: Optional[pymunk.Circle] = None

        self.launched = False
        self.has_impacted = False
        self.skill_used = False
        self.destroyed = False
        self.flight_time = 0.0
        self.trail_points: list[tuple[int, int]] = []
        self._trail_timer = 0.0

        # Idle breathing & blinking state
        self.idle_time = 0.0
        self._idle_phase = random.uniform(0.0, 2.0 * math.pi)
        self.blink_timer = random.uniform(2.5, 5.0)
        self._blink_duration = 0.0
        self.anchor_pos = (0.0, 0.0)
        self.idle_bob = False

    def set_idle_pos(self, pos: tuple[float, float], bob: bool = False) -> None:
        if self.body is None:
            self.anchor_pos = (float(pos[0]), float(pos[1]))
            self.idle_bob = bob
            self.rect.center = (int(pos[0]), int(pos[1]))

    def launch(self, space: pymunk.Space, pos: tuple[float, float], velocity: tuple[float, float]) -> None:
        mass = float(self.spec["mass"])
        moment = pymunk.moment_for_circle(mass, 0.0, float(self.radius))
        self.body = pymunk.Body(mass, moment)
        self.body.position = (float(pos[0]), float(pos[1]))
        self.body.velocity = (float(velocity[0]), float(velocity[1]))

        self.shape = pymunk.Circle(self.body, float(self.radius))
        self.shape.elasticity = float(self.spec["elasticity"])
        self.shape.friction = float(self.spec["friction"])
        self.shape.collision_type = COLLISION_BIRD
        self.shape.owner = self

        space.add(self.body, self.shape)
        self.launched = True
        self.rect.center = (int(pos[0]), int(pos[1]))

    def on_impact(self) -> None:
        self.has_impacted = True

    def activate_skill(
        self, physics_world: object, particles: object, targets: list[object]
    ) -> bool:
        """Override in subclasses for active flight abilities."""
        return False

    def get_speed(self) -> float:
        if self.body is None:
            return 0.0
        return float(self.body.velocity.length)

    def update(self, dt: float) -> None:
        if not self.launched or self.body is None:
            self.idle_time += dt
            if self._blink_duration > 0.0:
                self._blink_duration = max(0.0, self._blink_duration - dt)
            else:
                self.blink_timer -= dt
                if self.blink_timer <= 0.0:
                    self._blink_duration = 0.12
                    self.blink_timer = random.uniform(2.5, 5.0)
            self.image = self.blink_image if self._blink_duration > 0.0 else self.base_image
            if self.idle_bob:
                dy = math.sin(self.idle_time * 3.0 + self._idle_phase) * 2.0
                self.rect = self.image.get_rect(
                    center=(int(self.anchor_pos[0]), int(self.anchor_pos[1] + dy))
                )
            else:
                self.rect = self.image.get_rect(center=self.rect.center)
            return

        self.flight_time += dt
        if not self.has_impacted:
            self._trail_timer += dt
            if self._trail_timer >= 0.045:
                self._trail_timer = 0.0
                self.trail_points.append((int(self.body.position.x), int(self.body.position.y)))
                if len(self.trail_points) > 45:
                    self.trail_points.pop(0)

        angle_deg = -math.degrees(self.body.angle)
        self.image = pygame.transform.rotate(self.base_image, angle_deg)
        self.rect = self.image.get_rect(
            center=(int(self.body.position.x), int(self.body.position.y))
        )

    def draw_trail(self, screen: pygame.Surface) -> None:
        for i, pt in enumerate(self.trail_points):
            rad = 4 if i % 2 == 0 else 2
            pygame.draw.circle(screen, (255, 255, 255), pt, rad)


class RedBird(Bird):
    """Balanced starter bird with a short war-cry feather burst."""

    def __init__(self, assets: AssetManager) -> None:
        super().__init__("red", assets)

    def activate_skill(
        self, physics_world: object, particles: object, targets: list[object]
    ) -> bool:
        if self.skill_used or not self.launched or self.body is None:
            return False
        self.skill_used = True
        self.assets.play_sound("bird_skill")
        pos = (float(self.body.position.x), float(self.body.position.y))
        particles.emit_debris(pos, (220, 60, 60), count=8)
        return True


class YellowBird(Bird):
    """Dash bird: accelerates sharply along flight direction, strong vs wood."""

    def __init__(self, assets: AssetManager) -> None:
        super().__init__("yellow", assets)

    def activate_skill(
        self, physics_world: object, particles: object, targets: list[object]
    ) -> bool:
        if self.skill_used or not self.launched or self.has_impacted or self.body is None:
            return False
        self.skill_used = True
        vx, vy = self.body.velocity
        speed = math.hypot(vx, vy)
        if speed < 10.0:
            vx, vy = 450.0, 0.0
        mult = float(self.spec.get("boost_multiplier", 2.1))
        self.body.velocity = (vx * mult, vy * mult)
        self.assets.play_sound("bird_skill")
        pos = (float(self.body.position.x), float(self.body.position.y))
        particles.emit_debris(pos, (255, 224, 70), count=14)
        return True


class BlackBird(Bird):
    """Bomb bird: explodes on Space or after a short fuse on impact."""

    def __init__(self, assets: AssetManager) -> None:
        super().__init__("black", assets)
        self.fuse_active = False
        self.fuse_timer = float(self.spec.get("fuse_seconds", 1.4))
        self.exploded = False
        self._pending_world = None
        self._pending_particles = None
        self._pending_targets: list[object] = []

    def bind_context(self, physics_world: object, particles: object, targets: list[object]) -> None:
        self._pending_world = physics_world
        self._pending_particles = particles
        self._pending_targets = targets

    def on_impact(self) -> None:
        super().on_impact()
        if not self.exploded and not self.fuse_active:
            self.fuse_active = True

    def activate_skill(
        self, physics_world: object, particles: object, targets: list[object]
    ) -> bool:
        if self.exploded or not self.launched or self.body is None:
            return False
        self._explode(physics_world, particles, targets)
        return True

    def _explode(self, physics_world: object, particles: object, targets: list[object]) -> None:
        if self.exploded or self.body is None:
            return
        self.exploded = True
        self.skill_used = True
        self.destroyed = True
        center = (float(self.body.position.x), float(self.body.position.y))
        radius = float(self.spec.get("explosion_radius", 175.0))
        impulse = float(self.spec.get("explosion_impulse", 2800.0))
        damage = float(self.spec.get("explosion_damage", 165.0))

        physics_world.apply_explosion(center, radius, impulse, damage, targets)
        particles.emit_explosion(center, radius)
        self.assets.play_sound("explosion")
        physics_world.schedule_removal(self)

    def update(self, dt: float) -> None:
        super().update(dt)
        if self.fuse_active and not self.exploded:
            self.fuse_timer -= dt
            # Pulse red warning tint while fuse counts down
            if int(self.fuse_timer * 12) % 2 == 0 and self.image is not None:
                tinted = self.image.copy()
                tinted.fill((120, 20, 20, 0), special_flags=pygame.BLEND_RGB_ADD)
                self.image = tinted
            if self.fuse_timer <= 0.0 and self._pending_world is not None:
                self._explode(
                    self._pending_world,
                    self._pending_particles,
                    self._pending_targets,
                )


def create_bird(bird_type: str, assets: AssetManager) -> Bird:
    """Factory function returning the corresponding Bird subclass."""
    if bird_type == "yellow":
        return YellowBird(assets)
    if bird_type == "black":
        return BlackBird(assets)
    return RedBird(assets)
