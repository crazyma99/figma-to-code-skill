"""
Layout Processor
将 Figma auto-layout 转换为 CSS Flexbox/Grid
"""

from typing import Dict, List, Optional, Any
from dataclasses import dataclass


@dataclass
class LayoutResult:
    """布局处理结果"""
    display: str  # flex | grid | block
    flex_direction: Optional[str] = None
    justify_content: Optional[str] = None
    align_items: Optional[str] = None
    gap: Optional[str] = None
    padding: Optional[Dict[str, str]] = None
    grid_template_columns: Optional[str] = None
    grid_template_rows: Optional[str] = None


# Figma layoutMode -> CSS display
LAYOUT_MODE_MAP = {
    "HORIZONTAL": "flex",
    "VERTICAL": "flex",
    "NONE": "block"
}

# Figma primaryAxisAlign -> CSS justify-content
PRIMARY_ALIGN_MAP = {
    "MIN": "flex-start",
    "CENTER": "center",
    "MAX": "flex-end",
    "SPACE_BETWEEN": "space-between",
    "SPACE_EVENLY": "space-evenly",
    "SPACE_AROUND": "space-around"
}

# Figma counterAxisAlign -> CSS align-items
COUNTER_ALIGN_MAP = {
    "MIN": "flex-start",
    "CENTER": "center",
    "MAX": "flex-end",
    "BASELINE": "baseline",
    "STRETCH": "stretch"
}

# Figma layoutMode -> CSS flex-direction
FLEX_DIRECTION_MAP = {
    "HORIZONTAL": "row",
    "VERTICAL": "column"
}


def process_spacing(spacing_info: Dict[str, Any]) -> LayoutResult:
    """
    处理间距信息，生成 CSS 布局属性
    
    Args:
        spacing_info: figma-mcp-skill 的 spacing 输出
    
    Returns:
        LayoutResult 对象
    """
    layout_mode = spacing_info.get("layoutMode", "NONE")
    display = LAYOUT_MODE_MAP.get(layout_mode, "block")
    
    result = LayoutResult(display=display)
    
    # Flexbox 布局
    if display == "flex":
        # flex-direction
        result.flex_direction = FLEX_DIRECTION_MAP.get(layout_mode, "row")
        
        # justify-content (主轴对齐)
        primary_align = spacing_info.get("primaryAxisAlign")
        if primary_align:
            result.justify_content = PRIMARY_ALIGN_MAP.get(primary_align, "flex-start")
        
        # align-items (交叉轴对齐)
        counter_align = spacing_info.get("counterAxisAlign")
        if counter_align:
            result.align_items = COUNTER_ALIGN_MAP.get(counter_align, "stretch")
        
        # gap (间距)
        gap = spacing_info.get("gap")
        if gap is not None:
            result.gap = f"{gap}px"
    
    # padding
    padding = spacing_info.get("padding")
    if padding:
        result.padding = {
            "top": f"{padding.get('top', 0)}px",
            "right": f"{padding.get('right', 0)}px",
            "bottom": f"{padding.get('bottom', 0)}px",
            "left": f"{padding.get('left', 0)}px"
        }
    
    return result


def generate_css_from_layout(layout: LayoutResult) -> str:
    """
    将 LayoutResult 转换为 CSS 字符串
    
    Args:
        layout: LayoutResult 对象
    
    Returns:
        CSS 样式字符串
    """
    lines = []
    
    lines.append(f"display: {layout.display};")
    
    if layout.flex_direction:
        lines.append(f"flex-direction: {layout.flex_direction};")
    
    if layout.justify_content:
        lines.append(f"justify-content: {layout.justify_content};")
    
    if layout.align_items:
        lines.append(f"align-items: {layout.align_items};")
    
    if layout.gap:
        lines.append(f"gap: {layout.gap};")
    
    if layout.padding:
        top = layout.padding.get("top", "0")
        right = layout.padding.get("right", "0")
        bottom = layout.padding.get("bottom", "0")
        left = layout.padding.get("left", "0")
        lines.append(f"padding: {top} {right} {bottom} {left};")
    
    if layout.grid_template_columns:
        lines.append(f"grid-template-columns: {layout.grid_template_columns};")
    
    if layout.grid_template_rows:
        lines.append(f"grid-template-rows: {layout.grid_template_rows};")
    
    return "\n".join(lines)


def build_flex_container_css(spacing_info: Dict[str, Any]) -> str:
    """
    便捷函数：直接从 spacing_info 生成 Flexbox 容器 CSS
    
    Args:
        spacing_info: figma-mcp-skill 的 spacing 输出
    
    Returns:
        CSS 样式字符串
    """
    layout = process_spacing(spacing_info)
    return generate_css_from_layout(layout)
