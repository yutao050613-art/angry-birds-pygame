"""Pymunk 2D rigid-body physics wrapper and collision damage handler."""

from __future__ import annotations

import math
from typing import Callable, Optional

import pymunk

from settings import (
    BIRD_SPECS,
    COLLISION_BIRD,
    COLLISION_BLOCK,
    COLLISION_GROUND,
    COLLISION_PIG,
    GRAVITY,
    GROUND_Y,
    IMPULSE_TO_DAMAGE,
    MIN_DAMAGE_IMPULSE,
    SCREEN_WIDTH,
    SPACE_DAMPING,
)


class PhysicsWorld:
    """Encapsulates pymunk.Space, ground geometry, collision callbacks, and explosions."""

    def __init__(
        self,
        on_entity_damaged: Optional[Callable[[object, float], None]] = None,
        on_entity_destroyed: Optional[Callable[[object, tuple[float, float]], None]] = None,
        on_impact_sound: Optional[Callable[[str, float], None]] = None,
        on_screen_shake: Optional[Callable[[float], None]] = None,
    ) -> None:
        self.space = pymunk.Space()
        self.space.gravity = GRAVITY
        self.space.damping = SPACE_DAMPING

        self.on_entity_damaged = on_entity_damaged
        self.on_entity_destroyed = on_entity_destroyed
        self.on_impact_sound = on_impact_sound
        self.on_screen_shake = on_screen_shake

        # Grace period right after level spawn so initial stack settling causes no damage
        self.grace_timer = 0.45
        self._pending_removals: set[int] = set()

        self._create_ground()
        self._register_collisions()

    def _create_ground(self) -> None:
        ground_body = self.space.static_body
        # Place segment center 2px below GROUND_Y with radius 2px so top surface sits exactly at GROUND_Y
        ground_y = float(GROUND_Y + 2.0)
        ground_shape = pymunk.Segment(
            ground_body, (-250.0, ground_y), (float(SCREEN_WIDTH + 350), ground_y), 2.0
        )
        ground_shape.friction = 0.95
        ground_shape.elasticity = 0.25
        ground_shape.collision_type = COLLISION_GROUND
        self.space.add(ground_shape)

    def _register_collisions(self) -> None:
        pairs = [
            (COLLISION_BIRD, COLLISION_BLOCK),
            (COLLISION_BIRD, COLLISION_PIG),
            (COLLISION_BIRD, COLLISION_GROUND),
            (COLLISION_BLOCK, COLLISION_BLOCK),
            (COLLISION_BLOCK, COLLISION_PIG),
            (COLLISION_BLOCK, COLLISION_GROUND),
            (COLLISION_PIG, COLLISION_GROUND),
        ]
        for type_a, type_b in pairs:
            if hasattr(self.space, "on_collision"):
                # Pymunk 7.x API
                self.space.on_collision(type_a, type_b, post_solve=self._post_solve)
            else:
                # Pymunk 6.x fallback
                handler = self.space.add_collision_handler(type_a, type_b)
                handler.post_solve = self._post_solve

    def _post_solve(self, arbiter: pymunk.Arbiter, space: pymunk.Space, data: object = None) -> None:
        shape_a, shape_b = arbiter.shapes
        owner_a = getattr(shape_a, "owner", None)
        owner_b = getattr(shape_b, "owner", None)

        if owner_a is not None and hasattr(owner_a, "on_impact"):
            owner_a.on_impact()
        if owner_b is not None and hasattr(owner_b, "on_impact"):
            owner_b.on_impact()

        if self.grace_timer > 0.0:
            return

        # Use sqrt(total_ke) so static resting weight never damages supporting blocks
        impact_energy = math.sqrt(max(0.0, float(arbiter.total_ke)))
        if impact_energy < MIN_DAMAGE_IMPULSE:
            return

        base_damage = (impact_energy - MIN_DAMAGE_IMPULSE) * IMPULSE_TO_DAMAGE
        if base_damage <= 0.5:
            return

        # Determine material bonus if a bird is involved
        mult_a = self._get_attacker_multiplier(owner_b, owner_a)
        mult_b = self._get_attacker_multiplier(owner_a, owner_b)

        if owner_a is not None and hasattr(owner_a, "take_damage"):
            self._apply_damage(owner_a, base_damage * mult_a)
        if owner_b is not None and hasattr(owner_b, "take_damage"):
            self._apply_damage(owner_b, base_damage * mult_b)

        # Impact audio & screen shake feedback
        if impact_energy > 220.0 and self.on_impact_sound is not None:
            sound_key = self._pick_impact_sound(owner_a, owner_b)
            if sound_key:
                self.on_impact_sound(sound_key, impact_energy)
        if impact_energy > 520.0 and self.on_screen_shake is not None:
            self.on_screen_shake(min(8.0, impact_energy / 160.0))

    @staticmethod
    def _get_attacker_multiplier(attacker: object, target: object) -> float:
        if attacker is None or target is None:
            return 1.0
        bird_type = getattr(attacker, "bird_type", None)
        material = getattr(target, "material", None)
        if bird_type == "yellow" and material == "wood":
            return float(BIRD_SPECS["yellow"].get("wood_damage_mult", 2.0))
        if bird_type == "black" and material == "stone":
            return float(BIRD_SPECS["black"].get("stone_damage_mult", 1.6))
        return 1.0

    @staticmethod
    def _pick_impact_sound(owner_a: object, owner_b: object) -> str:
        for obj in (owner_a, owner_b):
            mat = getattr(obj, "material", None)
            if mat in ("wood", "ice", "stone"):
                return f"hit_{mat}"
        return "hit_wood"

    def _apply_damage(self, entity: object, damage: float) -> None:
        if getattr(entity, "destroyed", False):
            return
        was_destroyed = entity.take_damage(damage)
        if self.on_entity_damaged is not None:
            self.on_entity_damaged(entity, damage)
        if was_destroyed:
            self.schedule_removal(entity)

    def schedule_removal(self, entity: object) -> None:
        eid = id(entity)
        if eid in self._pending_removals:
            return
        self._pending_removals.add(eid)
        self.space.add_post_step_callback(self._remove_entity_callback, eid, entity=entity)

    def _remove_entity_callback(self, space: pymunk.Space, eid: int, entity: object) -> None:
        self._pending_removals.discard(eid)
        pos = (0.0, 0.0)
        body = getattr(entity, "body", None)
        shape = getattr(entity, "shape", None)
        if body is not None:
            pos = (float(body.position.x), float(body.position.y))
        if shape is not None and shape in space.shapes:
            space.remove(shape)
        if body is not None and body in space.bodies:
            space.remove(body)
        if hasattr(entity, "kill"):
            entity.kill()
        if self.on_entity_destroyed is not None:
            self.on_entity_destroyed(entity, pos)

    def apply_explosion(
        self,
        center: tuple[float, float],
        radius: float,
        max_impulse: float,
        max_damage: float,
        targets: list[object],
    ) -> None:
        """Apply radial shockwave impulse and distance-attenuated damage."""
        cx, cy = center
        for entity in list(targets):
            if getattr(entity, "destroyed", False):
                continue
            body = getattr(entity, "body", None)
            if body is None:
                continue
            dx = body.position.x - cx
            dy = body.position.y - cy
            dist = math.hypot(dx, dy)
            if dist > radius:
                continue

            falloff = max(0.15, 1.0 - (dist / radius) * 0.85)
            if dist < 1e-3:
                nx, ny = 0.0, -1.0
            else:
                nx, ny = dx / dist, dy / dist

            # Slight upward bias makes block stacks scatter dramatically
            impulse_vec = (nx * max_impulse * falloff, (ny - 0.25) * max_impulse * falloff)
            body.apply_impulse_at_world_point(impulse_vec, body.position)

            mat = getattr(entity, "material", None)
            mult = float(BIRD_SPECS["black"].get("stone_damage_mult", 1.6)) if mat == "stone" else 1.0
            self._apply_damage(entity, max_damage * falloff * mult)

        if self.on_screen_shake is not None:
            self.on_screen_shake(14.0)

    def step(self, dt: float, substeps: int = 2) -> None:
        if self.grace_timer > 0.0:
            self.grace_timer = max(0.0, self.grace_timer - dt)
        sub_dt = dt / max(1, substeps)
        for _ in range(substeps):
            self.space.step(sub_dt)
