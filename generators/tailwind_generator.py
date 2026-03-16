"""
Tailwind Generator
生成 Tailwind CSS 类名的 HTML 代码
Phase 3 - 支持响应式设计
"""

from typing import Dict, List, Any, Optional, Tuple
import re

try:
    from processors.layout_processor import process_spacing, generate_css_from_layout
    from processors.style_processor import (
        process_colors,
        process_effects,
        process_opacity,
        process_structure_style
    )
    from processors.component_processor import analyze_node_tree, guess_component_type
except ImportError:
    import sys
    import os
    sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
    from processors.layout_processor import process_spacing, generate_css_from_layout
    from processors.style_processor import (
        process_colors,
        process_effects,
        process_opacity,
        process_structure_style
    )
    from processors.component_processor import analyze_node_tree, guess_component_type


# 响应式断点配置
BREAKPOINTS = {
    "sm": "640px",
    "md": "768px",
    "lg": "1024px",
    "xl": "1280px",
    "2xl": "1536px"
}


def generate_tailwind(design_data: Dict[str, Any], options: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
    """
    生成 Tailwind CSS 代码
    
    Args:
        design_data: figma-mcp-skill 的输出数据
        options: 生成选项
            - responsive: 是否启用响应式设计 (默认 True)
            - baseBreakpoint: 基准断点 (默认 "md")
            - includeWrapper: 是否包含完整 HTML 包装 (默认 True)
            - includeTailwindCDN: 是否包含 Tailwind CDN (默认 True)
    
    Returns:
        dict: 生成结果
    """
    options = options or {}
    responsive = options.get("responsive", True)
    base_breakpoint = options.get("baseBreakpoint", "md")
    include_wrapper = options.get("includeWrapper", True)
    include_cdn = options.get("includeTailwindCDN", True)
    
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
            "format": "tailwind",
            "code": {"component": "", "styles": ""},
            "warnings": ["No structure data provided"],
            "stats": {"lines_of_code": 0, "components_count": 0, "css_rules_count": 0}
        }
    
    # 分析节点树
    components = analyze_node_tree(structure)
    
    # 生成 HTML 结构
    html_content, class_list = _generate_tailwind_html(
        structure=structure,
        colors=colors,
        effects=effects,
        opacities=opacities,
        spacing=spacing,
        responsive=responsive,
        base_breakpoint=base_breakpoint
    )
    
    # 包装成完整 HTML
    if include_wrapper:
        full_html = _wrap_in_html(html_content, include_cdn)
    else:
        full_html = html_content
    
    # 统计
    component_count = len([c for c in components if c["component"] != "unknown"])
    lines_of_code = len(full_html.split("\n"))
    css_rules_count = len(class_list)
    
    return {
        "status": "success",
        "format": "tailwind",
        "target": "index.html",
        "code": {
            "component": full_html,
            "styles": "/* Tailwind CSS (via CDN or build) */",
            "metadata": {
                "responsive": responsive,
                "baseBreakpoint": base_breakpoint,
                "classCount": len(class_list),
                "uniqueClasses": sorted(set(class_list))
            }
        },
        "preview": {
            "html": full_html[:1000],
            "classes": sorted(set(class_list))[:50]
        },
        "warnings": warnings,
        "stats": {
            "lines_of_code": lines_of_code,
            "components_count": component_count,
            "css_rules_count": css_rules_count
        }
    }


