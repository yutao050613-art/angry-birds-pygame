"""Entry point for Angry Birds (Pygame + Pymunk)."""

from __future__ import annotations

import sys
from typing import Any

import pygame

from settings import FPS, SCREEN_HEIGHT, SCREEN_WIDTH, TITLE
from src.core.asset_manager import AssetManager
from src.core.save_manager import SaveManager
from src.states.base_state import BaseState
from src.states.game_state import GameState
from src.states.menu_state import MenuState
from src.states.result_state import ResultState
from src.states.select_state import LevelSelectState
from src.states.world_select_state import WorldSelectState


class GameApp:
    """Top-level application controller managing window, clock, fade, and state transitions."""

    def __init__(self, headless: bool = False) -> None:
        pygame.init()
        flags = pygame.HIDDEN if headless else 0
        self.screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT), flags)
        pygame.display.set_caption(TITLE)
        self.clock = pygame.time.Clock()
        self.running = True
        self.fade_alpha = 0.0
        self._fade_surface = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT))
        self._fade_surface.fill((0, 0, 0))

        self.save_manager = SaveManager()
        self.assets = AssetManager()
        self.assets.set_volumes(
            self.save_manager.data["bgm_volume"],
            self.save_manager.data["sfx_volume"],
            self.save_manager.data["muted"],
        )

        self.states: dict[str, BaseState] = {
            "menu": MenuState(self),
            "world_select": WorldSelectState(self),
            "select": LevelSelectState(self),
            "game": GameState(self),
            "result": ResultState(self),
        }
        self.current_state: BaseState = self.states["menu"]
        self.current_state.on_enter()

    def change_state(self, state_name: str, **kwargs: Any) -> None:
        if state_name not in self.states:
            raise KeyError(f"Unknown state: {state_name}")
        self.current_state = self.states[state_name]
        self.current_state.on_enter(**kwargs)
        self.fade_alpha = 255.0

    def quit(self) -> None:
        self.running = False

    def run(self) -> None:
        while self.running:
            dt = min(0.05, self.clock.tick(FPS) / 1000.0)
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    self.running = False
                    break
                self.current_state.handle_event(event)

            if not self.running:
                break

            self.current_state.update(dt)
            self.current_state.draw(self.screen)

            if self.fade_alpha > 0.0:
                self._fade_surface.set_alpha(int(self.fade_alpha))
                self.screen.blit(self._fade_surface, (0, 0))
                self.fade_alpha = max(0.0, self.fade_alpha - (255.0 / 0.3) * dt)

            pygame.display.flip()

        pygame.quit()


def main() -> None:
    try:
        app = GameApp()
        app.run()
    except Exception as exc:
        print(f"[Fatal Error] 游戏运行出现未预期异常: {exc}", file=sys.stderr)
        pygame.quit()
        sys.exit(1)


if __name__ == "__main__":
    main()
