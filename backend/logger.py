"""
传送带货物分拣系统 - 统一日志模块

提供全局统一的日志配置，所有模块通过 get_logger(name) 获取各自的 logger 实例。
日志同时输出到控制台和文件（logs/game.log），便于开发调试和问题定位。

使用方式::

    from logger import get_logger
    logger = get_logger(__name__)
    logger.info("游戏启动")
"""
import logging
import os
import sys
from datetime import datetime

# ─── 日志目录 ───
# 日志文件存放在 backend/logs/ 目录下，自动创建
_LOG_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "logs")
os.makedirs(_LOG_DIR, exist_ok=True)

# ─── 日志文件路径 ───
_LOG_FILE = os.path.join(_LOG_DIR, "game.log")

# ─── 日志格式 ───
_LOG_FORMAT = "%(asctime)s [%(levelname)s] %(name)s - %(message)s"
_DATE_FORMAT = "%Y-%m-%d %H:%M:%S"

# ─── 全局日志级别（可通过环境变量 LOG_LEVEL 覆盖） ───
_LOG_LEVEL_NAME = os.environ.get("LOG_LEVEL", "DEBUG").upper()
_LOG_LEVEL = getattr(logging, _LOG_LEVEL_NAME, logging.DEBUG)

# ─── 根 logger 配置（只执行一次） ───
_root_configured = False


def _configure_root_logger():
    """
    配置根 logger，添加控制台和文件两个 handler。
    仅在首次调用时执行，避免重复添加 handler。
    """
    global _root_configured
    if _root_configured:
        return

    root_logger = logging.getLogger("conveyor")
    root_logger.setLevel(_LOG_LEVEL)

    formatter = logging.Formatter(_LOG_FORMAT, datefmt=_DATE_FORMAT)

    # 控制台 handler —— 输出到 stderr，不干扰 stdout
    console_handler = logging.StreamHandler(sys.stderr)
    console_handler.setLevel(_LOG_LEVEL)
    console_handler.setFormatter(formatter)
    root_logger.addHandler(console_handler)

    # 文件 handler —— 追加写入，UTF-8 编码
    try:
        file_handler = logging.FileHandler(_LOG_FILE, encoding="utf-8")
        file_handler.setLevel(logging.DEBUG)  # 文件始终记录 DEBUG 级别
        file_handler.setFormatter(formatter)
        root_logger.addHandler(file_handler)
    except (OSError, PermissionError) as e:
        # 文件 handler 创建失败时仅在控制台警告，不影响程序运行
        root_logger.warning("无法创建日志文件 %s: %s，仅使用控制台日志", _LOG_FILE, e)

    _root_configured = True


def get_logger(name: str) -> logging.Logger:
    """
    获取指定名称的 logger 实例。

    所有 logger 都是 'conveyor' 的子 logger，继承统一的格式和输出配置。

    Args:
        name: logger 名称，通常传入 __name__。

    Returns:
        logging.Logger: 配置好的 logger 实例。

    Example::

        from logger import get_logger
        logger = get_logger(__name__)
        logger.info("传送带 %d 生成货物: %s", belt_id, cargo_type)
    """
    _configure_root_logger()
    return logging.getLogger(f"conveyor.{name}")
