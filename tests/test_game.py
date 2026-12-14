"""Automated verification suite for Angry Birds (Pygame + Pymunk v2)."""

from __future__ import annotations

import os
import tempfile
import time
import unittest
from pathlib import Path

os.environ.setdefault("SDL_VIDEODRIVER", "dummy")
os.environ.setdefault("SDL_AUDIODRIVER", "dummy")

import pygame

from levels import LEVELS, TOTAL_LEVELS, WORLDS, get_levels_for_world
from main import GameApp
from settings import SCREEN_HEIGHT, SCREEN_WIDTH, SLING_POS
from src.core.background import ThemedBackground
from src.core.save_manager import SaveManager
from src.entities.bird import BlackBird, YellowBird


class TestSaveManager(unittest.TestCase):
    def test_corrupted_json_recovers_gracefully(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "save_data.json"
            path.write_text("{broken json!!!", encoding="utf-8")
            mgr = SaveManager(path)
            self.assertEqual(mgr.data["unlocked_level"], 1)
            self.assertEqual(mgr.get_level_stats(1)["high_score"], 0)
            self.assertEqual(len(mgr.data["levels"]), TOTAL_LEVELS)

    def test_record_level_win_updates_stars_and_unlocks(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "save_data.json"
            mgr = SaveManager(path)
            is_new = mgr.record_level_win(1, 25000, 3, total_levels=TOTAL_LEVELS)
            self.assertTrue(is_new)
            self.assertEqual(mgr.data["unlocked_level"], 2)
            self.assertEqual(mgr.get_level_stats(1), {"high_score": 25000, "stars": 3})

            is_new_2 = mgr.record_level_win(1, 15000, 1, total_levels=TOTAL_LEVELS)
            self.assertFalse(is_new_2)
            self.assertEqual(mgr.get_level_stats(1), {"high_score": 25000, "stars": 3})

    def test_world_unlock_progression(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "save_data.json"
            mgr = SaveManager(path)
            self.assertTrue(mgr.is_world_unlocked(1))
            self.assertFalse(mgr.is_world_unlocked(2))
            self.assertFalse(mgr.is_world_unlocked(3))
            self.assertFalse(mgr.is_world_unlocked(4))

            # Winning level 3 (last level of World 1) unlocks World 2
            mgr.record_level_win(3, 30000, 2, total_levels=TOTAL_LEVELS)
            self.assertTrue(mgr.is_world_unlocked(2))
            self.assertFalse(mgr.is_world_unlocked(3))
            self.assertEqual(mgr.get_world_stars(1), (2, 9))


class TestLevelDataIntegrity(unittest.TestCase):
    def test_level_data_integrity(self) -> None:
        self.assertEqual(TOTAL_LEVELS, 12)
        self.assertEqual([lvl["id"] for lvl in LEVELS], list(range(1, 13)))
        for world in WORLDS:
            w_lvls = get_levels_for_world(world["id"])
            self.assertEqual(len(w_lvls), 3, f"World {world['id']} must have 3 levels")

        for lvl in LEVELS:
            self.assertTrue(lvl["birds"], f"Level {lvl['id']} has no birds")
            s1, s2, s3 = lvl["stars"]
            self.assertTrue(0 < s1 < s2 < s3, f"Level {lvl['id']} stars not strictly increasing")
            for blk in lvl["blocks"]:
                bx = blk["pos"][0]
                self.assertTrue(650 <= bx <= 1220, f"Level {lvl['id']} block x={bx} out of range")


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
        """All 12 levels' initial stacks must settle cleanly without self-destruction."""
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
                    f"Level {lvl['id']} ({lvl['name']}) pigs died on spawn!",
                )
                self.assertEqual(
                    len(game.blocks_group),
                    initial_blocks,
                    f"Level {lvl['id']} ({lvl['name']}) blocks broke on spawn!",
                )
        finally:
            pygame.quit()

    def test_keyboard_launch_yellow_boost_and_black_explosion(self) -> None:
        app = self._make_app()
        try:
            app.change_state("game", level_id=4)
            game = app.states["game"]

            game.slingshot.adjust_keyboard(5.0, 15.0)
            vel = game.slingshot.launch_keyboard()
            game._launch_active_bird(vel)
            self.assertEqual(game.turn_phase, "FLYING")
            self.assertTrue(game.active_bird.launched)

            yellow = YellowBird(app.assets)
            yellow.launch(game.physics.space, SLING_POS, (500.0, -250.0))
            targets = list(game.blocks_group.sprites()) + list(game.pigs_group.sprites())
            used = yellow.activate_skill(game.physics, game.particles, targets)
            self.assertTrue(used)
            self.assertGreater(yellow.get_speed(), 900.0)

            first_pig = list(game.pigs_group.sprites())[0]
            pig_pos = (float(first_pig.body.position.x), float(first_pig.body.position.y))
            black = BlackBird(app.assets)
            black.launch(game.physics.space, pig_pos, (10.0, 0.0))
            exploded = black.activate_skill(game.physics, game.particles, targets)
            self.assertTrue(exploded)
            game.update(1.0 / 60.0)
            self.assertGreater(game.score, 0)
        finally:
            pygame.quit()

    def test_state_flow_and_themed_backgrounds(self) -> None:
        app = self._make_app()
        try:
            app.change_state("menu")
            app.current_state.update(0.016)
            app.current_state.draw(app.screen)

            app.change_state("world_select")
            app.current_state.update(0.016)
            app.current_state.draw(app.screen)

            app.change_state("select", world_id=1)
            app.current_state.update(0.016)
            app.current_state.draw(app.screen)

            app.change_state("game", level_id=1)
            game = app.states["game"]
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
            result.update(0.016)
            result.draw(app.screen)

            # Smoke & performance check for all 4 themed backgrounds
            surf = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT))
            for world in WORLDS:
                bg = ThemedBackground(world["theme"], app.assets)
                t0 = time.perf_counter()
                for _ in range(30):
                    bg.update(1.0 / 60.0, focus_x=700.0)
                    bg.draw(surf)
                elapsed_ms = (time.perf_counter() - t0) * 1000.0 / 30.0
                self.assertLess(elapsed_ms, 8.0, f"Theme {world['theme']} too slow: {elapsed_ms:.2f}ms/frame")
        finally:
            pygame.quit()


if __name__ == "__main__":
    unittest.main()
