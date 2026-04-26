# FPMT 建模智能体

> 基于自然语言生成完整 FPMT 结构分析模型的智能体系统
>
> 版本：v2.0 | 最后更新：2025-04-24

---

## 📋 概述

FPMT 建模智能体是一个基于 **DeerFlow 2.0** 多智能体框架的结构工程设计自动化系统。它采用 **三层架构**（LLM 理解层 + Python 执行层 + DeerFlow 编排层），将完整的结构建模流程拆分为**独立的模块化智能体**，通过**按需加载**和**增量更新**机制优化 Token 消耗，支持**多轮对话**确认设计需求。

### 核心设计理念

```
┌─────────────────────────────────────────────────────────────┐
│                    DeerFlow 编排层                            │
│  - 多智能体调度（协调器→各模块→整合器）                       │
│  - Docker 沙箱执行                                           │
│  - 项目级记忆管理                                             │
├─────────────────────────────────────────────────────────────┤
│                    LLM 理解层                                  │
│  - 意图理解（从自然语言提取结构化需求）                         │
│  - 对话管理（多轮交互、需求澄清）                               │
│  - 格式生成（根据 FPMT 规范生成正确文本）                       │
│  - 参数推理（从模糊描述推断具体参数）                           │
├─────────────────────────────────────────────────────────────┤
│                    Python 执行层                                │
│  - 几何生成（13种网壳结构的节点坐标和杆件拓扑计算）               │
│  - 数据校验（参数范围、类型检查）                               │
│  - 文件读写（FPMT 文件生成、保存）                              │
│  - 格式验证（语法检查、一致性检查）                             │
└─────────────────────────────────────────────────────────────┘
```

---

## 🎯 核心特性

### 模块化智能体架构

| 智能体 | 职责 | 依赖 | 输出 |
|--------|------|------|------|
| **协调器 (Orchestrator)** | 理解需求、调度模块、管理对话 | - | 调度指令 |
| **意图分析器 (Intent Analyzer)** | 分析用户输入、识别意图、评估信息完整性 | - | 结构化意图 |
| **对话管理器 (Dialogue Manager)** | 多轮对话、需求确认、上下文跟踪 | - | 对话响应 |
| **材料模块 (Material Module)** | 材料属性定义 | 无 | `*MATERIALS` 段 |
| **截面模块 (Section Module)** | 截面几何定义 | 材料模块 | `*SECTIONS` 段 |
| **组件模块 (Component Module)** | 构件建模（含13种几何生成器） | 截面模块 | `*COMPONENTS` 段 |
| **荷载模块 (Load Module)** | 荷载和边界条件定义 | 组件模块 | `*LOADS` + `*BOUNDARYS` 段 |
| **求解模块 (Solve Module)** | 求解设置和分析步定义 | 荷载 + 组件 | `*STEPS` 段 |
| **整合器 (Assembler)** | 合并各模块输出、语法验证 | 所有模块 | 完整 `.fpmt` 文件 |

### 智能对话

- 中文自然语言处理，支持工程术语理解
- **渐进式信息收集**：每轮只问 1-2 个问题，避免信息过载
- **智能推断**：未明确指定的参数使用工程默认值
- **上下文压缩**：只保留最近 2 轮对话 + 已确认关键信息
- **增量确认**：修改时只确认受影响的模块

### Token 优化

| 场景 | 加载内容 | Token 消耗 |
|------|---------|-----------|
| 初始对话 | 仅协调器提示词 | ~500 tokens |
| 材料模块 | 材料数据库 + 格式模板 | ~1000 tokens |
| 截面模块 | 截面数据库 + 格式模板 | ~1500 tokens |
| 组件模块 | 几何生成器 + 格式模板 | ~2000 tokens |
| 荷载模块 | 荷载类型库 + 格式模板 | ~1000 tokens |
| 求解模块 | 分析类型库 + 格式模板 | ~1000 tokens |
| **完整链路** | **按需逐个加载** | **~7000 tokens（峰值）** |

