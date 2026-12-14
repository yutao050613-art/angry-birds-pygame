"""Generate formatted Word (.docx) documents for project proposal and manual (v2)."""

from pathlib import Path

from docx import Document
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Inches, Pt, RGBColor

ROOT_DIR = Path(__file__).resolve().parent.parent
DOCS_DIR = ROOT_DIR / "docs"
DIAG_DIR = DOCS_DIR / "diagrams"
SHOT_DIR = DOCS_DIR / "screenshots"


def set_cell_shading(cell, fill_hex: str) -> None:
    tc_pr = cell._tc.get_or_add_tcPr()
    shd = OxmlElement("w:shd")
    shd.set(qn("w:val"), "clear")
    shd.set(qn("w:color"), "auto")
    shd.set(qn("w:fill"), fill_hex)
    tc_pr.append(shd)


def init_doc() -> Document:
    doc = Document()
    for section in doc.sections:
        section.top_margin = Inches(0.75)
        section.bottom_margin = Inches(0.75)
        section.left_margin = Inches(0.85)
        section.right_margin = Inches(0.85)

    normal = doc.styles["Normal"]
    normal.font.name = "Microsoft YaHei"
    normal._element.rPr.rFonts.set(qn("w:eastAsia"), "Microsoft YaHei")
    normal.font.size = Pt(10.5)
    normal.font.color.rgb = RGBColor(0x22, 0x26, 0x2E)
    return doc


def add_title(doc: Document, title: str, subtitle: str = "") -> None:
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.space_after = Pt(4)
    run = p.add_run(title)
    run.bold = True
    run.font.size = Pt(18)
    run.font.name = "Microsoft YaHei"
    run._element.rPr.rFonts.set(qn("w:eastAsia"), "Microsoft YaHei")
    run.font.color.rgb = RGBColor(0x1D, 0x35, 0x57)

    if subtitle:
        sp = doc.add_paragraph()
        sp.alignment = WD_ALIGN_PARAGRAPH.CENTER
        sp.paragraph_format.space_after = Pt(10)
        srun = sp.add_run(subtitle)
        srun.font.size = Pt(10)
        srun.font.color.rgb = RGBColor(0x55, 0x60, 0x70)


def add_heading(doc: Document, text: str, level: int = 1) -> None:
    p = doc.add_paragraph()
    p.paragraph_format.space_before = Pt(10 if level == 1 else 6)
    p.paragraph_format.space_after = Pt(4)
    run = p.add_run(text)
    run.bold = True
    run.font.name = "Microsoft YaHei"
    run._element.rPr.rFonts.set(qn("w:eastAsia"), "Microsoft YaHei")
    if level == 1:
        run.font.size = Pt(13.5)
        run.font.color.rgb = RGBColor(0x1D, 0x35, 0x57)
    else:
        run.font.size = Pt(11.5)
        run.font.color.rgb = RGBColor(0x2B, 0x54, 0x7E)


def add_para(doc: Document, text: str, bold_prefix: str = "") -> None:
    p = doc.add_paragraph()
    p.paragraph_format.space_after = Pt(4)
    p.paragraph_format.line_spacing = 1.25
    if bold_prefix:
        br = p.add_run(bold_prefix)
        br.bold = True
    p.add_run(text)


def add_bullet(doc: Document, text: str, bold_prefix: str = "") -> None:
    p = doc.add_paragraph(style="List Bullet")
    p.paragraph_format.space_after = Pt(2.5)
    p.paragraph_format.line_spacing = 1.2
    if bold_prefix:
        br = p.add_run(bold_prefix)
        br.bold = True
    p.add_run(text)


def add_table(doc: Document, headers: list[str], rows: list[list[str]], col_widths: list[float] | None = None) -> None:
    table = doc.add_table(rows=1 + len(rows), cols=len(headers))
    table.style = "Table Grid"
    table.alignment = WD_TABLE_ALIGNMENT.CENTER

    for j, h in enumerate(headers):
        cell = table.rows[0].cells[j]
        set_cell_shading(cell, "1D3557")
        p = cell.paragraphs[0]
        p.paragraph_format.space_after = Pt(2)
        run = p.add_run(h)
        run.bold = True
        run.font.size = Pt(10)
        run.font.color.rgb = RGBColor(0xFF, 0xFF, 0xFF)
        if col_widths:
            cell.width = Inches(col_widths[j])

    for i, row in enumerate(rows):
        for j, val in enumerate(row):
            cell = table.rows[i + 1].cells[j]
            if i % 2 == 1:
                set_cell_shading(cell, "F4F7FB")
            p = cell.paragraphs[0]
            p.paragraph_format.space_after = Pt(2)
            p.paragraph_format.line_spacing = 1.15
            run = p.add_run(val)
            run.font.size = Pt(9.5)
            if j == 0:
                run.bold = True
            if col_widths:
                cell.width = Inches(col_widths[j])


