"""
models 包 - 游戏实体类统一导出

本包包含传送带货物分拣系统的所有游戏实体：

- :class:`BeltCargo`     : 传送带上移动的货物
- :class:`ConveyorBelt`  : 传送带 + 收集箱
- :class:`Warehouse`     : 仓库存放区
- :class:`Robot`         : 搬运机器人

使用方式::

    from models import ConveyorBelt, Warehouse, Robot
"""
import logging

logger = logging.getLogger("conveyor.models")

try:
    from models.belt_cargo import BeltCargo
    from models.conveyor_belt import ConveyorBelt
    from models.warehouse import Warehouse
    from models.robot import Robot
except ImportError as e:
    logger.critical("模型模块导入失败: %s", e)
    raise

__all__ = ["BeltCargo", "ConveyorBelt", "Warehouse", "Robot"]
