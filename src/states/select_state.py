"""Level selection screen displaying unlocked levels, stars, and high scores."""

from __future__ import annotations

from typing import TYPE_CHECKING, Any

import pygame

from levels import LEVELS
from settings import CREAM, SCREEN_WIDTH, UI_GREEN, UI_GREEN_HOVER, UI_PANEL_BG, WHITE
from src.states.base_state import BaseState
from src.ui import Button, draw_star, draw_text_with_shadow

if TYPE_CHECKING:
    from main import GameApp


class LevelSelectState(BaseState):
    """Displays level cards with persistent high scores and star ratings."""

    def __init__(self, app: GameApp) -> None:
        super().__init__(app)
        self.cards: list[tuple[dict[str, Any], pygame.Rect, Button]] = []
        btn_font = self.app.assets.get_font(22, bold=True)
        self.btn_back = Button(
            (40, 32, 150, 46),
            "← 返回主菜单",
            btn_font,
            bg_color=(88, 98, 118),
            hover_color=(112, 124, 146),
        )
        self._build_cards()

    def _build_cards(self) -> None:
        self.cards.clear()
        btn_font = self.app.assets.get_font(22, bold=True)
        card_w, card_h = 265, 360
        gap = 30
        total_w = len(LEVELS) * card_w + (len(LEVELS) - 1) * gap
        start_x = (SCREEN_WIDTH - total_w) // 2
        top_y = 185

        for idx, lvl in enumerate(LEVELS):
            rect = pygame.Rect(start_x + idx * (card_w + gap), top_y, card_w, card_h)
            unlocked = self.app.save_manager.is_level_unlocked(lvl["id"])
            btn = Button(
                (rect.left + 32, rect.bottom - 68, card_w - 64, 46),
                "进入关卡" if unlocked else "未解锁",
                btn_font,
                bg_color=UI_GREEN,
                hover_color=UI_GREEN_HOVER,
                enabled=unlocked,
            )
            self.cards.append((lvl, rect, btn))

    def on_enter(self, **kwargs: Any) -> None:
        self._build_cards()

    def handle_event(self, event: pygame.event.Event) -> None:
        if self.btn_back.handle_click(event) or (
            event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE
        ):
            self.app.assets.play_sound("click")
            self.app.change_state("menu")
            return

        for lvl, rect, btn in self.cards:
            if btn.enabled and (
                btn.handle_click(event)
                or (
                    event.type == pygame.MOUSEBUTTONDOWN
                    and event.button == 1
                    and rect.collidepoint(event.pos)
                )
            ):
                self.app.assets.play_sound("click")
                self.app.change_state("game", level_id=lvl["id"])
                return

    def draw(self, screen: pygame.Surface) -> None:
        screen.blit(self.app.assets.get_background(), (0, 0))
        self.btn_back.draw(screen)

        title_font = self.app.assets.get_font(44, bold=True)
        card_title_font = self.app.assets.get_font(22, bold=True)
        info_font = self.app.assets.get_font(17)

        draw_text_with_shadow(
            screen,
            title_font,
            "选择关卡",
            (SCREEN_WIDTH // 2, 84),
            color=WHITE,
            center=True,
        )

        for lvl, rect, btn in self.cards:
            unlocked = self.app.save_manager.is_level_unlocked(lvl["id"])
            stats = self.app.save_manager.get_level_stats(lvl["id"])

            bg = UI_PANEL_BG if unlocked else (58, 62, 72)
            pygame.draw.rect(screen, (24, 28, 36), rect.move(0, 5), border_radius=16)
            pygame.draw.rect(screen, bg, rect, border_radius=16)
            pygame.draw.rect(
                screen,
                CREAM if unlocked else (110, 116, 128),
                rect,
                width=2,
                border_radius=16,
            )

            draw_text_with_shadow(
                screen,
                card_title_font,
                lvl["name"],
                (rect.centerx, rect.top + 36),
                color=WHITE,
                center=True,
            )

            # Subtitle wrapped into 2 lines max
            sub = lvl["subtitle"]
            mid = len(sub) // 2
            line1 = sub[:mid] if len(sub) > 13 else sub
            line2 = sub[mid:] if len(sub) > 13 else ""
            s1 = info_font.render(line1, True, (205, 214, 228))
            screen.blit(s1, s1.get_rect(center=(rect.centerx, rect.top + 76)))
            if line2:
                s2 = info_font.render(line2, True, (205, 214, 228))
                screen.blit(s2, s2.get_rect(center=(rect.centerx, rect.top + 98)))

            # Bird lineup preview
            birds = lvl["birds"]
            spacing = 42
            bx_start = rect.centerx - ((len(birds) - 1) * spacing) // 2
            for i, btype in enumerate(birds):
                icon = pygame.transform.smoothscale(
                    self.app.assets.get_bird_surface(btype, 16), (34, 34)
                )
                screen.blit(icon, icon.get_rect(center=(bx_start + i * spacing, rect.top + 148)))

            # Stars
            for s_idx in range(3):
                draw_star(
                    screen,
                    (rect.centerx - 46 + s_idx * 46, rect.top + 206),
                    17,
                    filled=(s_idx < stats["stars"]),
                )

            hi_txt = info_font.render(f"最高分：{stats['high_score']}", True, (255, 224, 110))
            screen.blit(hi_txt, hi_txt.get_rect(center=(rect.centerx, rect.top + 252)))

            btn.draw(screen)
