"""
传送带货物分拣系统 - 启动入口

本模块仅负责：
1. 初始化 Pygame 引擎
2. 处理 macOS 高 DPI 支持
3. 创建 Game 实例并启动主循环
4. 全局异常兜底和资源清理

启动方式::

    cd backend
    python3 main.py

环境变量::

    LOG_LEVEL=DEBUG|INFO|WARNING|ERROR  控制日志输出级别（默认 DEBUG）
"""
import pygame
import sys
import os
import traceback

from logger import get_logger

logger = get_logger(__name__)


def _init_pygame():
    """初始化 Pygame 引擎和平台相关设置。"""
    try:
        pygame.init()
        logger.info("Pygame 初始化成功 (version=%s)", pygame.version.ver)
    except pygame.error as e:
        logger.critical("Pygame 初始化失败: %s", e)
        sys.exit(1)

    # macOS 高 DPI 支持
    os.environ['SDL_VIDEO_ALLOW_SCREENSAVER'] = '1'
    try:
        from ctypes import c_void_p, cdll
        cdll.LoadLibrary('/System/Library/Frameworks/Cocoa.framework/Cocoa')
        logger.debug("macOS Cocoa 框架加载成功，高 DPI 支持已启用")
    except (OSError, AttributeError) as e:
        logger.debug("非 macOS 环境或 Cocoa 加载失败（可忽略）: %s", e)


def main():
    """游戏启动入口。"""
    _init_pygame()

    # 延迟导入：确保 Pygame 已初始化后再加载依赖 pygame.font 的模块
    from game import Game

    game = Game()
    game.run()

    logger.info("游戏退出，清理资源")
    pygame.quit()


if __name__ == "__main__":
    try:
        main()
    except SystemExit:
        pass
    except Exception as e:
        logger.critical("致命错误: %s\n%s", e, traceback.format_exc())
        pygame.quit()
        sys.exit(1)
