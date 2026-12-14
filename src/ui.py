"""Reusable cartoon UI primitives: 3D buttons, themed panels, stars, and progress bars."""

from __future__ import annotations

import math
from typing import Optional

import pygame

from settings import UI_BUTTON_BG, UI_BUTTON_HOVER, UI_GOLD, WHITE


def _scale_color(color: tuple[int, int, int], factor: float) -> tuple[int, int, int]:
    return (
        max(0, min(255, int(color[0] * factor))),
        max(0, min(255, int(color[1] * factor))),
        max(0, min(255, int(color[2] * factor))),
    )


class Button:
    """Clickable 3D cartoon button with bottom bevel shadow, top gloss, and hover lift."""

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
        hovered = self.is_hovered(pygame.mouse.get_pos())
        if not self.enabled:
            color = (128, 134, 144)
        elif hovered:
            color = self.hover_color
        else:
            color = self.bg_color

        draw_rect = self.rect.move(0, -2) if hovered else self.rect
        bevel_color = _scale_color(color, 0.65)
        border_color = (42, 30, 22)

        # Bottom 3D depth lip
        pygame.draw.rect(screen, bevel_color, draw_rect.move(0, 5), border_radius=13)
        pygame.draw.rect(screen, border_color, draw_rect.move(0, 5), width=2, border_radius=13)

        # Main face
        pygame.draw.rect(screen, color, draw_rect, border_radius=13)

        # Top-half glossy highlight
        gloss_h = max(6, draw_rect.height // 2 - 4)
        gloss = pygame.Surface((max(4, draw_rect.width - 10), gloss_h), pygame.SRCALPHA)
        pygame.draw.rect(gloss, (255, 255, 255, 62), gloss.get_rect(), border_radius=9)
        screen.blit(gloss, (draw_rect.left + 5, draw_rect.top + 4))

        # Crisp dark outline
        pygame.draw.rect(screen, border_color, draw_rect, width=2, border_radius=13)

        # Outlined text
        outline_surf = self.font.render(self.text, True, (34, 26, 20))
        txt_surf = self.font.render(self.text, True, self.text_color)
        txt_rect = txt_surf.get_rect(center=draw_rect.center)
        for ox, oy in ((-1, 0), (1, 0), (0, -1), (0, 1), (0, 2)):
            screen.blit(outline_surf, txt_rect.move(ox, oy))
        screen.blit(txt_surf, txt_rect)


def draw_panel(
    screen: pygame.Surface,
    rect: pygame.Rect | tuple[int, int, int, int],
    style: str = "cream",
    accent: Optional[tuple[int, int, int]] = None,
    radius: int = 18,
) -> pygame.Rect:
    """Draw a cartoon cream or wood-textured UI panel with shadow and crisp outline."""
    r = pygame.Rect(rect)
    # Soft drop shadow
    shadow = pygame.Surface((r.width, r.height), pygame.SRCALPHA)
    pygame.draw.rect(shadow, (18, 22, 32, 95), shadow.get_rect(), border_radius=radius)
    screen.blit(shadow, r.move(0, 6).topleft)

    if style == "wood":
        fill = (146, 90, 44)
        border = (78, 44, 18)
        inner_border = (182, 122, 68)
        pygame.draw.rect(screen, fill, r, border_radius=radius)
        for gy in range(r.top + 12, r.bottom - 10, 16):
            pygame.draw.line(screen, (124, 74, 34), (r.left + 8, gy), (r.right - 8, gy), 1)
    else:
        fill = (252, 245, 226)
        if accent is not None:
            fill = (
                int(fill[0] * 0.92 + accent[0] * 0.08),
                int(fill[1] * 0.92 + accent[1] * 0.08),
                int(fill[2] * 0.92 + accent[2] * 0.08),
            )
        border = (104, 62, 30)
        inner_border = (255, 252, 244)
        pygame.draw.rect(screen, fill, r, border_radius=radius)

    pygame.draw.rect(screen, inner_border, r.inflate(-6, -6), width=2, border_radius=max(6, radius - 3))
    pygame.draw.rect(screen, border, r, width=3, border_radius=radius)
    return r


def draw_progress_bar(
    screen: pygame.Surface,
    rect: pygame.Rect | tuple[int, int, int, int],
    ratio: float,
    ticks: list[float],
    color: tuple[int, int, int],
) -> None:
    """Draw a star-threshold progress bar with tick markers."""
    r = pygame.Rect(rect)
    clamped = max(0.0, min(1.0, float(ratio)))

    pygame.draw.rect(screen, (36, 42, 56), r, border_radius=r.height // 2)

    if clamped > 0.0:
        fill_w = max(r.height, int(r.width * clamped))
        fill_w = min(r.width, fill_w)
        fill_r = pygame.Rect(r.left, r.top, fill_w, r.height)
        pygame.draw.rect(screen, color, fill_r, border_radius=r.height // 2)
        gloss = pygame.Rect(r.left + 4, r.top + 2, max(2, fill_w - 8), max(2, r.height // 3))
        hi = tuple(min(255, c + 55) for c in color)
        pygame.draw.rect(screen, hi, gloss, border_radius=4)

    for t in ticks:
        t_clamped = max(0.05, min(0.98, float(t)))
        tx = int(r.left + r.width * t_clamped)
        pygame.draw.line(screen, (235, 240, 248), (tx, r.top + 2), (tx, r.bottom - 2), 2)
        reached = clamped >= t_clamped
        draw_star(screen, (tx, r.bottom + 9), 7, filled=reached)

    pygame.draw.rect(screen, (255, 255, 255), r, width=2, border_radius=r.height // 2)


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
