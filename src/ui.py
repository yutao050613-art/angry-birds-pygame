"""Reusable UI primitives: rounded buttons, star icons, and panels."""

from __future__ import annotations

import math

import pygame

from settings import UI_BUTTON_BG, UI_BUTTON_HOVER, UI_GOLD, WHITE


class Button:
    """Clickable rounded button with hover highlight."""

    def __init__(
        self,
        rect: tuple[int, int, int, int],
        text: str,
        font: pygame.font.Font,
        bg_color: tuple[int, int, int] = UI_BUTTON_BG,
        hover_color: tuple[int, int, int] = UI_BUTTON_HOVER,
        text_color: tuple[int, int, int] = WHITE,
        enabled: bool = True,
    ) -> None:
        self.rect = pygame.Rect(rect)
        self.text = text
        self.font = font
        self.bg_color = bg_color
        self.hover_color = hover_color
        self.text_color = text_color
        self.enabled = enabled

    def is_hovered(self, mouse_pos: tuple[int, int]) -> bool:
        return self.enabled and self.rect.collidepoint(mouse_pos)

    def handle_click(self, event: pygame.event.Event) -> bool:
        if not self.enabled:
            return False
        if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            return self.rect.collidepoint(event.pos)
        return False

    def draw(self, screen: pygame.Surface) -> None:
        mouse_pos = pygame.mouse.get_pos()
        if not self.enabled:
            color = (120, 126, 136)
        elif self.is_hovered(mouse_pos):
            color = self.hover_color
        else:
            color = self.bg_color

        # Drop shadow
        shadow_rect = self.rect.move(0, 4)
        pygame.draw.rect(screen, (30, 34, 42), shadow_rect, border_radius=12)
        pygame.draw.rect(screen, color, self.rect, border_radius=12)
        pygame.draw.rect(screen, (255, 255, 255), self.rect, width=2, border_radius=12)

        txt_surf = self.font.render(self.text, True, self.text_color)
        txt_rect = txt_surf.get_rect(center=self.rect.center)
        screen.blit(txt_surf, txt_rect)


def draw_star(
    screen: pygame.Surface,
    center: tuple[int, int],
    outer_r: int,
    filled: bool = True,
) -> None:
    """Draw a 5-point star centered at `center`."""
    cx, cy = center
    inner_r = outer_r * 0.44
    pts: list[tuple[float, float]] = []
    for i in range(10):
        angle = -math.pi / 2 + i * (math.pi / 5)
        r = outer_r if i % 2 == 0 else inner_r
        pts.append((cx + math.cos(angle) * r, cy + math.sin(angle) * r))

    fill_color = UI_GOLD if filled else (72, 78, 92)
    border_color = (184, 126, 12) if filled else (112, 120, 136)
    pygame.draw.polygon(screen, fill_color, pts)
    pygame.draw.polygon(screen, border_color, pts, 2)


def draw_text_with_shadow(
    screen: pygame.Surface,
    font: pygame.font.Font,
    text: str,
    pos: tuple[int, int],
    color: tuple[int, int, int] = WHITE,
    center: bool = False,
) -> pygame.Rect:
    shadow = font.render(text, True, (26, 28, 34))
    fg = font.render(text, True, color)
    if center:
        rect = fg.get_rect(center=pos)
    else:
        rect = fg.get_rect(topleft=pos)
    screen.blit(shadow, rect.move(2, 2))
    screen.blit(fg, rect)
    return rect
