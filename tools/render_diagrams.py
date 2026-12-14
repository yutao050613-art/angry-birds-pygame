"""Render clean Chinese architecture, state-flow, and class diagrams as PNGs via Pygame (v2)."""

from __future__ import annotations

import math
import os
from pathlib import Path

os.environ.setdefault("SDL_VIDEODRIVER", "dummy")
os.environ.setdefault("SDL_AUDIODRIVER", "dummy")

import pygame

ROOT_DIR = Path(__file__).resolve().parent.parent
OUT_DIR = ROOT_DIR / "docs" / "diagrams"
OUT_DIR.mkdir(parents=True, exist_ok=True)

pygame.init()
pygame.display.set_mode((100, 100), pygame.HIDDEN)

FONT_REG = Path("C:/Windows/Fonts/msyh.ttc")
FONT_BOLD = Path("C:/Windows/Fonts/msyhbd.ttc")


def get_font(size: int, bold: bool = False) -> pygame.font.Font:
    p = FONT_BOLD if bold and FONT_BOLD.exists() else FONT_REG
    if p.exists():
        return pygame.font.Font(str(p), size)
    return pygame.font.Font(None, size)


def draw_box(
    surf: pygame.Surface,
    rect: tuple[int, int, int, int],
    title: str,
    lines: list[str],
    fill: tuple[int, int, int] = (244, 248, 255),
    border: tuple[int, int, int] = (48, 86, 148),
    title_bg: tuple[int, int, int] = (48, 86, 148),
    title_fg: tuple[int, int, int] = (255, 255, 255),
) -> pygame.Rect:
    x, y0, w, min_h = rect
    needed_h = 36 + 10 + len(lines) * 23 + 12
    h = max(min_h, needed_h)
    r = pygame.Rect(x, y0, w, h)
    pygame.draw.rect(surf, (220, 226, 236), r.move(3, 3), border_radius=10)
    pygame.draw.rect(surf, fill, r, border_radius=10)
    pygame.draw.rect(surf, border, r, width=2, border_radius=10)

    hdr = pygame.Rect(r.left, r.top, r.width, 36)
    pygame.draw.rect(surf, title_bg, hdr, border_top_left_radius=10, border_top_right_radius=10)
    tf = get_font(16, bold=True)
    ts = tf.render(title, True, title_fg)
    surf.blit(ts, ts.get_rect(center=hdr.center))

    y = hdr.bottom + 10
    bf = get_font(14)
    for line in lines:
        ls = bf.render(line, True, (36, 44, 60))
        surf.blit(ls, (r.left + 12, y))
        y += 23
    return r


def draw_arrow(
    surf: pygame.Surface,
    p1: tuple[int, int],
    p2: tuple[int, int],
    color: tuple[int, int, int] = (65, 82, 108),
    label: str = "",
    label_offset: tuple[int, int] = (0, -14),
) -> None:
    pygame.draw.line(surf, color, p1, p2, 2)
    ang = math.atan2(p2[1] - p1[1], p2[0] - p1[0])
    head = 10
    a1 = ang + math.pi * 0.82
    a2 = ang - math.pi * 0.82
    pts = [
        p2,
        (p2[0] + head * math.cos(a1), p2[1] + head * math.sin(a1)),
        (p2[0] + head * math.cos(a2), p2[1] + head * math.sin(a2)),
    ]
    pygame.draw.polygon(surf, color, pts)
    if label:
        lf = get_font(13, bold=True)
        ls = lf.render(label, True, (45, 58, 78))
        mx = (p1[0] + p2[0]) // 2 + label_offset[0]
        my = (p1[1] + p2[1]) // 2 + label_offset[1]
        bg = ls.get_rect(center=(mx, my)).inflate(10, 4)
        pygame.draw.rect(surf, (255, 255, 255), bg, border_radius=4)
        surf.blit(ls, ls.get_rect(center=(mx, my)))