**增量更新 Token 节省：**

| 修改场景 | 全量 Token | 增量 Token | 节省 |
|---------|-----------|-----------|------|
| 修改材料 (Q345→Q235) | 7000 | 4500 | 36% |
| 修改截面 (IPE300→IPE400) | 7000 | 3500 | 50% |
| 修改荷载 (2.0→3.0 kN/m²) | 7000 | 2000 | 71% |
| 修改分析类型 (静力→模态) | 7000 | 1000 | 86% |

### 安全约束

- **沙箱环境执行**：所有文件操作在独立 sandbox 中执行
- **严格的输入验证**：参数范围检查、单位制一致性验证
- **引用完整性检查**：材料→截面→组件→荷载→求解 全链路引用验证
- **增量更新**：仅更新受影响的模块，保持未修改模块完整性
- **版本控制**：每个模块维护状态快照，支持回滚

---

## 🚀 快速开始

### 环境要求

- Python 3.11+
- DeerFlow 2.0+
- Docker（可选，用于沙箱执行）

### 安装

```bash
# 克隆项目
git clone <your-repo>
cd fpmt-modeling

# 安装依赖
pip install -r requirements.txt
```

### 基础使用

```python
from skills.public.fpmt_modeling.modules.coordinator import FPMTCoordinator

# 创建协调器实例
coordinator = FPMTCoordinator()

# 处理自然语言建模请求
result = coordinator.process_natural_language_request(
    "创建一个跨度30m的球面网壳，矢高6m，使用Q345钢材，钢管截面φ219×6"
)

print(result['fpmt_content'])  # 完整 FPMT 文件内容
print(result['validation'])    # 验证结果
```

### 多轮对话示例

```python
# 第一轮：用户提出需求
result = coordinator.process_natural_language_request("帮我建一个钢框架结构")
# 系统返回：需要补充材料、截面、荷载等信息

# 第二轮：用户补充材料
result = coordinator.process_natural_language_request("使用Q345钢材")
# 系统返回：已确认材料，还需要截面信息

# 第三轮：用户补充截面
result = coordinator.process_natural_language_request("IPE300梁截面，HEA200柱截面")
# 系统返回：已确认截面，还需要荷载信息

# 第四轮：用户补充荷载
result = coordinator.process_natural_language_request("恒载2.0kN/m²，活载3.0kN/m²")
# 系统返回：已确认荷载，还需要分析类型

# 第五轮：用户补充分析类型
result = coordinator.process_natural_language_request("静力分析")
# 系统返回：所有信息已完整，生成完整 FPMT 文件
```

### 增量修改示例

```python
# 初始建模
result = coordinator.process_natural_language_request(
    "跨度30m网壳，Q345钢材，钢管φ219×6，恒载2.0kN/m²，静力分析"
)

# 修改材料（只重新生成受影响的模块）
result = coordinator.process_natural_language_request("把材料改成Q235")
# 受影响模块: material, section, component（load 和 solve 保持不变）
# Token 消耗: ~4500（全量更新需要 ~7000）
```

---

## 🏗️ 架构详解

### 整体架构

