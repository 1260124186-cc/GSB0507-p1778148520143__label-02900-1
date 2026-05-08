# 传送带货物分拣系统

## How to Run

1. 创建并激活虚拟环境（推荐）：
   ```bash
   python3 -m venv .venv
   source .venv/bin/activate
   ```
2. 安装依赖：
   ```bash
   python -m pip install -U pip setuptools wheel
   python -m pip install pygame
   ```
3. 启动游戏：
   ```bash
   cd backend
   python main.py
   ```

## Apple Silicon（M1/M2/M3/M4）兼容说明

### 推荐环境

- 建议使用 Python 3.9+（推荐 3.9~3.12）
- 建议使用 `arm64` 原生 Python（不要用 Rosetta 的 x86_64 Python）

可用以下命令检查：

```bash
python -c "import platform; print(platform.machine())"
```

输出为 `arm64` 表示环境正常。

### 常见报错与处理

1. **`TypeError: unsupported operand type(s) for |`**

   - 原因：使用了 Python 3.10+ 的类型注解语法（如 `dict | None`），但当前解释器版本较低。
   - 处理：升级到 Python 3.10+，或将该写法改为 Python 3.9 兼容的 `Optional[...]`。

2. **`pygame` 安装失败 / 启动失败**

   - 先升级打包工具后重装：

   ```bash
   python -m pip install -U pip setuptools wheel
   python -m pip install --force-reinstall pygame
   ```

   - 若仍失败，可尝试社区维护分支：

   ```bash
   python -m pip install pygame-ce
   ```

### 一键安装运行（macOS）

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -U pip setuptools wheel
python -m pip install pygame
cd backend
python main.py
```

如果你有多个 Python 版本，可将命令里的 `python3` / `python` 替换为指定版本（如 `python3.9`）。


## Services

| 服务 | 目录 | 说明 |
|------|------|------|
| backend | `backend/` | Pygame 传送带货物分拣游戏主程序 |

## 测试账号

本项目为单机 Pygame 游戏，无需登录账号，直接运行即可。

## 题目内容

给我生成三个传送带上面随机生成三种不同的货物（红、黄、蓝），每个传送带前面都有一个收集箱，可以显示当前里里面的货物，现在有几个机器人运送这些货物至三个不同的地方分别存放三种货物的界面。
在这个界面中只能上下左右移动
这个是基于python中的pygame实现。

## 项目介绍

基于 Python Pygame 实现的传送带货物分拣模拟系统。

### 功能

- 3 条传送带定时随机生成红、黄、蓝三种货物到收集箱
- 收集箱实时显示当前存放的货物颜色与数量
- 3 个机器人可在界面中上下左右移动，搬运货物
- 右侧 3 个仓库分别存放对应颜色的货物

### 操作方式

| 按键 | 功能 |
|------|------|
| WASD | 移动当前机器人 |
| Tab | 切换选中的机器人 |
| ↑ 键 | 取货（在取货点旁按下） |
| ↓ 键 | 放货（在仓库放货点旁按下） |
| ESC | 退出游戏 |

### 技术栈

| 技术 | 说明 |
|------|------|
| Python 3 | 主语言 |
| Pygame | 游戏引擎，负责窗口管理、图形渲染、事件处理 |
| JSON | 外部配置文件（`settings.json`），支持零代码调参 |
| logging | Python 标准库日志模块，输出到控制台和文件 |

### 项目结构

```
label-02900/
├── README.md                  # 项目说明文档
├── .gitignore
└── backend/                   # 游戏主程序
    ├── main.py                # 启动入口（Pygame 初始化、异常兜底）
    ├── game.py                # Game 类（游戏状态管理、事件处理、主循环）
    ├── renderer.py            # Renderer 类（UI 渲染层，与逻辑解耦）
    ├── config.py              # GameConfig 配置类 + 颜色常量
    ├── settings.json          # 外部 JSON 配置文件（窗口/传送带/仓库/机器人参数）
    ├── utils.py               # 工具函数（字体缓存、文字渲染）
    ├── logger.py              # 统一日志模块（控制台 + 文件双输出）
    ├── logs/                  # 运行日志目录（自动生成）
    │   └── game.log
    └── models/                # 游戏实体模型
        ├── __init__.py        # 模型包统一导出
        ├── belt_cargo.py      # BeltCargo — 传送带上移动的货物
        ├── conveyor_belt.py   # ConveyorBelt — 传送带 + 收集箱
        ├── warehouse.py       # Warehouse — 仓库存放区
        └── robot.py           # Robot — 搬运机器人
```