def render_arch_diagram() -> None:
    surf = pygame.Surface((1160, 580))
    surf.fill((255, 255, 255))
    tf = get_font(22, bold=True)
    surf.blit(tf.render("《愤怒的小鸟 v2》系统功能结构图", True, (28, 42, 68)), (395, 14))

    r_root = draw_box(
        surf,
        (405, 58, 350, 96),
        "GameApp 主控 (main.py)",
        ["• 60 FPS 主循环、淡入过渡与状态切换", "• 全局异常处理与窗口管理"],
    )

    r_ui = draw_box(
        surf,
        (45, 195, 335, 165),
        "界面状态机 (src/states)",
        [
            "• MenuState：主菜单 / 玩法说明",
            "• WorldSelectState：4主题世界选择",
            "• LevelSelectState：世界内3关选关",
            "• GameState：战斗主控、HUD与暂停",
            "• ResultState：胜负结算与奖励分",
        ],
        title_bg=(56, 122, 88),
    )
    r_core = draw_box(
        surf,
        (415, 195, 335, 165),
        "核心支撑层 (src/core & ui.py)",
        [
            "• PhysicsWorld：Pymunk 刚体物理",
            "• ThemedBackground：视差与动态环境",
            "• themes.py：4主题配色与天气配置",
            "• AssetManager：矢量精灵与音效合成",
            "• SaveManager：12关 JSON 存档容错",
        ],
        title_bg=(48, 86, 148),
    )
    r_ent = draw_box(
        surf,
        (785, 195, 335, 165),
        "实体与特效层 (src/entities)",
        [
            "• Bird：红/黄/黑三鸟技能与待机动画",
            "• Block / Pig：材质耐久与眨眼动画",
            "• Slingshot：鼠标+键盘双控瞄准",
            "• ParticleSystem：爆炸/碎片/飘字",
        ],
        title_bg=(168, 92, 42),
    )

    r_cfg = draw_box(
        surf,
        (45, 420, 515, 125),
        "配置与数据持久化层",
        [
            "• settings.py：窗口、重力、小鸟/材质/绿猪物理参数",
            "• levels.py：4 个主题世界 × 3 关 = 12 关结构化配置",
            "• save_data.json：本地世界/关卡解锁、最高分、星级与静音",
        ],
        title_bg=(86, 94, 112),
    )
    r_tst = draw_box(
        surf,
        (600, 420, 520, 125),
        "自动化测试、截图与工程文档",
        [
            "• tests/test_game.py：存档容错 / 12关稳定性 / 技能 / 状态流",
            "• tools/capture_screenshots.py：无界面生成各世界游戏截图",
            "• README.md 与课程立项/说明文档（含嵌入式截图与类图）",
        ],
        title_bg=(86, 94, 112),
    )

    draw_arrow(surf, (r_root.centerx, r_root.bottom), (r_ui.centerx, r_ui.top))
    draw_arrow(surf, (r_root.centerx, r_root.bottom), (r_core.centerx, r_core.top))
    draw_arrow(surf, (r_root.centerx, r_root.bottom), (r_ent.centerx, r_ent.top))
    draw_arrow(surf, (r_ui.centerx, r_ui.bottom), (r_cfg.centerx - 80, r_cfg.top))
    draw_arrow(surf, (r_core.centerx, r_core.bottom), (r_cfg.centerx + 80, r_cfg.top))
    draw_arrow(surf, (r_ent.centerx, r_ent.bottom), (r_tst.centerx, r_tst.top))

    pygame.image.save(surf, str(OUT_DIR / "01_function_structure.png"))


