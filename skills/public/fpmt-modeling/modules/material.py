"""
FPMT 材料模块

根据 FPMWiki/材料.md 的定义生成正确的 *MATERIALS 段。

FPMT 格式规范:
- 使用 Tab 缩进
- 关键字以 * 开头
- 参数用逗号分隔

材料定义结构:
*MATERIALS
    *MATERIAL, name=材料名
        *BEHAVIOR, type=DENS
            密度值
        *BEHAVIOR, type=LE
            弹性模量, 泊松比
"""

from typing import Dict, List, Tuple, Any, Optional


class MaterialModule:
    """材料模块 - 生成 *MATERIALS 段"""
    
    def __init__(self):
        # 钢材数据库 (单位: N, mm, MPa)
        self.steel_db = {
            'Q235': {
                'E': 2.06e5,        # 弹性模量 MPa
                'nu': 0.3,           # 泊松比
                'density': 7.85e-9,  # 密度 ton/mm³ (7850 kg/m³)
                'fy': 235,           # 屈服强度 MPa
                'fu': 370            # 极限强度 MPa
            },
            'Q345': {
                'E': 2.06e5,
                'nu': 0.3,
                'density': 7.85e-9,
                'fy': 345,
                'fu': 470
            },
            'Q390': {
                'E': 2.06e5,
                'nu': 0.3,
                'density': 7.85e-9,
                'fy': 390,
                'fu': 510
            },
            'Q420': {
                'E': 2.06e5,
                'nu': 0.3,
                'density': 7.85e-9,
                'fy': 420,
                'fu': 540
            }
        }
        
        # 混凝土数据库
        self.concrete_db = {
            'C15': {
                'E': 2.2e4,
                'nu': 0.2,
                'density': 2.5e-9,  # 密度 ton/mm³ (2500 kg/m³)
                'fc': 15,           # 抗压强度 MPa
                'ft': 1.43          # 抗拉强度 MPa
            },
            'C20': {
                'E': 2.55e4,
                'nu': 0.2,
                'density': 2.5e-9,
                'fc': 20,
                'ft': 1.57
            },
            'C25': {
                'E': 2.8e4,
                'nu': 0.2,
                'density': 2.5e-9,
                'fc': 25,
                'ft': 1.78
            },
            'C30': {
                'E': 3.0e4,
                'nu': 0.2,
                'density': 2.5e-9,
                'fc': 30,
                'ft': 2.01
            },
            'C35': {
                'E': 3.15e4,
                'nu': 0.2,
                'density': 2.5e-9,
                'fc': 35,
                'ft': 2.10
            },
            'C40': {
                'E': 3.25e4,
                'nu': 0.2,
                'density': 2.5e-9,
                'fc': 40,
                'ft': 2.31
            },
            'C45': {
                'E': 3.35e4,
                'nu': 0.2,
                'density': 2.5e-9,
                'fc': 45,
                'ft': 2.40
            },
            'C50': {
                'E': 3.45e4,
                'nu': 0.2,
                'density': 2.5e-9,
                'fc': 50,
                'ft': 2.64
            }
        }
    
    def parse_input(self, user_input: str, context: dict = None) -> Dict[str, Any]:
        """
        解析用户输入中的材料信息
        
        支持格式:
        - "Q345钢材" / "使用Q345"
        - "C30混凝土" / "使用C30"
        
        返回: {材料名: {属性字典}}
        """
        import re
        materials = {}
        
        # 钢材检测
        for grade in ['Q235', 'Q345', 'Q390', 'Q420']:
            if grade in user_input:
                materials[f"Material_{grade}"] = self.steel_db[grade].copy()
        
        # 混凝土检测
        for grade in ['C15', 'C20', 'C25', 'C30', 'C35', 'C40', 'C45', 'C50']:
            if grade in user_input:
                materials[f"Material_{grade}"] = self.concrete_db[grade].copy()
        
        return materials
    
    def generate_fpmt(self, params: Dict[str, Any], model_state: dict = None) -> str:
        """
        生成 *MATERIALS 段
        
        正确格式:
        *MATERIALS
            *MATERIAL, name=Material_Q345
                *BEHAVIOR, type=DENS
                    7.85e-09
                *BEHAVIOR, type=LE
                    206000.0, 0.3
        """
        if not params:
            return ""
        
        lines = ["*MATERIALS"]
        
        for mat_name, mat_props in params.items():
            lines.append(f"    *MATERIAL, name={mat_name}")
            
            # 密度 (必须)
            density = mat_props.get('density', 7.85e-9)
            lines.append(f"        *BEHAVIOR, type=DENS")
            lines.append(f"            {density:.6g}")
            
            # 线弹性参数 (必须)
            E = mat_props.get('E', 2.06e5)
            nu = mat_props.get('nu', 0.3)
            lines.append(f"        *BEHAVIOR, type=LE")
            lines.append(f"            {E:.6g}, {nu}")
        
        return '\n'.join(lines)
    
    def validate(self, params: Dict[str, Any]) -> Tuple[bool, List[str]]:
        """验证材料参数"""
        errors = []
        
        for mat_name, mat_props in params.items():
            if 'E' in mat_props:
                if mat_props['E'] <= 0:
                    errors.append(f"{mat_name}: 弹性模量必须为正数")
            
            if 'density' in mat_props:
                if mat_props['density'] <= 0:
                    errors.append(f"{mat_name}: 密度必须为正数")
            
            if 'nu' in mat_props:
                if mat_props['nu'] < 0 or mat_props['nu'] >= 0.5:
                    errors.append(f"{mat_name}: 泊松比应在 [0, 0.5) 范围内")
        
        return len(errors) == 0, errors
    
    def get_dependency_info(self) -> dict:
        """获取模块依赖信息"""
        return {
            'module_name': 'material',
            'depends_on': [],
            'provides_for': ['section', 'component'],
            'required_params': ['material_name'],
            'optional_params': ['material_behavior']
        }