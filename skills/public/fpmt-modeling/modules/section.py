"""
FPMT 截面模块

根据 FPMWiki/截面.md 的定义生成正确的 *SECTIONS 段。

FPMT 格式规范:
- 使用 Tab 缩进
- 关键字以 * 开头
- 参数用逗号分隔

截面定义结构:
*SECTIONS
    *SECTION, family=TRUSS, name=截面名, type=HOMOGENEOUS
        *REGION, type=AREA
            NU, 泊松比
            MATERIAL, 材料名
            SHAPE, 面积值

截面族 (family): TRUSS, BEAM, PLANE, MEMBRANE, SHELL, SOLID, COHESIVE
截面类型 (type): HOMOGENEOUS, COMPOSITE

区域类型 (REGION type):
- AREA: 面积截面 (桁架)
- TUBE: 管形截面
- ROUND: 圆形截面
- RECT: 矩形截面
- BOX: 箱形截面
- HSHAPE: H型截面
- TSHAPE: T型截面
- FIBER: 纤维截面
- CUSTOM: 自定义截面
- THICKNESS: 厚型截面 (膜)
- PLANEREGION: 无厚度平面截面
- SOLIDREGION: 实体截面
- COHESIVEREGION: 粘聚区截面
"""

from typing import Dict, List, Tuple, Any, Optional