```
用户自然语言输入
    │
    ▼
┌──────────────────────────────────────────────────────────────┐
│                    Orchestrator (协调器)                       │
│                                                              │
│  ┌──────────────────────────────────────────────────────┐    │
│  │  Intent Analyzer (意图分析器)                         │    │
│  │  - 分析用户输入 → 识别意图类型                        │    │
│  │  - 判断需要哪些模块                                   │    │
│  │  - 评估信息完整性 → 决定是否需要对话澄清               │    │
│  └──────────────────────────────────────────────────────┘    │
│                                                              │
│  ┌──────────────────────────────────────────────────────┐    │
│  │  Dialogue Manager (对话管理器)                        │    │
│  │  - 多轮对话流程控制                                   │    │
│  │  - 上下文跟踪                                         │    │
│  │  - 需求确认                                           │    │
│  └──────────────────────────────────────────────────────┘    │
│                                                              │
│  ┌──────────────────────────────────────────────────────┐    │
│  │  Dependency Resolver (依赖解析器)                     │    │
│  │  - 维护模块依赖图                                     │    │
│  │  - 决定模块调用顺序                                   │    │
│  │  - 检测变更影响范围                                   │    │
│  └──────────────────────────────────────────────────────┘    │
└──────────────────┬───────────────────────────────────────────┘
                   │
    ┌──────────────┼──────────────┬──────────────┬──────────────┐
    ▼              ▼              ▼              ▼              ▼
┌────────┐   ┌────────┐    ┌────────┐    ┌────────┐    ┌────────┐
│ Material│   │ Section│    │Component│    │  Load  │    │ Solve  │
│ Module  │   │ Module │    │ Module  │    │ Module │    │ Module │
└────┬───┘   └────┬───┘    └────┬───┘    └────┬───┘    └────┬───┘
     │            │             │             │             │
     │            │             │  ┌──────────────────────┐ │
     │            │             │  │ 13 个几何生成器       │ │
     │            │             │  │ - 肋环型球面          │ │
     │            │             │  │ - 施威德勒球面        │ │
     │            │             │  │ - 凯威特球面          │ │
     │            │             │  │ - 联方型球面          │ │
     │            │             │  │ - 短程线球面          │ │
     │            │             │  │ - 三向网格球面        │ │
     │            │             │  │ - 三向网格柱面        │ │
     │            │             │  │ - 联方型柱面          │ │
     │            │             │  │ - 双斜杆柱面          │ │
     │            │             │  │ - 单斜杆柱面          │ │
     │            │             │  │ - 弗普尔柱面          │ │
     │            │             │  │ - 正交正放自由曲面    │ │
     │            │             │  │ - 对称斜杆自由曲面    │ │
     │            │             │  └──────────────────────┘ │
     └────────────┴─────────────┴─────────────┴─────────────┘
                   │
                   ▼
┌──────────────────────────────────────────────────────────────┐
│                    Assembler (整合器)                         │
│  - 合并各模块输出的 FPMT 段                                   │
│  - 按 FPMT 规范排序（MATERIALS → SECTIONS → COMPONENTS →    │
│    ASSEMBLY → LOADS → BOUNDARYS → STEPS）                    │
│  - 语法验证                                                   │
│  - 输出完整 .fpmt 文件                                        │
└──────────────────────────────────────────────────────────────┘
                   │
                   ▼
              完整 .fpmt 文件
```

### 模块依赖关系

```
Material ──► Section ──► Component ──┬──► Load ──► Solve
                                      │
                                      └──────────► Solve
```

| 执行顺序 | 模块 | 前置条件 |
|---------|------|---------|
| 1 | Material | 无 |
| 2 | Section | Material 已完成 |
| 3 | Component | Section 已完成 |
| 4 | Load | Component 已完成 |
| 5 | Solve | Load + Component 已完成 |

### 变更影响链

| 变更模块 | 需要重新生成的模块 | 不需要重新生成的模块 |
|---------|-------------------|-------------------|
| **Material** | material, section, component, load, solve | (无) |
| **Section** | section, component, load, solve | material |
| **Component** | component, load, solve | material, section |
| **Load** | load, solve | material, section, component |
| **Solve** | solve | material, section, component, load |

---

## 📝 模块接口定义

### 通用接口

```python
class BaseModule:
    """所有模块的基类接口"""

    def parse_input(self, user_input: str, context: dict) -> dict:
        """解析用户输入，提取模块需要的参数"""
        pass

    def generate_fpmt(self, params: dict, model_state: dict) -> str:
        """生成 FPMT 段文本"""
        pass

    def validate(self, params: dict) -> tuple[bool, list[str]]:
        """验证参数合法性"""
        pass

    def get_dependency_info(self) -> dict:
        """获取模块的依赖信息"""
        pass
```

### 材料模块

