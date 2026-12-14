"""Automated verification suite for Angry Birds (Pygame + Pymunk)."""

from __future__ import annotations

import os
import tempfile
import unittest
from pathlib import Path

os.environ.setdefault("SDL_VIDEODRIVER", "dummy")
os.environ.setdefault("SDL_AUDIODRIVER", "dummy")

import pygame

from levels import LEVELS
from main import GameApp
from settings import SLING_POS
from src.core.save_manager import SaveManager
from src.entities.bird import BlackBird, YellowBird
from src.entities.block import Block
from src.entities.pig import Pig


class TestSaveManager(unittest.TestCase):
    def test_corrupted_json_recovers_gracefully(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "save_data.json"
            path.write_text("{broken json!!!", encoding="utf-8")
            mgr = SaveManager(path)
            self.assertEqual(mgr.data["unlocked_level"], 1)
            self.assertEqual(mgr.get_level_stats(1)["high_score"], 0)

    def test_record_level_win_updates_stars_and_unlocks(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "save_data.json"
            mgr = SaveManager(path)
            is_new = mgr.record_level_win(1, 25000, 3, total_levels=4)
            self.assertTrue(is_new)
            self.assertEqual(mgr.data["unlocked_level"], 2)
            self.assertEqual(mgr.get_level_stats(1), {"high_score": 25000, "stars": 3})

            # Lower score does not overwrite high_score
            is_new_2 = mgr.record_level_win(1, 15000, 1, total_levels=4)
            self.assertFalse(is_new_2)
            self.assertEqual(mgr.get_level_stats(1), {"high_score": 25000, "stars": 3})


class TestGameplayAndPhysics(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.temp_dir = tempfile.TemporaryDirectory()

    @classmethod
    def tearDownClass(cls) -> None:
        cls.temp_dir.cleanup()

    def _make_app(self) -> GameApp:
        app = GameApp(headless=True)
        app.save_manager = SaveManager(Path(self.temp_dir.name) / "test_save.json")
        return app

    def test_all_levels_stable_at_spawn(self) -> None:
        """Each level's initial stack must settle cleanly without self-destruction."""
        app = self._make_app()
        try:
            for lvl in LEVELS:
                app.change_state("game", level_id=lvl["id"])
                game = app.states["game"]
                initial_blocks = len(game.blocks_group)
                initial_pigs = len(game.pigs_group)
                self.assertEqual(initial_blocks, len(lvl["blocks"]))
                self.assertEqual(initial_pigs, len(lvl["pigs"]))

                for _ in range(120):
                    game.update(1.0 / 60.0)

                self.assertEqual(
                    len(game.pigs_group),
                    initial_pigs,
                    f"Level {lvl['id']} pigs died on spawn!",
                )
                self.assertEqual(
                    len(game.blocks_group),
                    initial_blocks,
                    f"Level {lvl['id']} blocks broke on spawn!",
                )
        finally:
            pygame.quit()

    def test_keyboard_launch_yellow_boost_and_black_explosion(self) -> None:
        app = self._make_app()
        try:
            app.change_state("game", level_id=2)
            game = app.states["game"]

            # Test keyboard aim & launch on first bird
            game.slingshot.adjust_keyboard(5.0, 15.0)
            vel = game.slingshot.launch_keyboard()
            game._launch_active_bird(vel)
            self.assertEqual(game.turn_phase, "FLYING")
            self.assertTrue(game.active_bird.launched)

            # Test YellowBird boost skill directly
            yellow = YellowBird(app.assets)
            yellow.launch(game.physics.space, SLING_POS, (500.0, -250.0))
            targets = list(game.blocks_group.sprites()) + list(game.pigs_group.sprites())
            used = yellow.activate_skill(game.physics, game.particles, targets)
            self.assertTrue(used)
            self.assertGreater(yellow.get_speed(), 900.0)

            # Test BlackBird explosion directly near level structures
            black = BlackBird(app.assets)
            black.launch(game.physics.space, (815.0, 560.0), (10.0, 0.0))
            exploded = black.activate_skill(game.physics, game.particles, targets)
            self.assertTrue(exploded)
            game.update(1.0 / 60.0)
            self.assertGreater(game.score, 0)
        finally:
            pygame.quit()

    def test_state_flow_menu_select_game_result(self) -> None:
        app = self._make_app()
        try:
            app.change_state("menu")
            app.current_state.draw(app.screen)
            app.change_state("select")
            app.current_state.draw(app.screen)
            app.change_state("game", level_id=1)
            game = app.states["game"]
            # Eliminate all pigs to trigger victory flow
            for pig in list(game.pigs_group.sprites()):
                pig.take_damage(9999.0)
                game.physics.schedule_removal(pig)
            for _ in range(120):
                game.update(1.0 / 60.0)
                if app.current_state is app.states["result"]:
                    break
            self.assertIs(app.current_state, app.states["result"])
            result = app.states["result"]
            self.assertTrue(result.won)
            self.assertGreaterEqual(result.stars, 1)
            result.draw(app.screen)
        finally:
            pygame.quit()


if __name__ == "__main__":
    unittest.main()
