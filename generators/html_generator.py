"""
HTML Generator
生成静态 HTML/CSS 代码
"""

from typing import Dict, List, Any, Optional
from dataclasses import dataclass

try:
    from processors.layout_processor import process_spacing, generate_css_from_layout
    from processors.style_processor import (
        process_colors,
        process_effects,
        process_opacity,
        process_structure_style,
        merge_all_styles,
        generate_css_from_styles
    )
    from processors.component_processor import analyze_node_tree, get_semantic_html_tag
except ImportError:
    import sys
    import os
    sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
    from processors.layout_processor import process_spacing, generate_css_from_layout
    from processors.style_processor import (
        process_colors,
        process_effects,
        process_opacity,
        process_structure_style,
        merge_all_styles,
        generate_css_from_styles
    )
    from processors.component_processor import analyze_node_tree, get_semantic_html_tag


@dataclass
class HTMLResult:
    """HTML 生成结果"""
    html: str
    css: str
    component_count: int
    warnings: List[str]


def normalize_coordinates(structure: Dict[str, Any]) -> Dict[str, Any]:
    """
    归一化坐标，将整个设计平移到 (0, 0)，解决 Figma 绝对坐标导致内容跑出视口问题
    
    Args:
        structure: 根节点结构
    
    Returns:
        修改后的结构，所有子节点坐标都平移了
    """
    # 找到所有节点的最小 x 和 y
    def collect_bounds(node: Dict[str, Any], bounds: Dict[str, float]) -> None:
        x = node.get('x', 0.0)
        y = node.get('y', 0.0)
        w = node.get('width', 0.0)
        h = node.get('height', 0.0)
        
        if x < bounds['min_x']:
            bounds['min_x'] = x
        if y < bounds['min_y']:
            bounds['min_y'] = y
        
        for child in node.get('children', []):
            if isinstance(child, dict):
                collect_bounds(child, bounds)
    
    bounds = {'min_x': float('inf'), 'min_y': float('inf')}
    collect_bounds(structure, bounds)
    
    # 如果已经在原点，不需要平移
    if bounds['min_x'] >= -1 and bounds['min_y'] >= -1:
        return structure
    
    # 递归平移所有节点
    def translate_node(node: Dict[str, Any], dx: float, dy: float) -> None:
        if 'x' in node:
            node['x'] = node['x'] - dx
        if 'y' in node:
            node['y'] = node['y'] - dy
        for child in node.get('children', []):
            if isinstance(child, dict):
                translate_node(child, dx, dy)
    
    translate_node(structure, bounds['min_x'], bounds['min_y'])
    
    return structure


