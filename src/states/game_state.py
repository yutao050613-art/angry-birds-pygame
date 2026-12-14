"""Core gameplay state orchestrating physics, entities, turns, HUD, and pause menu."""

from __future__ import annotations

import random
from typing import TYPE_CHECKING, Any, Optional

import pygame

from levels import LEVELS, get_level_by_id, get_world_of_level
from settings import (
    BIRD_SPECS,
    CREAM,
    GROUND_Y,
    KEYBOARD_ANGLE_STEP,
    KEYBOARD_POWER_STEP,
    MAX_FLIGHT_SECONDS,
    OUT_OF_BOUNDS_MARGIN,
    PHYSICS_SUBSTEPS,
    SCREEN_HEIGHT,
    SCREEN_WIDTH,
    SETTLE_SPEED_THRESHOLD,
    SETTLE_WAIT_SECONDS,
    SLING_MAX_PULL,
    SLING_POS,
    UI_GREEN,
    UI_GREEN_HOVER,
    UI_RED,
    UNUSED_BIRD_BONUS,
    WHITE,
)
from src.core.background import ThemedBackground
from src.core.physics import PhysicsWorld
from src.core.themes import get_theme
from src.entities.bird import Bird, BlackBird, create_bird
from src.entities.block import Block
from src.entities.particle import ParticleSystem
from src.entities.pig import Pig
from src.entities.slingshot import Slingshot
from src.states.base_state import BaseState
from src.ui import Button, draw_panel, draw_progress_bar, draw_text_with_shadow

if TYPE_CHECKING:
    from main import GameApp


