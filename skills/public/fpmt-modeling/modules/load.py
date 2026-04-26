"""
FPMT 载荷模块

根据 FPMWiki/载荷.md 的定义生成正确的 *LOADS 段。

FPMT 格式规范:
- 使用 Tab 缩进
- 关键字以 * 开头
- 参数用逗号分隔

载荷定义结构:
*LOADS
    *LOAD, name=载荷名, start_step=起始步, end_step=结束步, type=载荷类型
        SET, 对象集名
        VALUE, Fx, Fy, Fz, Mx, My, Mz
        AMPLITUDE, 序列名
        COR, 坐标系名

载荷类型 (type):
- CF: 集中力与弯矩 (Concentrate Force & Moment)
- IF: 惯性力 (Inertia force)
- LF: 线荷载 (Line Force)
- SP: 面压力 (Surface Pressure)
- BF: 体荷载 (Body Force)
- G: 重力 (Gravity)

备注: SET对象组若采用组件中的对象组需要在名字前加上实例名，如"实例.对象组"
"""

from typing import Dict, List, Tuple, Any, Optional


class LoadModule:
    """载荷模块 - 生成 *LOADS 段"""
    
    # 载荷类型常量
    TYPE_CF = 'CF'  # 集中力与弯矩
    TYPE_IF = 'IF'  # 惯性力
    TYPE_LF = 'LF'  # 线荷载
    TYPE_SP = 'SP'  # 面压力
    TYPE_BF = 'BF'  # 体荷载
    TYPE_G = 'G'    # 重力
    
    def __init__(self):
        pass
    
    def parse_input(self, user_input: str, context: dict = None) -> Dict[str, Any]:
        """
        解析用户输入中的载荷信息
        
        支持格式:
        - "恒载2.0kN/m²" / "活载3.0kN/m²"
        - "集中力100kN" / "自重"
        
        返回: {载荷名: {属性字典}}
        """
        import re
        load_cases = {}
        
        # 集中力检测 (CF)
        force_patterns = [
            r'(?:集中力|力)[：: ]*([\d\.]+)(?:kN|KN|N)',
            r'([\d\.]+)(?:kN|KN|N)(?:集中力|力)',
            r'(?:施加|添加)(?:集中力|力)[：: ]*([\d\.]+)(?:kN|KN|N)',
        ]
        
        for pattern in force_patterns:
            match = re.search(pattern, user_input)
            if match:
                magnitude = float(match.group(1))
                load_name = f"CF_{len(load_cases) + 1}"
                load_cases[load_name] = {
                    'type': self.TYPE_CF,
                    'name': load_name,
                    'value': [0.0, 0.0, -magnitude, 0.0, 0.0, 0.0],  # 默认向下
                    'amplitude': 'USER_1',
                    'cor': 'Global'
                }
                break
        
        # 均布荷载检测 (SP - 面压力)
        pressure_patterns = [
            r'(?:恒载|活载|风载|雪载)[：: ]*([\d\.]+)(?:kN/m²|KN/M2|kPa|kPa)',
            r'([\d\.]+)(?:kN/m²|KN/M2|kPa|kPa)(?:恒载|活载|风载|雪载)',
            r'(?:施加|添加)(?:压力|荷载)[：: ]*([\d\.]+)(?:kN/m²|KN/M2)',
        ]
        
        for pattern in pressure_patterns:
            match = re.search(pattern, user_input)
            if match:
                magnitude = float(match.group(1))
                
                # 判断荷载类型
                load_type = self.TYPE_SP
                if '恒载' in user_input:
                    load_name = f"DL_{len(load_cases) + 1}"
                elif '活载' in user_input:
                    load_name = f"LL_{len(load_cases) + 1}"
                elif '风载' in user_input:
                    load_name = f"WL_{len(load_cases) + 1}"
                elif '雪载' in user_input:
                    load_name = f"SL_{len(load_cases) + 1}"
                else:
                    load_name = f"SP_{len(load_cases) + 1}"
                
                # 面压力: VALUE, Px, Py, Pz (压力垂直于表面，默认向下)
                load_cases[load_name] = {
                    'type': load_type,
                    'name': load_name,
                    'value': [0.0, 0.0, -magnitude, 0.0, 0.0, 0.0],
                    'amplitude': 'USER_1',
                    'cor': 'Global'
                }
                break
        
        # 自重检测 (G)
        gravity_patterns = [
            r'(?:自重|重力|gravity)',
            r'(?:考虑|施加)(?:自重|重力)',
        ]
        
        for pattern in gravity_patterns:
            if re.search(pattern, user_input, re.IGNORECASE):
                load_name = f"Gravity_{len(load_cases) + 1}"
                # 重力: VALUE, Gx, Gy, Gz (默认 Y 方向 -9.81)
                load_cases[load_name] = {
                    'type': self.TYPE_G,
                    'name': load_name,
                    'value': [0.0, -9810.0, 0.0, 0.0, 0.0, 0.0],  # mm/s²
                    'amplitude': 'INSTANT',
                    'cor': 'Global'
                }
                break
        
        return load_cases
    
    def generate_fpmt(self, params: Dict[str, Any], model_state: dict = None) -> str:
        """
        生成 *LOADS 段
        
        正确格式 (CF - 集中力):
        *LOADS
            *LOAD, name=CF_1, start_step=Step_1, end_step=NULL, type=CF
                SET, Component_1-1.MeshObjectSet1
                VALUE, 0.0, -100000.0, 0.0, 0.0, 0.0, 0.0
                AMPLITUDE, USER_1
                COR, Global
        
        正确格式 (G - 重力):
        *LOADS
            *LOAD, name=Gravity_1, start_step=Step_1, end_step=NULL, type=G
                SET, Component_1-1.MeshObjectSet1
                VALUE, 0.0, -9810.0, 0.0, 0.0, 0.0, 0.0
                AMPLITUDE, INSTANT
                COR, Global
        """
        if not params:
            return ""
        
        lines = ["*LOADS"]
        
        # 从 model_state 获取组件引用
        components = (model_state or {}).get('components', {})
        default_component = list(components.keys())[0] if components else 'Component_1'
        set_name = f"{default_component}-1.MeshObjectSet1"
        
        for load_name, load_props in params.items():
            load_type = load_props.get('type', self.TYPE_CF)
            amplitude = load_props.get('amplitude', 'USER_1')
            cor = load_props.get('cor', 'Global')
            value = load_props.get('value', [0.0, 0.0, 0.0, 0.0, 0.0, 0.0])
            
            # 使用组件实例的对象集名
            instance_set = load_props.get('set', set_name)
            
            lines.append(f"    *LOAD, name={load_name}, start_step=Step_1, end_step=NULL, type={load_type}")
            lines.append(f"        SET, {instance_set}")
            
            # VALUE 行
            value_str = ', '.join(f"{v:.6g}" for v in value)
            lines.append(f"        VALUE, {value_str}")
            
            lines.append(f"        AMPLITUDE, {amplitude}")
            lines.append(f"        COR, {cor}")
        
        return '\n'.join(lines)
    
    def validate(self, params: Dict[str, Any]) -> Tuple[bool, List[str]]:
        """验证载荷参数"""
        errors = []
        
        for load_name, load_props in params.items():
            # 检查载荷类型
            valid_types = [self.TYPE_CF, self.TYPE_IF, self.TYPE_LF, self.TYPE_SP, self.TYPE_BF, self.TYPE_G]
            if load_props.get('type') not in valid_types:
                errors.append(f"{load_name}: 无效的载荷类型 '{load_props.get('type')}'")
            
            # 检查载荷值
            value = load_props.get('value', [])
            if len(value) != 6:
                errors.append(f"{load_name}: 载荷值必须有6个分量 [Fx, Fy, Fz, Mx, My, Mz]")
        
        return len(errors) == 0, errors
    
    def get_dependency_info(self) -> dict:
        """获取模块依赖信息"""
        return {
            'module_name': 'load',
            'depends_on': ['component'],
            'provides_for': ['solve'],
            'required_params': ['load_name', 'type', 'set_name', 'value'],
            'optional_params': ['amplitude', 'cor', 'start_step', 'end_step']
        }