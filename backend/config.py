"""
传送带货物分拣系统 - 全局配置

本模块提供两层配置机制：

1. **GameConfig 配置类** — 集中管理所有可调游戏参数（窗口、传送带、仓库、机器人等），
   支持从外部 ``settings.json`` 文件加载覆盖，实现"零代码调参"。
2. **颜色常量** — UI 颜色、货物颜色映射等不适合放入 JSON 的视觉常量，
   仍以模块级常量形式提供。

配置加载优先级::

    settings.json 中的值  >  GameConfig 类中的默认值

使用方式::

    from config import game_config, CARGO_COLORS, WHITE
    print(game_config.window.fps)          # 60
    print(game_config.belt.spawn_interval) # 150
"""
import json
import os
from typing import Optional
from logger import get_logger

logger = get_logger(__name__)


# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
#  配置类定义
# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

class WindowConfig:
    """窗口与渲染相关配置。"""

    def __init__(self, data: Optional[dict] = None):
        d = data or {}
        self.title: str = d.get("title", "传送带货物分拣系统")
        self.design_width: int = d.get("design_width", 1400)
        self.design_height: int = d.get("design_height", 900)
        self.initial_width: int = d.get("initial_width", 1400)
        self.initial_height: int = d.get("initial_height", 900)
        self.min_width: int = d.get("min_width", 800)
        self.min_height: int = d.get("min_height", 600)
        self.fps: int = d.get("fps", 60)


class BeltConfig:
    """传送带相关配置。"""

    def __init__(self, data: Optional[dict] = None):
        d = data or {}
        self.count: int = d.get("count", 3)
        self.width: int = d.get("width", 260)
        self.height: int = d.get("height", 50)
        self.start_x: int = d.get("start_x", 40)
        self.start_y: int = d.get("start_y", 140)
        self.spacing_y: int = d.get("spacing_y", 240)
        self.max_box: int = d.get("max_box", 10)
        self.spawn_interval: int = d.get("spawn_interval", 150)
        self.cargo_speed: float = d.get("cargo_speed", 0.8)
        self.cargo_size: int = d.get("cargo_size", 30)
        self.row_height: int = d.get("row_height", 80)
        self.element_gap: int = d.get("element_gap", 16)
        self.box_width: int = d.get("box_width", 134)
        self.box_height: int = d.get("box_height", 62)
        self.pickup_btn_size: int = d.get("pickup_btn_size", 46)


class WarehouseConfig:
    """仓库相关配置。"""

    def __init__(self, data: Optional[dict] = None):
        d = data or {}
        self.width: int = d.get("width", 130)
        self.height: int = d.get("height", 100)
        self.right_margin: int = d.get("right_margin", 220)
        self.start_y: int = d.get("start_y", 110)
        self.spacing_y: int = d.get("spacing_y", 200)
        self.drop_btn_width: int = d.get("drop_btn_width", 42)
        self.drop_btn_height: int = d.get("drop_btn_height", 42)
        self.drop_btn_gap: int = d.get("drop_btn_gap", 8)


class RobotConfig:
    """机器人相关配置。"""

    def __init__(self, data: Optional[dict] = None):
        d = data or {}
        self.count: int = d.get("count", 3)
        self.size: int = d.get("size", 48)
        self.speed: int = d.get("speed", 5)
        self.start_x: int = d.get("start_x", 640)
        self.start_y: int = d.get("start_y", 170)
        self.spacing_y: int = d.get("spacing_y", 240)
        self.boundary_margin: int = d.get("boundary_margin", 10)


class GameConfig:
    """
    游戏总配置，聚合所有子配置。

    支持从 ``settings.json`` 文件加载，未指定的字段使用默认值。

    Attributes:
        window (WindowConfig):       窗口配置。
        belt (BeltConfig):           传送带配置。
        warehouse (WarehouseConfig): 仓库配置。
        robot (RobotConfig):         机器人配置。
        cargo_types (list[str]):     合法货物类型列表。
        cargo_names (dict[str,str]): 货物类型 -> 中文名称。
    """

    def __init__(self, data: Optional[dict] = None):
        d = data or {}
        self.window = WindowConfig(d.get("window"))
        self.belt = BeltConfig(d.get("belt"))
        self.warehouse = WarehouseConfig(d.get("warehouse"))
        self.robot = RobotConfig(d.get("robot"))
        self.cargo_types: list[str] = d.get("cargo_types", ["red", "yellow", "blue"])
        self.cargo_names: dict[str, str] = d.get("cargo_names", {
            "red": "红", "yellow": "黄", "blue": "蓝",
        })

    @classmethod
    def load(cls, path: Optional[str] = None) -> "GameConfig":
        """
        从 JSON 文件加载配置。

        Args:
            path: 配置文件路径。为 None 时自动查找同目录下的 settings.json。

        Returns:
            GameConfig 实例。文件不存在或解析失败时返回全默认配置。
        """
        if path is None:
            path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "settings.json")

        if not os.path.exists(path):
            logger.warning("配置文件不存在: %s，使用默认配置", path)
            return cls()

        try:
            with open(path, "r", encoding="utf-8") as f:
                data = json.load(f)
            logger.info("配置文件加载成功: %s", path)
            return cls(data)
        except (json.JSONDecodeError, OSError) as e:
            logger.error("配置文件加载失败 [%s]: %s，使用默认配置", path, e)
            return cls()


# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
#  全局配置单例
# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
game_config = GameConfig.load()
"""全局配置实例，所有模块通过此对象读取配置参数。"""


# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
#  颜色常量（视觉层，不适合放入 JSON）
# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
WHITE        = (255, 255, 255)
BLACK        = (0,   0,   0)
GRAY         = (180, 180, 180)
DARK_GRAY    = (110, 110, 110)
BG_COLOR     = (25,  25,  35)
PANEL_BG     = (38,  38,  52)
PANEL_BORDER = (60,  60,  80)

RED    = (220, 60,  60)
YELLOW = (240, 200, 40)
BLUE   = (60,  110, 230)
GREEN  = (50,  200, 80)

LIGHT_RED    = (255, 130, 130)
LIGHT_YELLOW = (255, 240, 150)
LIGHT_BLUE   = (130, 170, 255)

CARGO_COLORS = {"red": RED, "yellow": YELLOW, "blue": BLUE}
"""货物类型 -> 主色 RGB 元组。"""

CARGO_LIGHT = {"red": LIGHT_RED, "yellow": LIGHT_YELLOW, "blue": LIGHT_BLUE}
"""货物类型 -> 高亮色 RGB 元组。"""


# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
#  中文字体路径自动检测
# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
_CANDIDATE_FONTS = [
    "/System/Library/Fonts/PingFang.ttc",
    "/System/Library/Fonts/STHeiti Light.ttc",
    "/System/Library/Fonts/Hiragino Sans GB.ttc",
    "/System/Library/Fonts/Supplemental/Songti.ttc",
]

FONT_PATH = None
for _p in _CANDIDATE_FONTS:
    if os.path.exists(_p):
        FONT_PATH = _p
        logger.info("检测到中文字体: %s", _p)
        break

if FONT_PATH is None:
    logger.warning(
        "未找到任何候选中文字体 %s，将回退到系统默认字体",
        _CANDIDATE_FONTS,
    )