def _generate_tailwind_html(
    structure: Dict[str, Any],
    colors: List[Dict],
    effects: List[Dict],
    opacities: List[Dict],
    spacing: List[Dict],
    responsive: bool,
    base_breakpoint: str,
    depth: int = 0
) -> Tuple[str, List[str]]:
    """
    递归生成带 Tailwind 类名的 HTML
    
    Returns:
        (html_string, class_list)
    """
    node_name = structure.get("name", "Element")
    node_type = structure.get("type", "")
    node_id = structure.get("id", "")
    
    # 收集所有样式类
    classes = []
    
    # 1. 尺寸类
    width = structure.get("width", 0)
    height = structure.get("height", 0)
    
    if width > 0:
        w_class = _width_to_tailwind(width, responsive)
        if w_class:
            classes.append(w_class)
    
    if height > 0:
        h_class = _height_to_tailwind(height)
        if h_class:
            classes.append(h_class)
    
    # 2. 颜色类
    bg_class = _colors_to_tailwind(colors, node_name)
    if bg_class:
        classes.append(bg_class)
    
    # 3. 圆角类
    corner_radius = structure.get("cornerRadius", 0)
    if corner_radius > 0:
        radius_class = _radius_to_tailwind(corner_radius)
        if radius_class:
            classes.append(radius_class)
    
    # 4. 透明度类
    opacity_class = _opacity_to_tailwind(opacities, node_name)
    if opacity_class:
        classes.append(opacity_class)
    
    # 5. 阴影类
    shadow_class = _effects_to_tailwind(effects, node_name)
    if shadow_class:
        classes.append(shadow_class)
    
    # 6. 布局类 (flex)
    layout_classes = _layout_to_tailwind(spacing, node_name)
    classes.extend(layout_classes)
    
    # 7. 间距类 (gap, padding)
    spacing_classes = _spacing_to_tailwind(spacing, node_name)
    classes.extend(spacing_classes)
    
    # 8. 位置类
    position = structure.get("absoluteBoundingBox", {})
    if position:
        pos_class = _position_to_tailwind(position, responsive)
        if pos_class:
            classes.append(pos_class)
    
    # 处理子节点
    children_html = []
    children = structure.get("children", [])
    all_classes = list(classes)
    
    for child in children:
        if isinstance(child, dict):
            child_html, child_classes = _generate_tailwind_html(
                structure=child,
                colors=colors,
                effects=effects,
                opacities=opacities,
                spacing=spacing,
                responsive=responsive,
                base_breakpoint=base_breakpoint,
                depth=depth + 1
            )
            children_html.append(child_html)
            all_classes.extend(child_classes)
    
    # 构建 class 属性
    class_attr = " ".join(classes) if classes else ""
    class_str = f' class="{class_attr}"' if class_attr else ""
    
    # 获取组件类型
    component_info = guess_component_type(node_name, node_type, structure)
    tag = component_info.tag
    
    # 特殊处理文本节点
    if node_type == "TEXT":
        text_content = structure.get("characters", node_name)
        html = f'<span{class_str}>{text_content}</span>'
    elif tag == "img":
        html = f'<img{class_str} alt="{node_name}" />'
    elif children_html:
        children_content = "\n".join(children_html)
        # 缩进
        indent = "  " * (depth + 1)
        children_content = indent + children_content.replace("\n", "\n" + indent)
        html = f'<{tag}{class_str}>\n{children_content}\n{"  " * depth}</{tag}>'
    else:
        html = f'<{tag}{class_str} />'
    
    return html, all_classes


def _width_to_tailwind(width: float, responsive: bool) -> str:
    """宽度转 Tailwind 类"""
    if width <= 0:
        return ""
    
    # 精确值
    if width <= 640:
        return f"w-[{int(width)}px]"
    elif width <= 768:
        return f"w-[{int(width)}px]"
    elif width <= 1024:
        return f"w-[{int(width)}px]"
    else:
        return f"w-[{int(width)}px]"


def _height_to_tailwind(height: float) -> str:
    """高度转 Tailwind 类"""
    if height <= 0:
        return ""
    return f"h-[{int(height)}px]"


def _colors_to_tailwind(colors: List[Dict], node_name: str) -> str:
    """颜色转 Tailwind 背景色类"""
    for color in colors:
        if color.get("node") == node_name:
            hex_color = color.get("hex", "")
            if hex_color:
                # 检查是否是常见颜色
                common = _hex_to_common_color(hex_color)
                if common:
                    return f"bg-{common}"
                return f"bg-[{hex_color}]"
    return ""


def _hex_to_common_color(hex_color: str) -> str:
    """将 HEX 转换为 Tailwind 常见颜色名称"""
    hex_color = hex_color.upper()
    
    common_colors = {
        "#FFFFFF": "white",
        "#000000": "black",
        "#3399FF": "blue-500",
        "#3B82F6": "blue-500",
        "#EF4444": "red-500",
        "#10B981": "green-500",
        "#F59E0B": "amber-500",
        "#6366F1": "indigo-500",
        "#8B5CF6": "violet-500",
        "#EC4899": "pink-500",
        "#F97316": "orange-500",
        "#06B6D4": "cyan-500",
        "#84CC16": "lime-500",
    }
    
    return common_colors.get(hex_color, "")


def _radius_to_tailwind(radius: float) -> str:
    """圆角转 Tailwind 类"""
    if radius <= 0:
        return ""
    
    # 标准 Tailwind 圆角
    if radius <= 2:
        return "rounded-sm"
    elif radius <= 4:
        return "rounded"
    elif radius <= 6:
        return "rounded-md"
    elif radius <= 8:
        return "rounded-lg"
    elif radius <= 12:
        return "rounded-xl"
    elif radius <= 16:
        return "rounded-2xl"
    elif radius <= 24:
        return "rounded-3xl"
    else:
        return f"rounded-[{int(radius)}px]"


def _opacity_to_tailwind(opacities: List[Dict], node_name: str) -> str:
    """透明度转 Tailwind 类"""
    for opacity in opacities:
        if opacity.get("node") == node_name:
            opacity_value = opacity.get("opacity", 1.0)
            if opacity_value < 1.0:
                # Tailwind 透明度值
                tailwind_opacity = int(opacity_value * 100)
                if tailwind_opacity in [0, 5, 10, 20, 25, 30, 40, 50, 60, 70, 75, 80, 90, 95, 100]:
                    return f"opacity-{tailwind_opacity}"
                return f"opacity-[{int(opacity_value * 100)}]"
    return ""


