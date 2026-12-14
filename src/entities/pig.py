"""Target Pig entity backed by Pymunk circular rigid body."""

from __future__ import annotations

import math

import pygame
import pymunk

from settings import COLLISION_PIG, PIG_SPECS
from src.core.asset_manager import AssetManager


class Pig(pygame.sprite.Sprite):
    """Enemy pig target with health, bruised visual state, and defeat score."""

    def __init__(
        self,
        space: pymunk.Space,
        assets: AssetManager,
        pig_type: str,
        pos: tuple[float, float],
    ) -> None:
        super().__init__()
        self.pig_type = pig_type
        self.assets = assets
        self.spec = PIG_SPECS.get(pig_type, PIG_SPECS["normal"])

        self.radius = int(self.spec["radius"])
        self.max_hp = float(self.spec["hp"])
        self.hp = self.max_hp
        self.score_value = int(self.spec["score"])
        self.color = (128, 212, 82)
        self.destroyed = False
        self._damaged_sprite = False

        mass = float(self.spec["mass"])
        moment = pymunk.moment_for_circle(mass, 0.0, float(self.radius))
        self.body = pymunk.Body(mass, moment)
        self.body.position = (float(pos[0]), float(pos[1]))

        self.shape = pymunk.Circle(self.body, float(self.radius))
        self.shape.elasticity = float(self.spec["elasticity"])
        self.shape.friction = float(self.spec["friction"])
        self.shape.collision_type = COLLISION_PIG
        self.shape.owner = self

        space.add(self.body, self.shape)

        self.base_image = assets.get_pig_surface(pig_type, self.radius, damaged=False)
        self.image = self.base_image.copy()
        self.rect = self.image.get_rect(center=(int(pos[0]), int(pos[1])))

    def take_damage(self, amount: float) -> bool:
        if self.destroyed:
            return False
        self.hp -= amount
        if not self._damaged_sprite and self.hp < self.max_hp * 0.55:
            self._damaged_sprite = True
            self.base_image = self.assets.get_pig_surface(
                self.pig_type, self.radius, damaged=True
            )
        if self.hp <= 0.0:
            self.destroyed = True
            return True
        return False

    def get_speed(self) -> float:
        return float(self.body.velocity.length)

    def update(self, dt: float) -> None:
        if self.destroyed:
            return
        angle_deg = -math.degrees(self.body.angle)
        self.image = pygame.transform.rotate(self.base_image, angle_deg)
        self.rect = self.image.get_rect(
            center=(int(self.body.position.x), int(self.body.position.y))
        )
