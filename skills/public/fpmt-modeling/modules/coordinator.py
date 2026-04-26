"""
FPMT 建模智能体 - 协调器 (Coordinator)

核心交互逻辑，实现从自然语言输入到 FPMT 文件生成的完整路径。

交互哲学:
1. 能推断的不问 — 根据工程常识自动填充默认值
2. 用户说"你自己决定"就不要再问 — 直接用最佳实践生成
3. 随时可以改，改了要联动 — 任意时刻修改，自动处理依赖传播

交互流程:
  意图识别 → 参数提取 → 参数面板展示 → 用户确认/修改 → 模块化生成 → 预览 → 导出

参数来源追踪:
  每个参数标记来源: user(用户指定) | inferred(智能推断) | default(默认值) | calculated(计算值)
"""

import re
import json
from typing import Dict, List, Any, Tuple, Optional
from datetime import datetime


# ============================================================
# 参数推断规则库
# ============================================================

INFERENCE_RULES = {
    # 材料推断
    'material': {
        '钢结构':   {'grade': 'Q345', 'E': 206000, 'nu': 0.3, 'density': 7.85e-9},
        '钢':       {'grade': 'Q345', 'E': 206000, 'nu': 0.3, 'density': 7.85e-9},
        '混凝土结构': {'grade': 'C30', 'E': 30000, 'nu': 0.2, 'density': 2.5e-9},
        '混凝土':    {'grade': 'C30', 'E': 30000, 'nu': 0.2, 'density': 2.5e-9},
        '钢混':      {'grade': 'Q345+C30', 'E': 206000, 'nu': 0.3, 'density': 7.85e-9},
    },
    # 截面推断
    'section': {
        '网壳+钢':   {'type': '钢管', 'family': 'TRUSS', 'region_type': 'AREA'},
        '桁架+钢':   {'type': '钢管', 'family': 'TRUSS', 'region_type': 'AREA'},
        '框架+钢+梁': {'type': 'IPE', 'family': 'BEAM', 'default': 'IPE300'},
        '框架+钢+柱': {'type': 'HEB', 'family': 'BEAM', 'default': 'HEB300'},
    },
    # 荷载推断 (kN/m²)
    'load': {
        '办公楼': {'dead': 2.0, 'live': 2.0, 'roof': 0.5},
        '厂房':   {'dead': 2.5, 'live': 5.0, 'roof': 0.5},
        '住宅':   {'dead': 2.0, 'live': 2.0, 'roof': 0.5},
        '商场':   {'dead': 2.5, 'live': 3.5, 'roof': 0.5},
        '屋面':   {'live': 0.5},
    },
    # 分析类型推断
    'analysis': {
        'default':    ['static'],
        '网壳':       ['static', 'modal'],
        '框架':       ['static', 'modal'],
        '高层':       ['static', 'modal', 'wind'],
        '大跨':       ['static', 'modal'],
    },
    # 边界条件推断
    'boundary': {
        '网壳':  {'type': 'fixed', 'name': '网壳支座'},
        '框架':  {'type': 'fixed', 'name': '柱底固接'},
        '桁架':  {'type': 'pinned', 'name': '桁架支座'},
    },
}

# 用户说"你自己决定"的触发关键词
DECISION_KEYWORDS = [
    '你自己决定', '你看着办', '你决定', '都行', '随便',
    '默认', '用默认值', '你定', '你说了算', '听你的',
    'whatever', 'up to you', 'you decide', 'default',
    '可以', '没问题', '就这样', '都ok',
]

# 变更传播规则
PROPAGATION_RULES = {
    'material': {
        'direct': ['material'],
        'cascade': ['section.strength', 'component.material_ref'],
        'rebuild': ['section', 'component', 'assembly'],
    },
    'section': {
        'direct': ['section'],
        'cascade': ['component.section_ref'],
        'rebuild': ['component', 'assembly'],
    },
    'geometry': {
        'direct': ['component.nodes', 'component.elements'],
        'cascade': ['section.sizing', 'load.distribution'],
        'rebuild': ['component', 'assembly', 'load'],
    },
    'load': {
        'direct': ['load'],
        'cascade': ['solve.load_cases'],
        'rebuild': ['load', 'solve'],
    },
    'boundary': {
        'direct': ['boundary'],
        'cascade': ['solve.boundary_refs'],
        'rebuild': ['boundary', 'solve'],
    },
    'analysis': {
        'direct': ['solve'],
        'cascade': [],
        'rebuild': ['solve'],
    },
}


