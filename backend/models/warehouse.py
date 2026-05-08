"""
仓库存放区实体

Warehouse 表示一个颜色专属仓库，只接收对应颜色的货物。
每个仓库维护一个存储计数器，并提供放货接口和 UI 绘制。

布局::

    [仓库主体] -- gap -- [放货按钮]
"""
import pygame
from config import (
    game_config, CARGO_COLORS, CARGO_LIGHT,
    PANEL_BG, WHITE, GRAY,
)
from utils import render_text
from logger import get_logger

logger = get_logger(__name__)

_cfg = game_config.warehouse


class Warehouse:
    """
    仓库存放区。

    所有尺寸参数从 game_config.warehouse 读取。

    Attributes:
        x (int):      仓库左上角 x 坐标。
        y (int):      仓库左上角 y 坐标。
        type (str):   接收的货物类型。
        stored (int): 已存储的货物数量。
    """

    def __init__(self, x: int, y: int, cargo_type: str):
        """
        初始化仓库。

        Args:
            x:          仓库左上角 x 坐标。
            y:          仓库左上角 y 坐标。
            cargo_type: 仓库接收的货物类型。

        Raises:
            ValueError: cargo_type 不在合法类型列表中时抛出。
        """
        if cargo_type not in game_config.cargo_types:
            logger.error("非法仓库类型: %r，合法值: %s", cargo_type, game_config.cargo_types)
            raise ValueError(f"非法仓库类型 '{cargo_type}'")

        self.x = x
        self.y = y
        self.type = cargo_type
        self.stored = 0
        self.width = _cfg.width
        self.height = _cfg.height

        logger.info(
            "%s色仓库初始化完成 (x=%d, y=%d)",
            game_config.cargo_names[cargo_type], x, y,
        )

    def deposit(self):
        """存入一件货物，存储计数 +1。"""
        self.stored += 1
        logger.info(
            "%s色仓库存入货物，当前库存: %d",
            game_config.cargo_names[self.type], self.stored,
        )

    def draw(self, surface: pygame.Surface):
        """
        绘制仓库完整 UI：仓库主体 + 放货按钮。

        Args:
            surface: 目标绘制表面。
        """
        color = CARGO_COLORS[self.type]
        light = CARGO_LIGHT[self.type]

        # ── 外框阴影 ──
        shadow = pygame.Rect(self.x + 2, self.y + 2, self.width, self.height)
        pygame.draw.rect(surface, (15, 15, 20), shadow, border_radius=8)

        # ── 仓库主体 ──
        rect = pygame.Rect(self.x, self.y, self.width, self.height)
        pygame.draw.rect(surface, (35, 35, 48), rect, border_radius=8)
        pygame.draw.rect(surface, color, rect, 2, border_radius=8)

        # ── 顶部色条 ──
        top_h = 30
        top_surf = pygame.Surface((self.width, top_h), pygame.SRCALPHA)
        pygame.draw.rect(top_surf, (*color, 200), (0, 0, self.width, top_h),
                         border_top_left_radius=8, border_top_right_radius=8)
        surface.blit(top_surf, (self.x, self.y))

        # ── 仓库名称 ──
        name = render_text(f"{game_config.cargo_names[self.type]}色仓库", 16, WHITE, bold=True)
        surface.blit(name, (self.x + self.width // 2 - name.get_width() // 2, self.y + 6))

        # ── 存储数量 ──
        count = render_text(f"{self.stored}", 30, light, bold=True)
        surface.blit(count, (self.x + self.width // 2 - count.get_width() // 2, self.y + 38))

        unit = render_text("件", 14, GRAY)
        surface.blit(unit, (self.x + self.width // 2 - unit.get_width() // 2, self.y + 74))

        # ── 放货按钮 ──
        btn_w, btn_h = _cfg.drop_btn_width, _cfg.drop_btn_height
        drop_x = self.x + self.width + _cfg.drop_btn_gap
        drop_y = self.y + (self.height - btn_h) // 2
        pygame.draw.rect(surface, PANEL_BG, (drop_x, drop_y, btn_w, btn_h), border_radius=6)
        pygame.draw.rect(surface, color, (drop_x, drop_y, btn_w, btn_h), 2, border_radius=6)
        arrow = render_text("↓放", 14, color)
        surface.blit(arrow, (drop_x + btn_w // 2 - arrow.get_width() // 2,
                             drop_y + btn_h // 2 - arrow.get_height() // 2))

    def get_drop_pos(self) -> tuple[int, int]:
        """
        获取放货按钮的左上角坐标，用于碰撞检测。

        Returns:
            (x, y) 元组。
        """
        btn_w, btn_h = _cfg.drop_btn_width, _cfg.drop_btn_height
        drop_x = self.x + self.width + _cfg.drop_btn_gap
        drop_y = self.y + (self.height - btn_h) // 2
        return (drop_x, drop_y)
