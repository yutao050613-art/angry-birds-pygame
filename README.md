# 愤怒的小鸟（Angry Birds - Pygame + Pymunk 版）

《Python 程序设计》课程期末项目（选题一：Pygame 小游戏设计与实现）。

## 运行方式

```bash
# 使用项目自带虚拟环境运行
.venv\Scripts\python.exe main.py
```

或自行安装依赖后运行：

```bash
pip install -r requirements.txt
python main.py
```

## 操作说明（鼠标 + 键盘双交互）

- **鼠标拖拽**：在弹弓位置按下左键向后拖拽瞄准，松开发射小鸟。
- **键盘微调**：方向键 `↑ / ↓` 调整仰角，`← / →` 调整拉弓力度，`Space` 发射小鸟。
- **空中技能**：飞行过程中按 `Space`（或点击左键）触发当前小鸟技能：
  - **怒红鸟**：均衡撞击
  - **疾速黄鸟**：沿飞行方向加速冲刺，对木头伤害翻倍
  - **爆破黑鸟**：立即引爆（或撞击后延时爆炸），产生范围冲击波，克制石头
- **快捷键**：`R` 快速重开当前关卡，`ESC` / `P` 暂停与静音切换。

## 替换原版素材说明

程序默认内置了可运行的矢量卡通兜底绘制与程序合成音效（位于 `src/core/asset_manager.py`）。如需使用下载裁剪的原版素材，可将对应图片和音效放入 `assets/` 目录即可自动加载（记得在课程说明文档中注明素材来源）：

- `assets/images/`：`background.png`、`bird_red.png`、`bird_yellow.png`、`bird_black.png`、`pig_normal.png`、`pig_helmet.png`、`pig_king.png`、`wood_intact.png`、`wood_damaged.png`、`ice_intact.png`、`ice_damaged.png`、`stone_intact.png`、`stone_damaged.png`
- `assets/sounds/`：`launch.wav`、`hit_wood.wav`、`hit_ice.wav`、`hit_stone.wav`、`pig_pop.wav`、`bird_skill.wav`、`explosion.wav`、`win.wav`、`lose.wav`

## 自动化测试

```bash
.venv\Scripts\python.exe -m unittest discover -s tests -v
```
