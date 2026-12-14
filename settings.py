"""Global configuration constants for Angry Birds (Pygame + Pymunk)."""

from pathlib import Path

# Paths
BASE_DIR = Path(__file__).resolve().parent
ASSETS_DIR = BASE_DIR / "assets"
IMAGES_DIR = ASSETS_DIR / "images"
SOUNDS_DIR = ASSETS_DIR / "sounds"
SAVE_FILE_PATH = BASE_DIR / "save_data.json"

# Display & Timing
TITLE = "愤怒的小鸟 - Python 物理版"
SCREEN_WIDTH = 1280
SCREEN_HEIGHT = 720
FPS = 60
GROUND_Y = 620

# Physics (Y-down coordinate system matching Pygame)
GRAVITY = (0.0, 900.0)
SPACE_DAMPING = 0.995
PHYSICS_SUBSTEPS = 2

# Slingshot & Aiming
SLING_POS = (230, 500)
SLING_MAX_PULL = 115.0
LAUNCH_SPEED_SCALE = 8.4  # velocity = pull_vector * LAUNCH_SPEED_SCALE
KEYBOARD_ANGLE_STEP = 2.0
KEYBOARD_POWER_STEP = 5.0

# Turn Settlement
SETTLE_SPEED_THRESHOLD = 18.0
SETTLE_WAIT_SECONDS = 1.2
MAX_FLIGHT_SECONDS = 5.5
OUT_OF_BOUNDS_MARGIN = 120

# Collision Types
COLLISION_GROUND = 1
COLLISION_BIRD = 2
COLLISION_BLOCK = 3
COLLISION_PIG = 4

# Collision Damage Tuning (using sqrt of lost kinetic energy arbiter.total_ke)
MIN_DAMAGE_IMPULSE = 130.0
IMPULSE_TO_DAMAGE = 0.16

# Colors
SKY_TOP = (118, 198, 245)
SKY_BOTTOM = (205, 236, 252)
GROUND_GRASS = (92, 179, 66)
GROUND_GRASS_DARK = (70, 146, 48)
GROUND_SOIL = (122, 82, 48)
WHITE = (255, 255, 255)
BLACK = (24, 24, 28)
CREAM = (252, 247, 232)
UI_PANEL_BG = (38, 46, 61)
UI_BUTTON_BG = (236, 152, 44)
UI_BUTTON_HOVER = (248, 176, 72)
UI_GREEN = (76, 175, 80)
UI_GREEN_HOVER = (102, 196, 106)
UI_RED = (214, 69, 65)
UI_GOLD = (255, 206, 54)
SLING_WOOD = (126, 74, 38)
SLING_BAND = (58, 34, 20)

# Bird Specifications
BIRD_SPECS = {
    "red": {
        "name": "怒红鸟",
        "radius": 20,
        "mass": 4.2,
        "elasticity": 0.45,
        "friction": 0.7,
        "skill_desc": "均衡冲击，适合撞击基础结构",
        "color": (218, 46, 46),
    },
    "yellow": {
        "name": "疾速黄鸟",
        "radius": 20,
        "mass": 3.8,
        "elasticity": 0.4,
        "friction": 0.65,
        "boost_multiplier": 2.1,
        "wood_damage_mult": 2.0,
        "skill_desc": "飞行中按 Space 极速冲刺，克制木头",
        "color": (245, 202, 42),
    },
    "black": {
        "name": "爆破黑鸟",
        "radius": 24,
        "mass": 6.2,
        "elasticity": 0.3,
        "friction": 0.85,
        "explosion_radius": 185.0,
        "explosion_impulse": 1250.0,
        "explosion_damage": 175.0,
        "fuse_seconds": 1.4,
        "stone_damage_mult": 1.6,
        "skill_desc": "按 Space 立即引爆或撞击后延时爆炸，克制石头",
        "color": (42, 44, 52),
    },
}

# Material Specifications
MATERIAL_SPECS = {
    "wood": {
        "hp": 95.0,
        "density": 0.0012,
        "elasticity": 0.22,
        "friction": 0.85,
        "score": 500,
        "color": (184, 121, 56),
        "border": (122, 76, 30),
    },
    "ice": {
        "hp": 55.0,
        "density": 0.0008,
        "elasticity": 0.18,
        "friction": 0.45,
        "score": 400,
        "color": (150, 218, 248),
        "border": (96, 174, 214),
    },
    "stone": {
        "hp": 195.0,
        "density": 0.0022,
        "elasticity": 0.12,
        "friction": 0.95,
        "score": 800,
        "color": (138, 144, 152),
        "border": (86, 90, 98),
    },
}

# Pig Specifications
PIG_SPECS = {
    "normal": {
        "radius": 21,
        "hp": 52.0,
        "mass": 2.4,
        "elasticity": 0.35,
        "friction": 0.7,
        "score": 5000,
    },
    "helmet": {
        "radius": 25,
        "hp": 115.0,
        "mass": 3.4,
        "elasticity": 0.3,
        "friction": 0.75,
        "score": 7000,
    },
    "king": {
        "radius": 31,
        "hp": 175.0,
        "mass": 4.6,
        "elasticity": 0.3,
        "friction": 0.8,
        "score": 10000,
    },
}

UNUSED_BIRD_BONUS = 10000
