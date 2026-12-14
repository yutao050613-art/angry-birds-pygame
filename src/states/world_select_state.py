"""World selection screen showing the 4 themed worlds with preview thumbnails."""

from __future__ import annotations

from typing import TYPE_CHECKING, Any

import pygame

from levels import WORLDS
from settings import SCREEN_WIDTH, WHITE
from src.core.themes import get_theme
from src.states.base_state import BaseState
from src.ui import Button, draw_panel, draw_star, draw_text_with_shadow

if TYPE_CHECKING:
    from main import GameApp


def _wrap_text(font: pygame.font.Font, text: str, max_width: int) -> list[str]:
    """Wrap mixed Chinese/English text strictly by pixel width without mid-word breaks."""
    lines: list[str] = []
    cur = ""
    i = 0
    while i < len(text):
        ch = text[i]
        # Keep ASCII alphanumeric words together when possible
        if ch.isascii() and ch.isalnum():
            j = i
            while j < len(text) and text[j].isascii() and text[j].isalnum():
                j += 1
            token = text[i:j]
            i = j
        else:
            token = ch
            i += 1
        if font.size(cur + token)[0] <= max_width or not cur:
            cur += token
        else:
            lines.append(cur.rstrip())
            cur = token.lstrip()
    if cur:
        lines.append(cur.rstrip())
    return lines[:2]