def render_state_diagram() -> None:
    surf = pygame.Surface((1160, 560))
    surf.fill((255, 255, 255))
    tf = get_font(22, bold=True)
    surf.blit(tf.render("页面与 BaseState 两级选关状态流转图", True, (28, 42, 68)), (370, 14))

    r_menu = draw_box(
        surf,
        (40, 90, 220, 130),
        "MenuState (主菜单)",
        ["• 开始游戏 / 选关", "• 玩法说明弹窗", "• 重置存档 / 退出"],
        title_bg=(48, 86, 148),
    )
    r_world = draw_box(
        surf,
        (330, 90, 240, 130),
        "WorldSelectState",
        ["• 4 主题世界缩略卡片", "• 展示世界星数 x/9", "• 通关前一世界解锁"],
        title_bg=(116, 82, 168),
    )
    r_sel = draw_box(
        surf,
        (640, 90, 220, 130),
        "LevelSelectState",
        ["• 显示当前世界 3 关", "• 展示星级与最高分", "• 主题背景联动"],
        title_bg=(56, 122, 88),
    )
    r_game = draw_box(
        surf,
        (745, 285, 365, 225),
        "GameState (战斗主循环)",
        [
            "内部回合状态机：",
            "• AIMING：拖拽/方向键瞄准 + 读数",
            "• FLYING：飞行 + Space 技能 + 视差",
            "• SETTLING：等待静止(防卡死)",
            "• ENDING：判定胜负跳转结算",
            "• PAUSED：ESC/P 暂停与静音",
        ],
        title_bg=(168, 92, 42),
    )
    r_res = draw_box(
        surf,
        (320, 325, 290, 160),
        "ResultState (结算界面)",
        [
            "• 显示胜利/失败与 1~3 星",
            "• 剩余小鸟 +10,000 奖励分",
            "• 写入 save_data.json 纪录",
            "• 下一关 / 再玩一次 / 返回选关",
        ],
        title_bg=(148, 64, 82),
    )

    draw_arrow(surf, (r_menu.right, 135), (r_world.left, 135), label="开始", label_offset=(0, -14))
    draw_arrow(surf, (r_world.left, 180), (r_menu.right, 180), label="返回", label_offset=(0, 15))
    draw_arrow(surf, (r_world.right, 135), (r_sel.left, 135), label="选世界", label_offset=(0, -14))
    draw_arrow(surf, (r_sel.left, 180), (r_world.right, 180), label="返回", label_offset=(0, 15))
    draw_arrow(surf, (r_sel.right, 165), (960, 285), label="进入关卡", label_offset=(24, -12))
    draw_arrow(surf, (r_game.left, 390), (r_res.right, 390), label="全灭猪或鸟耗尽", label_offset=(0, -16))
    draw_arrow(surf, (r_res.right, 445), (r_game.left, 445), label="下一关 / 再玩", label_offset=(0, 16))
    draw_arrow(surf, (r_res.centerx + 40, r_res.top), (r_sel.left + 35, r_sel.bottom), label="返回选关", label_offset=(-42, 0))

    pygame.image.save(surf, str(OUT_DIR / "02_state_flow.png"))