class GameState(BaseState):
    """Runs an active Angry Birds level with turn management and pause overlay."""

    def __init__(self, app: GameApp) -> None:
        super().__init__(app)
        self.level_id = 1
        self.level_data: dict[str, Any] = LEVELS[0]
        self.theme_key = "plains"
        self.theme = get_theme(self.theme_key)
        self.background = ThemedBackground(self.theme_key, self.app.assets)

        self.physics: Optional[PhysicsWorld] = None
        self.slingshot = Slingshot()

        self.birds_group = pygame.sprite.Group()
        self.blocks_group = pygame.sprite.Group()
        self.pigs_group = pygame.sprite.Group()
        self.particles_group = pygame.sprite.Group()
        self.particles = ParticleSystem(self.particles_group)

        self.bird_queue: list[Bird] = []
        self.active_bird: Optional[Bird] = None
        self.spent_birds: list[Bird] = []

        self.turn_phase = "AIMING"  # AIMING | FLYING | SETTLING | ENDING
        self.settle_timer = 0.0
        self.end_delay_timer = 0.0
        self.pending_win = False

        self.score = 0
        self.shake_intensity = 0.0
        self.paused = False

        self.world_surface = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT))
        self.hud_font = self.app.assets.get_font(22, bold=True)
        self.small_font = self.app.assets.get_font(17)
        self.popup_font = self.app.assets.get_font(20, bold=True)

        # HUD & Pause buttons
        self.btn_pause = Button((SCREEN_WIDTH - 115, 16, 98, 38), "暂停", self.small_font)
        self.btn_restart = Button(
            (SCREEN_WIDTH - 225, 16, 98, 38),
            "重开(R)",
            self.small_font,
            bg_color=(98, 108, 128),
            hover_color=(122, 134, 156),
        )

        cx = SCREEN_WIDTH // 2
        self.btn_resume = Button((cx - 120, 250, 240, 48), "继续游戏", self.hud_font, bg_color=UI_GREEN, hover_color=UI_GREEN_HOVER)
        self.btn_mute = Button((cx - 120, 314, 240, 46), "音效：开启", self.hud_font)
        self.btn_pause_restart = Button((cx - 120, 376, 240, 46), "重新开始本关", self.hud_font)
        self.btn_pause_select = Button(
            (cx - 120, 438, 240, 46),
            "返回选关",
            self.hud_font,
            bg_color=UI_RED,
            hover_color=(232, 92, 88),
        )

    def on_enter(self, **kwargs: Any) -> None:
        self.level_id = int(kwargs.get("level_id", 1))
        self._load_level(self.level_id)

    def _load_level(self, level_id: int) -> None:
        self.level_data = get_level_by_id(level_id)
        world = get_world_of_level(level_id)
        self.theme_key = world["theme"]
        self.theme = get_theme(self.theme_key)
        self.background = ThemedBackground(self.theme_key, self.app.assets)

        self.paused = False
        self.score = 0
        self.shake_intensity = 0.0
        self.turn_phase = "AIMING"
        self.settle_timer = 0.0
        self.end_delay_timer = 0.0
        self.pending_win = False

        self.birds_group.empty()
        self.blocks_group.empty()
        self.pigs_group.empty()
        self.particles_group.empty()
        self.bird_queue.clear()
        self.spent_birds.clear()
        self.active_bird = None
        self.slingshot.reset()

        self.physics = PhysicsWorld(
            on_entity_destroyed=self._on_entity_destroyed,
            on_impact_sound=self._on_impact_sound,
            on_screen_shake=self._add_screen_shake,
        )

        # Spawn blocks
        for blk_cfg in self.level_data["blocks"]:
            block = Block(
                space=self.physics.space,
                assets=self.app.assets,
                material=blk_cfg["material"],
                pos=blk_cfg["pos"],
                size=blk_cfg["size"],
                angle_deg=blk_cfg.get("angle", 0.0),
            )
            self.blocks_group.add(block)

        # Spawn pigs
        for pig_cfg in self.level_data["pigs"]:
            pig = Pig(
                space=self.physics.space,
                assets=self.app.assets,
                pig_type=pig_cfg["type"],
                pos=pig_cfg["pos"],
            )
            self.pigs_group.add(pig)

        # Spawn bird queue
        for btype in self.level_data["birds"]:
            bird = create_bird(btype, self.app.assets)
            self.bird_queue.append(bird)
            self.birds_group.add(bird)

        self._load_next_bird()
        self._sync_mute_label()

    def _sync_mute_label(self) -> None:
        muted = bool(self.app.save_manager.data.get("muted", False))
        self.btn_mute.text = "音效：静音" if muted else "音效：开启"

    def _load_next_bird(self) -> None:
        if not self.bird_queue:
            self.active_bird = None
            return
        self.active_bird = self.bird_queue.pop(0)
        self.active_bird.set_idle_pos(SLING_POS, bob=False)
        self.slingshot.reset()
        self.turn_phase = "AIMING"
        self.settle_timer = 0.0

        # Position remaining waiting birds behind slingshot with idle bobbing
        spacing = 38 if len(self.bird_queue) >= 4 else 44
        for idx, bird in enumerate(self.bird_queue):
            bird.set_idle_pos((156 - idx * spacing, GROUND_Y - bird.radius), bob=True)

    def _launch_active_bird(self, velocity: tuple[float, float]) -> None:
        if self.active_bird is None or self.physics is None:
            return
        launch_pos = self.slingshot.get_bird_draw_pos()
        if isinstance(self.active_bird, BlackBird):
            targets = list(self.blocks_group.sprites()) + list(self.pigs_group.sprites())
            self.active_bird.bind_context(self.physics, self.particles, targets)
        self.active_bird.launch(self.physics.space, launch_pos, velocity)
        self.app.assets.play_sound("launch")
        self.turn_phase = "FLYING"
        self.settle_timer = 0.0

    def _on_entity_destroyed(self, entity: object, pos: tuple[float, float]) -> None:
        if isinstance(entity, (Block, Pig)):
            points = entity.score_value
            self.score += points
            self.particles.emit_score_popup(pos, points, self.popup_font)
            self.particles.emit_debris(pos, entity.color, count=12)
            if isinstance(entity, Pig):
                self.app.assets.play_sound("pig_pop")

    def _on_impact_sound(self, sound_key: str, impulse: float) -> None:
        self.app.assets.play_sound(sound_key)

    def _add_screen_shake(self, amount: float) -> None:
        self.shake_intensity = min(16.0, max(self.shake_intensity, amount))

    def handle_event(self, event: pygame.event.Event) -> None:
        if self.paused:
            self._handle_pause_event(event)
            return

        if self.btn_pause.handle_click(event) or (
            event.type == pygame.KEYDOWN and event.key in (pygame.K_ESCAPE, pygame.K_p)
        ):
            self.app.assets.play_sound("click")
            self.paused = True
            return

        if self.btn_restart.handle_click(event) or (
            event.type == pygame.KEYDOWN and event.key == pygame.K_r
        ):
            self.app.assets.play_sound("click")
            self._load_level(self.level_id)
            return

        if self.turn_phase == "AIMING" and self.active_bird is not None:
            if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                if self.slingshot.start_drag(event.pos):
                    self.active_bird.set_idle_pos(self.slingshot.get_bird_draw_pos())
            elif event.type == pygame.MOUSEMOTION:
                if self.slingshot.dragging:
                    self.slingshot.update_drag(event.pos)
                    self.active_bird.set_idle_pos(self.slingshot.get_bird_draw_pos())
            elif event.type == pygame.MOUSEBUTTONUP and event.button == 1:
                vel = self.slingshot.release_drag()
                if vel is not None:
                    self._launch_active_bird(vel)
                else:
                    self.active_bird.set_idle_pos(SLING_POS)
            elif event.type == pygame.KEYDOWN and event.key == pygame.K_SPACE:
                vel = self.slingshot.launch_keyboard()
                self._launch_active_bird(vel)

        elif self.turn_phase == "FLYING" and self.active_bird is not None:
            if (
                (event.type == pygame.KEYDOWN and event.key == pygame.K_SPACE)
                or (event.type == pygame.MOUSEBUTTONDOWN and event.button == 1)
            ):
                targets = list(self.blocks_group.sprites()) + list(self.pigs_group.sprites())
                self.active_bird.activate_skill(self.physics, self.particles, targets)

    def _handle_pause_event(self, event: pygame.event.Event) -> None:
        if self.btn_resume.handle_click(event) or (
            event.type == pygame.KEYDOWN and event.key in (pygame.K_ESCAPE, pygame.K_p)
        ):
            self.app.assets.play_sound("click")
            self.paused = False
        elif self.btn_mute.handle_click(event):
            cur = bool(self.app.save_manager.data.get("muted", False))
            self.app.save_manager.set_audio_settings(muted=not cur)
            self.app.assets.set_volumes(
                self.app.save_manager.data["bgm_volume"],
                self.app.save_manager.data["sfx_volume"],
                self.app.save_manager.data["muted"],
            )
            self._sync_mute_label()
            self.app.assets.play_sound("click")
        elif self.btn_pause_restart.handle_click(event):
            self.app.assets.play_sound("click")
            self._load_level(self.level_id)
        elif self.btn_pause_select.handle_click(event):
            self.app.assets.play_sound("click")
            self.app.change_state("select", world_id=self.level_data["world"])

    def update(self, dt: float) -> None:
        if self.paused or self.physics is None:
            return

        # Continuous keyboard fine-tuning while aiming
        if self.turn_phase == "AIMING" and self.active_bird is not None and not self.slingshot.dragging:
            keys = pygame.key.get_pressed()
            d_angle = 0.0
            d_power = 0.0
            if keys[pygame.K_UP]:
                d_angle += KEYBOARD_ANGLE_STEP * (dt * 60.0)
            if keys[pygame.K_DOWN]:
                d_angle -= KEYBOARD_ANGLE_STEP * (dt * 60.0)
            if keys[pygame.K_RIGHT]:
                d_power += KEYBOARD_POWER_STEP * (dt * 60.0)
            if keys[pygame.K_LEFT]:
                d_power -= KEYBOARD_POWER_STEP * (dt * 60.0)
            if d_angle != 0.0 or d_power != 0.0:
                self.slingshot.adjust_keyboard(d_angle, d_power)
                self.active_bird.set_idle_pos(self.slingshot.get_bird_draw_pos())

        focus_x: Optional[float] = None
        if self.turn_phase == "FLYING" and self.active_bird is not None and self.active_bird.body is not None:
            focus_x = float(self.active_bird.body.position.x)
        self.background.update(dt, focus_x=focus_x)

        self.physics.step(dt, substeps=PHYSICS_SUBSTEPS)
        self.birds_group.update(dt)
        self.blocks_group.update(dt)
        self.pigs_group.update(dt)
        self.particles_group.update(dt)

        self._cleanup_out_of_bounds()

        if self.shake_intensity > 0.0:
            self.shake_intensity = max(0.0, self.shake_intensity - dt * 28.0)

        self._update_turn_state(dt)

    def _cleanup_out_of_bounds(self) -> None:
        if self.physics is None:
            return
        for entity in list(self.pigs_group.sprites()) + list(self.blocks_group.sprites()):
            x, y = entity.body.position.x, entity.body.position.y
            if (
                x < -OUT_OF_BOUNDS_MARGIN
                or x > SCREEN_WIDTH + OUT_OF_BOUNDS_MARGIN
                or y > SCREEN_HEIGHT + OUT_OF_BOUNDS_MARGIN
            ):
                if not entity.destroyed:
                    entity.destroyed = True
                    self.physics.schedule_removal(entity)

    def _is_world_settled(self) -> bool:
        for sprite in list(self.blocks_group.sprites()) + list(self.pigs_group.sprites()):
            if sprite.get_speed() > SETTLE_SPEED_THRESHOLD:
                return False
        if self.active_bird is not None and not self.active_bird.destroyed and self.active_bird.launched:
            if self.active_bird.get_speed() > SETTLE_SPEED_THRESHOLD:
                return False
        return True

    def _update_turn_state(self, dt: float) -> None:
        # Victory check as soon as all pigs are gone and debris calms briefly
        if len(self.pigs_group) == 0 and self.turn_phase != "ENDING":
            self.turn_phase = "ENDING"
            self.pending_win = True
            self.end_delay_timer = 1.4
            return

        if self.turn_phase == "ENDING":
            self.end_delay_timer -= dt
            if self.end_delay_timer <= 0.0:
                self._finish_level(self.pending_win)
            return

        if self.turn_phase == "FLYING" and self.active_bird is not None:
            bird_oob = False
            if self.active_bird.body is not None:
                bx = self.active_bird.body.position.x
                by = self.active_bird.body.position.y
                bird_oob = bx < -90 or bx > SCREEN_WIDTH + 90 or by > SCREEN_HEIGHT + 90

            # Don't end turn while BlackBird fuse is still ticking
            fuse_ticking = (
                isinstance(self.active_bird, BlackBird)
                and self.active_bird.fuse_active
                and not self.active_bird.exploded
            )
            if not fuse_ticking and (
                self.active_bird.destroyed
                or bird_oob
                or self.active_bird.flight_time >= MAX_FLIGHT_SECONDS
                or (self.active_bird.has_impacted and self.active_bird.get_speed() < SETTLE_SPEED_THRESHOLD)
            ):
                self.turn_phase = "SETTLING"
                self.settle_timer = 0.0

        elif self.turn_phase == "SETTLING":
            self.settle_timer += dt
            if self._is_world_settled() or self.settle_timer >= SETTLE_WAIT_SECONDS:
                if len(self.pigs_group) == 0:
                    self.turn_phase = "ENDING"
                    self.pending_win = True
                    self.end_delay_timer = 1.0
                elif self.bird_queue:
                    if self.active_bird is not None:
                        self.spent_birds.append(self.active_bird)
                    self._load_next_bird()
                else:
                    self.turn_phase = "ENDING"
                    self.pending_win = False
                    self.end_delay_timer = 1.0

    def _finish_level(self, won: bool) -> None:
        unused_count = len(self.bird_queue) + (1 if self.active_bird is not None and not self.active_bird.launched else 0)
        bonus = unused_count * UNUSED_BIRD_BONUS if won else 0
        final_score = self.score + bonus

        stars = 0
        is_new_record = False
        if won:
            thresholds = self.level_data["stars"]
            stars = 1
            if final_score >= thresholds[1]:
                stars = 2
            if final_score >= thresholds[2]:
                stars = 3
            is_new_record = self.app.save_manager.record_level_win(
                self.level_id, final_score, stars, len(LEVELS)
            )
            self.app.assets.play_sound("win")
        else:
            self.app.assets.play_sound("lose")

        self.app.change_state(
            "result",
            level_id=self.level_id,
            won=won,
            score=final_score,
            bonus=bonus,
            stars=stars,
            is_new_record=is_new_record,
        )

    def draw(self, screen: pygame.Surface) -> None:
        # Render battlefield onto off-screen surface so screen shake doesn't jitter HUD
        ws = self.world_surface
        self.background.draw(ws)

        # Flight trails for launched birds
        for bird in self.spent_birds:
            bird.draw_trail(ws)
        if self.active_bird is not None and self.active_bird.launched:
            self.active_bird.draw_trail(ws)

        self.slingshot.draw_back(ws)
        self.blocks_group.draw(ws)
        self.pigs_group.draw(ws)
        self.birds_group.draw(ws)
        self.slingshot.draw_front(ws)
        self.particles_group.draw(ws)

        ox = random.randint(-int(self.shake_intensity), int(self.shake_intensity)) if self.shake_intensity >= 1.0 else 0
        oy = random.randint(-int(self.shake_intensity), int(self.shake_intensity)) if self.shake_intensity >= 1.0 else 0
        screen.blit(ws, (ox, oy))

        self._draw_hud(screen)
        if self.paused:
            self._draw_pause_overlay(screen)

    def _draw_hud(self, screen: pygame.Surface) -> None:
        high = self.app.save_manager.get_level_stats(self.level_id)["high_score"]
        accent = self.theme["accent"]

        # Top-left status card (level name, score, remaining birds & pigs)
        hud_box = pygame.Surface((330, 96), pygame.SRCALPHA)
        pygame.draw.rect(hud_box, (22, 26, 38, 165), hud_box.get_rect(), border_radius=14)
        pygame.draw.rect(hud_box, (*accent, 235), hud_box.get_rect(), width=2, border_radius=14)
        screen.blit(hud_box, (14, 12))

        draw_text_with_shadow(screen, self.small_font, self.level_data["name"], (26, 18), color=WHITE)
        draw_text_with_shadow(
            screen,
            self.small_font,
            f"得分：{self.score}   最高：{high}",
            (26, 42),
            color=(255, 232, 118),
        )

        # Remaining birds icons + remaining pigs badge
        bx = 26
        for bird in self.bird_queue:
            icon = pygame.transform.smoothscale(
                self.app.assets.get_bird_surface(bird.bird_type, 12), (24, 24)
            )
            screen.blit(icon, (bx, 72))
            bx += 26
        if not self.bird_queue:
            empty_txt = self.small_font.render("最后一只", True, (220, 226, 236))
            screen.blit(empty_txt, (26, 74))

        pig_icon = pygame.transform.smoothscale(
            self.app.assets.get_pig_surface("normal", 11), (24, 24)
        )
        screen.blit(pig_icon, (254, 72))
        draw_text_with_shadow(screen, self.small_font, f"×{len(self.pigs_group)}", (282, 74), color=(166, 245, 132))

        # Top-center 3-star progress bar
        thresholds = self.level_data["stars"]
        max_star_score = max(1, thresholds[2])
        ticks = [thresholds[0] / max_star_score, thresholds[1] / max_star_score, 1.0]
        bar_rect = pygame.Rect(SCREEN_WIDTH // 2 - 150, 22, 300, 18)
        draw_progress_bar(screen, bar_rect, self.score / max_star_score, ticks, accent)

        # Keyboard/drag aiming angle & power readout near slingshot
        if self.turn_phase == "AIMING" and self.slingshot.is_aiming():
            angle_deg = int(round(self.slingshot.aim_angle_deg))
            power_pct = int(round((self.slingshot.aim_power / SLING_MAX_PULL) * 100))
            aim_txt = self.small_font.render(f"仰角 {angle_deg}° | 力度 {power_pct}%", True, WHITE)
            aim_bg = pygame.Surface((aim_txt.get_width() + 18, 28), pygame.SRCALPHA)
            pygame.draw.rect(aim_bg, (20, 24, 34, 180), aim_bg.get_rect(), border_radius=8)
            pos_x = int(SLING_POS[0] - aim_bg.get_width() // 2)
            pos_y = int(SLING_POS[1] - 110)
            screen.blit(aim_bg, (pos_x, pos_y))
            screen.blit(aim_txt, (pos_x + 9, pos_y + 4))

        # Active bird skill prompt at bottom-left (exact text-measured width)
        if self.active_bird is not None:
            spec = BIRD_SPECS[self.active_bird.bird_type]
            hint = f"当前：{spec['name']} — {spec['skill_desc']} | 方向键微调 / 鼠标拖拽"
            txt = self.small_font.render(hint, True, CREAM)
            bar = pygame.Surface((txt.get_width() + 24, 32), pygame.SRCALPHA)
            pygame.draw.rect(bar, (20, 26, 36, 175), bar.get_rect(), border_radius=8)
            screen.blit(bar, (18, SCREEN_HEIGHT - 44))
            screen.blit(txt, (30, SCREEN_HEIGHT - 40))

        self.btn_restart.draw(screen)
        self.btn_pause.draw(screen)

    def _draw_pause_overlay(self, screen: pygame.Surface) -> None:
        dim = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT), pygame.SRCALPHA)
        dim.fill((12, 16, 24, 165))
        screen.blit(dim, (0, 0))

        panel = draw_panel(screen, (SCREEN_WIDTH // 2 - 195, 162, 390, 368), style="cream", accent=self.theme["accent"], radius=20)
        title_font = self.app.assets.get_font(34, bold=True)
        t_surf = title_font.render("游戏暂停", True, (58, 38, 22))
        screen.blit(t_surf, t_surf.get_rect(center=(panel.centerx, panel.top + 46)))

        for btn in (self.btn_resume, self.btn_mute, self.btn_pause_restart, self.btn_pause_select):
            btn.draw(screen)