class FPMTCoordinator:
    """
    FPMT 建模协调器
    
    负责管理整个建模流程:
    - 会话状态管理
    - 意图识别与参数提取
    - 参数推断与默认值填充
    - 模块化生成与联动更新
    - 变更传播与增量修改
    """

    def __init__(self):
        # 会话状态
        self.state = self._create_initial_state()
        
        # 执行历史（用于撤销）
        self.history: List[Dict] = []
        self.history_limit = 50

    @staticmethod
    def _create_initial_state() -> Dict[str, Any]:
        """创建初始会话状态"""
        return {
            # 项目信息
            'project_name': '',
            'description': '',
            'created_at': '',
            'last_modified': '',
            
            # 交互模式
            'mode': 'idle',  # idle | collecting | generating | previewing | modifying
            'user_decided_mode': False,  # 用户是否说了"你自己决定"
            
            # 模块数据（结构化数据 + FPMT 文本 + 来源追踪 + 状态）
            'modules': {
                'material':  FPMTCoordinator._create_module_state(),
                'section':   FPMTCoordinator._create_module_state(),
                'component': FPMTCoordinator._create_module_state(),
                'boundary':  FPMTCoordinator._create_module_state(),
                'load':      FPMTCoordinator._create_module_state(),
                'solve':     FPMTCoordinator._create_module_state(),
            },
            
            # 参数面板
            'param_panel': {
                'confirmed': {},    # 用户确认的参数
                'inferred': {},     # 智能推断的参数
                'defaults': {},     # 使用的默认值
                'pending': [],      # 待确认的关键问题
            },
            
            # 对话上下文
            'dialogue': {
                'phase': 'idle',  # idle | param_collection | generation | preview | modification
                'history': [],    # 对话历史（压缩存储）
                'last_questions': [],
                'user_preferences': {},
            },
            
            # FPMT 输出
            'fpmt_content': '',
            'fpmt_file_path': '',
            'validation': {
                'is_valid': False,
                'errors': [],
                'warnings': [],
            },
            
            # 变更日志
            'change_log': [],
        }

    @staticmethod
    def _create_module_state() -> Dict[str, Any]:
        """创建模块初始状态"""
        return {
            'status': 'empty',     # empty | draft | confirmed | locked
            'data': {},            # 结构化数据
            'fpmt': '',            # 生成的 FPMT 文本
            'source': {},          # 参数来源追踪 {param_name: user|inferred|default|calculated}
            'version': 0,
            'confirmed_at': None,
            'last_modified': None,
        }

    # ================================================================
    # 主入口：处理用户输入
    # ================================================================

    def process_input(self, user_input: str) -> Dict[str, Any]:
        """
        主入口：处理用户输入
        
        根据当前会话状态，自动判断用户意图并路由到对应的处理逻辑:
        - 新建模型请求 → 参数收集 → 生成
        - 增量修改请求 → 变更分析 → 联动更新
        - 查看/导出请求 → 状态展示/文件导出
        - "你自己决定" → 直接生成
        """
        if not user_input or not user_input.strip():
            return self._error_response('输入不能为空')
        
        user_input = user_input.strip()
        mode = self.state['mode']
        
        # --- 特殊命令处理 ---
        cmd_result = self._handle_commands(user_input)
        if cmd_result:
            return cmd_result
        
        # --- "你自己决定"模式检测 ---
        if self._is_user_deciding(user_input):
            return self._handle_user_decides()
        
        # --- 根据当前模式路由 ---
        if mode in ('idle', 'collecting'):
            return self._handle_new_request(user_input)
        elif mode == 'previewing':
            return self._handle_preview_modification(user_input)
        elif mode == 'modifying':
            return self._handle_modification(user_input)
        elif mode == 'generating':
            # 生成过程中收到输入，可能是中途修改
            return self._handle_mid_generation_change(user_input)
        else:
            return self._handle_new_request(user_input)

    # ================================================================
    # 新建模型流程
    # ================================================================

    def _handle_new_request(self, user_input: str) -> Dict[str, Any]:
        """处理新建模型请求"""
        self.state['mode'] = 'collecting'
        
        # Step 1: 意图识别 + 参数提取
        extracted = self._extract_params(user_input)
        
        # Step 2: 参数推断（填充缺失参数）
        inferred = self._infer_params(extracted, user_input)
        
        # Step 3: 更新参数面板
        self._update_param_panel(extracted, inferred)
        
        # Step 4: 判断信息完整度
        completeness = self._assess_completeness()
        
        if completeness >= 0.8:
            # 信息足够，直接生成
            return self._generate_directly()
        else:
            # 展示参数面板，让用户确认/修改
            return self._show_param_panel(completeness)

    def _extract_params(self, user_input: str) -> Dict[str, Any]:
        """
        从用户输入中提取参数
        
        提取内容包括:
        - 结构类型（网壳/框架/桁架等）
        - 材料（Q345/C30等）
        - 截面（φ219×6/IPE300等）
        - 几何尺寸（跨度/层高等）
        - 荷载信息
        - 分析类型
        """
        params = {
            'structure_type': None,
            'material': {},
            'section': {},
            'geometry': {},
            'load': {},
            'boundary': {},
            'analysis': [],
            'project_name': '',
        }
        
        # 结构类型识别
        structure_patterns = {
            '网壳': r'(?:网壳|shell|dome)',
            '框架': r'(?:框架|frame|门式|刚架)',
            '桁架': r'(?:桁架|truss)',
            '网架': r'(?:网架|space.?frame)',
            '悬索': r'(?:悬索|cable)',
            '膜结构': r'(?:膜|membrane)',
        }
        for stype, pattern in structure_patterns.items():
            if re.search(pattern, user_input, re.IGNORECASE):
                params['structure_type'] = stype
                break
        
        # 材料识别
        material_patterns = [
            (r'Q235', 'Q235'),
            (r'Q345', 'Q345'),
            (r'Q390', 'Q390'),
            (r'Q420', 'Q420'),
            (r'C15', 'C15'),
            (r'C20', 'C20'),
            (r'C25', 'C25'),
            (r'C30', 'C30'),
            (r'C35', 'C35'),
            (r'C40', 'C40'),
            (r'C50', 'C50'),
        ]
        for pattern, grade in material_patterns:
            if re.search(pattern, user_input):
                params['material']['grade'] = grade
                params['material']['source'] = 'user'
                break
        
        # 截面识别（钢管）
        tube_match = re.search(r'[φΦ](\d+)[×xX*](\d+)', user_input)
        if tube_match:
            D, t = float(tube_match.group(1)), float(tube_match.group(2))
            params['section']['type'] = '钢管'
            params['section']['D'] = D
            params['section']['t'] = t
            params['section']['name'] = f'Tube_D{int(D)}xt{int(t)}'
            params['section']['source'] = 'user'
        
        # 型钢截面
        ipe_match = re.search(r'IPE(\d{3})', user_input)
        if ipe_match:
            params['section']['type'] = 'IPE'
            params['section']['name'] = f'IPE{ipe_match.group(1)}'
            params['section']['source'] = 'user'
        
        he_match = re.search(r'HE([AB])(\d{3})', user_input)
        if he_match:
            params['section']['type'] = f'HE{he_match.group(1)}'
            params['section']['name'] = f'HE{he_match.group(1)}{he_match.group(2)}'
            params['section']['source'] = 'user'
        
        # 几何尺寸
        span_match = re.search(r'(\d+(?:\.\d+)?)\s*(?:米|m|M)(?:跨度|跨)?', user_input)
        if span_match:
            params['geometry']['span'] = float(span_match.group(1))
        
        height_match = re.search(r'(?:高度|矢高|层高|高)[度]?\s*(\d+(?:\.\d+)?)\s*(?:米|m|M)', user_input)
        if height_match:
            params['geometry']['height'] = float(height_match.group(1))
        
        # 层数
        floor_match = re.search(r'(\d+)\s*(?:层|楼)', user_input)
        if floor_match:
            params['geometry']['floors'] = int(floor_match.group(1))
        
        # 平面尺寸
        plane_match = re.search(r'(\d+(?:\.\d+)?)\s*[×xX*]\s*(\d+(?:\.\d+)?)\s*(?:米|m|M)?', user_input)
        if plane_match:
            params['geometry']['length'] = float(plane_match.group(1))
            params['geometry']['width'] = float(plane_match.group(2))
        
        # 荷载
        dead_match = re.search(r'(?:恒载|Dead)[荷]?\s*(\d+(?:\.\d+)?)\s*(?:kN/m²|KN/M2|kPa)?', user_input)
        if dead_match:
            params['load']['dead'] = float(dead_match.group(1))
        
        live_match = re.search(r'(?:活载|Live)[荷]?\s*(\d+(?:\.\d+)?)\s*(?:kN/m²|KN/M2|kPa)?', user_input)
        if live_match:
            params['load']['live'] = float(live_match.group(1))
        
        wind_match = re.search(r'(?:风载|Wind)[荷]?\s*(\d+(?:\.\d+)?)\s*(?:kN/m²|KN/M2|kPa)?', user_input)
        if wind_match:
            params['load']['wind'] = float(wind_match.group(1))
        
        # 分析类型
        if re.search(r'(?:静力|静态|static)', user_input, re.IGNORECASE):
            params['analysis'].append('static')
        if re.search(r'(?:模态|modal|振型)', user_input, re.IGNORECASE):
            params['analysis'].append('modal')
        if re.search(r'(?:屈曲|buckl|稳定)', user_input, re.IGNORECASE):
            params['analysis'].append('buckling')
        if re.search(r'(?:动力|dynamic|时程)', user_input, re.IGNORECASE):
            params['analysis'].append('dynamic')
        
        return params

    def _infer_params(self, extracted: Dict, user_input: str) -> Dict[str, Any]:
        """
        基于提取的参数和推断规则，填充缺失参数
        """
        inferred = {}
        stype = extracted.get('structure_type', '')
        
        # 材料推断
        if not extracted['material'].get('grade'):
            for key, mat in INFERENCE_RULES['material'].items():
                if key in user_input or key in stype:
                    inferred['material'] = mat.copy()
                    inferred['material']['source'] = 'inferred'
                    break
            if 'material' not in inferred:
                # 默认钢结构用Q345
                inferred['material'] = INFERENCE_RULES['material']['钢'].copy()
                inferred['material']['source'] = 'default'
        
        # 截面推断
        if not extracted['section'].get('name'):
            if stype in ('网壳', '桁架'):
                inferred['section'] = {
                    'type': '钢管', 'family': 'TRUSS', 'region_type': 'AREA',
                    'source': 'default'
                }
            elif stype == '框架':
                inferred['section'] = {
                    'type': '型钢', 'family': 'BEAM',
                    'beam': 'IPE300', 'column': 'HEB300',
                    'source': 'default'
                }
        
        # 荷载推断
        if not extracted.get('load'):
            for building_type, loads in INFERENCE_RULES['load'].items():
                if building_type in user_input:
                    inferred['load'] = loads.copy()
                    inferred['load']['source'] = 'inferred'
                    break
            if 'load' not in inferred:
                inferred['load'] = INFERENCE_RULES['load']['办公楼'].copy()
                inferred['load']['source'] = 'default'
        
        # 分析类型推断
        if not extracted.get('analysis'):
            if stype in INFERENCE_RULES['analysis']:
                inferred['analysis'] = INFERENCE_RULES['analysis'][stype]
            else:
                inferred['analysis'] = INFERENCE_RULES['analysis']['default']
            inferred['analysis_source'] = 'default'
        
        # 边界条件推断
        if stype in INFERENCE_RULES['boundary']:
            inferred['boundary'] = INFERENCE_RULES['boundary'][stype].copy()
            inferred['boundary']['source'] = 'default'
        
        # 几何默认值
        if not extracted['geometry'].get('span') and not extracted['geometry'].get('length'):
            inferred['geometry'] = inferred.get('geometry', {})
            inferred['geometry']['needs_confirmation'] = True
        
        return inferred

    def _update_param_panel(self, extracted: Dict, inferred: Dict):
        """更新参数面板"""
        panel = self.state['param_panel']
        
        # 用户确认的参数
        for category in ['material', 'section', 'geometry', 'load', 'boundary']:
            if extracted.get(category):
                for k, v in extracted[category].items():
                    if k != 'source':
                        panel['confirmed'][f'{category}.{k}'] = v
        
        # 推断的参数
        for category in ['material', 'section', 'geometry', 'load', 'boundary', 'analysis']:
            if inferred.get(category):
                data = inferred[category]
                if isinstance(data, dict):
                    for k, v in data.items():
                        if k != 'source':
                            panel['inferred'][f'{category}.{k}'] = v
                elif isinstance(data, list):
                    panel['inferred'][category] = data
        
        # 待确认的关键问题（信息完整度低时）
        panel['pending'] = []
        if not extracted['geometry'].get('span') and not extracted['geometry'].get('length'):
            panel['pending'].append({
                'key': 'geometry.span',
                'question': '请提供结构的跨度或平面尺寸',
                'type': 'geometry',
                'required': True,
            })
        if not extracted.get('structure_type'):
            panel['pending'].append({
                'key': 'structure_type',
                'question': '请选择结构类型',
                'type': 'choice',
                'options': ['网壳', '框架', '桁架', '网架'],
                'required': True,
            })

    def _assess_completeness(self) -> float:
        """评估信息完整度 (0-1)"""
        required = {
            'structure_type': False,
            'material': False,
            'section': False,
            'geometry': False,
        }
        
        confirmed = self.state['param_panel']['confirmed']
        inferred = self.state['param_panel']['inferred']
        
        all_params = {**confirmed, **inferred}
        
        if any(k.startswith('structure_type') for k in all_params):
            required['structure_type'] = True
        if any(k.startswith('material.') for k in all_params):
            required['material'] = True
        if any(k.startswith('section.') for k in all_params):
            required['section'] = True
        if any(k.startswith('geometry.') for k in all_params):
            required['geometry'] = True
        
        return sum(required.values()) / len(required)

    # ================================================================
    # 参数面板展示
    # ================================================================

    def _show_param_panel(self, completeness: float) -> Dict[str, Any]:
        """展示参数面板"""
        panel = self.state['param_panel']
        confirmed = panel['confirmed']
        inferred = panel['inferred']
        pending = panel['pending']
        
        # 构建友好的参数面板文本
        lines = ['好的！我来帮你建模型。', '']
        lines.append('┌─────────────────────────────────────────────────────────┐')
        lines.append('│ 📋 参数面板                                              │')
        lines.append('├─────────────────────────────────────────────────────────┤')
        
        # 已确认
        if confirmed:
            lines.append('│ ✅ 已确认:                                               │')
            for k, v in confirmed.items():
                lines.append(f'│    {k}: {v}')
            lines.append('│                                                         │')
        
        # 使用默认值
        if inferred:
            lines.append('│ 🔧 使用默认值（可修改）:                                  │')
            for k, v in inferred.items():
                lines.append(f'│    {k}: {v}  [修改]')
            lines.append('│                                                         │')
        
        # 待确认
        if pending:
            lines.append('│ ❓ 需要你确认:                                            │')
            for q in pending:
                if q.get('options'):
                    options_str = ' / '.join(q['options'])
                    lines.append(f'│    ❓ {q["question"]}')
                    lines.append(f'│      [{options_str}]')
                else:
                    lines.append(f'│    ❓ {q["question"]}')
            lines.append('│                                                         │')
        
        lines.append('└─────────────────────────────────────────────────────────┘')
        lines.append('')
        lines.append('你可以：')
        lines.append('- 直接回复"确认生成"或"你自己决定"')
        lines.append('- 修改任意参数，如"材料改成Q235"')
        lines.append('- 回答上面的问题')
        
        self.state['dialogue']['phase'] = 'param_collection'
        
        return {
            'success': True,
            'response': '\n'.join(lines),
            'panel': {
                'confirmed': confirmed,
                'inferred': inferred,
                'pending': pending,
            },
            'completeness': completeness,
            'requires_input': True,
        }

    # ================================================================
    # "你自己决定"模式
    # ================================================================

    def _is_user_deciding(self, user_input: str) -> bool:
        """检测用户是否说了"你自己决定"类的话"""
        return any(kw in user_input for kw in DECISION_KEYWORDS)

    def _handle_user_decides(self) -> Dict[str, Any]:
        """处理"你自己决定"请求"""
        self.state['user_decided_mode'] = True
        self.state['mode'] = 'generating'
        
        # 用默认值填充所有缺失参数
        self._fill_all_defaults()
        
        # 直接生成
        return self._generate_directly()

    def _fill_all_defaults(self):
        """用最佳实践填充所有缺失参数"""
        panel = self.state['param_panel']
        
        # 将所有推断的参数提升为确认
        for k, v in panel['inferred'].items():
            panel['confirmed'][k] = v
        
        # 清空待确认列表
        panel['pending'] = []
        
        # 如果有仍未填充的参数，使用全局默认值
        all_params = panel['confirmed']
        
        if not any(k.startswith('material.') for k in all_params):
            panel['confirmed'].update({
                'material.grade': 'Q345',
                'material.E': 206000,
                'material.nu': 0.3,
                'material.density': 7.85e-9,
            })
        
        if not any(k.startswith('section.') for k in all_params):
            panel['confirmed'].update({
                'section.family': 'TRUSS',
                'section.type': '钢管',
            })
        
        if not any(k.startswith('load.') for k in all_params):
            panel['confirmed'].update({
                'load.dead': 2.0,
                'load.live': 2.0,
                'load.roof': 0.5,
            })
        
        if 'analysis' not in all_params:
            panel['confirmed']['analysis'] = ['static']
        
        if not any(k.startswith('boundary.') for k in all_params):
            panel['confirmed'].update({
                'boundary.type': 'fixed',
            })

    # ================================================================
    # 直接生成
    # ================================================================

    def _generate_directly(self) -> Dict[str, Any]:
        """直接生成模型"""
        self.state['mode'] = 'generating'
        panel = self.state['param_panel']
        all_params = panel['confirmed']
        
        # 设置项目名
        if not self.state['project_name']:
            self.state['project_name'] = f'FPMT_{datetime.now().strftime("%Y%m%d_%H%M%S")}'
            self.state['created_at'] = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        
        # 构建模块数据
        self._build_module_data(all_params)
        
        # 生成各模块 FPMT
        self._generate_all_modules()
        
        # 整合
        self._assemble_fpmt()
        
        # 验证
        validation = self._validate_model()
        
        # 切换到预览模式
        self.state['mode'] = 'previewing'
        self.state['dialogue']['phase'] = 'preview'
        
        # 构建响应
        summary = self._build_summary()
        preview = self._build_fpmt_preview()
        
        response_lines = [
            '⏳ 正在生成...',
            '',
            '✅ 生成完成！',
            '',
            summary,
            '',
            preview,
            '',
            '[确认导出] [修改参数] [全部重来]',
        ]
        
        return {
            'success': validation['is_valid'],
            'response': '\n'.join(response_lines),
            'summary': self._get_summary_dict(),
            'validation': validation,
            'requires_input': True,
        }

    def _build_module_data(self, params: Dict):
        """根据参数面板构建各模块的结构化数据"""
        # 材料模块
        if any(k.startswith('material.') for k in params):
            mat_data = {}
            for k, v in params.items():
                if k.startswith('material.'):
                    mat_data[k.split('.', 1)[1]] = v
            if mat_data:
                grade = mat_data.get('grade', 'Q345')
                self.state['modules']['material']['data'] = {
                    f'Material_{grade}': {
                        'E': mat_data.get('E', 206000),
                        'nu': mat_data.get('nu', 0.3),
                        'density': mat_data.get('density', 7.85e-9),
                        'grade': grade,
                    }
                }
                self.state['modules']['material']['status'] = 'draft'
        
        # 截面模块
        if any(k.startswith('section.') for k in params):
            sec_data = {}
            for k, v in params.items():
                if k.startswith('section.'):
                    sec_data[k.split('.', 1)[1]] = v
            if sec_data:
                self.state['modules']['section']['data'] = {
                    'Section_1': sec_data
                }
                self.state['modules']['section']['status'] = 'draft'
        
        # 组件模块
        self.state['modules']['component']['data'] = {
            'Component_1': {
                'name': 'Component_1',
                'type': params.get('structure_type', 'DEFAULT'),
                'nodes': self._generate_default_nodes(params),
                'elements': self._generate_default_elements(params),
                'section': 'Section_1',
                'elem_type': 'TRUSS2_1',
            }
        }
        self.state['modules']['component']['status'] = 'draft'
        
        # 荷载模块
        if any(k.startswith('load.') for k in params):
            load_data = {}
            for k, v in params.items():
                if k.startswith('load.'):
                    load_data[k.split('.', 1)[1]] = v
            if load_data:
                self.state['modules']['load']['data'] = {
                    'Load_1': {
                        'type': 'SP',
                        'name': 'Load_1',
                        'value': [0.0, 0.0, -load_data.get('dead', 2.0), 0.0, 0.0, 0.0],
                        'amplitude': 'USER_1',
                        'cor': 'Global',
                    }
                }
                self.state['modules']['load']['status'] = 'draft'
        
        # 边界条件模块
        if any(k.startswith('boundary.') for k in params):
            bc_data = {}
            for k, v in params.items():
                if k.startswith('boundary.'):
                    bc_data[k.split('.', 1)[1]] = v
            if bc_data:
                self.state['modules']['boundary']['data'] = {
                    'BC_1': {
                        'type': bc_data.get('type', 'D'),
                        'name': bc_data.get('name', 'BC_1'),
                        'value': [0, 0, 0, 0, 0, 0],
                        'amplitude': 'INSTANT',
                    }
                }
                self.state['modules']['boundary']['status'] = 'draft'
        
        # 求解模块
        analysis = params.get('analysis', ['static'])
        self.state['modules']['solve']['data'] = {
            'Step_1': {
                'name': 'Step_1',
                'type': 'GENERAL',
                'time_control': {
                    'total_time': 1.0,
                    'auto_step': False,
                    'initial_step': 0.0001,
                    'max_iterations': 100,
                },
                'damping': {'enabled': False},
                'output_control': {
                    'by_frame': True,
                    'frames': 100,
                    'variables': ['UT', 'S', 'E'],
                }
            }
        }
        self.state['modules']['solve']['status'] = 'draft'

    def _generate_default_nodes(self, params: Dict) -> List[Dict]:
        """根据几何参数生成默认节点"""
        nodes = []
        span = params.get('geometry.span', 30000.0)  # 默认30m
        height = params.get('geometry.height', 5000.0)  # 默认5m
        
        # 生成简单的三角形桁架节点
        nodes.append({'id': 0, 'x': 0.0, 'y': 0.0, 'z': 0.0})
        nodes.append({'id': 1, 'x': span / 2, 'y': 0.0, 'z': height})
        nodes.append({'id': 2, 'x': span, 'y': 0.0, 'z': 0.0})
        
        return nodes

    def _generate_default_elements(self, params: Dict) -> List[Dict]:
        """生成默认单元"""
        return [
            {'id': 0, 'type': 'TRUSS2', 'nodes': [0, 1]},
            {'id': 1, 'type': 'TRUSS2', 'nodes': [1, 2]},
        ]

    def _generate_all_modules(self):
        """生成所有模块的 FPMT 文本"""
        # 导入各模块的生成函数
        from .material import MaterialModule
        from .section import SectionModule
        from .component import ComponentModule
        from .load import LoadModule
        from .solve import SolveModule
        
        mat_mod = MaterialModule()
        sec_mod = SectionModule()
        comp_mod = ComponentModule()
        load_mod = LoadModule()
        solve_mod = SolveModule()
        
        # 生成各模块 FPMT
        mat_data = self.state['modules']['material']['data']
        if mat_data:
            self.state['modules']['material']['fpmt'] = mat_mod.generate_fpmt(mat_data)
        
        sec_data = self.state['modules']['section']['data']
        if sec_data:
            self.state['modules']['section']['fpmt'] = sec_mod.generate_fpmt(sec_data)
        
        comp_data = self.state['modules']['component']['data']
        if comp_data:
            self.state['modules']['component']['fpmt'] = comp_mod.generate_fpmt(comp_data)
        
        load_data = self.state['modules']['load']['data']
        if load_data:
            self.state['modules']['load']['fpmt'] = load_mod.generate_fpmt(load_data)
        
        solve_data = self.state['modules']['solve']['data']
        if solve_data:
            self.state['modules']['solve']['fpmt'] = solve_mod.generate_fpmt(solve_data)

    def _assemble_fpmt(self):
        """整合所有模块的 FPMT 文本"""
        from .assembler import Assembler
        
        # 构建 model_state
        model_state = {
            'project_name': self.state['project_name'],
            'description': self.state['description'],
            'materials': self.state['modules']['material']['data'],
            'sections': self.state['modules']['section']['data'],
            'components': self.state['modules']['component']['data'],
            'load_cases': self.state['modules']['load']['data'],
            'solvers': self.state['modules']['solve']['data'],
        }
        
        assembler = Assembler()
        self.state['fpmt_content'] = assembler.assemble(model_state)

    def _validate_model(self) -> Dict[str, Any]:
        """验证模型"""
        errors = []
        warnings = []
        
        # 检查必需模块
        for mod_name in ['material', 'section', 'component', 'load', 'solve']:
            if self.state['modules'][mod_name]['status'] == 'empty':
                errors.append(f'缺少必需模块: {mod_name}')
        
        # 检查 FPMT 内容
        if not self.state['fpmt_content']:
            errors.append('FPMT 内容为空')
        
        # 检查语法
        content = self.state['fpmt_content']
        for i, line in enumerate(content.split('\n'), 1):
            stripped = line.strip()
            if stripped.startswith('*') and line.startswith(' ') and not line.startswith('\t'):
                warnings.append(f'第{i}行: 缩进建议使用Tab')
        
        self.state['validation'] = {
            'is_valid': len(errors) == 0,
            'errors': errors,
            'warnings': warnings,
        }
        
        return self.state['validation']

    # ================================================================
    # 预览后修改
    # ================================================================

    def _handle_preview_modification(self, user_input: str) -> Dict[str, Any]:
        """处理预览阶段的修改请求"""
        return self._handle_modification(user_input)

    def _handle_modification(self, user_input: str) -> Dict[str, Any]:
        """处理修改请求（任意时刻）"""
        # 识别变更
        change = self._identify_change(user_input)
        if not change:
            return self._error_response('无法识别修改内容，请明确说明要修改什么，如"材料改成Q235"')
        
        # 分析影响
        impact = self._analyze_impact(change)
        
        # 记录变更日志
        self._log_change(change, impact)
        
        # 执行变更
        self._apply_change(change, impact)
        
        # 重新生成受影响的模块
        self._regenerate_affected_modules(impact)
        
        # 重新整合
        self._assemble_fpmt()
        
        # 验证
        validation = self._validate_model()
        
        # 构建响应
        response_lines = [
            f'🔄 变更: {change["description"]}',
            '',
            '影响范围:',
        ]
        for mod in impact['affected_modules']:
            response_lines.append(f'  - {mod}')
        response_lines.extend([
            '',
            '⏳ 正在更新...',
            '✅ 更新完成！',
            '',
            self._build_fpmt_preview(changes_only=True),
            '',
            '[确认导出] [继续修改] [撤销]',
        ])
        
        return {
            'success': validation['is_valid'],
            'response': '\n'.join(response_lines),
            'change': change,
            'impact': impact,
            'requires_input': True,
        }

    def _handle_mid_generation_change(self, user_input: str) -> Dict[str, Any]:
        """处理生成中途的修改请求"""
        return {
            'success': True,
            'response': '⏸️ 收到！正在处理你的修改...',
            'requires_input': False,
        }

    def _identify_change(self, user_input: str) -> Optional[Dict[str, Any]]:
        """
        识别用户要做的变更
        
        支持格式:
        - "把材料改成Q235"
        - "截面改成φ273×8"
        - "增加风载0.5"
        - "跨度改成35m"
        """
        change = None
        
        # 材料变更
        mat_match = re.search(r'(?:材料|钢材)[改换成]*\s*([QCN]\d+)', user_input)
        if mat_match:
            change = {
                'module': 'material',
                'param': 'grade',
                'old_value': None,
                'new_value': mat_match.group(1),
                'description': f'材料 → {mat_match.group(1)}',
            }
        
        # 截面变更
        sec_match = re.search(r'(?:截面)[改换成]*\s*[φΦ]?(\d+)[×xX*](\d+)', user_input)
        if sec_match:
            change = {
                'module': 'section',
                'param': 'spec',
                'old_value': None,
                'new_value': f'φ{sec_match.group(1)}×{sec_match.group(2)}',
                'description': f'截面 → φ{sec_match.group(1)}×{sec_match.group(2)}',
            }
        
        # 几何变更
        geo_match = re.search(r'(?:跨度|长度|高度|矢高)[改换成]*\s*(\d+(?:\.\d+)?)\s*(?:米|m)?', user_input)
        if geo_match:
            change = {
                'module': 'geometry',
                'param': 'dimension',
                'old_value': None,
                'new_value': float(geo_match.group(1)),
                'description': f'几何尺寸 → {geo_match.group(1)}m',
            }
        
        # 荷载变更
        load_match = re.search(r'(?:恒载|活载|风载|雪载)[改增]*\s*(\d+(?:\.\d+)?)', user_input)
        if load_match:
            load_type = 'dead' if '恒' in user_input else 'live' if '活' in user_input else 'wind'
            change = {
                'module': 'load',
                'param': load_type,
                'old_value': None,
                'new_value': float(load_match.group(1)),
                'description': f'荷载 {load_type} → {load_match.group(1)} kN/m²',
            }
        
        # 分析类型变更
        analysis_match = re.search(r'(?:分析|求解)[改换成]*(静力|模态|屈曲|动力)', user_input)
        if analysis_match:
            analysis_map = {'静力': 'static', '模态': 'modal', '屈曲': 'buckling', '动力': 'dynamic'}
            new_type = analysis_map.get(analysis_match.group(1), 'static')
            change = {
                'module': 'solve',
                'param': 'analysis_type',
                'old_value': None,
                'new_value': new_type,
                'description': f'分析类型 → {analysis_match.group(1)}分析',
            }
        
        return change

    def _analyze_impact(self, change: Dict) -> Dict[str, Any]:
        """分析变更影响范围"""
        module = change['module']
        rules = PROPAGATION_RULES.get(module, {})
        
        affected = rules.get('rebuild', [module])
        
        return {
            'direct_module': module,
            'affected_modules': affected,
            'cascade_params': rules.get('cascade', []),
        }

    def _apply_change(self, change: Dict, impact: Dict):
        """应用变更到参数面板和模块数据"""
        module = change['module']
        param = change['param']
        new_value = change['new_value']
        
        # 更新参数面板
        key = f'{module}.{param}'
        self.state['param_panel']['confirmed'][key] = new_value
        
        # 更新模块数据
        if module in self.state['modules']:
            mod_state = self.state['modules'][module]
            if mod_state['status'] != 'empty':
                mod_state['status'] = 'draft'
                mod_state['last_modified'] = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
                
                # 根据变更类型更新具体数据
                if module == 'material' and param == 'grade':
                    for mat_name in mod_state['data']:
                        mod_state['data'][mat_name]['grade'] = new_value
                        # 更新推断的材料属性
                        if new_value.startswith('Q'):
                            steel_grades = {
                                'Q235': {'E': 206000, 'fy': 235},
                                'Q345': {'E': 206000, 'fy': 345},
                                'Q390': {'E': 206000, 'fy': 390},
                                'Q420': {'E': 206000, 'fy': 420},
                            }
                            if new_value in steel_grades:
                                mod_state['data'][mat_name].update(steel_grades[new_value])
                
                elif module == 'section' and param == 'spec':
                    mod_state['data']['Section_1']['spec'] = new_value
                
                elif module == 'load':
                    for load_name in mod_state['data']:
                        if param == 'dead':
                            mod_state['data'][load_name]['value'][2] = -new_value
                        elif param == 'live':
                            pass  # 活载可能需要额外的载荷工况

    def _regenerate_affected_modules(self, impact: Dict):
        """重新生成受影响的模块"""
        from .material import MaterialModule
        from .section import SectionModule
        from .component import ComponentModule
        from .load import LoadModule
        from .solve import SolveModule
        
        module_map = {
            'material': (MaterialModule, 'materials'),
            'section': (SectionModule, 'sections'),
            'component': (ComponentModule, 'components'),
            'load': (LoadModule, 'load_cases'),
            'solve': (SolveModule, 'solvers'),
        }
        
        for mod_name in impact['affected_modules']:
            if mod_name in module_map:
                ModClass, data_key = module_map[mod_name]
                mod_instance = ModClass()
                mod_state = self.state['modules'].get(mod_name, self._create_module_state())
                
                if mod_state['data']:
                    mod_state['fpmt'] = mod_instance.generate_fpmt(mod_state['data'])
                    mod_state['status'] = 'draft'
                
                self.state['modules'][mod_name] = mod_state

    # ================================================================
    # 特殊命令处理
    # ================================================================

    def _handle_commands(self, user_input: str) -> Optional[Dict[str, Any]]:
        """处理特殊命令"""
        cmd = user_input.lower().strip()
        
        # 查看当前状态
        if cmd in ('查看', '状态', 'status', '查看模型', '看看'):
            return self._show_current_status()
        
        # 导出
        if cmd in ('导出', 'export', '保存', 'save', '下载'):
            return self._export_fpmt()
        
        # 全部重来
        if cmd in ('重来', '重置', 'reset', '重新开始', '全部重来'):
            return self._reset_all()
        
        # 帮助
        if cmd in ('帮助', 'help', '?', '怎么用'):
            return self._show_help()
        
        return None

    def _show_current_status(self) -> Dict[str, Any]:
        """展示当前模型状态"""
        lines = ['📋 当前模型状态', '']
        
        for mod_name, mod_state in self.state['modules'].items():
            status_icon = {
                'empty': '⬜', 'draft': '🔧',
                'confirmed': '✅', 'locked': '🔒'
            }.get(mod_state['status'], '⬜')
            
            lines.append(f'  {status_icon} {mod_name}: {mod_state["status"]}')
        
        lines.append('')
        lines.append(f'FPMT 内容长度: {len(self.state["fpmt_content"])} 字符')
        lines.append(f'验证状态: {"✅ 通过" if self.state["validation"]["is_valid"] else "❌ 未通过"}')
        
        return {
            'success': True,
            'response': '\n'.join(lines),
            'requires_input': True,
        }

    def _export_fpmt(self) -> Dict[str, Any]:
        """导出 FPMT 文件"""
        if not self.state['fpmt_content']:
            return self._error_response('没有可导出的内容，请先生成模型')
        
        # 确认所有模块状态
        for mod_name, mod_state in self.state['modules'].items():
            if mod_state['status'] == 'draft':
                mod_state['status'] = 'confirmed'
                mod_state['confirmed_at'] = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        
        self.state['mode'] = 'idle'
        
        return {
            'success': True,
            'response': f'✅ FPMT 文件已生成！\n\n内容长度: {len(self.state["fpmt_content"])} 字符\n\n你可以继续修改或开始新模型。',
            'fpmt_content': self.state['fpmt_content'],
            'requires_input': True,
        }

    def _reset_all(self) -> Dict[str, Any]:
        """重置所有状态"""
        self.state = self._create_initial_state()
        self.history.clear()
        
        return {
            'success': True,
            'response': '✅ 已重置所有状态。请告诉我你要建什么模型？',
            'requires_input': True,
        }

    def _show_help(self) -> Dict[str, Any]:
        """展示帮助信息"""
        help_text = """
📖 FPMT 建模助手使用指南

建模:
  - 直接描述你想建的模型，如"帮我建一个跨度30m的网壳结构"
  - 可以说"你自己决定"让智能体自动填充参数

修改:
  - "把材料改成Q235"
  - "截面改成φ273×8"
  - "增加风载0.5"
  - "跨度改成35m"

查看/导出:
  - "查看" — 查看当前模型状态
  - "导出" — 导出 FPMT 文件
  - "重来" — 重新开始

提示:
  - 任何时候都可以修改参数
  - 修改后会自动更新相关模块
  - 不确定的参数可以说"你自己决定"
"""
        return {
            'success': True,
            'response': help_text,
            'requires_input': True,
        }

    # ================================================================
    # 辅助方法
    # ================================================================

    def _build_summary(self) -> str:
        """构建模型摘要"""
        panel = self.state['param_panel']
        confirmed = panel['confirmed']
        
        lines = ['📋 模型摘要', '']
        
        # 结构类型
        stype = confirmed.get('structure_type', '未指定')
        lines.append(f'  结构类型: {stype}')
        
        # 几何
        if 'geometry.span' in confirmed:
            lines.append(f'  跨度: {confirmed["geometry.span"]}m')
        if 'geometry.height' in confirmed:
            lines.append(f'  高度/矢高: {confirmed["geometry.height"]}m')
        if 'geometry.floors' in confirmed:
            lines.append(f'  层数: {confirmed["geometry.floors"]}层')
        
        # 材料
        if 'material.grade' in confirmed:
            lines.append(f'  材料: {confirmed["material.grade"]}')
        
        # 截面
        if 'section.name' in confirmed:
            lines.append(f'  截面: {confirmed["section.name"]}')
        elif 'section.type' in confirmed:
            lines.append(f'  截面类型: {confirmed["section.type"]}')
        
        # 荷载
        if 'load.dead' in confirmed:
            lines.append(f'  恒载: {confirmed["load.dead"]} kN/m²')
        if 'load.live' in confirmed:
            lines.append(f'  活载: {confirmed["load.live"]} kN/m²')
        
        # 分析
        analysis = confirmed.get('analysis', ['静力'])
        lines.append(f'  分析类型: {" + ".join(analysis)}')
        
        return '\n'.join(lines)

    def _build_fpmt_preview(self, changes_only: bool = False) -> str:
        """构建 FPMT 预览"""
        content = self.state.get('fpmt_content', '')
        if not content:
            return '  (暂无内容)'
        
        lines = content.split('\n')
        
        if changes_only:
            # 只展示最后变更相关的部分（简化处理：展示最后20行）
            preview_lines = lines[-20:]
            return '📄 FPMT 预览 (变更部分):\n' + '\n'.join(preview_lines)
        else:
            # 展示前30行
            preview_lines = lines[:30]
            result = '📄 FPMT 预览 (前30行):\n'
            result += '\n'.join(preview_lines)
            if len(lines) > 30:
                result += f'\n... (共{len(lines)}行)'
            return result

    def _get_summary_dict(self) -> Dict[str, Any]:
        """获取摘要字典"""
        return {
            'project_name': self.state['project_name'],
            'mode': self.state['mode'],
            'modules': {
                name: state['status']
                for name, state in self.state['modules'].items()
            },
            'fpmt_length': len(self.state['fpmt_content']),
            'validation': self.state['validation'],
        }

    def _log_change(self, change: Dict, impact: Dict):
        """记录变更日志"""
        self.state['change_log'].append({
            'timestamp': datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            'change': change,
            'impact': impact,
        })

    @staticmethod
    def _error_response(message: str) -> Dict[str, Any]:
        """构建错误响应"""
        return {
            'success': False,
            'response': f'❌ {message}',
            'requires_input': True,
        }