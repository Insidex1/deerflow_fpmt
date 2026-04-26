"""
FPMT 建模智能体 - 模块包

模块化架构，每个模块负责 FPMT 建模的一个独立环节。
核心交互逻辑由 coordinator.py 统一管理。
"""

# 核心协调器（主入口）
from .coordinator import FPMTCoordinator

# FPMT 格式生成模块
from .material import MaterialModule
from .section import SectionModule
from .component import ComponentModule
from .load import LoadModule
from .solve import SolveModule

# 整合器
from .assembler import Assembler

__all__ = [
    # 核心协调器
    'FPMTCoordinator',
    # 格式生成模块
    'MaterialModule',
    'SectionModule',
    'ComponentModule',
    'LoadModule',
    'SolveModule',
    # 整合器
    'Assembler',
]