def add_image(doc: Document, img_path: Path, caption: str, width_in: float = 6.3) -> None:
    if not img_path.exists():
        return
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.space_before = Pt(4)
    p.paragraph_format.space_after = Pt(2)
    p.add_run().add_picture(str(img_path), width=Inches(width_in))

    cp = doc.add_paragraph()
    cp.alignment = WD_ALIGN_PARAGRAPH.CENTER
    cp.paragraph_format.space_after = Pt(6)
    cr = cp.add_run(caption)
    cr.font.size = Pt(9)
    cr.font.color.rgb = RGBColor(0x55, 0x60, 0x70)


def build_proposal_doc() -> None:
    doc = init_doc()
    add_title(
        doc,
        "《Python 程序设计》课程期末项目立项表与阶段一设计文档",
        "任课教师：冯文辉  |  选题方向：选题一（Pygame 小游戏设计与实现）",
    )

    add_heading(doc, "一、项目立项表", level=1)
    add_table(
        doc,
        ["项目字段", "填写内容"],
        [
            ["项目名称", "愤怒的小鸟（Angry Birds — Pygame 2D 物理版 v2）"],
            ["选题方向", "（1）Pygame 小游戏的设计与实现"],
            ["小组成员（2人）", "成员 A：【请填写姓名 / 学号】    成员 B：【请填写姓名 / 学号】"],
            ["技术栈与环境", "Python 3.12 + Pygame 2.6.1 + Pymunk 7.4.0（2D 刚体物理引擎）"],
            [
                "初步功能设想与\n特色说明",
                "1. 真实 2D 刚体物理：使用 Pymunk 实现抛物线发射、积木旋转倒塌、连锁砸猪与基于碰撞动能的破坏判定。\n"
                "2. 精致矢量卡通画风与 4 大主题世界（12 关）：青草平原、落日沙漠、冰雪冻原、夜晚猪王城堡，含预渲染视差背景、动态天气与待机呼吸/眨眼动画。\n"
                "3. 多鸟多材质克制：怒红鸟（均衡）、疾速黄鸟（Space 加速破木）、爆破黑鸟（爆炸冲击波破石）及木/冰/石积木与三类绿猪。\n"
                "4. 两级选关、立体 UI 与持久化：主菜单→世界选择→关卡通关选择→战斗→结算界面，支持鼠标+键盘双控、save_data.json 存档及 try-except 容错。",
            ],
            [
                "初步分工设想",
                "成员 A（核心物理、实体与 12 关设计）：负责 Pymunk 物理世界、碰撞动能伤害、Bird 继承体系与多态技能、Block/Pig 实体及 4 世界 12 关建筑布局调参。\n"
                "成员 B（视觉主题、交互与系统工程）：负责 themes.py 主题配色、ThemedBackground 视差动态背景、立体卡通 UI 与两级选关状态机、弹弓双控、粒子与 JSON 存档。",
            ],
        ],
        col_widths=[1.6, 5.1],
    )

    add_heading(doc, "二、阶段一：需求分析与系统设计（约 1 页 A4）", level=1)
    add_heading(doc, "1. 需求说明", level=2)
    add_para(
        doc,
        "本项目使用 Python 3 结合 Pygame 与 Pymunk 开发一款 1280×720 横屏 2D 物理弹射益智游戏《愤怒的小鸟》。"
        "玩家通过弹弓控制不同小鸟的发射角度与力度，挑战 4 个主题世界共 12 个渐进关卡，消灭全部绿猪并冲击最高 36 颗星评价。",
        bold_prefix="项目目标：",
    )
    add_bullet(doc, "完整包含开始菜单（MenuState）、4 世界选择（WorldSelectState）、世界内 3 关选关（LevelSelectState）、战斗界面（GameState，含暂停弹窗）与结算界面（ResultState），切屏带 0.3s 淡入过渡。", bold_prefix="两级选关与状态流：")
    add_bullet(doc, "鼠标左键拖拽拉弓并松开发射；键盘 ↑/↓ 调仰角、←/→ 调力度、Space 发射与激活空中技能、R 重开、ESC/P 暂停；世界选择页支持 ←/→ 切换与 Enter 进入。", bold_prefix="双模式控制：")
    add_bullet(doc, "RedBird（均衡）、YellowBird（2.1x 加速，克制木头）、BlackBird（立即或撞击后 1.4s 引爆产生 185px 冲击波，克制石头），支持待机呼吸与眨眼动画；Block 具备木/冰/石渐变与破损外观。", bold_prefix="多态角色与物理：")
    add_bullet(doc, "摧毁积木与绿猪实时加分，通关剩余小鸟每只奖励 10,000 分；save_data.json 持久化 12 关记录与静音设置，所有图形与音效纯代码生成且带 try-except 容错。", bold_prefix="计分与容错：")

    doc.add_page_break()
    add_heading(doc, "2. 系统功能结构图与页面流转图", level=2)
    add_image(doc, DIAG_DIR / "01_function_structure.png", "图 1  《愤怒的小鸟 v2》系统功能结构图", width_in=6.3)
    add_image(doc, DIAG_DIR / "02_state_flow.png", "图 2  页面与 BaseState 两级选关状态流转图", width_in=6.3)

    add_heading(doc, "3. 核心面向对象类图", level=2)
    add_image(doc, DIAG_DIR / "03_class_diagram.png", "图 3  核心类图（BaseState、Bird 继承体系与 ThemedBackground）", width_in=6.4)

    out_path = DOCS_DIR / "01_项目立项表与阶段一设计文档.docx"
    doc.save(str(out_path))
    print("Saved:", out_path)


