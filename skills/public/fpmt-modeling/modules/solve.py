"""
FPMT 求解步模块

根据 FPMWiki/求解步.md 的定义生成正确的 *STEPS 段。

FPMT 格式规范:
- 使用 Tab 缩进
- 关键字以 * 开头
- 参数用逗号分隔

求解步定义结构:
*STEPS
    *STEP, name=Step_initial, type=INITIAL
    *STEP, name=Step_1, type=GENERAL
        *PARAM, type=Time_Step_Control
            TIME, 总时长, ON/OFF, 初始时间步
            CHECK, ON/OFF, 最大迭代步
        *PARAM, type=Damping_Control
            DAMP, OFF
        *PARAM, type=Output_Control
            BYFRAME, 总帧数
            OUTPUT, 输出变量

时间步类型 (type):
- INITIAL: 初始步
- GENERAL: 常规步
- EQUILIBRIUM: 平衡态步

输出变量:
UT(位移), UR(转角), VT(速度), VR(角速度), AT(加速度), AR(角加速度)
SIP(积分点应力), EIP(积分点应变), TF(质点总力), TM(质点总矩)
EILF(单元内力-局部), EILM(单元内矩-局部), EIGF(单元内力-全局), EIGM(单元内矩-全局)
RF(反力), RM(反力矩)
"""

from typing import Dict, List, Tuple, Any, Optional