class SectionModule:
    """截面模块 - 生成 *SECTIONS 段"""
    
    # 截面族
    FAMILY_TRUSS = 'TRUSS'
    FAMILY_BEAM = 'BEAM'
    FAMILY_PLANE = 'PLANE'
    FAMILY_MEMBRANE = 'MEMBRANE'
    FAMILY_SHELL = 'SHELL'
    FAMILY_SOLID = 'SOLID'
    FAMILY_COHESIVE = 'COHESIVE'
    
    # 截面类型
    TYPE_HOMOGENEOUS = 'HOMOGENEOUS'
    TYPE_COMPOSITE = 'COMPOSITE'
    
    def __init__(self):
        # 钢管截面数据库 (单位: mm)
        self.tube_db = {
            'phi219x6': {'D': 219.0, 't': 6.0},
            'phi273x8': {'D': 273.0, 't': 8.0},
            'phi325x10': {'D': 325.0, 't': 10.0},
            'phi377x12': {'D': 377.0, 't': 12.0},
            'phi426x14': {'D': 426.0, 't': 14.0},
            'phi500x16': {'D': 500.0, 't': 16.0},
        }
    
    def parse_input(self, user_input: str, context: dict = None) -> Dict[str, Any]:
        """
        解析用户输入中的截面信息
        
        支持格式:
        - "钢管φ219×6" / "φ219×6钢管"
        - "IPE300" / "HEA200"
        
        返回: {截面名: {属性字典}}
        """
        import re
        sections = {}
        
        # 钢管截面检测 (格式: φ219×6, phi219x6, D219*6等)
        tube_patterns = [
            r'[φΦ](\d+)[×xX*](\d+)(?:钢管)?',
            r'钢管[φΦ](\d+)[×xX*](\d+)',
            r'[φΦ](\d+)[×xX*](\d+)',
        ]
        
        for pattern in tube_patterns:
            match = re.search(pattern, user_input)
            if match:
                D = float(match.group(1))
                t = float(match.group(2))
                section_name = f"Tube_D{int(D)}xt{int(t)}"
                
                # 计算截面面积 (圆环面积)
                import math
                outer_r = D / 2
                inner_r = outer_r - t
                area = math.pi * (outer_r**2 - inner_r**2)
                
                sections[section_name] = {
                    'family': self.FAMILY_TRUSS,
                    'type': self.TYPE_HOMOGENEOUS,
                    'region_type': 'AREA',
                    'D': D,
                    't': t,
                    'area': area,
                    'nu': 0.3
                }
        
        # IPE型钢检测
        ipe_pattern = r'IPE(\d{3})'
        match = re.search(ipe_pattern, user_input)
        if match:
            ipe_size = match.group(1)
            section_name = f"IPE{ipe_size}"
            # 这里可以从数据库获取实际截面属性
            sections[section_name] = {
                'family': self.FAMILY_BEAM,
                'type': self.TYPE_HOMOGENEOUS,
                'region_type': 'HSHAPE',
                'name': section_name
            }
        
        # HE型钢检测
        he_pattern = r'HE([AB])(\d{3})'
        match = re.search(he_pattern, user_input)
        if match:
            he_type = match.group(1)
            he_size = match.group(2)
            section_name = f"HE{he_type}{he_size}"
            sections[section_name] = {
                'family': self.FAMILY_BEAM,
                'type': self.TYPE_HOMOGENEOUS,
                'region_type': 'HSHAPE',
                'name': section_name
            }
        
        return sections
    
    def generate_fpmt(self, params: Dict[str, Any], model_state: dict = None) -> str:
        """
        生成 *SECTIONS 段
        
        正确格式 (AREA截面):
        *SECTIONS
            *SECTION, family=TRUSS, name=Tube_D219xt6, type=HOMOGENEOUS
                *REGION, type=AREA
                    NU, 0.3
                    MATERIAL, Material_Q345
                    SHAPE, 4014.0
        
        正确格式 (TUBE截面):
        *SECTIONS
            *SECTION, family=TRUSS, name=Tube_D219xt6, type=HOMOGENEOUS
                *REGION, type=TUBE
                    NU, 0.3
                    MATERIAL, Material_Q345
                    SHAPE, 219.0, 6.0
                    INTPOINT, 16, 3
        """
        if not params:
            return ""
        
        lines = ["*SECTIONS"]
        
        # 从 model_state 获取材料引用
        materials = (model_state or {}).get('materials', {})
        default_material = list(materials.keys())[0] if materials else 'Material_Q345'
        
        for sec_name, sec_props in params.items():
            family = sec_props.get('family', self.FAMILY_TRUSS)
            sec_type = sec_props.get('type', self.TYPE_HOMOGENEOUS)
            region_type = sec_props.get('region_type', 'AREA')
            material = sec_props.get('material', default_material)
            nu = sec_props.get('nu', 0.3)
            
            lines.append(f"    *SECTION, family={family}, name={sec_name}, type={sec_type}")
            lines.append(f"        *REGION, type={region_type}")
            
            if region_type == 'AREA':
                # 面积截面 (桁架用)
                area = sec_props.get('area', 1000.0)
                lines.append(f"            NU, {nu}")
                lines.append(f"            MATERIAL, {material}")
                lines.append(f"            SHAPE, {area:.6g}")
                
            elif region_type == 'TUBE':
                # 管形截面
                D = sec_props.get('D', 219.0)
                t = sec_props.get('t', 6.0)
                lines.append(f"            NU, {nu}")
                lines.append(f"            MATERIAL, {material}")
                lines.append(f"            SHAPE, {D:.6g}, {t:.6g}")
                lines.append(f"            INTPOINT, 16, 3")
                
            elif region_type == 'HSHAPE':
                # H型截面
                lines.append(f"            NU, {nu}")
                lines.append(f"            MATERIAL, {material}")
                # 这里需要从数据库获取实际尺寸
                lines.append(f"            SHAPE, 150.0, 300.0, 8.0, 5.5")
                lines.append(f"            INTPOINT, 8, 8, 2, 2")
        
        return '\n'.join(lines)
    
    def validate(self, params: Dict[str, Any]) -> Tuple[bool, List[str]]:
        """验证截面参数"""
        errors = []
        
        for sec_name, sec_props in params.items():
            # 检查必需参数
            if 'family' not in sec_props:
                errors.append(f"{sec_name}: 缺少截面族 (family)")
            
            # 检查截面族有效性
            valid_families = [
                self.FAMILY_TRUSS, self.FAMILY_BEAM, self.FAMILY_PLANE,
                self.FAMILY_MEMBRANE, self.FAMILY_SHELL, self.FAMILY_SOLID,
                self.FAMILY_COHESIVE
            ]
            if sec_props.get('family') not in valid_families:
                errors.append(f"{sec_name}: 无效的截面族 '{sec_props.get('family')}'")
            
            # 检查面积/尺寸
            if sec_props.get('region_type') == 'AREA':
                area = sec_props.get('area', 0)
                if area <= 0:
                    errors.append(f"{sec_name}: 截面面积必须为正数")
            
            if sec_props.get('region_type') == 'TUBE':
                D = sec_props.get('D', 0)
                t = sec_props.get('t', 0)
                if D <= 0:
                    errors.append(f"{sec_name}: 外径必须为正数")
                if t <= 0:
                    errors.append(f"{sec_name}: 壁厚必须为正数")
                if t >= D / 2:
                    errors.append(f"{sec_name}: 壁厚不能大于等于半径")
        
        return len(errors) == 0, errors
    
    def get_dependency_info(self) -> dict:
        """获取模块依赖信息"""
        return {
            'module_name': 'section',
            'depends_on': ['material'],
            'provides_for': ['component'],
            'required_params': ['section_name', 'family', 'material_name'],
            'optional_params': ['region_type', 'section_type']
        }