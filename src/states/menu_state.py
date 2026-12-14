"""Main menu state with help modal and total star progress."""

from __future__ import annotations

from typing import TYPE_CHECKING, Any

import pygame

from levels import LEVELS
from settings import CREAM, SCREEN_HEIGHT, SCREEN_WIDTH, UI_GREEN, UI_GREEN_HOVER, UI_PANEL_BG, UI_RED, WHITE
from src.states.base_state import BaseState
from src.ui import Button, draw_star, draw_text_with_shadow

if TYPE_CHECKING:
    from main import GameApp


class MenuState(BaseState):
    """Start screen showing game title, showcase sprites, controls modal, and actions."""

    def __init__(self, app: GameApp) -> None:
        super().__init__(app)
        self.show_help = False
        btn_font = self.app.assets.get_font(26, bold=True)
        cx = SCREEN_WIDTH // 2

        self.btn_play = Button(
            (cx - 140, 315, 280, 58),
            "开始游戏 / 选关",
            btn_font,
            bg_color=UI_GREEN,
            hover_color=UI_GREEN_HOVER,
        )
        self.btn_help = Button((cx - 140, 392, 280, 54), "玩法与键位说明", btn_font)
        self.btn_reset = Button(
            (cx - 140, 464, 280, 50),
            "重置本地存档",
            btn_font,
            bg_color=(98, 108, 128),
            hover_color=(122, 134, 156),
        )
        self.btn_quit = Button(
            (cx - 140, 532, 280, 50),
            "退出游戏",
            btn_font,
            bg_color=UI_RED,
            hover_color=(232, 92, 88),
        )
        self.btn_close_help = Button((cx - 90, 535, 180, 46), "我知道了", btn_font, bg_color=UI_GREEN, hover_color=UI_GREEN_HOVER)
        self.reset_notice_timer = 0.0

    def on_enter(self, **kwargs: Any) -> None:
        self.show_help = False
        self.reset_notice_timer = 0.0

    def handle_event(self, event: pygame.event.Event) -> None:
        if self.show_help:
            if self.btn_close_help.handle_click(event) or (
                event.type == pygame.KEYDOWN and event.key in (pygame.K_ESCAPE, pygame.K_RETURN, pygame.K_SPACE)
            ):
                self.app.assets.play_sound("click")
                self.show_help = False
            return

        if self.btn_play.handle_click(event) or (
            event.type == pygame.KEYDOWN and event.key in (pygame.K_RETURN, pygame.K_SPACE)
        ):
            self.app.assets.play_sound("click")
            self.app.change_state("select")
        elif self.btn_help.handle_click(event):
            self.app.assets.play_sound("click")
            self.show_help = True
        elif self.btn_reset.handle_click(event):
            self.app.assets.play_sound("click")
            self.app.save_manager.reset_progress()
            self.reset_notice_timer = 2.0
        elif self.btn_quit.handle_click(event):
            self.app.quit()

    def update(self, dt: float) -> None:
        if self.reset_notice_timer > 0.0:
            self.reset_notice_timer = max(0.0, self.reset_notice_timer - dt)

    def draw(self, screen: pygame.Surface) -> None:
        screen.blit(self.app.assets.get_background(), (0, 0))

        # Decorative character showcase
        red = self.app.assets.get_bird_surface("red", 24)
        yellow = self.app.assets.get_bird_surface("yellow", 24)
        black = self.app.assets.get_bird_surface("black", 26)
        pig = self.app.assets.get_pig_surface("king", 31)
        screen.blit(red, (150, 560))
        screen.blit(yellow, (220, 562))
        screen.blit(black, (290, 554))
        screen.blit(pig, (1030, 548))

        title_font = self.app.assets.get_font(62, bold=True)
        sub_font = self.app.assets.get_font(22)
        draw_text_with_shadow(
            screen,
            title_font,
            "愤怒的小鸟",
            (SCREEN_WIDTH // 2, 130),
            color=(255, 240, 210),
            center=True,
        )
        draw_text_with_shadow(
            screen,
            sub_font,
            "Pygame + Pymunk 2D 刚体物理课程项目",
            (SCREEN_WIDTH // 2, 195),
            color=WHITE,
            center=True,
        )

        # Total stars badge
        total_stars = self.app.save_manager.get_total_stars()
        max_stars = len(LEVELS) * 3
        badge_rect = pygame.Rect(SCREEN_WIDTH // 2 - 115, 232, 230, 44)
        pygame.draw.rect(screen, UI_PANEL_BG, badge_rect, border_radius=22)
        pygame.draw.rect(screen, WHITE, badge_rect, width=2, border_radius=22)
        draw_star(screen, (badge_rect.left + 44, badge_rect.centery), 13, filled=True)
        draw_text_with_shadow(
            screen,
            sub_font,
            f"总星数：{total_stars} / {max_stars}",
            (badge_rect.centerx + 16, badge_rect.centery),
            color=WHITE,
            center=True,
        )

        for btn in (self.btn_play, self.btn_help, self.btn_reset, self.btn_quit):
            btn.draw(screen)

        if self.reset_notice_timer > 0.0:
            draw_text_with_shadow(
                screen,
                sub_font,
                "已重置关卡进度与最高分记录！",
                (SCREEN_WIDTH // 2, 615),
                color=(255, 235, 110),
                center=True,
            )

        if self.show_help:
            self._draw_help_overlay(screen)

    def _draw_help_overlay(self, screen: pygame.Surface) -> None:
        dim = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT), pygame.SRCALPHA)
        dim.fill((12, 16, 24, 175))
        screen.blit(dim, (0, 0))

        panel = pygame.Rect(240, 115, 800, 495)
        pygame.draw.rect(screen, UI_PANEL_BG, panel, border_radius=18)
        pygame.draw.rect(screen, CREAM, panel, width=3, border_radius=18)

        h_font = self.app.assets.get_font(32, bold=True)
        b_font = self.app.assets.get_font(20)
        draw_text_with_shadow(screen, h_font, "玩法与操作说明", (panel.centerx, panel.top + 42), center=True)

        lines = [
            "1. 瞄准与发射（鼠标 + 键盘双控制）：",
            "   • 鼠标在弹弓附近拖拽并松开，即可发射小鸟",
            "   • 键盘 ↑/↓ 调整仰角，←/→ 调整拉弓力度，Space 发射",
            "2. 空中主动技能（按 Space 触发）：",
            "   • 怒红鸟：均衡冲击 | 疾速黄鸟：瞬间加速冲刺（克制木头）",
            "   • 爆破黑鸟：立即引爆或撞击后延时爆炸（产生冲击波，克制石头）",
            "3. 辅助快捷键：R 快速重开本关，ESC / P 暂停与音量调节",
            "4. 计分规则：摧毁积木与绿猪得分，通关时剩余未发射小鸟每只奖励 10,000 分！",
        ]
        y = panel.top + 95
        for line in lines:
            surf = b_font.render(line, True, CREAM)
            screen.blit(surf, (panel.left + 44, y))
            y += 40

        self.btn_close_help.draw(screen)
