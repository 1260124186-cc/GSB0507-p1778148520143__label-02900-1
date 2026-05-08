"""
机器人实体

Robot 表示一个可由玩家控制的搬运机器人，能在游戏区域内
上下左右移动，拾取和放下货物。

操作流程::

    1. 玩家通过 WASD 移动选中的机器人
    2. 在取货按钮旁按 ↑ 键拾取货物
    3. 移动到对应仓库旁按 ↓ 键放下货物
"""
from typing import Optional
import pygame
from config import game_config, CARGO_COLORS, WHITE, GRAY, BLACK
from utils import render_text
from logger import get_logger

logger = get_logger(__name__)

_cfg = game_config.robot


class Robot:
    """
    搬运机器人。

    所有尺寸和速度参数从 game_config.robot 读取。

    Attributes:
        x (int):            机器人左上角 x 坐标。
        y (int):            机器人左上角 y 坐标。
        robot_id (int):     机器人编号（0-based）。
        carrying (str|None): 当前携带的货物类型。
        selected (bool):    是否被玩家选中。
    """

    def __init__(self, x: int, y: int, robot_id: int):
        """
        初始化机器人。

        Args:
            x:        初始 x 坐标。
            y:        初始 y 坐标。
            robot_id: 机器人编号。
        """
        self.x = x
        self.y = y
        self.robot_id = robot_id
        self.speed = _cfg.speed
        self.carrying: Optional[str] = None
        self.selected = False
        self.size = _cfg.size

        logger.info("机器人 R%d 初始化完成 (x=%d, y=%d)", robot_id + 1, x, y)

    def move(self, dx: int, dy: int, robots: list, screen_w: int, screen_h: int):
        """
        按方向移动机器人，自动进行边界约束和碰撞检测。

        Args:
            dx:       水平方向（-1/0/1）。
            dy:       垂直方向（-1/0/1）。
            robots:   所有机器人列表，用于碰撞检测。
            screen_w: 当前屏幕宽度。
            screen_h: 当前屏幕高度。
        """
        margin = _cfg.boundary_margin
        new_x = self.x + dx * self.speed
        new_y = self.y + dy * self.speed

        # 边界约束
        new_x = max(margin, min(screen_w - self.size - margin, new_x))
        new_y = max(margin, min(screen_h - self.size - margin, new_y))

        # 碰撞检测
        my_rect = pygame.Rect(new_x, new_y, self.size, self.size)
        for r in robots:
            if r.robot_id != self.robot_id:
                other_rect = pygame.Rect(r.x, r.y, r.size, r.size)
                if my_rect.colliderect(other_rect):
                    logger.debug(
                        "R%d 移动被阻挡（与 R%d 碰撞）",
                        self.robot_id + 1, r.robot_id + 1,
                    )
                    return

        self.x = new_x
        self.y = new_y

    def draw(self, surface: pygame.Surface):
        """
        绘制机器人完整 UI。

        Args:
            surface: 目标绘制表面。
        """
        body_color = (100, 255, 100) if self.selected else (70, 190, 70)
        rect = pygame.Rect(self.x, self.y, self.size, self.size)

        # 阴影
        pygame.draw.rect(surface, (20, 20, 25),
                         (self.x + 2, self.y + 2, self.size, self.size), border_radius=12)
        # 主体
        pygame.draw.rect(surface, body_color, rect, border_radius=12)
        # 边框
        pygame.draw.rect(surface, WHITE if self.selected else GRAY, rect, 2, border_radius=12)

        # 编号标签
        num = render_text(f"R{self.robot_id + 1}", 18, BLACK, bold=True)
        surface.blit(num, (self.x + self.size // 2 - num.get_width() // 2,
                           self.y + self.size // 2 - num.get_height() // 2))

        # 携带货物指示
        if self.carrying:
            cargo_color = CARGO_COLORS.get(self.carrying, GRAY)
            cx = self.x + self.size // 2 - 11
            cy = self.y + self.size // 2 + 2
            pygame.draw.rect(surface, cargo_color, (cx, cy, 22, 22), border_radius=4)
            pygame.draw.rect(surface, WHITE, (cx, cy, 22, 22), 2, border_radius=4)

        # 选中指示箭头
        if self.selected:
            ix = self.x + self.size // 2
            iy = self.y - 16
            pygame.draw.polygon(surface, (255, 255, 80), [
                (ix, iy + 12), (ix - 8, iy), (ix + 8, iy),
            ])

    def get_rect(self) -> pygame.Rect:
        """获取机器人的碰撞矩形。"""
        return pygame.Rect(self.x, self.y, self.size, self.size)
