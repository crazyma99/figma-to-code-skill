"""
Responsive Processor
处理响应式设计相关的转换
Phase 3
"""

from typing import Dict, List, Any, Optional, Tuple
import math


# 响应式断点配置
BREAKPOINTS = {
    "sm": 640,
    "md": 768,
    "lg": 1024,
    "xl": 1280,
    "2xl": 1536
}


def generate_responsive_classes(
    base_width: float,
    base_height: float,
    target_breakpoints: Optional[List[str]] = None
) -> Dict[str, str]:
    """
    根据基准尺寸生成响应式类名
    
    Args:
        base_width: 基准宽度 (px)
        base_height: 基准高度 (px)
        target_breakpoints: 目标断点列表，默认为 ["md", "lg", "xl"]
    
    Returns:
        dict: 各断点对应的 Tailwind 类名
    """
    if target_breakpoints is None:
        target_breakpoints = ["md", "lg", "xl"]
    
    result = {}
    
    for bp in target_breakpoints:
        bp_width = BREAKPOINTS.get(bp)
        if not bp_width:
            continue
        
        # 计算缩放比例
        scale = bp_width / base_width if base_width > 0 else 1
        
        # 生成响应式类名
        w_scaled = int(base_width * scale)
        h_scaled = int(base_height * scale)
        
        result[bp] = {
            "width": f"{bp}:w-[{w_scaled}px]",
            "height": f"{bp}:h-[{h_scaled}px]",
            "scale": round(scale, 2)
        }
    
    return result


def calculate_responsive_grid(
    total_width: float,
    column_count: int = 12,
    gap: float = 16
) -> Dict[str, Any]:
    """
    计算响应式网格系统
    
    Args:
        total_width: 总宽度
        column_count: 列数 (默认 12)
        gap: 间距 (px)
    
    Returns:
        dict: 网格配置
    """
    column_width = (total_width - gap * (column_count - 1)) / column_count
    
    return {
        "columns": column_count,
        "gap": gap,
        "column_width": round(column_width, 2),
        "total_width": total_width,
        "tailwind_grid": f"grid grid-cols-{column_count} gap-{int(gap // 4)}" if gap % 4 == 0 else f"grid grid-cols-{column_count} gap-[{int(gap)}px]"
    }


def adapt_layout_for_mobile(
    structure: Dict[str, Any],
    mobile_width: float = 375
) -> Dict[str, Any]:
    """
    将桌面布局适配为移动端布局
    
    Args:
        structure: Figma 结构数据
        mobile_width: 移动端目标宽度
    
    Returns:
        dict: 适配后的布局建议
    """
    original_width = structure.get("width", 0)
    original_height = structure.get("height", 0)
    
    if original_width <= 0:
        return {"error": "Invalid original width"}
    
    # 计算缩放比例
    scale = mobile_width / original_width
    
    # 适配建议
    suggestions = {
        "original": {
            "width": original_width,
            "height": original_height
        },
        "mobile": {
            "width": mobile_width,
            "height": round(original_height * scale, 2)
        },
        "scale": round(scale, 2),
        "recommendations": []
    }
    
    # 检查布局模式
    layout_mode = None
    for sp in structure.get("children", []):
        if isinstance(sp, dict) and sp.get("layoutMode"):
            layout_mode = sp.get("layoutMode")
            break
    
    if layout_mode == "HORIZONTAL":
        suggestions["recommendations"].append({
            "type": "layout",
            "action": "Change horizontal layout to vertical stack",
            "reason": "Mobile screens are narrow, vertical stacking improves readability"
        })
    
    # 检查元素宽度
    children = structure.get("children", [])
    wide_elements = []
    for child in children:
        if isinstance(child, dict):
            child_width = child.get("width", 0)
            if child_width > mobile_width:
                wide_elements.append({
                    "name": child.get("name", "Unknown"),
                    "width": child_width,
                    "recommendation": "Scale down or wrap"
                })
    
    if wide_elements:
        suggestions["recommendations"].append({
            "type": "elements",
            "action": "Scale or wrap wide elements",
            "details": wide_elements
        })
    
    # 检查字体大小
    suggestions["recommendations"].append({
        "type": "typography",
        "action": "Ensure minimum font size of 16px for body text",
        "reason": "Prevent zoom on mobile devices"
    })
    
    return suggestions


def generate_media_queries(
    base_styles: Dict[str, str],
    responsive_rules: Dict[str, Dict[str, str]]
) -> str:
    """
    生成 CSS 媒体查询
    
    Args:
        base_styles: 基准样式 {property: value}
        responsive_rules: 响应式规则 {breakpoint: {property: value}}
    
    Returns:
        str: 完整的 CSS 样式块
    """
    css_parts = []
    
    # 基准样式
    base_css = ";\n".join([f"  {k}: {v}" for k, v in base_styles.items()])
    css_parts.append(base_css)
    
    # 响应式样式
    for bp, rules in responsive_rules.items():
        bp_width = BREAKPOINTS.get(bp)
        if not bp_width:
            continue
        
        media_css = ";\n    ".join([f"{k}: {v}" for k, v in rules.items()])
        css_parts.append(f"  @media (min-width: {bp_width}px) {{\n    {media_css}\n  }}")
    
    return "{\n" + ";\n".join(css_parts) + ";\n}"


def get_tailwind_responsive_classes(
    base_classes: List[str],
    breakpoints: Optional[List[str]] = None
) -> List[str]:
    """
    将基础类名扩展为响应式类名
    
    Args:
        base_classes: 基准类名列表 ["w-full", "flex-col"]
        breakpoints: 断点列表 ["sm", "md", "lg"]
    
    Returns:
        list: 包含响应式变体的类名列表
    """
    if breakpoints is None:
        breakpoints = ["sm", "md", "lg"]
    
    # 不需要响应式变体的类
    skip_responsive = ["relative", "absolute", "fixed", "sticky", "hidden", "block", "flex", "grid"]
    
    result = []
    for cls in base_classes:
        # 添加基准类
        result.append(cls)
        
        # 为需要响应式的类添加变体
        if not any(skip in cls for skip in skip_responsive):
            for bp in breakpoints:
                result.append(f"{bp}:{cls}")
    
    return result


def optimize_for_viewport(
    elements: List[Dict[str, Any]],
    viewport_width: float,
    min_touch_target: float = 44
) -> List[Dict[str, Any]]:
    """
    优化元素以适应视口
    
    Args:
        elements: 元素列表
        viewport_width: 视口宽度
        min_touch_target: 最小触摸目标尺寸 (px)
    
    Returns:
        list: 优化后的元素列表
    """
    optimized = []
    
    for elem in elements:
        width = elem.get("width", 0)
        height = elem.get("height", 0)
        
        # 检查是否需要调整
        suggestions = []
        
        if width > viewport_width:
            suggestions.append(f"Width {width}px exceeds viewport, max recommended: {viewport_width}px")
        
        if width < min_touch_target and height < min_touch_target:
            suggestions.append(f"Touch target too small ({width}x{height}), minimum: {min_touch_target}x{min_touch_target}px")
        
        optimized.append({
            **elem,
            "responsive_suggestions": suggestions,
            "needs_optimization": len(suggestions) > 0
        })
    
    return optimized
