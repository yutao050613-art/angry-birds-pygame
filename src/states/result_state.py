"""Level completion / failure result screen."""

from __future__ import annotations

from typing import TYPE_CHECKING, Any

import pygame

from levels import TOTAL_LEVELS, get_world_of_level
from settings import SCREEN_HEIGHT, SCREEN_WIDTH, UI_GREEN, UI_GREEN_HOVER, UI_RED
from src.core.themes import get_theme
from src.states.base_state import BaseState
from src.ui import Button, draw_panel, draw_star

if TYPE_CHECKING:
    from main import GameApp


class ResultState(BaseState):
    """Displays score breakdown, star rating, and replay/next-level options."""

    def __init__(self, app: GameApp) -> None:
        super().__init__(app)
        self.level_id = 1
        self.world_id = 1
        self.theme_key = "plains"
        self.won = False
        self.score = 0
        self.bonus = 0
        self.stars = 0
        self.is_new_record = False

        btn_font = self.app.assets.get_font(22, bold=True)
        cx = SCREEN_WIDTH // 2
        self.btn_next = Button(
            (cx - 125, 420, 250, 48),
            "下一关 →",
            btn_font,
            bg_color=UI_GREEN,
            hover_color=UI_GREEN_HOVER,
        )
        self.btn_retry = Button((cx - 125, 480, 250, 46), "再玩一次", btn_font)
        self.btn_select = Button(
            (cx - 125, 538, 250, 46),
            "返回选关",
            btn_font,
            bg_color=(98, 108, 128),
            hover_color=(122, 134, 156),
        )

    def on_enter(self, **kwargs: Any) -> None:
        self.level_id = int(kwargs.get("level_id", 1))
        world = get_world_of_level(self.level_id)
        self.world_id = world["id"]
        self.theme_key = world["theme"]

        self.won = bool(kwargs.get("won", False))
        self.score = int(kwargs.get("score", 0))
        self.bonus = int(kwargs.get("bonus", 0))
        self.stars = int(kwargs.get("stars", 0))
        self.is_new_record = bool(kwargs.get("is_new_record", False))
        self.btn_next.enabled = self.won and self.level_id < TOTAL_LEVELS

    def handle_event(self, event: pygame.event.Event) -> None:
        if self.btn_next.enabled and self.btn_next.handle_click(event):
            self.app.assets.play_sound("click")
            self.app.change_state("game", level_id=self.level_id + 1)
        elif self.btn_retry.handle_click(event) or (
            event.type == pygame.KEYDOWN and event.key == pygame.K_r
        ):
            self.app.assets.play_sound("click")
            self.app.change_state("game", level_id=self.level_id)
        elif self.btn_select.handle_click(event) or (
            event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE
        ):
            self.app.assets.play_sound("click")
            self.app.change_state("select", world_id=self.world_id)

    def update(self, dt: float) -> None:
        self.app.assets.get_themed_background(self.theme_key).update(dt)

    def draw(self, screen: pygame.Surface) -> None:
        self.app.assets.get_themed_background(self.theme_key).draw(screen)
        dim = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT), pygame.SRCALPHA)
        dim.fill((12, 16, 24, 145))
        screen.blit(dim, (0, 0))

        theme = get_theme(self.theme_key)
        panel = draw_panel(screen, (SCREEN_WIDTH // 2 - 255, 102, 510, 512), style="cream", accent=theme["accent"], radius=22)

        title_font = self.app.assets.get_font(44, bold=True)
        info_font = self.app.assets.get_font(24, bold=True)

        header = "关卡胜利！" if self.won else "挑战失败..."
        header_color = (42, 148, 56) if self.won else UI_RED
        h_surf = title_font.render(header, True, header_color)
        screen.blit(h_surf, h_surf.get_rect(center=(panel.centerx, panel.top + 52)))

        for i in range(3):
            draw_star(
                screen,
                (panel.centerx - 78 + i * 78, panel.top + 135),
                29,
                filled=(i < self.stars),
            )

        score_surf = info_font.render(f"总得分：{self.score}", True, (56, 38, 22))
        screen.blit(score_surf, score_surf.get_rect(center=(panel.centerx, panel.top + 204)))

        if self.bonus > 0:
            b_surf = self.app.assets.get_font(18).render(
                f"（含剩余小鸟奖励 +{self.bonus} 分）", True, (158, 96, 18)
            )
            screen.blit(b_surf, b_surf.get_rect(center=(panel.centerx, panel.top + 238)))
        if self.is_new_record:
            rec_surf = self.app.assets.get_font(21, bold=True).render(
                "★ 刷新本关最高分纪录！ ★", True, (206, 124, 14)
            )
            screen.blit(rec_surf, rec_surf.get_rect(center=(panel.centerx, panel.top + 276)))
        elif not self.won:
            tip_surf = self.app.assets.get_font(19).render(
                "小提示：试试用黄鸟/黑鸟破坏建筑承重底座！", True, (86, 64, 44)
            )
            screen.blit(tip_surf, tip_surf.get_rect(center=(panel.centerx, panel.top + 262)))

        if self.btn_next.enabled:
            self.btn_next.draw(screen)
        self.btn_retry.draw(screen)
        self.btn_select.draw(screen)