```python
class MaterialModule(BaseModule):
    module_name = "material"
    dependencies = []

    def parse_input(self, user_input: str, context: dict) -> dict:
        """
        输入示例:
        - "使用Q345钢材"
        - "混凝土C30"
        - "材料用Q235"
        """

    def generate_fpmt(self, params: dict, model_state: dict) -> str:
        """
        输出格式:
        *MATERIALS
            *MATERIAL, name=Material_1
                *BEHAVIOR, type=DENS
                    7850
                *BEHAVIOR, type=LE
                    2.06e+11, 0.3
        """
```

### 截面模块

```python
class SectionModule(BaseModule):
    module_name = "section"
    dependencies = ['material']

    def parse_input(self, user_input: str, context: dict) -> dict:
        """
        输入示例:
        - "IPE300"
        - "钢管截面φ219×6"
        - "H型钢400×200×8×13"
        """

    def generate_fpmt(self, params: dict, model_state: dict) -> str:
        """
        输出格式:
        *SECTIONS
            *SECTION, family=TRUSS, name=Section_1, type=HOMOGENEOUS
                *REGION, type=AREA
                    MATERIAL, Material_1
                    SHAPE, 0.0025
        """
```

### 组件模块

```python
class ComponentModule(BaseModule):
    module_name = "component"
    dependencies = ['section']

    def parse_input(self, user_input: str, context: dict) -> dict:
        """
        输入示例:
        - "创建一根3m长的梁构件"
        - "网壳结构，跨度30m，矢高6m"
        - "柱面网壳，跨度24m，长度48m"
        """

    def generate_fpmt(self, params: dict, model_state: dict) -> str:
        """
        输出格式:
        *COMPONENTS
            *COMPONENT, name=组件1
                *PARTICLE
                    0, 0, 0, 0
                    1, 3, 0, 0
                *ELEMENT, elemtypename=TRUSS2_1
                    0, 0, 1
                *SETSECTION
                    SET, MeshObjectSet1, Section_1
                *SET, internal=0, name=MeshObjectSet1, type=MESH_ELEMENT
                    0
        """
```

### 荷载模块

```python
class LoadModule(BaseModule):
    module_name = "load"
    dependencies = ['component']

    def parse_input(self, user_input: str, context: dict) -> dict:
        """
        输入示例:
        - "恒载2.0kN/m²"
        - "施加集中力500kN在节点1"
        - "风荷载0.5kN/m²"
        """

    def generate_fpmt(self, params: dict, model_state: dict) -> str:
        """
        输出格式:
        *LOADS
            *LOAD, end_step=NULL, name=CF_1, start_step=Step_1, type=CF
                SET, 组件1-1.对象组1
                VALUE, 0, -2e+07, 0, 0, 0, 0
                AMPLITUDE, USER_1
                COR, Global

        *BOUNDARYS
            *BOUNDARY, name=BC_1
                SET, 组件1-1.对象组1
                VALUE, 0, 0, 0, 0, 0, 0
        """
```

### 求解模块

```python
class SolveModule(BaseModule):
    module_name = "solve"
    dependencies = ['load', 'component']

    def parse_input(self, user_input: str, context: dict) -> dict:
        """
        输入示例:
        - "进行静力分析"
        - "模态分析，提取前10阶模态"
        - "屈曲分析，考虑5阶屈曲模态"
        """

    def generate_fpmt(self, params: dict, model_state: dict) -> str:
        """
        输出格式:
        *STEPS
            *STEP, name=Step_initial, type=INITIAL
            *STEP, name=Step_1, type=GENERAL
                *PARAM, type=Time_Step_Control
                    TIME, 1, OFF, 0.0001
                    CHECK, ON, 100
                *PARAM, type=Output_Control
                    BYFRAME, 100
                    OUTPUT, UT, S, E
        """
```

---

## 🔄 工作流程

### 完整链路

