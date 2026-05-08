"""
传送带上移动的货物实体

BeltCargo 表示一个正在传送带上从左向右移动的货物方块。
当货物到达传送带末端（target_x）时标记为 arrived，
由 ConveyorBelt 负责将其转入收集箱。

生命周期::

    ConveyorBelt.update()
        -> 创建 BeltCargo(...)
        -> 每帧调用 cargo.update() 向右移动
        -> cargo.arrived == True 时转入 collection_box
"""
import pygame
from config import game_config, CARGO_COLORS, WHITE
from logger import get_logger

logger = get_logger(__name__)

_cfg = game_config.belt


class BeltCargo:
    """
    传送带上正在移动的货物。

    Attributes:
        type (str):       货物类型，取值为 "red" / "yellow" / "blue"。
        color (tuple):    货物显示颜色，从 CARGO_COLORS 映射获取。
        x (float):        当前水平位置（像素），每帧递增 speed。
        y (int):          垂直位置（像素），由传送带高度居中计算。
        target_x (float): 传送带末端 x 坐标，到达后标记 arrived。
        speed (float):    每帧移动像素数。
        arrived (bool):   是否已到达传送带末端。
        size (int):       货物方块边长（像素）。
    """

    def __init__(self, cargo_type: str, belt_x: int, belt_y: int,
                 belt_width: int, belt_height: int):
        """
        初始化传送带货物。

        Args:
            cargo_type:  货物类型，必须是合法值。
            belt_x:      传送带左边缘 x 坐标。
            belt_y:      传送带顶部 y 坐标。
            belt_width:  传送带宽度（像素）。
            belt_height: 传送带高度（像素）。

        Raises:
            ValueError: cargo_type 不在合法类型列表中时抛出。
        """
        if cargo_type not in game_config.cargo_types:
            logger.error("非法货物类型: %r，合法值: %s", cargo_type, game_config.cargo_types)
            raise ValueError(
                f"非法货物类型 '{cargo_type}'，合法值: {game_config.cargo_types}"
            )

        self.type = cargo_type
        self.color = CARGO_COLORS[cargo_type]
        self.size = _cfg.cargo_size
        self.x = float(belt_x + 4)
        self.y = belt_y + (belt_height - self.size) // 2
        self.target_x = belt_x + belt_width - 4
        self.speed = _cfg.cargo_speed
        self.arrived = False

        logger.debug(
            "创建货物 [%s] 起点=%.0f 终点=%.0f",
            cargo_type, self.x, self.target_x,
        )

    def update(self):
        """
        每帧更新货物位置。

        向右移动 speed 像素，到达 target_x 后将 arrived 标记为 True。
        """
        if self.x < self.target_x:
            self.x += self.speed
        else:
            if not self.arrived:
                logger.debug("货物 [%s] 到达传送带末端 x=%.0f", self.type, self.x)
            self.arrived = True

    def draw(self, surface: pygame.Surface):
        """
        在指定 Surface 上绘制货物方块。

        Args:
            surface: 目标绘制表面。
        """
        rect = pygame.Rect(int(self.x), int(self.y), self.size, self.size)
        pygame.draw.rect(surface, self.color, rect, border_radius=5)
        pygame.draw.rect(surface, WHITE, rect, 2, border_radius=5)
