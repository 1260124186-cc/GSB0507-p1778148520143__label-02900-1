"""
传送带 + 收集箱实体

ConveyorBelt 管理一条完整的传送带流水线，包括：
- 定时随机生成货物（BeltCargo）并在传送带上移动
- 货物到达末端后自动转入收集箱（collection_box）
- 提供取货接口供机器人拾取
- 绘制传送带动画、收集箱内容、取货按钮

布局结构（从左到右）::

    [传送带主体] -- gap -- [收集箱] -- gap -- [取货按钮]
"""
import random
from typing import Optional
import pygame
from config import (
    game_config, CARGO_COLORS, PANEL_BG,
    WHITE, GRAY, GREEN,
)
from utils import render_text
from models.belt_cargo import BeltCargo
from logger import get_logger

logger = get_logger(__name__)

_cfg = game_config.belt


class ConveyorBelt:
    """
    传送带 + 收集箱。

    所有尺寸参数从 game_config.belt 读取，不再硬编码。

    Attributes:
        x (int):             传送带左上角 x 坐标。
        y (int):             传送带左上角 y 坐标。
        belt_id (int):       传送带编号（0-based）。
        collection_box (list[str]): 收集箱中已到达的货物类型列表。
        moving_cargos (list[BeltCargo]): 正在传送带上移动的货物列表。
    """

    def __init__(self, x: int, y: int, belt_id: int):
        """
        初始化传送带。

        Args:
            x:       传送带左上角 x 坐标。
            y:       传送带左上角 y 坐标。
            belt_id: 传送带编号（0, 1, 2）。
        """
        self.x = x
        self.y = y
        self.belt_id = belt_id
        self.width = _cfg.width
        self.height = _cfg.height
        self.collection_box: list[str] = []
        self.max_box = _cfg.max_box
        self.spawn_timer = 0
        self.spawn_interval = _cfg.spawn_interval
        self.belt_offset = 0
        self.moving_cargos: list[BeltCargo] = []

        logger.info("传送带 %d 初始化完成 (x=%d, y=%d)", belt_id + 1, x, y)

    def update(self):
        """
        每帧更新传送带状态：动画推进、货物生成、位置更新、收集箱转入。
        """
        self.belt_offset = (self.belt_offset + 1) % 24

        self.spawn_timer += 1
        if self.spawn_timer >= self.spawn_interval:
            self.spawn_timer = 0
            total_cargo = len(self.collection_box) + len(self.moving_cargos)
            if total_cargo < self.max_box:
                cargo_type = random.choice(game_config.cargo_types)
                try:
                    cargo = BeltCargo(cargo_type, self.x, self.y, self.width, self.height)
                    self.moving_cargos.append(cargo)
                    logger.debug(
                        "传送带 %d 生成货物 [%s]，当前总数: %d/%d",
                        self.belt_id + 1, cargo_type, total_cargo + 1, self.max_box,
                    )
                except ValueError as e:
                    logger.error("传送带 %d 生成货物失败: %s", self.belt_id + 1, e)

        for c in self.moving_cargos:
            c.update()

        arrived = [c for c in self.moving_cargos if c.arrived]
        for c in arrived:
            if len(self.collection_box) < self.max_box:
                self.collection_box.append(c.type)
                logger.debug(
                    "传送带 %d 货物 [%s] 进入收集箱 (%d/%d)",
                    self.belt_id + 1, c.type,
                    len(self.collection_box), self.max_box,
                )
            else:
                logger.warning("传送带 %d 收集箱已满，丢弃货物 [%s]", self.belt_id + 1, c.type)
            self.moving_cargos.remove(c)

    def take_cargo(self) -> Optional[str]:
        """
        从收集箱中取出最后到达的一个货物。

        收集箱视觉布局：先到达的在左上，后到达的在右下。
        按照收集箱内的顺序取货，即从右下角（最后到达的）开始取。

        Returns:
            货物类型字符串，收集箱为空时返回 None。
        """
        if self.collection_box:
            cargo_type = self.collection_box.pop()
            logger.info(
                "传送带 %d 取出货物 [%s]，剩余: %d",
                self.belt_id + 1, cargo_type, len(self.collection_box),
            )
            return cargo_type
        logger.debug("传送带 %d 收集箱为空，无法取货", self.belt_id + 1)
        return None

    def draw(self, surface: pygame.Surface):
        """
        绘制传送带完整 UI：传送带主体 + 收集箱 + 取货按钮。

        Args:
            surface: 目标绘制表面。
        """
        row_h = _cfg.row_height
        row_y = self.y
        gap = _cfg.element_gap

        # ── 传送带标签 ──
        label = render_text(f"传送带 {self.belt_id + 1}", 18, WHITE)
        surface.blit(label, (self.x, row_y - 26))

        # ── 传送带主体 ──
        belt_h = self.height
        belt_y = row_y + (row_h - belt_h) // 2
        belt_rect = pygame.Rect(self.x, belt_y, self.width, belt_h)
        pygame.draw.rect(surface, (70, 70, 80), belt_rect, border_radius=8)
        inner = pygame.Rect(self.x + 3, belt_y + 3, self.width - 6, belt_h - 6)
        pygame.draw.rect(surface, (55, 55, 65), inner, border_radius=6)

        for i in range(-1, self.width // 24 + 2):
            lx = self.x + 4 + (i * 24 + self.belt_offset) % (self.width - 8)
            if self.x + 4 <= lx <= self.x + self.width - 6:
                pygame.draw.line(surface, (90, 90, 100),
                                 (lx, belt_y + 8), (lx, belt_y + belt_h - 8), 2)

        # ── 传送带上移动的货物（裁剪到传送带区域内） ──
        surface.set_clip(belt_rect)
        for c in self.moving_cargos:
            c.y = belt_y + (belt_h - c.size) // 2
            c.draw(surface)
        surface.set_clip(None)

        # ── 收集箱 ──
        box_w, box_h = _cfg.box_width, _cfg.box_height
        box_x = self.x + self.width + gap
        box_y = row_y + (row_h - box_h) // 2

        box_label = render_text("收集箱", 14, GRAY)
        surface.blit(box_label, (box_x + box_w // 2 - box_label.get_width() // 2, box_y - 18))

        pygame.draw.rect(surface, PANEL_BG, (box_x, box_y, box_w, box_h), border_radius=6)
        pygame.draw.rect(surface, (80, 80, 100), (box_x, box_y, box_w, box_h), 1, border_radius=6)

        cell = 22
        pad_x = (box_w - 5 * cell) // 2
        pad_y = (box_h - 2 * cell) // 2
        for i, ct in enumerate(self.collection_box[:self.max_box]):
            cx = box_x + pad_x + (i % 5) * cell
            cy = box_y + pad_y + (i // 5) * cell
            pygame.draw.rect(surface, CARGO_COLORS[ct], (cx, cy, 18, 18), border_radius=3)
            pygame.draw.rect(surface, WHITE, (cx, cy, 18, 18), 1, border_radius=3)

        count_text = render_text(f"{len(self.collection_box)}/{self.max_box}", 13, GRAY)
        surface.blit(count_text, (box_x + box_w - count_text.get_width() - 4, box_y + box_h + 4))

        # ── 取货按钮 ──
        btn_size = _cfg.pickup_btn_size
        pickup_x = box_x + box_w + gap
        pickup_y = row_y + (row_h - btn_size) // 2
        pygame.draw.rect(surface, PANEL_BG, (pickup_x, pickup_y, btn_size, btn_size), border_radius=6)
        pygame.draw.rect(surface, GREEN, (pickup_x, pickup_y, btn_size, btn_size), 2, border_radius=6)
        arrow = render_text("↑取", 16, GREEN)
        surface.blit(arrow, (pickup_x + btn_size // 2 - arrow.get_width() // 2,
                             pickup_y + btn_size // 2 - arrow.get_height() // 2))

    def get_pickup_pos(self) -> tuple[int, int]:
        """
        获取取货按钮的左上角坐标，用于碰撞检测。

        Returns:
            (x, y) 元组。
        """
        gap = _cfg.element_gap
        box_w = _cfg.box_width
        btn_size = _cfg.pickup_btn_size
        row_h = _cfg.row_height
        box_x = self.x + self.width + gap
        pickup_x = box_x + box_w + gap
        pickup_y = self.y + (row_h - btn_size) // 2
        return (pickup_x, pickup_y)