```
用户: "帮我建一个跨度30m的网壳结构，Q345钢材，钢管截面φ219×6"

Step 1: 意图分析
  → primary_intent: "component_modeling"
  → required_modules: ["material", "section", "component", "load", "solve"]
  → confidence: 0.85

Step 2: 依赖解析
  → 执行顺序: material → section → component → load → solve

Step 3: 材料模块
  → 输入: "Q345钢材"
  → 输出: *MATERIALS 段

Step 4: 截面模块
  → 输入: "钢管截面φ219×6"
  → 输出: *SECTIONS 段

Step 5: 组件模块
  → 输入: "跨度30m网壳结构"
  → 输出: *COMPONENTS 段

Step 6: 荷载模块
  → 输入: 对话确认（恒载/活载等）
  → 输出: *LOADS + *BOUNDARYS 段

Step 7: 求解模块
  → 输入: 对话确认（分析类型）
  → 输出: *STEPS 段

Step 8: 整合器
  → 合并所有段 → 语法验证 → 输出完整 .fpmt 文件
```

### 对话流程

```
用户: "帮我建一个钢框架结构"
系统: "好的！请问使用什么钢材？(Q235/Q345/Q390)"
用户: "Q345"
系统: "梁柱用什么截面？(IPE/HEA/H型钢)"
用户: "H型钢400×200×8×13"
系统: "荷载情况如何？(恒载/活载/风载)"
用户: "恒载2.0kN/m²，活载3.0kN/m²"
系统: "分析类型？(静力/模态/屈曲)"
用户: "静力分析"
系统: "好的，正在生成模型..."
     [生成完整 .fpmt 文件]
系统: "模型已生成，请确认以下内容：
       - 材料: Q345
       - 截面: H400×200×8×13
       - 荷载: 恒2.0 + 活3.0 kN/m²
       - 分析: 静力
       是否确认？"
用户: "确认"
系统: "文件已保存: output.fpmt"
```

---

## 📁 FPMT 输出格式

生成的 FPMT 文件遵循以下规范：

```fpmt
# FPMT Model: 项目名称
# Description: 项目描述
# Generated by FPMT Modeling Assistant
# Date: 2025年04月23日

*SEQUENCES
    ...

*MATERIALS
    *MATERIAL, name=Material_1
        *BEHAVIOR, type=DENS
            7850
        *BEHAVIOR, type=LE
            2.06e+11, 0.3

*SECTIONS
    *SECTION, family=TRUSS, name=Section_1, type=HOMOGENEOUS
        *REGION, type=AREA
            MATERIAL, Material_1
            SHAPE, 0.0025

*ELEMENTS
    ...

*STEPS
    *STEP, name=Step_initial, type=INITIAL
    *STEP, name=Step_1, type=GENERAL
        *PARAM, type=Time_Step_Control
            TIME, 1, OFF, 0.0001
            CHECK, ON, 100
        *PARAM, type=Output_Control
            BYFRAME, 100
            OUTPUT, UT, S, E

*COMPONENTS
    *COMPONENT, name=组件1
        *PARTICLE
            0, 0, 0, 0
            1, 3, 0, 0
        *ELEMENT, elemtypename=TRUSS2_1
            0, 0, 1
        *SETSECTION
            SET, MeshObjectSet1, Section_1
        *SET, internal=0, name=MeshObjectSet1, type=MESH_ELEMENT
            0

*ASSEMBLY
    ...

*LOADS
    *LOAD, end_step=NULL, name=CF_1, start_step=Step_1, type=CF
        SET, 组件1-1.对象组1
        VALUE, 0, -2e+07, 0, 0, 0, 0
        AMPLITUDE, USER_1
        COR, Global

*BOUNDARYS
    *BOUNDARY, name=BC_1, ...
        SET, 组件1-1.对象组1
        VALUE, 0, 0, 0, 0, 0, 0
```

**格式规范：**
1. 使用 Tab 缩进（不是空格）
2. 关键字以 `*` 开头
3. 参数用逗号分隔
4. 关键字和参数值不区分大小写
5. 注释以 `#` 开头

---

## 🧪 测试

### 单元测试

