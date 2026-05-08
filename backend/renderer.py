"""
传送带货物分拣系统 - UI 渲染层

Renderer 类负责所有与屏幕绘制相关的逻辑，包括：
- 标题栏、区域标签
- 游戏对象（传送带、仓库、机器人）的绘制委托
- 操作提示框
- 状态栏和统计信息

将渲染逻辑与游戏状态管理彻底分离，Game 类只需调用
``renderer.draw(...)`` 即可完成一帧的绘制。
"""
import pygame
from config import (
    game_config, BG_COLOR, PANEL_BG, PANEL_BORDER, WHITE, GRAY,
)
from utils import render_text
from logger import get_logger

logger = get_logger(__name__)


class Renderer:
    """
    游戏 UI 渲染器。

    职责单一：接收游戏状态数据，绘制到屏幕上。
    不持有任何游戏逻辑状态，不修改任何游戏对象。

    Attributes:
        tips (list[str]): 操作提示文字列表。
    """

    def __init__(self):
        self.tips = [
            "WASD: 移动机器人",
            "Tab: 切换机器人",
            "↑键: 取货",
            "↓键: 放货",
        ]

    def draw(
        self,
        screen: pygame.Surface,
        screen_w: int,
        screen_h: int,
        belts: list,
        warehouses: list,
        robots: list,
        selected_robot: int,
    ):
        """
        绘制完整的一帧游戏画面。

        Args:
            screen:         主渲染表面。
            screen_w:       当前屏幕宽度。
            screen_h:       当前屏幕高度。
            belts:          传送带列表。
            warehouses:     仓库列表。
            robots:         机器人列表。
            selected_robot: 当前选中的机器人索引。
        """
        screen.fill(BG_COLOR)

        self._draw_header(screen, screen_w)
        self._draw_game_objects(screen, belts, warehouses, robots)
        self._draw_tips(screen, screen_h)
        self._draw_status_bar(screen, screen_w, screen_h, robots, selected_robot)
        self._draw_statistics(screen, screen_w, screen_h, warehouses)

    def _draw_header(self, screen: pygame.Surface, screen_w: int):
        """绘制标题栏和区域标签。"""
        title = render_text(game_config.window.title, 34, WHITE, bold=True)
        screen.blit(title, (screen_w // 2 - title.get_width() // 2, 14))
        pygame.draw.line(screen, PANEL_BORDER, (0, 58), (screen_w, 58), 2)

        lbl1 = render_text("[ 传送带区域 ]", 20, GRAY)
        screen.blit(lbl1, (40, 72))
        lbl2 = render_text("[ 仓库区域 ]", 20, GRAY)
        screen.blit(lbl2, (screen_w - game_config.warehouse.right_margin, 66))

    def _draw_game_objects(self, screen: pygame.Surface, belts, warehouses, robots):
        """委托各游戏对象绘制自身。"""
        for belt in belts:
            belt.draw(screen)
        for wh in warehouses:
            wh.draw(screen)
        for robot in robots:
            robot.draw(screen)

    def _draw_tips(self, screen: pygame.Surface, screen_h: int):
        """绘制操作提示框（左下角）。"""
        tip_x, tip_y = 20, screen_h - 110
        tip_w, tip_h = 260, 100
        pygame.draw.rect(screen, PANEL_BG, (tip_x, tip_y, tip_w, tip_h), border_radius=8)
        pygame.draw.rect(screen, PANEL_BORDER, (tip_x, tip_y, tip_w, tip_h), 1, border_radius=8)
        for i, tip in enumerate(self.tips):
            t = render_text(tip, 16, GRAY)
            screen.blit(t, (tip_x + 14, tip_y + 10 + i * 22))

    def _draw_status_bar(
        self, screen: pygame.Surface, screen_w: int, screen_h: int,
        robots: list, selected_robot: int,
    ):
        """绘制所有机器人状态（底部居中），高亮当前操控的机器人。"""
        parts = []
        for r in robots:
            rid = f"R{r.robot_id + 1}"
            if r.carrying:
                cargo_name = game_config.cargo_names.get(r.carrying, "?")
                state = f"携带{cargo_name}色"
            else:
                state = "空闲"

            if r.robot_id == selected_robot:
                parts.append(f"[操控] {rid}: {state}")
            else:
                parts.append(f"{rid}: {state}")

        status_text = "  |  ".join(parts)
        status = render_text(status_text, 20, (200, 255, 200))
        screen.blit(status, (screen_w // 2 - status.get_width() // 2, screen_h - 42))

    def _draw_statistics(
        self, screen: pygame.Surface, screen_w: int, screen_h: int,
        warehouses: list,
    ):
        """绘制分拣统计（右下角）。"""
        total = sum(wh.stored for wh in warehouses)
        stat = render_text(f"已分拣总数: {total}", 18, WHITE)
        screen.blit(stat, (screen_w - game_config.warehouse.right_margin, screen_h - 30))
