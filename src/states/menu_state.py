"""Main menu state with animated plains backdrop, help modal, and total star badge."""

from __future__ import annotations

import math
from typing import TYPE_CHECKING, Any

import pygame

from settings import SCREEN_HEIGHT, SCREEN_WIDTH, UI_GREEN, UI_GREEN_HOVER, UI_RED, WHITE
from src.states.base_state import BaseState
from src.ui import Button, draw_panel, draw_star, draw_text_with_shadow

if TYPE_CHECKING:
    from main import GameApp


class MenuState(BaseState):
    """Start screen showing game title, showcase sprites, controls modal, and actions."""

    def __init__(self, app: GameApp) -> None:
        super().__init__(app)
        self.show_help = False
        self.anim_time = 0.0
        btn_font = self.app.assets.get_font(25, bold=True)
        cx = SCREEN_WIDTH // 2

        self.btn_play = Button(
            (cx - 145, 315, 290, 58),
            "开始游戏 / 选关",
            btn_font,
            bg_color=UI_GREEN,
            hover_color=UI_GREEN_HOVER,
        )
        self.btn_help = Button((cx - 145, 392, 290, 54), "玩法与键位说明", btn_font)
        self.btn_reset = Button(
            (cx - 145, 464, 290, 50),
            "重置本地存档",
            btn_font,
            bg_color=(98, 108, 128),
            hover_color=(122, 134, 156),
        )
        self.btn_quit = Button(
            (cx - 145, 532, 290, 50),
            "退出游戏",
            btn_font,
            bg_color=UI_RED,
            hover_color=(232, 92, 88),
        )
        self.btn_close_help = Button(
            (cx - 95, 535, 190, 46),
            "我知道了",
            btn_font,
            bg_color=UI_GREEN,
            hover_color=UI_GREEN_HOVER,
        )
        self.reset_notice_timer = 0.0

    def on_enter(self, **kwargs: Any) -> None:
        self.show_help = False
        self.reset_notice_timer = 0.0

    def handle_event(self, event: pygame.event.Event) -> None:
        if self.show_help:
            if self.btn_close_help.handle_click(event) or (
                event.type == pygame.KEYDOWN
                and event.key in (pygame.K_ESCAPE, pygame.K_RETURN, pygame.K_SPACE)
            ):
                self.app.assets.play_sound("click")
                self.show_help = False
            return

        if self.btn_play.handle_click(event) or (
            event.type == pygame.KEYDOWN and event.key in (pygame.K_RETURN, pygame.K_SPACE)
        ):
            self.app.assets.play_sound("click")
            self.app.change_state("world_select")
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
        self.anim_time += dt
        self.app.assets.get_themed_background("plains").update(dt)
        if self.reset_notice_timer > 0.0:
            self.reset_notice_timer = max(0.0, self.reset_notice_timer - dt)

    def draw(self, screen: pygame.Surface) -> None:
        self.app.assets.get_themed_background("plains").draw(screen)

        # Decorative character showcase with gentle idle bob
        red = self.app.assets.get_bird_surface("red", 24)
        yellow = self.app.assets.get_bird_surface("yellow", 24)
        black = self.app.assets.get_bird_surface("black", 26)
        pig = self.app.assets.get_pig_surface("king", 31)
        screen.blit(red, (145, int(558 + math.sin(self.anim_time * 3.0) * 3)))
        screen.blit(yellow, (218, int(560 + math.sin(self.anim_time * 3.0 + 1.2) * 3)))
        screen.blit(black, (292, int(552 + math.sin(self.anim_time * 3.0 + 2.4) * 3)))
        screen.blit(pig, (1030, int(546 + math.sin(self.anim_time * 2.5) * 2)))

        title_font = self.app.assets.get_font(64, bold=True)
        sub_font = self.app.assets.get_font(22)
        draw_text_with_shadow(
            screen,
            title_font,
            "愤怒的小鸟",
            (SCREEN_WIDTH // 2, 124),
            color=(255, 242, 206),
            center=True,
        )
        draw_text_with_shadow(
            screen,
            sub_font,
            "Pygame + Pymunk 2D 物理版 · 4 大主题世界 12 关",
            (SCREEN_WIDTH // 2, 190),
            color=WHITE,
            center=True,
        )

        # Total stars badge (out of 36)
        total_stars = self.app.save_manager.get_total_stars()
        max_stars = self.app.save_manager.get_max_stars()
        badge_rect = pygame.Rect(SCREEN_WIDTH // 2 - 125, 232, 250, 48)
        draw_panel(screen, badge_rect, style="cream", radius=22)
        draw_star(screen, (badge_rect.left + 44, badge_rect.centery), 14, filled=True)
        badge_txt = sub_font.render(f"总星数：{total_stars} / {max_stars}", True, (68, 44, 24))
        screen.blit(badge_txt, badge_txt.get_rect(center=(badge_rect.centerx + 16, badge_rect.centery)))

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
        dim.fill((12, 16, 24, 165))
        screen.blit(dim, (0, 0))

        panel = draw_panel(screen, (235, 110, 810, 505), style="cream", radius=20)
        h_font = self.app.assets.get_font(32, bold=True)
        b_font = self.app.assets.get_font(20)
        title_surf = h_font.render("玩法与操作说明", True, (64, 42, 22))
        screen.blit(title_surf, title_surf.get_rect(center=(panel.centerx, panel.top + 44)))

        lines = [
            "1. 瞄准与发射（鼠标 + 键盘双控制）：",
            "   • 鼠标在弹弓附近拖拽并松开，即可发射小鸟",
            "   • 键盘 ↑/↓ 调整仰角，←/→ 调整拉弓力度，Space 发射",
            "2. 空中主动技能（按 Space 触发）：",
            "   • 怒红鸟：均衡冲击 | 疾速黄鸟：瞬间加速冲刺（克制木头）",
            "   • 爆破黑鸟：立即引爆或撞击后延时爆炸（产生冲击波，克制石头）",
            "3. 主题世界：青草平原、落日沙漠、冰雪冻原、夜晚猪王城堡（共 12 关）",
            "4. 快捷按键与计分：R 重开，ESC / P 暂停；通关剩余小鸟每只奖励 10,000 分",
        ]
        y = panel.top + 92
        for line in lines:
            surf = b_font.render(line, True, (52, 42, 34))
            screen.blit(surf, (panel.left + 44, y))
            y += 40

        self.btn_close_help.draw(screen)