def render_class_diagram() -> None:
    surf = pygame.Surface((1180, 640))
    surf.fill((255, 255, 255))
    tf = get_font(22, bold=True)
    surf.blit(tf.render("核心面向对象类图（BaseState、Bird 与 ThemedBackground）", True, (28, 42, 68)), (275, 14))

    r_base = draw_box(
        surf,
        (45, 65, 360, 125),
        "BaseState (抽象基类)",
        [
            "+ app: GameApp",
            "+ on_enter(**kwargs)",
            "+ handle_event(event) / update(dt)",
            "+ draw(screen)",
        ],
        title_bg=(60, 74, 102),
    )

    r_m = draw_box(surf, (30, 245, 165, 85), "MenuState", ["+ show_help: bool", "+ anim_time: float"], title_bg=(76, 102, 142))
    r_w = draw_box(surf, (240, 245, 185, 85), "WorldSelectState", ["+ selected_idx: int", "+ cards: list"], title_bg=(116, 82, 168))
    r_s = draw_box(surf, (30, 355, 165, 85), "LevelSelectState", ["+ world_id: int", "+ _build_cards()"], title_bg=(76, 102, 142))
    r_r = draw_box(surf, (30, 465, 165, 95), "ResultState", ["+ won / stars", "+ world_id: int"], title_bg=(76, 102, 142))
    r_g = draw_box(
        surf,
        (240, 355, 250, 205),
        "GameState",
        [
            "+ physics: PhysicsWorld",
            "+ background: ThemedBackground",
            "+ slingshot: Slingshot",
            "+ birds / blocks / pigs_group",
            "+ turn_phase: str",
            "+ update(dt) / draw(screen)",
        ],
        title_bg=(168, 92, 42),
    )

    bus_x = 216
    pygame.draw.line(surf, (65, 82, 108), (bus_x, r_base.bottom + 24), (bus_x, r_r.top + 35), 2)
    draw_arrow(surf, (bus_x, r_base.bottom + 24), (bus_x, r_base.bottom), label="继承", label_offset=(26, 2))
    for box in (r_m, r_s, r_r):
        pygame.draw.line(surf, (65, 82, 108), (box.right, box.top + 35), (bus_x, box.top + 35), 2)
    for box in (r_w, r_g):
        pygame.draw.line(surf, (65, 82, 108), (box.left, box.top + 35), (bus_x, box.top + 35), 2)

    # Right: Bird hierarchy + PhysicsWorld + ThemedBackground + Block/Pig
    r_bird = draw_box(
        surf,
        (545, 62, 595, 148),
        "Bird (继承 pygame.sprite.Sprite)",
        [
            "+ bird_type: str | body: pymunk.Body | shape: pymunk.Circle",
            "+ idle_time / blink_timer / idle_bob (待机呼吸与眨眼)",
            "+ launch(space, pos, velocity) | activate_skill(world, particles, targets)",
            "+ update(dt) [未发射时待机动画；飞行时同步刚体坐标与旋转]",
        ],
        title_bg=(162, 52, 52),
    )

    r_red = draw_box(
        surf,
        (535, 255, 190, 110),
        "RedBird",
        ["• 均衡基础型", "• activate_skill():", "  战吼羽毛特效"],
        title_bg=(198, 52, 52),
    )
    r_yel = draw_box(
        surf,
        (745, 255, 200, 110),
        "YellowBird",
        ["• 疾速冲刺型", "• activate_skill():", "  2.1x 加速，克制木头"],
        title_bg=(198, 152, 28),
    )
    r_blk = draw_box(
        surf,
        (960, 255, 200, 122),
        "BlackBird",
        ["• 爆破引信型", "• activate_skill() / on_impact()", "  1.4s 引爆范围冲击波", "  克制石头材质"],
        title_bg=(48, 52, 62),
    )

    draw_arrow(surf, (r_red.centerx, r_red.top), (r_bird.left + 95, r_bird.bottom), label="继承")
    draw_arrow(surf, (r_yel.centerx, r_yel.top), (r_bird.centerx, r_bird.bottom), label="继承")
    draw_arrow(surf, (r_blk.centerx, r_blk.top), (r_bird.right - 95, r_bird.bottom), label="继承")

    r_bg = draw_box(
        surf,
        (540, 425, 205, 145),
        "ThemedBackground",
        [
            "+ theme_key: str",
            "+ update(dt, focus_x)",
            "+ draw(surface)",
            "+ render_thumbnail(size)",
            "  [预渲染缓存+视差+粒子]",
        ],
        title_bg=(56, 122, 88),
    )
    r_phy = draw_box(
        surf,
        (762, 425, 205, 145),
        "PhysicsWorld",
        [
            "+ space: pymunk.Space",
            "+ _post_solve(): total_ke",
            "+ schedule_removal()",
            "+ apply_explosion()",
        ],
        title_bg=(48, 86, 148),
    )
    r_bp = draw_box(
        surf,
        (985, 425, 175, 145),
        "Block & Pig",
        [
            "• Block: 木/冰/石",
            "• Pig: 普/盔/王+眨眼",
            "• take_damage()",
            "• update(dt)",
        ],
        title_bg=(56, 122, 88),
    )

    draw_arrow(surf, (r_g.right, r_bg.top + 35), (r_bg.left, r_bg.top + 35), label="背景")
    draw_arrow(surf, (r_phy.right, r_phy.centery), (r_bp.left, r_bp.centery), label="管理")

    pygame.image.save(surf, str(OUT_DIR / "03_class_diagram.png"))


if __name__ == "__main__":
    render_arch_diagram()
    render_state_diagram()
    render_class_diagram()
    pygame.quit()
    print("v2 diagrams generated in", OUT_DIR)
