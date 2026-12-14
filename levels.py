"""Level configurations for the 4 progressive stages (GROUND_Y = 620)."""

from __future__ import annotations

from typing import Any


LEVELS: list[dict[str, Any]] = [
    {
        "id": 1,
        "name": "第 1 关：初出茅庐",
        "subtitle": "熟悉弹弓发射，用怒红鸟击垮木屋",
        "birds": ["red", "red", "red"],
        "stars": (12000, 21000, 27000),
        "blocks": [
            # Left & right lower pillars (height 100 -> y = 620 - 50 = 570)
            {"material": "wood", "pos": (820, 570), "size": (22, 100)},
            {"material": "wood", "pos": (950, 570), "size": (22, 100)},
            # Lower roof beam (y = 520 - 11 = 509)
            {"material": "wood", "pos": (885, 509), "size": (164, 22)},
            # Ice window & upper pillars (y = 498 - 38 = 460)
            {"material": "ice", "pos": (842, 460), "size": (20, 76)},
            {"material": "ice", "pos": (928, 460), "size": (20, 76)},
            # Top roof (y = 422 - 10 = 412)
            {"material": "wood", "pos": (885, 412), "size": (126, 20)},
            # Front barricade
            {"material": "ice", "pos": (748, 590), "size": (24, 60)},
        ],
        "pigs": [
            {"type": "normal", "pos": (885, 599)},
            {"type": "normal", "pos": (885, 477)},
        ],
    },
    {
        "id": 2,
        "name": "第 2 关：疾速破木",
        "subtitle": "飞行中按 Space 激活黄鸟冲刺，贯穿木塔",
        "birds": ["red", "yellow", "yellow", "red"],
        "stars": (18000, 27000, 35000),
        "blocks": [
            # Tower A (left)
            {"material": "wood", "pos": (760, 570), "size": (22, 100)},
            {"material": "wood", "pos": (870, 570), "size": (22, 100)},
            {"material": "wood", "pos": (815, 509), "size": (146, 22)},
            {"material": "ice", "pos": (776, 463), "size": (20, 70)},
            {"material": "ice", "pos": (854, 463), "size": (20, 70)},
            {"material": "wood", "pos": (815, 418), "size": (118, 20)},
            # Tower B (right)
            {"material": "wood", "pos": (960, 570), "size": (22, 100)},
            {"material": "wood", "pos": (1080, 570), "size": (22, 100)},
            {"material": "wood", "pos": (1020, 509), "size": (154, 22)},
            {"material": "wood", "pos": (978, 458), "size": (20, 80)},
            {"material": "wood", "pos": (1062, 458), "size": (20, 80)},
            {"material": "ice", "pos": (1020, 408), "size": (124, 20)},
        ],
        "pigs": [
            {"type": "normal", "pos": (815, 599)},
            {"type": "normal", "pos": (815, 477)},
            {"type": "helmet", "pos": (1020, 595)},
        ],
    },
    {
        "id": 3,
        "name": "第 3 关：爆破拆迁",
        "subtitle": "黑鸟按 Space 立即引爆或撞击后延时炸毁石堡",
        "birds": ["yellow", "black", "black", "red"],
        "stars": (20000, 31000, 41000),
        "blocks": [
            # Outer stone wall
            {"material": "stone", "pos": (745, 565), "size": (26, 110)},
            {"material": "ice", "pos": (745, 480), "size": (24, 60)},
            # Main stone bunker
            {"material": "stone", "pos": (840, 565), "size": (26, 110)},
            {"material": "stone", "pos": (980, 565), "size": (26, 110)},
            {"material": "stone", "pos": (910, 499), "size": (176, 22)},
            # Upper wood attic
            {"material": "wood", "pos": (860, 448), "size": (20, 80)},
            {"material": "wood", "pos": (960, 448), "size": (20, 80)},
            {"material": "wood", "pos": (910, 398), "size": (138, 20)},
            # Right side stone pillar
            {"material": "stone", "pos": (1085, 570), "size": (26, 100)},
            {"material": "wood", "pos": (1085, 505), "size": (70, 20)},
        ],
        "pigs": [
            {"type": "helmet", "pos": (910, 595)},
            {"type": "normal", "pos": (910, 467)},
            {"type": "helmet", "pos": (1035, 595)},
        ],
    },
    {
        "id": 4,
        "name": "第 4 关：猪王要塞",
        "subtitle": "灵活搭配红/黄/黑三鸟，攻克猪王终极堡垒",
        "birds": ["yellow", "black", "red", "black"],
        "stars": (26000, 38000, 49000),
        "blocks": [
            # Front shield
            {"material": "wood", "pos": (720, 570), "size": (22, 100)},
            {"material": "ice", "pos": (720, 490), "size": (22, 60)},
            # Left wing
            {"material": "stone", "pos": (800, 565), "size": (24, 110)},
            {"material": "wood", "pos": (895, 565), "size": (22, 110)},
            {"material": "stone", "pos": (848, 499), "size": (130, 22)},
            # Throne room center
            {"material": "stone", "pos": (935, 565), "size": (24, 110)},
            {"material": "stone", "pos": (1085, 565), "size": (24, 110)},
            {"material": "stone", "pos": (1010, 499), "size": (186, 22)},
            # Second floor
            {"material": "wood", "pos": (955, 443), "size": (22, 90)},
            {"material": "wood", "pos": (1065, 443), "size": (22, 90)},
            {"material": "wood", "pos": (1010, 388), "size": (146, 20)},
            # Crown spire
            {"material": "ice", "pos": (980, 348), "size": (18, 60)},
            {"material": "ice", "pos": (1040, 348), "size": (18, 60)},
            {"material": "wood", "pos": (1010, 308), "size": (96, 20)},
        ],
        "pigs": [
            {"type": "normal", "pos": (848, 599)},
            {"type": "king", "pos": (1010, 589)},
            {"type": "helmet", "pos": (1010, 463)},
            {"type": "normal", "pos": (1010, 357)},
        ],
    },
]


def get_level_by_id(level_id: int) -> dict[str, Any]:
    for lvl in LEVELS:
        if lvl["id"] == level_id:
            return lvl
    return LEVELS[0]