def generate_html(design_data: Dict[str, Any], options: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
    """
    生成 HTML/CSS 代码
    
    Args:
        design_data: figma-mcp-skill 的输出数据
        options: 生成选项
            - classNamePrefix: CSS 类名前缀 (默认 "figma-")
            - includeWrapper: 是否包含 HTML 包装器 (默认 True)
            - normalizeCoordinates: 是否归一化坐标到 (0,0) (默认 True，解决打开空白问题)
            - responsive: 是否生成响应式 CSS (Phase 3)
    
    Returns:
        dict: 包含 status, format, code, preview, warnings, stats
    """
    options = options or {}
    class_prefix = options.get("classNamePrefix", "figma-")
    include_wrapper = options.get("includeWrapper", True)
    normalize = options.get("normalizeCoordinates", True)
    
    warnings = []
    
    # 提取数据
    structure = design_data.get("structure", {})
    colors = design_data.get("colors", [])
    effects = design_data.get("effects", [])
    spacing = design_data.get("spacing", [])
    opacities = design_data.get("opacities", [])
    
    if not structure:
        return {
            "status": "error",
            "format": "html",
            "code": {"component": "", "styles": ""},
            "warnings": ["No structure data provided"],
            "stats": {"lines_of_code": 0, "components_count": 0, "css_rules_count": 0}
        }
    
    # 归一化坐标 - 解决打开空白问题
    if normalize:
        structure = normalize_coordinates(structure)
        warnings.append("Coordinates normalized to origin (0, 0)")
    
    # 分析节点树
    components = analyze_node_tree(structure)
    
    # 生成 HTML
    html_parts = []
    css_parts = []
    component_count = 0
    
    # 为根节点生成 HTML
    root_html, root_css = _generate_node_html(
        structure=structure,
        depth=0,
        class_prefix=class_prefix,
        colors=colors,
        effects=effects,
        opacities=opacities,
        spacing=spacing,
        components=components
    )
    
    html_parts.append(root_html)
    css_parts.extend(root_css)
    component_count = len([c for c in components if c["component"] != "unknown"])
    
    # 组装最终 CSS
    final_css = "\n\n".join(css_parts)
    
    # 组装最终 HTML
    if include_wrapper:
        final_html = _wrap_in_html(html_parts[0], final_css, class_prefix, component_count)
    else:
        final_html = html_parts[0]
    
    # 统计
    lines_of_code = len(final_html.split("\n")) + len(final_css.split("\n"))
    css_rules_count = final_css.count("{")
    
    return {
        "status": "success",
        "format": "html",
        "target": "index.html",
        "code": {
            "component": final_html,
            "styles": final_css,
            "metadata": {
                "componentName": structure.get("name", "FigmaComponent"),
                "props": [],
                "dependencies": []
            }
        },
        "preview": {
            "html": final_html,
            "css": final_css
        },
        "warnings": warnings,
        "stats": {
            "lines_of_code": lines_of_code,
            "components_count": component_count,
            "css_rules_count": css_rules_count
        }
    }


def _generate_node_html(
    structure: Dict[str, Any],
    depth: int,
    class_prefix: str,
    colors: List[Dict],
    effects: List[Dict],
    opacities: List[Dict],
    spacing: List[Dict],
    components: List[Dict]
) -> tuple:
    """
    递归生成单个节点的 HTML
    
    Returns:
        (html_string, css_list)
    """
    node_name = structure.get("name", "Element")
    node_type = structure.get("type", "")
    node_id = structure.get("id", "")
    
    # 生成类名
    safe_name = node_name.replace(" ", "-").lower()
    class_name = f"{class_prefix}{safe_name}"
    
    # 收集样式
    styles = {}
    
    # 1. 结构样式（尺寸、位置、圆角）
    structure_style = process_structure_style(structure)
    styles.update(structure_style)
    
    # 2. 颜色样式
    colors_style = process_colors(colors, node_name)
    styles.update(colors_style)
    
    # 3. 效果样式（阴影、模糊）
    effects_style = process_effects(effects, node_name)
    styles.update(effects_style)
    
    # 4. 透明度样式
    opacity_style = process_opacity(opacities, node_name)
    styles.update(opacity_style)
    
    # 5. 布局样式（如果有 spacing 信息）
    for sp in spacing:
        if sp.get("node") == node_name:
            layout = process_spacing(sp)
            layout_css = generate_css_from_layout(layout)
            # 将 layout CSS 转换为字典
            for line in layout_css.split("\n"):
                line = line.strip().rstrip(";")
                if ":" in line:
                    key, value = line.split(":", 1)
                    styles[key.strip()] = value.strip()
            break
    
    # 生成 CSS 规则
    css_rule = generate_css_from_styles(styles)
    css_list = []
    if css_rule:
        css_list.append(f".{class_name} {{\n{css_rule}\n}}")
    
    # 获取语义化标签
    tag = get_semantic_html_tag(
        guess_component_type_from_name(node_name, node_type, structure).component_type
    )
    
    # 处理子节点
    children_html = []
    children = structure.get("children", [])
    for child in children:
        if isinstance(child, dict):
            child_html, child_css = _generate_node_html(
                structure=child,
                depth=depth + 1,
                class_prefix=class_prefix,
                colors=colors,
                effects=effects,
                opacities=opacities,
                spacing=spacing,
                components=components
            )
            children_html.append(child_html)
            css_list.extend(child_css)
    
    # 构建 HTML
    children_content = "\n".join(children_html)
    
    # 特殊处理文本节点
    if node_type == "TEXT":
        text_content = structure.get("characters", node_name)
        html = f'<span class="{class_name}">{text_content}</span>'
    elif tag == "img":
        html = f'<{tag} class="{class_name}" alt="{node_name}" />'
    elif children_content:
        html = f'<{tag} class="{class_name}">\n{children_content}\n</{tag}>'
    else:
        html = f'<{tag} class="{class_name}"></{tag}>'
    
    return html, css_list


def guess_component_type_from_name(name: str, node_type: str, structure: Dict[str, Any]):
    """辅助函数：导入 component_processor 的函数"""
    from processors.component_processor import guess_component_type
    return guess_component_type(name, node_type, structure)


def _wrap_in_html(content: str, css: str, class_prefix: str, component_count: int) -> str:
    """
    将内容包装成完整的 HTML 文档
    
    Args:
        content: HTML 内容
        css: 生成的 CSS 样式
        class_prefix: 类名前缀
        component_count: 组件数量
    """
    return f"""<!DOCTYPE html>
<html lang="zh-CN">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0">
  <title>Figma Export</title>
  <style>
    /* Reset */
    * {{
      margin: 0;
      padding: 0;
      box-sizing: border-box;
    }}
    
    body {{
      font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif;
    }}
    
    /* Generated styles */
{css}
  </style>
</head>
<body>
{content}
</body>
</html>"""
