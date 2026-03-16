"""
Style Processor
将 Figma 颜色/效果/透明度转换为 CSS 样式
"""

from typing import Dict, List, Optional, Any
from dataclasses import dataclass


@dataclass
class StyleResult:
    """样式处理结果"""
    background: Optional[str] = None
    color: Optional[str] = None
    border: Optional[str] = None
    border_radius: Optional[str] = None
    box_shadow: Optional[str] = None
    opacity: Optional[str] = None
    filter: Optional[str] = None


# Figma effect type -> CSS property
EFFECT_TYPE_MAP = {
    "DROP_SHADOW": "box-shadow",
    "INNER_SHADOW": "box-shadow",
    "LAYER_BLUR": "filter",
    "BACKGROUND_BLUR": "backdrop-filter"
}


def process_colors(colors: List[Dict[str, Any]], node_name: Optional[str] = None) -> Dict[str, str]:
    """
    处理颜色信息
    
    Args:
        colors: figma-mcp-skill 的 colors 输出
        node_name: 可选，只处理指定节点的颜色
    
    Returns:
        dict: {"background": "#hex", "color": "#hex"}
    """
    result = {}
    
    for color_info in colors:
        # 如果指定了 node_name，只处理匹配的节点
        if node_name and color_info.get("node") != node_name:
            continue
        
        hex_color = color_info.get("hex")
        role = color_info.get("role", "fill")
        
        if not hex_color:
            continue
        
        if role == "fill":
            result["background"] = hex_color
        elif role == "stroke":
            result["border_color"] = hex_color
        elif role == "background":
            result["background"] = hex_color
    
    return result


def process_effects(effects: List[Dict[str, Any]], node_name: Optional[str] = None) -> Dict[str, str]:
    """
    处理效果信息（阴影、模糊）
    
    Args:
        effects: figma-mcp-skill 的 effects 输出
        node_name: 可选，只处理指定节点的效果
    
    Returns:
        dict: {"box-shadow": "...", "filter": "..."}
    """
    result = {}
    shadows = []
    
    for effect in effects:
        # 如果指定了 node_name，只处理匹配的节点
        if node_name and effect.get("node") != node_name:
            continue
        
        effect_type = effect.get("type")
        
        if effect_type == "DROP_SHADOW":
            # box-shadow: offset-x offset-y blur-radius spread-radius color
            offset_x = effect.get("offset_x", 0)
            offset_y = effect.get("offset_y", 0)
            radius = effect.get("radius", 0)
            spread = effect.get("spread", 0)
            color = effect.get("hex") or effect.get("color", "rgba(0,0,0,0.25)")
            shadow = f"{offset_x}px {offset_y}px {radius}px {spread}px {color}"
            shadows.append(shadow)
        
        elif effect_type == "INNER_SHADOW":
            # box-shadow with inset
            offset_x = effect.get("offset_x", 0)
            offset_y = effect.get("offset_y", 0)
            radius = effect.get("radius", 0)
            spread = effect.get("spread", 0)
            color = effect.get("hex") or effect.get("color", "rgba(0,0,0,0.25)")
            shadow = f"{offset_x}px {offset_y}px {radius}px {spread}px {color} inset"
            shadows.append(shadow)
        
        elif effect_type == "LAYER_BLUR":
            # filter: blur()
            radius = effect.get("radius", 0)
            result["filter"] = f"blur({radius}px)"
        
        elif effect_type == "BACKGROUND_BLUR":
            # backdrop-filter: blur()
            radius = effect.get("radius", 0)
            result["backdrop-filter"] = f"blur({radius}px)"
    
    if shadows:
        result["box-shadow"] = ", ".join(shadows)
    
    return result


