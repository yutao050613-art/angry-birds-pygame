"""Level selection screen displaying the 3 levels of the chosen world."""

from __future__ import annotations

from typing import TYPE_CHECKING, Any

import pygame

from levels import get_levels_for_world, get_world
from settings import SCREEN_WIDTH, WHITE
from src.core.themes import get_theme
from src.states.base_state import BaseState
from src.states.world_select_state import _wrap_text
from src.ui import Button, draw_panel, draw_star, draw_text_with_shadow

if TYPE_CHECKING:
    from main import GameApp


class LevelSelectState(BaseState):
    """Displays level cards for one world with high scores and star ratings."""

    def __init__(self, app: GameApp) -> None:
        super().__init__(app)
        self.world_id = 1
        self.world_data = get_world(1)
        self.cards: list[tuple[dict[str, Any], pygame.Rect, Button]] = []
        btn_font = self.app.assets.get_font(20, bold=True)
        self.btn_back = Button(
            (36, 28, 168, 46),
            "← 返回世界选择",
            btn_font,
            bg_color=(88, 98, 118),
            hover_color=(112, 124, 146),
        )
        self._build_cards()

    def _build_cards(self) -> None:
        self.cards.clear()
        self.world_data = get_world(self.world_id)
        world_levels = get_levels_for_world(self.world_id)
        theme = get_theme(self.world_data["theme"])
        accent = theme["accent"]
        hover = tuple(min(255, c + 26) for c in accent)

        btn_font = self.app.assets.get_font(22, bold=True)
        card_w, card_h = 300, 365
        gap = 42
        total_w = len(world_levels) * card_w + (len(world_levels) - 1) * gap
        start_x = (SCREEN_WIDTH - total_w) // 2
        top_y = 185

        for idx, lvl in enumerate(world_levels):
            rect = pygame.Rect(start_x + idx * (card_w + gap), top_y, card_w, card_h)
            unlocked = self.app.save_manager.is_level_unlocked(lvl["id"])
            btn = Button(
                (rect.left + 36, rect.bottom - 66, card_w - 72, 46),
                "进入关卡" if unlocked else "未解锁",
                btn_font,
                bg_color=accent,
                hover_color=hover,
                enabled=unlocked,
            )
            self.cards.append((lvl, rect, btn))

    def on_enter(self, **kwargs: Any) -> None:
        self.world_id = int(kwargs.get("world_id", self.world_id))
        self._build_cards()

    def handle_event(self, event: pygame.event.Event) -> None:
        if self.btn_back.handle_click(event) or (
            event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE
        ):
            self.app.assets.play_sound("click")
            self.app.change_state("world_select")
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

    def update(self, dt: float) -> None:
        self.app.assets.get_themed_background(self.world_data["theme"]).update(dt)

    def draw(self, screen: pygame.Surface) -> None:
        self.app.assets.get_themed_background(self.world_data["theme"]).draw(screen)
        self.btn_back.draw(screen)

        title_font = self.app.assets.get_font(42, bold=True)
        card_title_font = self.app.assets.get_font(23, bold=True)
        info_font = self.app.assets.get_font(17)
        theme = get_theme(self.world_data["theme"])

        draw_text_with_shadow(
            screen,
            title_font,
            f"世界 {self.world_data['id']}：{self.world_data['name']}",
            (SCREEN_WIDTH // 2, 78),
            color=WHITE,
            center=True,
        )
        draw_text_with_shadow(
            screen,
            self.app.assets.get_font(18),
            self.world_data["subtitle"],
            (SCREEN_WIDTH // 2, 124),
            color=(252, 246, 224),
            center=True,
        )

        for lvl, rect, btn in self.cards:
            unlocked = self.app.save_manager.is_level_unlocked(lvl["id"])
            stats = self.app.save_manager.get_level_stats(lvl["id"])

            if unlocked:
                draw_panel(screen, rect, style="cream", accent=theme["accent"], radius=18)
            else:
                pygame.draw.rect(screen, (36, 40, 50), rect.move(0, 6), border_radius=18)
                pygame.draw.rect(screen, (62, 68, 82), rect, border_radius=18)
                pygame.draw.rect(screen, (112, 118, 134), rect, width=2, border_radius=18)

            title_col = (56, 38, 22) if unlocked else (220, 226, 236)
            sub_col = (94, 72, 52) if unlocked else (178, 184, 198)

            t_surf = card_title_font.render(lvl["name"], True, title_col)
            screen.blit(t_surf, t_surf.get_rect(center=(rect.centerx, rect.top + 38)))

            # Pixel-width wrapped subtitle (never breaks mid-word)
            lines = _wrap_text(info_font, lvl["subtitle"], rect.width - 30)
            for li, line in enumerate(lines):
                ls = info_font.render(line, True, sub_col)
                screen.blit(ls, ls.get_rect(center=(rect.centerx, rect.top + 78 + li * 22)))

            # Bird lineup preview
            birds = lvl["birds"]
            spacing = 42
            bx_start = rect.centerx - ((len(birds) - 1) * spacing) // 2
            for i, btype in enumerate(birds):
                icon = pygame.transform.smoothscale(
                    self.app.assets.get_bird_surface(btype, 16), (36, 36)
                )
                screen.blit(icon, icon.get_rect(center=(bx_start + i * spacing, rect.top + 150)))

            # Stars
            for s_idx in range(3):
                draw_star(
                    screen,
                    (rect.centerx - 48 + s_idx * 48, rect.top + 210),
                    18,
                    filled=(s_idx < stats["stars"]),
                )

            hi_col = (166, 98, 16) if unlocked else (200, 206, 218)
            hi_txt = self.app.assets.get_font(18, bold=True).render(
                f"最高分：{stats['high_score']}", True, hi_col
            )
            screen.blit(hi_txt, hi_txt.get_rect(center=(rect.centerx, rect.top + 256)))

            btn.draw(screen)
