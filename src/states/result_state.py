"""Level completion / failure result screen."""

from __future__ import annotations

from typing import TYPE_CHECKING, Any

import pygame

from levels import LEVELS
from settings import CREAM, SCREEN_HEIGHT, SCREEN_WIDTH, UI_GREEN, UI_GREEN_HOVER, UI_PANEL_BG, UI_RED, WHITE
from src.states.base_state import BaseState
from src.ui import Button, draw_star, draw_text_with_shadow

if TYPE_CHECKING:
    from main import GameApp


class ResultState(BaseState):
    """Displays score breakdown, star rating, and replay/next-level options."""

    def __init__(self, app: GameApp) -> None:
        super().__init__(app)
        self.level_id = 1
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
        self.won = bool(kwargs.get("won", False))
        self.score = int(kwargs.get("score", 0))
        self.bonus = int(kwargs.get("bonus", 0))
        self.stars = int(kwargs.get("stars", 0))
        self.is_new_record = bool(kwargs.get("is_new_record", False))
        self.btn_next.enabled = self.won and self.level_id < len(LEVELS)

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
            self.app.change_state("select")

    def draw(self, screen: pygame.Surface) -> None:
        screen.blit(self.app.assets.get_background(), (0, 0))
        dim = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT), pygame.SRCALPHA)
        dim.fill((12, 16, 24, 150))
        screen.blit(dim, (0, 0))

        panel = pygame.Rect(SCREEN_WIDTH // 2 - 250, 105, 500, 505)
        pygame.draw.rect(screen, UI_PANEL_BG, panel, border_radius=20)
        pygame.draw.rect(screen, CREAM, panel, width=3, border_radius=20)

        title_font = self.app.assets.get_font(44, bold=True)
        info_font = self.app.assets.get_font(23)

        header = "关卡胜利！" if self.won else "挑战失败..."
        header_color = (145, 255, 130) if self.won else UI_RED
        draw_text_with_shadow(
            screen, title_font, header, (panel.centerx, panel.top + 52), color=header_color, center=True
        )

        # Stars row
        for i in range(3):
            draw_star(
                screen,
                (panel.centerx - 76 + i * 76, panel.top + 135),
                28,
                filled=(i < self.stars),
            )

        draw_text_with_shadow(
            screen,
            info_font,
            f"总得分：{self.score}",
            (panel.centerx, panel.top + 205),
            color=WHITE,
            center=True,
        )
        if self.bonus > 0:
            draw_text_with_shadow(
                screen,
                self.app.assets.get_font(18),
                f"（含剩余小鸟奖励 +{self.bonus} 分）",
                (panel.centerx, panel.top + 238),
                color=(255, 224, 110),
                center=True,
            )
        if self.is_new_record:
            draw_text_with_shadow(
                screen,
                self.app.assets.get_font(22, bold=True),
                "★ 刷新本关最高分纪录！ ★",
                (panel.centerx, panel.top + 275),
                color=(255, 215, 64),
                center=True,
            )
        elif not self.won:
            draw_text_with_shadow(
                screen,
                self.app.assets.get_font(19),
                "小提示：试试先用黄鸟/黑鸟破坏承重结构！",
                (panel.centerx, panel.top + 260),
                color=CREAM,
                center=True,
            )

        if self.btn_next.enabled:
            self.btn_next.draw(screen)
        self.btn_retry.draw(screen)
        self.btn_select.draw(screen)
