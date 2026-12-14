"""Destructible building block entity (wood, ice, stone)."""

from __future__ import annotations

import math

import pygame
import pymunk

from settings import COLLISION_BLOCK, MATERIAL_SPECS
from src.core.asset_manager import AssetManager


class Block(pygame.sprite.Sprite):
    """Rigid-body rectangular block that cracks and shatters under impact."""

    def __init__(
        self,
        space: pymunk.Space,
        assets: AssetManager,
        material: str,
        pos: tuple[float, float],
        size: tuple[int, int],
        angle_deg: float = 0.0,
    ) -> None:
        super().__init__()
        self.material = material
        self.assets = assets
        self.width, self.height = int(size[0]), int(size[1])
        self.spec = MATERIAL_SPECS[material]

        self.max_hp = float(self.spec["hp"])
        self.hp = self.max_hp
        self.score_value = int(self.spec["score"])
        self.color = self.spec["color"]
        self.destroyed = False
        self._damaged_sprite = False

        mass = max(0.8, self.width * self.height * float(self.spec["density"]))
        moment = pymunk.moment_for_box(mass, (self.width, self.height))
        self.body = pymunk.Body(mass, moment)
        self.body.position = (float(pos[0]), float(pos[1]))
        self.body.angle = math.radians(angle_deg)

        self.shape = pymunk.Poly.create_box(self.body, (self.width, self.height))
        self.shape.elasticity = float(self.spec["elasticity"])
        self.shape.friction = float(self.spec["friction"])
        self.shape.collision_type = COLLISION_BLOCK
        self.shape.owner = self

        space.add(self.body, self.shape)

        self.base_image = assets.get_block_surface(material, self.width, self.height, damaged=False)
        self.image = self.base_image.copy()
        self.rect = self.image.get_rect(center=(int(pos[0]), int(pos[1])))

    def take_damage(self, amount: float) -> bool:
        if self.destroyed:
            return False
        self.hp -= amount
        if not self._damaged_sprite and self.hp < self.max_hp * 0.55:
            self._damaged_sprite = True
            self.base_image = self.assets.get_block_surface(
                self.material, self.width, self.height, damaged=True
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