```bash
# 运行所有测试
python -m pytest tests/

# 运行特定模块测试
python -m pytest tests/test_material.py -v
python -m pytest tests/test_section.py -v
python -m pytest tests/test_component.py -v
```

### 集成测试

```bash
# 运行完整链路测试
python -m pytest tests/test_full_pipeline.py -v

# 运行增量更新测试
python -m pytest tests/test_incremental_update.py -v

# 运行格式一致性测试
python -m pytest tests/test_format_consistency.py -v
```

---

## 📚 项目结构

```
fpmt-modeling/
├── SKILL.md                    # DeerFlow Skill 定义
├── README.md                   # 项目说明（本文件）
├── requirements.txt            # 依赖
├── modules/
│   ├── __init__.py
│   ├── base_module.py          # 基类接口
│   ├── coordinator.py          # 协调器
│   ├── intent_analyzer.py      # 意图分析器
│   ├── dialogue_manager.py     # 对话管理器
│   ├── dependency_resolver.py  # 依赖解析器
│   ├── material.py             # 材料模块
│   ├── section.py              # 截面模块
│   ├── component.py            # 组件模块（含13个几何生成器）
│   ├── load.py                 # 荷载模块
│   ├── solve.py                # 求解模块
│   ├── assembler.py            # 整合器
│   ├── module_registry.py      # 模块注册表
│   └── fpmt_validator.py       # FPMT 格式验证器
├── docs/
│   ├── FPMWiki/                # FPMT 格式文档
│   ├── 示例/                   # 真实 FPMT 示例
│   └── agent-design/           # 智能体设计文档
│       ├── ARCHITECTURE.md     # 整体架构设计
│       ├── MODULE_DEFINITIONS.md # 模块接口定义
│       ├── DEPENDENCY_GRAPH.md # 模块依赖关系图
│       ├── TOKEN_OPTIMIZATION.md # Token 优化策略
│       ├── IMPLEMENTATION_PLAN.md # 实施计划
│       └── FULL_ARCHITECTURE_REPORT.md # 完整架构分析报告
└── tests/
    ├── test_full_pipeline.py   # 端到端测试
    ├── test_format.py          # 格式测试
    └── test_incremental.py     # 增量测试
```

---

## 🤝 DeerFlow 集成

### Skill 注册

```yaml
# SKILL.md
name: fpmt-modeling
description: 基于自然语言生成完整FPMT设计建模文件的智能助手。支持材料、截面、组件、荷载、求解等模块的自动生成和交互式确认。适用于结构工程设计建模。
```

### 多智能体协作

FPMT 建模智能体可以作为 DeerFlow 的子智能体，与其他专业智能体协同工作：

- **协调器智能体**：管理整体建模流程
- **材料专家智能体**：专门处理材料选择
- **几何建模智能体**：专注于截面和构件设计
- **荷载分析智能体**：处理荷载工况
- **求解器智能体**：配置分析参数

---

## 🚨 故障排除

### 常见问题

| 问题 | 解决方案 |
|------|---------|
| 初始化失败 | 检查项目名称是否为空，确保有有效的描述 |
| 模块执行错误 | 检查网络连接，确保 DeerFlow 服务正常运行 |
| 验证错误 | 查看详细错误信息，调整相应参数 |
| 文件导出失败 | 检查输出目录权限，确保有足够的磁盘空间 |
| FPMT 格式错误 | 检查是否使用 Tab 缩进，关键字是否以 `*` 开头 |

### 调试工具

```python
# 获取详细的模型状态
status = coordinator.get_model_status()

# 获取模块信息
module_info = coordinator.get_module_info()

# 重置模型
coordinator.reset_model()
```

---

## 📞 技术支持

- [DeerFlow 官方文档](https://github.com/bytedance/deer-flow)
- [FPMT 格式规范](docs/FPMWiki/)
- [智能体设计文档](docs/agent-design/)

---

**版本**: 2.0.0
**最后更新**: 2025-04-24
**维护者**: FPMT Modeling Team
