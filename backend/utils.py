"""
传送带货物分拣系统 - 工具函数

提供字体加载（带缓存）和文字渲染的通用工具，供所有需要绘制文字的模块使用。

核心函数:
    - ``get_font(size)``    : 获取指定大小的 pygame.font.Font，自动缓存避免重复加载。
    - ``render_text(...)``  : 渲染抗锯齿文字并返回 Surface，支持加粗。

字体加载策略:
    1. 优先使用 config.FONT_PATH 指定的中文字体文件。
    2. 若字体文件加载失败（损坏、权限不足等），回退到系统默认 Arial 字体。
    3. 若系统默认字体也不可用，使用 pygame 内置默认字体作为最终兜底。
"""
import pygame
from config import FONT_PATH
from logger import get_logger

logger = get_logger(__name__)

# ─── 字体对象缓存 ───
# key: int (字号), value: pygame.font.Font
_font_cache: dict[int, pygame.font.Font] = {}


def get_font(size: int) -> pygame.font.Font:
    """
    获取指定大小的字体对象（带缓存）。

    首次请求某个字号时加载字体并缓存，后续直接返回缓存对象。
    加载失败时自动降级到系统字体，并记录警告日志。

    Args:
        size: 字体大小（像素）。

    Returns:
        pygame.font.Font: 可用于 render() 的字体对象。

    Raises:
        不会抛出异常 —— 所有加载错误均在内部捕获并降级处理。
    """
    if size in _font_cache:
        return _font_cache[size]

    font = None

    # 尝试加载指定的中文字体文件
    if FONT_PATH:
        try:
            font = pygame.font.Font(FONT_PATH, size)
            logger.debug("加载字体成功: %s (size=%d)", FONT_PATH, size)
        except (FileNotFoundError, OSError, RuntimeError) as e:
            logger.warning("加载字体文件失败 [%s, size=%d]: %s，尝试回退", FONT_PATH, size, e)

    # 回退: 系统字体
    if font is None:
        try:
            font = pygame.font.SysFont("arial", size)
            logger.debug("回退到系统字体 arial (size=%d)", size)
        except Exception as e:
            logger.warning("系统字体 arial 加载失败 (size=%d): %s，使用 pygame 默认字体", size, e)

    # 最终兜底: pygame 内置默认字体
    if font is None:
        font = pygame.font.Font(None, size)
        logger.warning("使用 pygame 内置默认字体 (size=%d)", size)

    _font_cache[size] = font
    return font


def render_text(
    text: str,
    size: int,
    color: tuple[int, int, int],
    bold: bool = False,
) -> pygame.Surface:
    """
    渲染抗锯齿文字并返回 Surface。

    Args:
        text:  要渲染的文字内容。
        size:  字体大小（像素）。
        color: 文字颜色，RGB 三元组，如 (255, 255, 255)。
        bold:  是否加粗，默认 False。渲染完成后会自动恢复非加粗状态。

    Returns:
        pygame.Surface: 包含渲染后文字的 Surface，可直接 blit 到屏幕。
    """
    font = get_font(size)
    font.set_bold(bold)
    try:
        surface = font.render(text, True, color)
    except Exception as e:
        # 极端情况：渲染失败（如非法字符），返回空白 Surface 避免崩溃
        logger.error("文字渲染失败 [text=%r, size=%d]: %s", text, size, e)
        surface = pygame.Surface((1, 1), pygame.SRCALPHA)
    finally:
        font.set_bold(False)
    return surface
