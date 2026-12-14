"""Headless screenshot generator for all menus, worlds, and gameplay themes."""

from __future__ import annotations

import os
import sys
import tempfile
from pathlib import Path

os.environ.setdefault("SDL_VIDEODRIVER", "dummy")
os.environ.setdefault("SDL_AUDIODRIVER", "dummy")

ROOT_DIR = Path(__file__).resolve().parent.parent
if str(ROOT_DIR) not in sys.path:
    sys.path.insert(0, str(ROOT_DIR))

import pygame

from main import GameApp
from src.core.save_manager import SaveManager

OUT_DIR = ROOT_DIR / "docs" / "screenshots"


def main() -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory() as tmp:
        app = GameApp(headless=True)
        save_path = Path(tmp) / "screenshot_save.json"
        app.save_manager = SaveManager(save_path)
        app.save_manager.data["unlocked_level"] = 12
        app.save_manager.record_level_win(1, 32500, 3, 12)
        app.save_manager.record_level_win(2, 28400, 2, 12)
        app.save_manager.record_level_win(4, 31200, 3, 12)

        def snap(name: str) -> None:
            app.current_state.draw(app.screen)
            out = OUT_DIR / name
            pygame.image.save(app.screen, str(out))
            print("Saved:", out)

        # 1. Main menu & World select
        app.change_state("menu")
        app.current_state.update(0.4)
        snap("01_menu.png")

        app.change_state("world_select")
        app.current_state.update(0.4)
        snap("02_world_select.png")

        # 2. Level select per world
        for wid in (1, 2, 3, 4):
            app.change_state("select", world_id=wid)
            app.current_state.update(0.4)
            snap(f"0{2 + wid}_select_world{wid}.png")

        # 3. Gameplay levels across all 4 themes
        gameplay_shots = [
            (1, "10_world1_plains.png", False),
            (1, "11_world1_aiming.png", True),
            (5, "12_world2_desert.png", False),
            (8, "13_world3_tundra.png", False),
            (12, "14_world4_night_castle.png", False),
        ]
        for level_id, filename, aiming in gameplay_shots:
            app.change_state("game", level_id=level_id)
            game = app.states["game"]
            for _ in range(60):
                game.update(1.0 / 60.0)
            if aiming and game.active_bird is not None:
                game.slingshot.adjust_keyboard(2.0, 8.0)
                game.active_bird.set_idle_pos(game.slingshot.get_bird_draw_pos(), bob=False)
            snap(filename)

        pygame.quit()


if __name__ == "__main__":
    main()