class WorldSelectState(BaseState):
    """Displays the 4 themed worlds with thumbnails, star counts, and unlock badges."""

    def __init__(self, app: GameApp) -> None:
        super().__init__(app)
        self.cards: list[tuple[dict[str, Any], pygame.Rect, Button]] = []
        self.selected_idx = 0
        btn_font = self.app.assets.get_font(20, bold=True)
        self.btn_back = Button(
            (36, 28, 156, 46),
            "← 返回主菜单",
            btn_font,
            bg_color=(88, 98, 118),
            hover_color=(112, 124, 146),
        )
        self._build_cards()

    def _build_cards(self) -> None:
        self.cards.clear()
        btn_font = self.app.assets.get_font(20, bold=True)
        card_w, card_h = 266, 365
        gap = 28
        total_w = len(WORLDS) * card_w + (len(WORLDS) - 1) * gap
        start_x = (SCREEN_WIDTH - total_w) // 2
        top_y = 180

        for idx, world in enumerate(WORLDS):
            rect = pygame.Rect(start_x + idx * (card_w + gap), top_y, card_w, card_h)
            unlocked = self.app.save_manager.is_world_unlocked(world["id"])
            theme = get_theme(world["theme"])
            accent = theme["accent"]
            hover = tuple(min(255, c + 26) for c in accent)
            btn = Button(
                (rect.left + 28, rect.bottom - 62, card_w - 56, 44),
                "选择世界" if unlocked else "尚未解锁",
                btn_font,
                bg_color=accent,
                hover_color=hover,
                enabled=unlocked,
            )
            self.cards.append((world, rect, btn))

    def on_enter(self, **kwargs: Any) -> None:
        self._build_cards()
        # Keep selection on an unlocked world
        if not self.app.save_manager.is_world_unlocked(WORLDS[self.selected_idx]["id"]):
            self.selected_idx = 0

    def handle_event(self, event: pygame.event.Event) -> None:
        if self.btn_back.handle_click(event) or (
            event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE
        ):
            self.app.assets.play_sound("click")
            self.app.change_state("menu")
            return

        if event.type == pygame.KEYDOWN:
            if event.key == pygame.K_LEFT:
                self.selected_idx = (self.selected_idx - 1) % len(WORLDS)
                self.app.assets.play_sound("click")
                return
            if event.key == pygame.K_RIGHT:
                self.selected_idx = (self.selected_idx + 1) % len(WORLDS)
                self.app.assets.play_sound("click")
                return
            if event.key in (pygame.K_RETURN, pygame.K_SPACE):
                world = WORLDS[self.selected_idx]
                if self.app.save_manager.is_world_unlocked(world["id"]):
                    self.app.assets.play_sound("click")
                    self.app.change_state("select", world_id=world["id"])
                return

        for idx, (world, rect, btn) in enumerate(self.cards):
            if btn.enabled and (
                btn.handle_click(event)
                or (
                    event.type == pygame.MOUSEBUTTONDOWN
                    and event.button == 1
                    and rect.collidepoint(event.pos)
                )
            ):
                self.selected_idx = idx
                self.app.assets.play_sound("click")
                self.app.change_state("select", world_id=world["id"])
                return

    def update(self, dt: float) -> None:
        theme_key = WORLDS[self.selected_idx]["theme"]
        self.app.assets.get_themed_background(theme_key).update(dt)

    def draw(self, screen: pygame.Surface) -> None:
        active_theme_key = WORLDS[self.selected_idx]["theme"]
        self.app.assets.get_themed_background(active_theme_key).draw(screen)
        self.btn_back.draw(screen)

        title_font = self.app.assets.get_font(44, bold=True)
        card_title_font = self.app.assets.get_font(22, bold=True)
        info_font = self.app.assets.get_font(16)
        star_font = self.app.assets.get_font(20, bold=True)

        draw_text_with_shadow(
            screen,
            title_font,
            "选择主题世界",
            (SCREEN_WIDTH // 2, 78),
            color=WHITE,
            center=True,
        )
        draw_text_with_shadow(
            screen,
            self.app.assets.get_font(18),
            "通关上一世界第 3 关即可解锁下一个主题世界（←/→ 切换，Enter 进入）",
            (SCREEN_WIDTH // 2, 124),
            color=(252, 246, 224),
            center=True,
        )

        for idx, (world, rect, btn) in enumerate(self.cards):
            unlocked = self.app.save_manager.is_world_unlocked(world["id"])
            earned, max_w_stars = self.app.save_manager.get_world_stars(world["id"])
            theme = get_theme(world["theme"])

            if unlocked:
                draw_panel(screen, rect, style="cream", accent=theme["accent"], radius=18)
            else:
                pygame.draw.rect(screen, (36, 40, 50), rect.move(0, 6), border_radius=18)
                pygame.draw.rect(screen, (62, 68, 82), rect, border_radius=18)
                pygame.draw.rect(screen, (112, 118, 134), rect, width=2, border_radius=18)

            if idx == self.selected_idx:
                pygame.draw.rect(screen, (255, 214, 72), rect.inflate(8, 8), width=3, border_radius=20)

            # Thumbnail preview
            thumb_w, thumb_h = rect.width - 28, 132
            thumb_rect = pygame.Rect(rect.left + 14, rect.top + 16, thumb_w, thumb_h)
            thumb = self.app.assets.get_themed_background(world["theme"]).render_thumbnail(
                (thumb_w, thumb_h)
            )
            screen.blit(thumb, thumb_rect.topleft)
            if not unlocked:
                lock_mask = pygame.Surface((thumb_w, thumb_h), pygame.SRCALPHA)
                lock_mask.fill((18, 22, 32, 145))
                screen.blit(lock_mask, thumb_rect.topleft)
                lock_txt = self.app.assets.get_font(20, bold=True).render("未解锁", True, WHITE)
                screen.blit(lock_txt, lock_txt.get_rect(center=thumb_rect.center))
            pygame.draw.rect(screen, (78, 52, 30), thumb_rect, width=2, border_radius=6)

            # World title
            title_col = (56, 38, 22) if unlocked else (220, 226, 236)
            w_title = card_title_font.render(f"{world['id']}. {world['name']}", True, title_col)
            screen.blit(w_title, w_title.get_rect(center=(rect.centerx, rect.top + 174)))

            # Wrapped subtitle
            sub_col = (94, 72, 52) if unlocked else (178, 184, 198)
            lines = _wrap_text(info_font, world["subtitle"], rect.width - 32)
            for li, line in enumerate(lines):
                ls = info_font.render(line, True, sub_col)
                screen.blit(ls, ls.get_rect(center=(rect.centerx, rect.top + 206 + li * 21)))

            # Star count
            star_y = rect.top + 266
            draw_star(screen, (rect.centerx - 36, star_y), 14, filled=(earned > 0))
            st = star_font.render(f"{earned} / {max_w_stars}", True, title_col)
            screen.blit(st, st.get_rect(midleft=(rect.centerx - 12, star_y)))

            btn.draw(screen)