def _effects_to_tailwind(effects: List[Dict], node_name: str) -> str:
    """效果转 Tailwind 阴影类"""
    for effect in effects:
        if effect.get("node") == node_name and effect.get("type") == "DROP_SHADOW":
            radius = effect.get("radius", 0)
            if radius <= 1:
                return "shadow-sm"
            elif radius <= 3:
                return "shadow"
            elif radius <= 5:
                return "shadow-md"
            elif radius <= 10:
                return "shadow-lg"
            elif radius <= 15:
                return "shadow-xl"
            else:
                return "shadow-2xl"
    return ""


def _layout_to_tailwind(spacing: List[Dict], node_name: str) -> List[str]:
    """布局转 Tailwind flex 类"""
    classes = []
    
    for sp in spacing:
        if sp.get("node") == node_name:
            layout_mode = sp.get("layoutMode", "")
            if layout_mode == "HORIZONTAL":
                classes.append("flex")
                classes.append("flex-row")
            elif layout_mode == "VERTICAL":
                classes.append("flex")
                classes.append("flex-col")
            
            # 对齐
            primary_align = sp.get("primaryAxisAlign", "")
            if primary_align == "CENTER":
                classes.append("justify-center")
            elif primary_align == "SPACE_BETWEEN":
                classes.append("justify-between")
            elif primary_align == "START":
                classes.append("justify-start")
            elif primary_align == "END":
                classes.append("justify-end")
            
            counter_align = sp.get("counterAxisAlign", "")
            if counter_align == "CENTER":
                classes.append("items-center")
            elif counter_align == "START":
                classes.append("items-start")
            elif counter_align == "END":
                classes.append("items-end")
    
    return classes


def _spacing_to_tailwind(spacing: List[Dict], node_name: str) -> List[str]:
    """间距转 Tailwind gap/padding 类"""
    classes = []
    
    for sp in spacing:
        if sp.get("node") == node_name:
            # gap
            gap = sp.get("gap", 0)
            if gap > 0:
                gap_class = _px_to_tailwind_gap(gap)
                if gap_class:
                    classes.append(gap_class)
            
            # padding
            padding = sp.get("padding", {})
            if padding:
                pt = padding.get("top", 0)
                pr = padding.get("right", 0)
                pb = padding.get("bottom", 0)
                pl = padding.get("left", 0)
                
                # 统一 padding
                if pt == pr == pb == pl and pt > 0:
                    p_class = _px_to_tailwind_padding(pt)
                    if p_class:
                        classes.append(p_class)
                else:
                    # 分别设置
                    if pt > 0:
                        classes.append(_px_to_tailwind_padding_pt(pt))
                    if pr > 0:
                        classes.append(_px_to_tailwind_padding_pr(pr))
                    if pb > 0:
                        classes.append(_px_to_tailwind_padding_pb(pb))
                    if pl > 0:
                        classes.append(_px_to_tailwind_padding_pl(pl))
    
    return classes


def _px_to_tailwind_gap(px: float) -> str:
    """像素转 gap 类"""
    if px <= 0:
        return ""
    # Tailwind gap scale
    gap_map = {4: "gap-1", 8: "gap-2", 12: "gap-3", 16: "gap-4", 20: "gap-5",
               24: "gap-6", 28: "gap-7", 32: "gap-8", 36: "gap-9", 40: "gap-10",
               44: "gap-11", 48: "gap-12"}
    return gap_map.get(int(px), f"gap-[{int(px)}px]")


def _px_to_tailwind_padding(px: float) -> str:
    """像素转 padding 类"""
    if px <= 0:
        return ""
    pad_map = {4: "p-1", 8: "p-2", 12: "p-3", 16: "p-4", 20: "p-5",
               24: "p-6", 28: "p-7", 32: "p-8", 36: "p-9", 40: "p-10",
               44: "p-11", 48: "p-12"}
    return pad_map.get(int(px), f"p-[{int(px)}px]")


def _px_to_tailwind_padding_pt(px: float) -> str:
    """像素转 pt 类"""
    return f"pt-[{int(px)}px]" if px > 0 else ""


def _px_to_tailwind_padding_pr(px: float) -> str:
    """像素转 pr 类"""
    return f"pr-[{int(px)}px]" if px > 0 else ""


def _px_to_tailwind_padding_pb(px: float) -> str:
    """像素转 pb 类"""
    return f"pb-[{int(px)}px]" if px > 0 else ""


def _px_to_tailwind_padding_pl(px: float) -> str:
    """像素转 pl 类"""
    return f"pl-[{int(px)}px]" if px > 0 else ""


def _position_to_tailwind(position: Dict[str, Any], responsive: bool) -> str:
    """位置转 Tailwind 类"""
    # 简化处理，只返回 absolute
    if position:
        return "absolute"
    return ""


def _wrap_in_html(content: str, include_cdn: bool) -> str:
    """包装成完整 HTML 文档"""
    cdn_script = """
  <script src="https://cdn.tailwindcss.com"></script>
""" if include_cdn else ""
    
    return f"""<!DOCTYPE html>
<html lang="zh-CN">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0">
  <title>Figma Export (Tailwind CSS)</title>{cdn_script}
</head>
<body class="min-h-screen bg-gray-50">
{content}
</body>
</html>"""
