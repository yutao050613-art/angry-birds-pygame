"""Level and world configurations: 4 themed worlds × 3 levels = 12 progressive stages."""

from __future__ import annotations

from typing import Any

from settings import GROUND_Y, MATERIAL_SPECS, PIG_SPECS, UNUSED_BIRD_BONUS

G = GROUND_Y

WORLDS: list[dict[str, Any]] = [
    {
        "id": 1,
        "name": "青草平原",
        "theme": "plains",
        "subtitle": "阳光草地与木质小屋，熟悉三色小鸟基础弹射",
    },
    {
        "id": 2,
        "name": "落日沙漠",
        "theme": "desert",
        "subtitle": "夕阳金字塔与石木混合掩体，善用黑鸟爆破",
    },
    {
        "id": 3,
        "name": "冰雪冻原",
        "theme": "tundra",
        "subtitle": "飞雪冰原与晶莹冰柱高塔，精准打击承重点",
    },
    {
        "id": 4,
        "name": "夜晚猪王城堡",
        "theme": "night_castle",
        "subtitle": "月夜要塞与重甲防线，向猪王发起总攻",
    },
]


def pillar(x: float, base_y: float, h: float, mat: str, w: int = 22) -> dict[str, Any]:
    """Return a vertical pillar block sitting with its bottom on base_y."""
    return {"material": mat, "pos": (x, base_y - h / 2.0), "size": (w, h)}


def beam(cx: float, base_y: float, length: float, mat: str, t: int = 20) -> dict[str, Any]:
    """Return a horizontal beam block sitting with its bottom on base_y."""
    return {"material": mat, "pos": (cx, base_y - t / 2.0), "size": (length, t)}


def pig(ptype: str, x: float, base_y: float) -> dict[str, Any]:
    """Return a pig resting cleanly on base_y (ground or beam top)."""
    radius = float(PIG_SPECS[ptype]["radius"])
    return {"type": ptype, "pos": (x, base_y - radius - 1.0)}


def hut(
    cx: float,
    base_y: float,
    span: float,
    h: float,
    pillar_mat: str,
    roof_mat: str,
    pillar_w: int = 22,
    roof_t: int = 20,
) -> tuple[list[dict[str, Any]], float]:
    """Build two symmetric pillars plus a roof beam; returns (blocks, roof_top_y)."""
    left_p = pillar(cx - span / 2.0, base_y, h, pillar_mat, w=pillar_w)
    right_p = pillar(cx + span / 2.0, base_y, h, pillar_mat, w=pillar_w)
    roof = beam(cx, base_y - h, span + pillar_w + 4.0, roof_mat, t=roof_t)
    top_y = base_y - h - roof_t
    return [left_p, right_p, roof], top_y


def _calc_stars(blocks: list[dict[str, Any]], pigs: list[dict[str, Any]]) -> tuple[int, int, int]:
    pig_total = sum(int(PIG_SPECS[p["type"]]["score"]) for p in pigs)
    block_total = sum(int(MATERIAL_SPECS[b["material"]]["score"]) for b in blocks)
    return (
        pig_total,
        pig_total + int(0.5 * block_total),
        pig_total + int(0.8 * block_total) + UNUSED_BIRD_BONUS,
    )


def _make_level(
    level_id: int,
    world_id: int,
    name: str,
    subtitle: str,
    birds: list[str],
    blocks: list[dict[str, Any]],
    pigs: list[dict[str, Any]],
) -> dict[str, Any]:
    return {
        "id": level_id,
        "world": world_id,
        "name": name,
        "subtitle": subtitle,
        "birds": birds,
        "blocks": blocks,
        "pigs": pigs,
        "stars": _calc_stars(blocks, pigs),
    }


