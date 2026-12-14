# 愤怒的小鸟（Angry Birds - Pygame + Pymunk v2）

《Python 程序设计》课程期末项目（选题一：Pygame 小游戏设计与实现）。

## v2 核心特性

- **精致矢量卡通画风**：纯代码绘制渐变、高光、描边与立体 3D 按钮；待机小鸟呼吸/眨眼、绿猪随机眨眼、撞击屏幕震动与碎片/爆炸粒子特效。
- **4 大主题世界 × 3 关 = 12 关**：
  1. **青草平原（1-1 ~ 1-3）**：白天草地与木质结构基础试炼
  2. **落日沙漠（2-1 ~ 2-3）**：夕阳金字塔、飘散沙尘与石木掩体
  3. **冰雪冻原（3-1 ~ 3-3）**：雪山松林、飘雪特效与冰柱高塔
  4. **夜晚猪王城堡（4-1 ~ 4-3）**：闪烁星空、火把城墙与猪王终极堡垒
- **预渲染视差背景**：静态层一次性缓存，飞行中随小鸟位置平滑视差偏移，稳定 60 FPS。
- **两级选关与完整 HUD**：主菜单 → 世界选择（缩略图 + 星数 `x/9`）→ 关卡选择；战斗界面展示剩余小鸟图标、剩余绿猪数、三星进度条及弹弓仰角/力度读数。

## 运行方式

```powershell
# 使用项目自带虚拟环境运行
cd C:\Users\Cerdric\.gemini\antigravity\scratch\angry_birds
.venv\Scripts\python.exe main.py
```

或自行安装依赖后运行：

```bash
pip install -r requirements.txt
python main.py
```

## 操作说明（鼠标 + 键盘双交互）

- **鼠标拖拽**：在弹弓位置按下左键向后拖拽瞄准，松开发射小鸟。
- **键盘微调**：方向键 `↑ / ↓` 调整仰角，`← / →` 调整拉弓力度，`Space` 发射小鸟；世界选择页支持 `← / →` 切换世界、`Enter` 进入。
- **空中技能**：飞行过程中按 `Space`（或点击左键）触发当前小鸟技能：
  - **怒红鸟**：均衡撞击
  - **疾速黄鸟**：沿飞行方向加速冲刺，对木头伤害翻倍
  - **爆破黑鸟**：立即引爆（或撞击后延时爆炸），产生范围冲击波，克制石头
- **快捷键**：`R` 快速重开当前关卡，`ESC` / `P` 暂停与静音切换。

## 测试与工程工具

```powershell
# 运行全部 7 项单元测试（存档容错、世界解锁、12 关开局稳定性、技能与视差背景性能）
.venv\Scripts\python.exe -m unittest discover -s tests -v

# 无界面批量生成菜单/世界/关卡截图（输出到 docs/screenshots/）
.venv\Scripts\python.exe tools\capture_screenshots.py

# 重新生成架构图、状态流转图与类图（输出到 docs/diagrams/）
.venv\Scripts\python.exe tools\render_diagrams.py
```