def process_opacity(opacities: List[Dict[str, Any]], node_name: Optional[str] = None) -> Dict[str, str]:
    """
    处理透明度信息
    
    Args:
        opacities: figma-mcp-skill 的 opacities 输出
        node_name: 可选，只处理指定节点的透明度
    
    Returns:
        dict: {"opacity": "0.8"}
    """
    result = {}
    
    for opacity_info in opacities:
        # 如果指定了 node_name，只处理匹配的节点
        if node_name and opacity_info.get("node") != node_name:
            continue
        
        opacity = opacity_info.get("opacity")
        if opacity is not None:
            result["opacity"] = str(opacity)
            break  # 取第一个匹配的
    
    return result


def process_structure_style(structure: Dict[str, Any]) -> Dict[str, str]:
    """
    从节点结构中提取内联样式
    
    Args:
        structure: figma-mcp-skill 的 structure 输出中的单个节点
    
    Returns:
        dict: CSS 样式属性
    """
    styles = {}
    
    # 尺寸
    width = structure.get("width")
    height = structure.get("height")
    if width:
        styles["width"] = f"{width}px"
    if height:
        styles["height"] = f"{height}px"
    
    # 位置
    x = structure.get("x")
    y = structure.get("y")
    if x is not None and y is not None:
        styles["position"] = "absolute"
        styles["left"] = f"{x}px"
        styles["top"] = f"{y}px"
    
    # 圆角
    corner_radius = structure.get("cornerRadius")
    if corner_radius is not None:
        styles["border-radius"] = f"{corner_radius}px"
    
    # 透明度
    opacity = structure.get("opacity")
    if opacity is not None and opacity < 1.0:
        styles["opacity"] = str(opacity)
    
    # 修复 badge/弹出元素：父容器允许溢出，防止裁剪
    node_name = structure.get("name", "").lower()
    if "badge" in node_name or "notification" in node_name:
        styles["z-index"] = "5"
    
    # 对于包含 badge 的图标容器，允许溢出
    parent_name = ""  # 无法获取父节点名称，我们通过猜测修复
    if "icon" in node_name and "thumb" in node_name:
        styles["overflow"] = "visible"
    
    # fills (填充颜色)
    fills = structure.get("fills", [])
    if fills and isinstance(fills, list):
        for fill in fills:
            if fill.get("type") == "SOLID":
                color = fill.get("color", {})
                r = int(color.get("r", 0) * 255)
                g = int(color.get("g", 0) * 255)
                b = int(color.get("b", 0) * 255)
                a = color.get("a", 1.0)
                if a == 1.0:
                    styles["background"] = f"rgb({r}, {g}, {b})"
                else:
                    styles["background"] = f"rgba({r}, {g}, {b}, {a})"
    
    # strokes (边框)
    strokes = structure.get("strokes", [])
    if strokes and isinstance(strokes, list):
        for stroke in strokes:
            if stroke.get("type") == "SOLID":
                color = stroke.get("color", {})
                r = int(color.get("r", 0) * 255)
                g = int(color.get("g", 0) * 255)
                b = int(color.get("b", 0) * 255)
                styles["border-color"] = f"rgb({r}, {g}, {b})"
                styles["border-style"] = "solid"
                # 假设 strokeWeight 为 1
                styles["border-width"] = "1px"
    
    return styles


def merge_all_styles(
    structure_style: Dict[str, str],
    colors_style: Dict[str, str],
    effects_style: Dict[str, str],
    opacity_style: Dict[str, str]
) -> Dict[str, str]:
    """
    合并所有样式，后面的覆盖前面的
    
    Args:
        structure_style: 从结构提取的样式
        colors_style: 从颜色提取的样式
        effects_style: 从效果提取的样式
        opacity_style: 从透明度提取的样式
    
    Returns:
        合并后的样式字典
    """
    merged = {}
    merged.update(structure_style)
    merged.update(colors_style)
    merged.update(effects_style)
    merged.update(opacity_style)
    return merged


def generate_css_from_styles(styles: Dict[str, str]) -> str:
    """
    将样式字典转换为 CSS 字符串
    
    Args:
        styles: 样式字典
    
    Returns:
        CSS 样式字符串
    """
    lines = []
    for prop, value in styles.items():
        if value:
            lines.append(f"{prop}: {value};")
    return "\n".join(lines)
