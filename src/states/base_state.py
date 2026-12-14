"""Abstract base state for the game state machine."""

from __future__ import annotations

from typing import TYPE_CHECKING, Any

import pygame

if TYPE_CHECKING:
    from main import GameApp


class BaseState:
    """Interface implemented by all screen states."""

    def __init__(self, app: GameApp) -> None:
        self.app = app

    def on_enter(self, **kwargs: Any) -> None:
        pass

    def handle_event(self, event: pygame.event.Event) -> None:
        pass

    def update(self, dt: float) -> None:
        pass

    def draw(self, screen: pygame.Surface) -> None:
        pass