class SolveModule:
    """求解步模块 - 生成 *STEPS 段"""
    
    # 时间步类型常量
    TYPE_INITIAL = 'INITIAL'
    TYPE_GENERAL = 'GENERAL'
    TYPE_EQUILIBRIUM = 'EQUILIBRIUM'
    
    def __init__(self):
        pass
    
    def parse_input(self, user_input: str, context: dict = None) -> Dict[str, Any]:
        """
        解析用户输入中的求解设置
        
        支持格式:
        - "静力分析" / "进行静力分析"
        - "模态分析，10阶"
        - "屈曲分析，5个特征值"
        
        返回: {求解步名: {属性字典}}
        """
        import re
        steps = {}
        
        # 静力分析检测
        static_patterns = [
            r'(?:静力分析|静力|静态分析)',
            r'(?:进行|执行|做)(?:静力|静态)(?:分析)?',
        ]
        
        for pattern in static_patterns:
            if re.search(pattern, user_input):
                step_name = "Step_1"
                steps[step_name] = {
                    'name': step_name,
                    'type': self.TYPE_GENERAL,
                    'time_control': {
                        'total_time': 1.0,
                        'auto_step': False,
                        'initial_step': 0.0001,
                        'max_iterations': 100
                    },
                    'damping': {
                        'enabled': False
                    },
                    'output_control': {
                        'by_frame': True,
                        'frames': 100,
                        'variables': ['UT', 'S', 'E']
                    }
                }
                break
        
        # 模态分析检测
        modal_patterns = [
            r'(?:模态分析|模态|振型分析)',
            r'(?:进行|执行|做)(?:模态|振型)(?:分析)?',
        ]
        
        for pattern in modal_patterns:
            if re.search(pattern, user_input):
                # 提取阶数
                mode_match = re.search(r'(\d+)(?:阶|个)', user_input)
                num_modes = int(mode_match.group(1)) if mode_match else 10
                
                step_name = "Step_Modal"
                steps[step_name] = {
                    'name': step_name,
                    'type': self.TYPE_GENERAL,
                    'num_modes': num_modes,
                    'output_control': {
                        'by_frame': True,
                        'frames': num_modes,
                        'variables': 'UT'
                    }
                }
                break
        
        # 屈曲分析检测
        buckling_patterns = [
            r'(?:屈曲分析|屈曲|稳定分析)',
            r'(?:进行|执行|做)(?:屈曲|稳定)(?:分析)?',
        ]
        
        for pattern in buckling_patterns:
            if re.search(pattern, user_input):
                # 提取特征值数量
                eigen_match = re.search(r'(\d+)(?:个|阶)', user_input)
                num_eigen = int(eigen_match.group(1)) if eigen_match else 5
                
                step_name = "Step_Buckle"
                steps[step_name] = {
                    'name': step_name,
                    'type': self.TYPE_GENERAL,
                    'num_eigenvalues': num_eigen,
                    'output_control': {
                        'by_frame': True,
                        'frames': num_eigen,
                        'variables': 'UT'
                    }
                }
                break
        
        # 如果没有匹配到特定类型，创建默认静力分析步
        if not steps:
            step_name = "Step_1"
            steps[step_name] = {
                'name': step_name,
                'type': self.TYPE_GENERAL,
                'time_control': {
                    'total_time': 1.0,
                    'auto_step': False,
                    'initial_step': 0.0001,
                    'max_iterations': 100
                },
                'damping': {
                    'enabled': False
                },
                'output_control': {
                    'by_frame': True,
                    'frames': 100,
                    'variables': ['UT', 'S', 'E']
                }
            }
        
        return steps
    
    def generate_fpmt(self, params: Dict[str, Any], model_state: dict = None) -> str:
        """
        生成 *STEPS 段
        
        正确格式:
        *STEPS
            *STEP, name=Step_initial, type=INITIAL
            *STEP, name=Step_1, type=GENERAL
                *PARAM, type=Time_Step_Control
                    TIME, 1, OFF, 0.0001
                    CHECK, ON, 100
                *PARAM, type=Damping_Control
                    DAMP, OFF
                *PARAM, type=Output_Control
                    BYFRAME, 100
                    OUTPUT, UT, S, E
        """
        if not params:
            return ""
        
        lines = ["*STEPS"]
        
        # 初始步 (必须)
        lines.append(f"    *STEP, name=Step_initial, type={self.TYPE_INITIAL}")
        
        for step_name, step_props in params.items():
            step_type = step_props.get('type', self.TYPE_GENERAL)
            
            lines.append(f"    *STEP, name={step_name}, type={step_type}")
            
            # 时间步控制 (GENERAL 步)
            if step_type == self.TYPE_GENERAL:
                time_control = step_props.get('time_control', {})
                if time_control:
                    total_time = time_control.get('total_time', 1.0)
                    auto_step = 'ON' if time_control.get('auto_step', False) else 'OFF'
                    initial_step = time_control.get('initial_step', 0.0001)
                    max_iter = time_control.get('max_iterations', 100)
                    
                    lines.append(f"        *PARAM, type=Time_Step_Control")
                    lines.append(f"            TIME, {total_time:.6g}, {auto_step}, {initial_step:.6g}")
                    lines.append(f"            CHECK, ON, {max_iter}")
                
                # 阻尼控制
                damping = step_props.get('damping', {})
                damp_enabled = damping.get('enabled', False)
                lines.append(f"        *PARAM, type=Damping_Control")
                if damp_enabled:
                    d_mass = damping.get('d_mass', 0.0)
                    d_stiffness = damping.get('d_stiffness', 0.0)
                    lines.append(f"            DAMP, ON, {d_mass:.6g}, {d_stiffness:.6g}")
                else:
                    lines.append(f"            DAMP, OFF")
                
                # 输出控制
                output_control = step_props.get('output_control', {})
                if output_control:
                    variables = output_control.get('variables', ['UT', 'S', 'E'])
                    if isinstance(variables, list):
                        variables_str = ', '.join(variables)
                    else:
                        variables_str = variables
                    
                    lines.append(f"        *PARAM, type=Output_Control")
                    
                    if output_control.get('by_frame', True):
                        frames = output_control.get('frames', 100)
                        lines.append(f"            BYFRAME, {frames}")
                    else:
                        dt = output_control.get('dt', 0.01)
                        lines.append(f"            BYTIME, {dt:.6g}")
                    
                    lines.append(f"            OUTPUT, {variables_str}")
        
        return '\n'.join(lines)
    
    def validate(self, params: Dict[str, Any]) -> Tuple[bool, List[str]]:
        """验证求解步参数"""
        errors = []
        
        for step_name, step_props in params.items():
            # 检查时间步类型
            valid_types = [self.TYPE_INITIAL, self.TYPE_GENERAL, self.TYPE_EQUILIBRIUM]
            if step_props.get('type') not in valid_types:
                errors.append(f"{step_name}: 无效的时间步类型 '{step_props.get('type')}'")
            
            # 检查时间步控制参数
            time_control = step_props.get('time_control', {})
            if time_control:
                if time_control.get('total_time', 1.0) <= 0:
                    errors.append(f"{step_name}: 总时长必须为正数")
                if time_control.get('initial_step', 0.0001) <= 0:
                    errors.append(f"{step_name}: 初始时间步必须为正数")
                if time_control.get('max_iterations', 100) <= 0:
                    errors.append(f"{step_name}: 最大迭代步必须为正数")
        
        return len(errors) == 0, errors
    
    def get_dependency_info(self) -> dict:
        """获取模块依赖信息"""
        return {
            'module_name': 'solve',
            'depends_on': ['load', 'component'],
            'provides_for': [],
            'required_params': ['step_name', 'type'],
            'optional_params': ['time_control', 'damping', 'output_control']
        }