def _build_levels() -> list[dict[str, Any]]:
    levels: list[dict[str, Any]] = []

    # --- World 1: 青草平原 (plains) ---
    b11_base, t11 = hut(885, G, 130, 100, "wood", "wood")
    b11_top, _ = hut(885, t11, 86, 76, "ice", "wood", pillar_w=20)
    b11 = b11_base + b11_top + [pillar(748, G, 60, "ice", w=24)]
    p11 = [pig("normal", 885, G), pig("normal", 885, t11)]
    levels.append(_make_level(1, 1, "1-1 初出茅庐", "熟悉弹弓发射，用怒红鸟击垮木屋", ["red", "red", "red"], b11, p11))

    b12_l, _ = hut(800, G, 110, 90, "wood", "wood")
    b12_r, t12_r = hut(1000, G, 110, 90, "wood", "wood")
    b12 = b12_l + b12_r
    p12 = [pig("normal", 800, G), pig("normal", 1000, G), pig("normal", 1000, t12_r)]
    levels.append(_make_level(2, 1, "1-2 双屋连营", "空中按 Space 激活黄鸟冲刺，贯穿木屋", ["red", "yellow", "red"], b12, p12))

    b13_l1, t13_l1 = hut(815, G, 110, 100, "wood", "wood")
    b13_l2, _ = hut(815, t13_l1, 78, 70, "ice", "wood", pillar_w=20)
    b13_r1, t13_r1 = hut(1020, G, 120, 100, "wood", "wood")
    b13_r2, _ = hut(1020, t13_r1, 84, 80, "wood", "ice", pillar_w=20)
    b13 = b13_l1 + b13_l2 + b13_r1 + b13_r2
    p13 = [pig("normal", 815, G), pig("normal", 815, t13_l1), pig("helmet", 1020, G)]
    levels.append(_make_level(3, 1, "1-3 疾速双塔", "黄鸟横扫木塔，击败头盔猪守卫", ["red", "yellow", "yellow", "red"], b13, p13))

    # --- World 2: 落日沙漠 (desert) ---
    b21_base, t21 = hut(880, G, 140, 95, "stone", "stone", pillar_w=24)
    b21_top, _ = hut(880, t21, 92, 80, "wood", "wood")
    b21 = b21_base + b21_top
    p21 = [pig("helmet", 880, G), pig("normal", 880, t21)]
    levels.append(_make_level(4, 2, "2-1 沙漠哨所", "黑鸟按 Space 引爆或撞击后延时炸裂石墙", ["red", "black", "red"], b21, p21))

    b22_l, _ = hut(820, G, 100, 82, "stone", "stone", pillar_w=22)
    b22_r, _ = hut(970, G, 100, 82, "stone", "stone", pillar_w=22)
    b22_mid, t22_mid = hut(895, G - 102, 150, 80, "wood", "wood")
    b22 = b22_l + b22_r + b22_mid
    p22 = [pig("normal", 820, G), pig("normal", 970, G), pig("normal", 895, t22_mid)]
    levels.append(_make_level(5, 2, "2-2 沙丘金字塔", "击破双石底座，让金字塔整座坍塌", ["yellow", "black", "red"], b22, p22))

    b23_main, t23_1 = hut(910, G, 140, 110, "stone", "stone", pillar_w=26)
    b23_attic, _ = hut(910, t23_1, 100, 80, "wood", "wood")
    b23 = (
        [
            pillar(735, G, 110, "stone", w=26),
            pillar(735, G - 110, 60, "ice", w=24),
        ]
        + b23_main
        + b23_attic
        + [
            pillar(1085, G, 100, "stone", w=26),
            beam(1085, G - 100, 74, "wood", t=20),
        ]
    )
    p23 = [pig("helmet", 910, G), pig("normal", 910, t23_1), pig("helmet", 1030, G)]
    levels.append(_make_level(6, 2, "2-3 石堡爆破", "黑鸟连续爆破坚固石堡与后方掩体", ["yellow", "black", "black", "red"], b23, p23))

    # --- World 3: 冰雪冻原 (tundra) ---
    b31_l, _ = hut(850, G, 110, 90, "ice", "ice")
    b31_r, _ = hut(1010, G, 110, 90, "ice", "ice")
    b31 = b31_l + b31_r
    p31 = [pig("normal", 850, G), pig("normal", 1010, G)]
    levels.append(_make_level(7, 3, "3-1 冰原双屋", "晶莹冰块脆而不坚，一击贯穿连锁碎裂", ["red", "yellow", "red"], b31, p31))

    b32_1, t32_1 = hut(930, G, 134, 92, "ice", "ice")
    b32_2, t32_2 = hut(930, t32_1, 100, 82, "ice", "ice", pillar_w=20)
    b32_3, _ = hut(930, t32_2, 76, 70, "ice", "ice", pillar_w=18)
    b32 = b32_1 + b32_2 + b32_3 + [pillar(795, G, 78, "ice", w=22), pillar(1065, G, 78, "ice", w=22)]
    p32 = [pig("normal", 930, G), pig("normal", 930, t32_1), pig("normal", 930, t32_2)]
    levels.append(_make_level(8, 3, "3-2 寒冰高塔", "三层冰晶高塔，击碎底层冰柱引发雪崩", ["yellow", "red", "black"], b32, p32))

    b33_l, _ = hut(840, G, 110, 95, "stone", "ice", pillar_w=24)
    b33_r, _ = hut(1000, G, 110, 95, "stone", "ice", pillar_w=24)
    b33_top, _ = hut(920, G - 115, 160, 84, "ice", "ice", pillar_w=22)
    b33 = b33_l + b33_r + b33_top
    p33 = [pig("helmet", 840, G), pig("normal", 1000, G), pig("normal", 920, G - 115)]
    levels.append(_make_level(9, 3, "3-3 冻原冰宫", "石基冰殿结构稳固，结合冲击波瓦解防线", ["yellow", "black", "red", "yellow"], b33, p33))

    # --- World 4: 夜晚猪王城堡 (night_castle) ---
    b41_l, _ = hut(775, G, 90, 80, "stone", "wood", pillar_w=22)
    b41_c, _ = hut(925, G, 130, 100, "stone", "stone", pillar_w=24)
    b41_r, _ = hut(1075, G, 90, 80, "stone", "wood", pillar_w=22)
    b41 = b41_l + b41_c + b41_r
    p41 = [pig("normal", 775, G), pig("helmet", 925, G), pig("normal", 1075, G)]
    levels.append(_make_level(10, 4, "4-1 黑夜石哨", "夜袭城堡前哨，精准破坏三座石碉堡", ["red", "black", "yellow"], b41, p41))

    b42_l1, t42_l1 = hut(805, G, 120, 100, "stone", "stone", pillar_w=24)
    b42_l2, _ = hut(805, t42_l1, 86, 78, "wood", "wood")
    b42_r1, t42_r1 = hut(1025, G, 120, 100, "stone", "stone", pillar_w=24)
    b42_r2, _ = hut(1025, t42_r1, 86, 78, "wood", "wood")
    b42 = b42_l1 + b42_l2 + b42_r1 + b42_r2
    p42 = [pig("helmet", 805, G), pig("normal", 805, t42_l1), pig("helmet", 1025, G), pig("normal", 1025, t42_r1)]
    levels.append(_make_level(11, 4, "4-2 暗夜双塔", "石木复合双塔守备森严，黑鸟黄鸟协同突围", ["yellow", "black", "black", "red"], b42, p42))

    b43_lw, _ = hut(825, G, 100, 105, "stone", "stone", pillar_w=24)
    b43_c1, t43_1 = hut(1010, G, 150, 110, "stone", "stone", pillar_w=24)
    b43_c2, t43_2 = hut(1010, t43_1, 110, 90, "wood", "wood")
    b43_c3, _ = hut(1010, t43_2, 72, 65, "ice", "wood", pillar_w=18)
    b43 = (
        [pillar(715, G, 100, "wood", w=22), pillar(715, G - 100, 60, "ice", w=22)]
        + b43_lw
        + b43_c1
        + b43_c2
        + b43_c3
    )
    p43 = [
        pig("normal", 825, G),
        pig("king", 1010, G),
        pig("helmet", 1010, t43_1),
        pig("normal", 1010, t43_2),
    ]
    levels.append(_make_level(12, 4, "4-3 猪王要塞", "终极决战！击溃多层堡垒并拿下猪王", ["yellow", "black", "red", "black", "red"], b43, p43))

    return levels


LEVELS: list[dict[str, Any]] = _build_levels()
TOTAL_LEVELS = len(LEVELS)


def get_level_by_id(level_id: int) -> dict[str, Any]:
    for lvl in LEVELS:
        if lvl["id"] == level_id:
            return lvl
    return LEVELS[0]


def get_world(world_id: int) -> dict[str, Any]:
    for world in WORLDS:
        if world["id"] == world_id:
            return world
    return WORLDS[0]


def get_levels_for_world(world_id: int) -> list[dict[str, Any]]:
    return [lvl for lvl in LEVELS if lvl["world"] == world_id]


def get_world_of_level(level_id: int) -> dict[str, Any]:
    lvl = get_level_by_id(level_id)
    return get_world(lvl["world"])
