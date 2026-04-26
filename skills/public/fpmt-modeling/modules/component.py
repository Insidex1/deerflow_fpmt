"""
FPMT 组件模块

根据 FPMWiki/组件.md 的定义生成正确的 *COMPONENTS 段。

FPMT 格式规范:
- 使用 Tab 缩进
- 关键字以 * 开头
- 参数用逗号分隔

组件定义结构:
*COMPONENTS
    *COMPONENT, name=组件名
        *PARTICLE
            质点ID, x, y, z
        *ELEMENT, elemtypename=单元类型名
            单元ID, 质点ID1, 质点ID2, ...
        *SETSECTION
            SET, 对象集名, 截面名
        *SET, internal=0, name=对象集名, type=MESH_ELEMENT
            单元ID列表
"""

from typing import Dict, List, Tuple, Any, Optional


class ComponentModule:
    """组件模块 - 生成 *COMPONENTS 段"""
    
    def __init__(self):
        self.node_counter = 0
        self.element_counter = 0
    
    def parse_input(self, user_input: str, context: dict = None) -> Dict[str, Any]:
        """
        解析用户输入中的组件信息
        
        支持格式:
        - "创建一个桁架结构，跨度30m"
        - "网壳结构，矢高5m"
        
        返回: {组件名: {属性字典}}
        """
        import re
        components = {}
        
        # 简单桁架检测
        truss_patterns = [
            r'(?:桁架|truss)',
            r'创建一个桁架',
        ]
        
        for pattern in truss_patterns:
            if re.search(pattern, user_input, re.IGNORECASE):
                # 创建一个简单的桁架组件
                comp_name = "Truss_1"
                components[comp_name] = {
                    'name': comp_name,
                    'type': 'TRUSS',
                    'nodes': [
                        {'id': 0, 'x': 0.0, 'y': 0.0, 'z': 0.0},
                        {'id': 1, 'x': 3000.0, 'y': 0.0, 'z': 0.0},
                        {'id': 2, 'x': 6000.0, 'y': 0.0, 'z': 0.0},
                    ],
                    'elements': [
                        {'id': 0, 'type': 'TRUSS2', 'nodes': [0, 1]},
                        {'id': 1, 'type': 'TRUSS2', 'nodes': [1, 2]},
                    ],
                    'section': 'Section_1',
                    'elem_type': 'TRUSS2_1'
                }
                break
        
        # 如果没有匹配到特定类型，创建一个默认组件
        if not components:
            comp_name = "Component_1"
            components[comp_name] = {
                'name': comp_name,
                'type': 'DEFAULT',
                'nodes': [
                    {'id': 0, 'x': 0.0, 'y': 0.0, 'z': 0.0},
                    {'id': 1, 'x': 3000.0, 'y': 0.0, 'z': 0.0},
                ],
                'elements': [
                    {'id': 0, 'type': 'TRUSS2', 'nodes': [0, 1]},
                ],
                'section': 'Section_1',
                'elem_type': 'TRUSS2_1'
            }
        
        return components
    
    def generate_fpmt(self, params: Dict[str, Any], model_state: dict = None) -> str:
        """
        生成 *COMPONENTS 段
        
        正确格式:
        *COMPONENTS
            *COMPONENT, name=Component_1
                *PARTICLE
                    0, 0.0, 0.0, 0.0
                    1, 3000.0, 0.0, 0.0
                *ELEMENT, elemtypename=TRUSS2_1
                    0, 0, 1
                *SETSECTION
                    SET, Component_1.MeshObjectSet1, Section_1
                *SET, internal=0, name=Component_1.MeshObjectSet1, type=MESH_ELEMENT
                    0
        """
        if not params:
            return ""
        
        lines = ["*COMPONENTS"]
        
        # 从 model_state 获取截面引用
        sections = (model_state or {}).get('sections', {})
        default_section = list(sections.keys())[0] if sections else 'Section_1'
        
        for comp_name, comp_props in params.items():
            lines.append(f"    *COMPONENT, name={comp_name}")
            
            # 质点定义
            nodes = comp_props.get('nodes', [])
            if nodes:
                lines.append(f"        *PARTICLE")
                for node in nodes:
                    node_id = node.get('id', 0)
                    x = node.get('x', 0.0)
                    y = node.get('y', 0.0)
                    z = node.get('z', 0.0)
                    lines.append(f"            {node_id}, {x:.6g}, {y:.6g}, {z:.6g}")
            
            # 单元定义
            elements = comp_props.get('elements', [])
            if elements:
                elem_type = comp_props.get('elem_type', 'TRUSS2_1')
                lines.append(f"        *ELEMENT, elemtypename={elem_type}")
                for elem in elements:
                    elem_id = elem.get('id', 0)
                    elem_nodes = elem.get('nodes', [])
                    nodes_str = ', '.join(str(n) for n in elem_nodes)
                    lines.append(f"            {elem_id}, {nodes_str}")
            
            # 截面赋予
            section = comp_props.get('section', default_section)
            set_name = f"{comp_name}.MeshObjectSet1"
            lines.append(f"        *SETSECTION")
            lines.append(f"            SET, {set_name}, {section}")
            
            # 单元集定义
            if elements:
                elem_ids = [str(elem.get('id', i)) for i, elem in enumerate(elements)]
                lines.append(f"        *SET, internal=0, name={set_name}, type=MESH_ELEMENT")
                lines.append(f"            {', '.join(elem_ids)}")
        
        return '\n'.join(lines)
    
    def validate(self, params: Dict[str, Any]) -> Tuple[bool, List[str]]:
        """验证组件参数"""
        errors = []
        
        for comp_name, comp_props in params.items():
            # 检查质点
            nodes = comp_props.get('nodes', [])
            if not nodes:
                errors.append(f"{comp_name}: 组件必须包含至少一个质点")
            
            # 检查单元
            elements = comp_props.get('elements', [])
            if not elements:
                errors.append(f"{comp_name}: 组件必须包含至少一个单元")
            
            # 检查单元引用的质点是否存在
            node_ids = {node.get('id') for node in nodes}
            for elem in elements:
                elem_nodes = elem.get('nodes', [])
                for node_id in elem_nodes:
                    if node_id not in node_ids:
                        errors.append(
                            f"{comp_name}: 单元 {elem.get('id')} 引用了不存在的质点 {node_id}"
                        )
        
        return len(errors) == 0, errors
    
    def get_dependency_info(self) -> dict:
        """获取模块依赖信息"""
        return {
            'module_name': 'component',
            'depends_on': ['section'],
            'provides_for': ['load', 'solve'],
            'required_params': ['component_name', 'nodes', 'elements'],
            'optional_params': ['section_ref', 'elem_type']
        }