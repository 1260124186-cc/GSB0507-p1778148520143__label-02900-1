"""
传送带货物分拣系统 - 游戏核心逻辑

Game 类封装了完整的游戏生命周期：
- 游戏对象的创建和管理
- 事件处理（键盘输入、窗口缩放）
- 游戏逻辑更新（传送带、取放货）
- 渲染委托（通过 Renderer）

职责划分::

    main.py   -> 初始化 Pygame，创建 Game 实例，调用 game.run()
    Game      -> 管理游戏状态，驱动主循环，协调各子系统
    Renderer  -> 纯 UI 绘制，不持有游戏状态
    models/*  -> 各实体自身的数据和行为
"""
import pygame
import traceback
from config import game_config
from models import ConveyorBelt, Warehouse, Robot
from renderer import Renderer
from logger import get_logger

logger = get_logger(__name__)

_win = game_config.window
_belt_cfg = game_config.belt
_wh_cfg = game_config.warehouse
_robot_cfg = game_config.robot


class Game:
    """
    游戏核心类，管理完整的游戏生命周期。

    Attributes:
        screen (pygame.Surface): 主渲染表面。
        screen_w (int):          当前屏幕宽度。
        screen_h (int):          当前屏幕高度。
        belts (list[ConveyorBelt]):   传送带列表。
        warehouses (list[Warehouse]): 仓库列表。
        robots (list[Robot]):         机器人列表。
        selected_robot (int):         当前选中的机器人索引。
        renderer (Renderer):          UI 渲染器。
        running (bool):               主循环运行标志。
    """

    def __init__(self):
        """初始化游戏窗口和所有子系统。"""
        self.screen_w = _win.initial_width
        self.screen_h = _win.initial_height

        try:
            self.screen = pygame.display.set_mode(
                (self.screen_w, self.screen_h), pygame.RESIZABLE
            )
            pygame.display.set_caption(_win.title)
        except pygame.error as e:
            logger.critical("创建游戏窗口失败: %s", e)
            raise

        self.clock = pygame.time.Clock()
        self.renderer = Renderer()
        self.running = False

        # 禁止文字输入（防止 WASD 触发系统输入法）
        try:
            pygame.key.stop_text_input()
            pygame.key.set_repeat(0, 0)
        except AttributeError:
            logger.warning("当前 Pygame 版本不支持 stop_text_input，跳过")

        # 创建游戏对象
        self.belts, self.warehouses, self.robots = self._create_objects()
        self.selected_robot = 0
        self.robots[self.selected_robot].selected = True

        logger.info("Game 初始化完成 (%dx%d)", self.screen_w, self.screen_h)

    def _create_objects(self):
        """
        根据配置创建所有游戏对象。

        Returns:
            (belts, warehouses, robots) 三元组。
        """
        logger.info("创建游戏对象 (screen=%dx%d)", self.screen_w, self.screen_h)

        belts = [
            ConveyorBelt(
                _belt_cfg.start_x,
                _belt_cfg.start_y + i * _belt_cfg.spacing_y,
                i,
            )
            for i in range(_belt_cfg.count)
        ]

        warehouses = [
            Warehouse(
                self.screen_w - _wh_cfg.right_margin,
                _wh_cfg.start_y + i * _wh_cfg.spacing_y,
                ct,
            )
            for i, ct in enumerate(game_config.cargo_types)
        ]

        robots = [
            Robot(
                _robot_cfg.start_x,
                _robot_cfg.start_y + i * _robot_cfg.spacing_y,
                i,
            )
            for i in range(_robot_cfg.count)
        ]

        return belts, warehouses, robots

    # ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
    #  事件处理
    # ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

    def _handle_events(self):
        """处理所有 Pygame 事件。"""
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                logger.info("收到退出事件")
                self.running = False

            elif event.type == pygame.KEYDOWN:
                self._handle_keydown(event)

            elif event.type == pygame.VIDEORESIZE:
                self._handle_resize(event)

            elif event.type in (pygame.TEXTINPUT, pygame.TEXTEDITING):
                pass  # 屏蔽文字输入事件

    def _handle_keydown(self, event: pygame.event.Event):
        """处理按键按下事件。"""
        if event.key == pygame.K_ESCAPE:
            logger.info("ESC 键退出")
            self.running = False

        elif event.key == pygame.K_TAB:
            self._switch_robot()

        elif event.key == pygame.K_UP:
            self._handle_pickup()

        elif event.key == pygame.K_DOWN:
            self._handle_drop()

    def _handle_resize(self, event: pygame.event.Event):
        """处理窗口缩放事件。"""
        self.screen_w = max(event.w, _win.min_width)
        self.screen_h = max(event.h, _win.min_height)
        self.screen = pygame.display.set_mode(
            (self.screen_w, self.screen_h), pygame.RESIZABLE
        )
        # 更新仓库位置（仓库始终靠右）
        for i, wh in enumerate(self.warehouses):
            wh.x = self.screen_w - _wh_cfg.right_margin
            wh.y = _wh_cfg.start_y + i * _wh_cfg.spacing_y
        logger.debug("窗口缩放: %dx%d", self.screen_w, self.screen_h)

    # ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
    #  游戏逻辑
    # ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

    def _switch_robot(self):
        """切换选中的机器人。"""
        self.robots[self.selected_robot].selected = False
        self.selected_robot = (self.selected_robot + 1) % len(self.robots)
        self.robots[self.selected_robot].selected = True
        logger.debug("切换到机器人 R%d", self.selected_robot + 1)

    def _handle_pickup(self):
        """处理取货操作。"""
        robot = self.robots[self.selected_robot]
        if robot.carrying is not None:
            logger.debug("R%d 已携带货物 [%s]，无法取货", robot.robot_id + 1, robot.carrying)
            return

        robot_rect = robot.get_rect()
        btn_size = _belt_cfg.pickup_btn_size
        for belt in self.belts:
            px, py = belt.get_pickup_pos()
            pickup_rect = pygame.Rect(px, py, btn_size, btn_size)
            if robot_rect.colliderect(pickup_rect):
                cargo = belt.take_cargo()
                if cargo:
                    robot.carrying = cargo
                    logger.info(
                        "R%d 从传送带 %d 取货 [%s]",
                        robot.robot_id + 1, belt.belt_id + 1, cargo,
                    )
                break

    def _handle_drop(self):
        """处理放货操作。"""
        robot = self.robots[self.selected_robot]
        if robot.carrying is None:
            logger.debug("R%d 未携带货物，无法放货", robot.robot_id + 1)
            return

        robot_rect = robot.get_rect()
        for wh in self.warehouses:
            dx, dy = wh.get_drop_pos()
            drop_rect = pygame.Rect(dx, dy, _wh_cfg.drop_btn_width, _wh_cfg.drop_btn_height)
            if robot_rect.colliderect(drop_rect):
                if robot.carrying == wh.type:
                    wh.deposit()
                    logger.info(
                        "R%d 向 %s色仓库 放入货物 [%s]",
                        robot.robot_id + 1,
                        game_config.cargo_names.get(wh.type, "?"),
                        robot.carrying,
                    )
                    robot.carrying = None
                else:
                    logger.debug(
                        "R%d 携带 [%s] 但仓库类型为 [%s]，颜色不匹配",
                        robot.robot_id + 1, robot.carrying, wh.type,
                    )
                break

    def _handle_movement(self):
        """处理 WASD 连续移动。"""
        keys = pygame.key.get_pressed()
        dx, dy = 0, 0
        if keys[pygame.K_a]:
            dx = -1
        if keys[pygame.K_d]:
            dx = 1
        if keys[pygame.K_w]:
            dy = -1
        if keys[pygame.K_s]:
            dy = 1
        if dx != 0 or dy != 0:
            self.robots[self.selected_robot].move(
                dx, dy, self.robots, self.screen_w, self.screen_h
            )

    def _update(self):
        """更新所有游戏逻辑（每帧调用一次）。"""
        self._handle_movement()
        for belt in self.belts:
            belt.update()

    # ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
    #  主循环
    # ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

    def run(self):
        """
        启动游戏主循环。

        循环内部捕获异常，确保不会因单帧错误导致整个游戏崩溃。
        """
        logger.info("游戏主循环启动")
        self.running = True

        while self.running:
            try:
                self.clock.tick(_win.fps)
                self._handle_events()
                self._update()
                self.renderer.draw(
                    self.screen, self.screen_w, self.screen_h,
                    self.belts, self.warehouses, self.robots,
                    self.selected_robot,
                )
                pygame.display.flip()
            except Exception as e:
                logger.error("主循环异常: %s\n%s", e, traceback.format_exc())

        logger.info("游戏主循环结束")