def build_manual_doc() -> None:
    doc = init_doc()
    add_title(
        doc,
        "《愤怒的小鸟（Pygame + Pymunk 物理版 v2）》项目说明文档",
        "《Python 程序设计》期末考核  |  任课教师：冯文辉  |  成员 A：【姓名/学号】  成员 B：【姓名/学号】",
    )

    add_heading(doc, "一、项目简介与选题方向", level=1)
    add_para(
        doc,
        "本项目属于课程考核“选题一：Pygame 小游戏的设计与实现”，使用 Python 3.12、Pygame 2.6.1 与 Pymunk 7.4.0 "
        "实现了一款具有真实 2D 刚体物理效果的横屏休闲弹射游戏《愤怒的小鸟》。玩家需要观察木头、冰块、石头三种材质搭建的堡垒结构，"
        "合理搭配怒红鸟、疾速黄鸟（空中加速）与爆破黑鸟（范围冲击波），在有限小鸟数量内消灭关卡中的普通猪、头盔猪和猪王。",
    )
    add_para(
        doc,
        "v2 版本将关卡扩展至 4 大主题世界×3 关共 12 个递进关卡（青草平原、落日沙漠、冰雪冻原、夜晚猪王城堡），"
        "全面升级为精致矢量卡通画风与立体 UI，并引入预渲染多层视差动态背景、待机呼吸/眨眼动画、两级选关流转、本地 JSON 存档及完备异常容错。",
    )

    add_heading(doc, "二、系统结构与模块设计", level=1)
    add_image(doc, DIAG_DIR / "01_function_structure.png", "图 1  系统功能结构与模块划分图", width_in=6.2)
    add_table(
        doc,
        ["模块路径", "核心类 / 内容", "职责说明"],
        [
            ["main.py", "GameApp, main()", "管理 60 FPS 主循环、0.3s 淡入过渡、状态切换与全局异常捕获"],
            ["settings.py", "常量与配置字典", "统一管理窗口大小、重力、鸟类/材质/绿猪参数与奖励分"],
            ["levels.py", "WORLDS, LEVELS, hut/pillar", "结构化定义 4 大世界×3 关=12 关配置及自动三星阈值计算"],
            ["src/ui.py", "Button, draw_panel, draw_progress_bar", "立体卡通按钮、木纹/米白面板与顶部三星进度条公共组件"],
            ["src/core/themes.py", "THEMES, get_theme()", "定义平原、沙漠、冻原、夜晚城堡 4 套配色与天体/天气参数"],
            ["src/core/background.py", "ThemedBackground", "静态图层预渲染缓存、飞行视差滚动、动态云/尘/雪/星光与缩略图生成"],
            ["src/core/physics.py", "PhysicsWorld", "封装 pymunk.Space、total_ke 碰撞动能伤害、post_step 安全销毁及爆炸"],
            ["src/core/asset_manager.py", "AssetManager", "渐变动效矢量精灵生成、程序合成音效、CJK 字体与外部资源覆盖容错"],
            ["src/core/save_manager.py", "SaveManager", "管理 12 关 save_data.json 读写、世界解锁判定与 JSON 损坏恢复"],
            ["src/entities/bird.py", "Bird, Red/Yellow/BlackBird", "继承 Sprite 并绑定刚体，多态实现技能及待机呼吸/眨眼动画"],
            ["src/entities/block.py & pig.py", "Block, Pig", "按耐久切换完好/破损外观、猪随机眨眼及刚体旋转中心同步"],
            ["src/entities/slingshot.py", "Slingshot", "鼠标拖拽与键盘方向键双控瞄准、皮筋与前段抛物线预测点绘制"],
            ["src/states/*.py", "BaseState 及 5 个状态子类", "MenuState、WorldSelectState、LevelSelectState、GameState、ResultState"],
            ["tests/ & tools/", "test_game.py, capture_screenshots.py", "7 项单元测试（12 关稳定性/解锁/性能）及自动化截图脚本"],
        ],
        col_widths=[1.7, 1.7, 3.3],
    )

    add_heading(doc, "三、两级选关流程与核心类关系", level=1)
    add_image(doc, DIAG_DIR / "02_state_flow.png", "图 2  两级选关与游戏回合状态流转图", width_in=6.2)
    add_image(doc, DIAG_DIR / "03_class_diagram.png", "图 3  BaseState、Bird 与 ThemedBackground 核心类图", width_in=6.2)

    add_heading(doc, "四、关键技术说明", level=1)
    add_bullet(
        doc,
        "ThemedBackground 在初始化时将天空渐变、日月光晕、拓展了 ±40px 余量的远景/近景剪影及地面纹理一次性预渲染至离线 Surface，"
        "运行期仅按小鸟飞行位置 focus_x 计算远景 0.02×、近景 0.05× 平滑视差偏移并叠加轻量化天气粒子（云朵/尘土/飘雪/闪烁星光），"
        "实测 4 个主题单帧绘制+更新均远低于 8ms，稳定维持 60 FPS；同时通过 render_thumbnail() 复用生成世界选关缩略图。",
        bold_prefix="1. 主题背景预渲染缓存、视差滚动与动态天气：",
    )
    add_bullet(
        doc,
        "主菜单进入 WorldSelectState 展示 4 张主题卡片（含缩略图与世界星数 x/9），通关前一世界第 3 关自动解锁下一世界；"
        "选定后进入 LevelSelectState 显示该世界 3 关并采用像素宽度换行算法 _wrap_text() 避免英文单词截断。"
        "战斗 HUD 同步升级了剩余小鸟图标、绿猪计数、三星阈值进度条及仰角/力度实时读数。",
        bold_prefix="2. 两级选关体系与统一卡通 UI：",
    )
    add_bullet(
        doc,
        "PhysicsWorld._post_solve() 使用碰撞损失动能平方根 math.sqrt(arbiter.total_ke) 与阈值 130.0 比较，彻底避免静止叠放时底层积木被上层重力自毁；"
        "配合 0.45s 出生缓冲期与黄鸟打木头 ×2.0、黑鸟炸石头 ×1.6 的材质倍率，并通过 space.add_post_step_callback() 在物理步结束后安全移除刚体。",
        bold_prefix="3. 基于 Pymunk 碰撞动能的伤害模型与安全销毁：",
    )
    add_bullet(
        doc,
        "Slingshot 实时同步鼠标拖拽与键盘方向键极坐标（↑/↓ 仰角、←/→ 力度、Space 发射/触发技能），GameState 回合状态机设置 5.5s 最大飞行与 1.2s 静止超时防止卡死。"
        "SaveManager 与 AssetManager 均使用 try-except 保障存档损坏自动重建、外部资源缺失兜底及 Windows CJK 字体稳定加载。",
        bold_prefix="4. 鼠标+键盘双交互、防卡死与 try-except 容错持久化：",
    )

    add_heading(doc, "五、游戏界面截图展示", level=1)
    add_image(doc, SHOT_DIR / "02_world_select.png", "图 4  两级选关：四大主题世界选择界面", width_in=5.8)
    add_image(doc, SHOT_DIR / "12_world2_desert.png", "图 5  世界 2 落日沙漠（沙丘金字塔与尘土氛围）", width_in=5.8)
    add_image(doc, SHOT_DIR / "14_world4_night_castle.png", "图 6  世界 4 夜晚猪王城堡（闪烁星空、城墙与猪王要塞）", width_in=5.8)

    add_heading(doc, "六、运行方式与自动化测试", level=1)
    add_para(
        doc,
        "在项目根目录执行 .venv\\Scripts\\python.exe main.py（或安装 requirements.txt 后运行 python main.py）。"
        "操作方式：鼠标左键拖拽或方向键 ↑/↓/←/→ 调仰角与力度、Space 发射及触发技能、R 重开、ESC/P 暂停。",
        bold_prefix="启动与操作：",
    )
    add_para(
        doc,
        "运行 .venv\\Scripts\\python.exe -m unittest discover -s tests -v 可执行 7 项测试（存档容错、世界解锁、12 关数据完整性、12 关开局 120 帧稳定性、技能、状态流与 4 主题背景性能），全部通过。",
        bold_prefix="自动化测试：",
    )

    add_heading(doc, "七、2 人小组具体分工说明", level=1)
    add_table(
        doc,
        ["成员", "负责模块", "具体工作内容与答辩讲解重点", "工作量占比"],
        [
            [
                "成员 A\n【姓名/学号】",
                "settings.py\nlevels.py\nsrc/core/physics.py\nsrc/entities/bird.py\nsrc/entities/block.py\nsrc/entities/pig.py",
                "1. 搭建 Pymunk 物理空间、total_ke 动能伤害模型与 post_step_callback 移除机制；\n"
                "2. 设计 Bird 继承体系、红/黄/黑鸟多态技能及待机呼吸/眨眼动画；\n"
                "3. 编写 hut/pillar/beam 构建辅助函数，完成 4 大世界共 12 个关卡的结构设计与平衡调参。",
                "50%",
            ],
            [
                "成员 B\n【姓名/学号】",
                "main.py, src/ui.py\nsrc/core/themes.py\nsrc/core/background.py\nsrc/core/asset_manager.py\nsrc/core/save_manager.py\nsrc/entities/slingshot.py\nsrc/entities/particle.py\nsrc/states/*.py\ntests/ & tools/",
                "1. 设计 4 套主题配色与 ThemedBackground 预渲染缓存、视差滚动及动态天气特效；\n"
                "2. 重做立体卡通 UI、战斗 HUD（剩余鸟/猪、三星进度条、仰角力度读数）与两级选关状态机；\n"
                "3. 实现弹弓双控瞄准、try-except 容错、12 关 JSON 存档及单元测试/截图脚本。",
                "50%",
            ],
        ],
        col_widths=[1.1, 1.8, 3.1, 0.7],
    )

    add_heading(doc, "八、外部参考资料与素材来源说明", level=1)
    add_bullet(doc, "Pygame 官方文档（Surface 混合绘制、Sprite 精灵组、事件与字体模块）：https://www.pygame.org/docs/")
    add_bullet(doc, "Pymunk 7.x 官方文档（Space.on_collision、Arbiter.total_ke 与 add_post_step_callback）：https://www.pymunk.org/en/latest/")
    add_bullet(doc, "核心弹射与材质克制玩法参考经典游戏《Angry Birds（愤怒的小鸟）》，所有源代码、矢量卡通背景与角色绘制及合成音效均由本小组独立编写生成，未使用外部商业图片或源码。")

    out_path = DOCS_DIR / "02_项目说明文档.docx"
    doc.save(str(out_path))
    print("Saved:", out_path)


if __name__ == "__main__":
    build_proposal_doc()
    build_manual_doc()
