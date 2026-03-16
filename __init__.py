"""
Figma-to-Code Skill
将 Figma 设计数据转换为前端代码

Phase 1 MVP:
- HTML/CSS 生成器
- 基本布局转换（auto-layout → Flexbox）
- 颜色/圆角/阴影转换
- 输入数据验证
"""

from typing import Dict, Any, Optional

# 使用相对导入（作为包使用时）
try:
    from .generators.html_generator import generate_html
    from .generators.react_generator import generate_react
    from .generators.vue_generator import generate_vue
    from .generators.tailwind_generator import generate_tailwind
    from .generators.animation_generator import generate_animation_css
    from .processors.layout_processor import process_spacing, build_flex_container_css
    from .processors.style_processor import (
        process_colors,
        process_effects,
        process_opacity,
        process_structure_style
    )
    from .processors.component_processor import analyze_node_tree
except ImportError:
    # 直接运行时使用绝对导入
    import sys
    import os
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
    from generators.html_generator import generate_html
    from generators.react_generator import generate_react
    from generators.vue_generator import generate_vue
    from generators.tailwind_generator import generate_tailwind
    from generators.animation_generator import generate_animation_css
    from processors.layout_processor import process_spacing, build_flex_container_css
    from processors.style_processor import (
        process_colors,
        process_effects,
        process_opacity,
        process_structure_style
    )
    from processors.component_processor import analyze_node_tree


__version__ = "1.0.0"
__author__ = "亏贼马的强壮大龙虾 🦞"


def generate(design_data: Dict[str, Any], format: str = "html", options: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
    """
    主入口函数：从设计数据生成代码
    
    Args:
        design_data: figma-mcp-skill 的输出数据
        format: 输出格式 ("html", "react", "vue", "tailwind")
        options: 生成选项
    
    Returns:
        dict: 生成结果
    
    Example:
        >>> from skills.figma_mcp import get_node_structure, get_colors
        >>> structure = get_node_structure("https://www.figma.com/...")
        >>> colors = get_colors("https://www.figma.com/...")
        >>> from skills.figma_to_code import generate
        >>> result = generate({"structure": structure, "colors": colors}, format="html")
        >>> print(result["code"]["component"])
    """
    options = options or {}
    
    if format == "html":
        return generate_html(design_data, options)
    elif format == "react":
        return generate_react(design_data, options)
    elif format == "vue":
        return generate_vue(design_data, options)
    elif format == "tailwind":
        return generate_tailwind(design_data, options)
    elif format == "animation":
        return generate_animation_css(design_data, options)
    else:
        return {
            "status": "error",
            "format": format,
            "code": {"component": "", "styles": ""},
            "warnings": [f"Format '{format}' not supported. Available: html, react, vue, tailwind, animation"],
            "stats": {"lines_of_code": 0, "components_count": 0, "css_rules_count": 0}
        }


def validate_input(design_data: Dict[str, Any]) -> Dict[str, Any]:
    """
    验证输入数据是否符合规范
    
    Args:
        design_data: 输入数据
    
    Returns:
        dict: {"valid": bool, "errors": list}
    """
    errors = []
    
    if not isinstance(design_data, dict):
        return {"valid": False, "errors": ["Input must be a dictionary"]}
    
    # 检查必需字段
    if "structure" not in design_data:
        errors.append("Missing required field: 'structure'")
    
    # 检查 structure 格式
    structure = design_data.get("structure", {})
    if structure:
        if not isinstance(structure, dict):
            errors.append("'structure' must be a dictionary")
        elif "name" not in structure or "type" not in structure:
            errors.append("'structure' must contain 'name' and 'type' fields")
    
    # 检查可选字段类型
    for field in ["colors", "effects", "spacing", "opacities"]:
        value = design_data.get(field)
        if value is not None and not isinstance(value, list):
            errors.append(f"'{field}' must be a list")
    
    return {
        "valid": len(errors) == 0,
        "errors": errors
    }


def get_info() -> Dict[str, Any]:
    """
    获取技能信息
    
    Returns:
        dict: 技能元数据
    """
    return {
        "name": "figma-to-code",
        "version": __version__,
        "author": __author__,
        "description": "将 Figma 设计数据转换为前端代码",
        "phase": "Phase 4",
        "supported_formats": ["html", "react", "vue", "tailwind", "animation"],
        "capabilities": [
            "HTML/CSS 生成",
            "React 组件生成",
            "Vue 单文件组件生成",
            "Tailwind CSS 生成",
            "动画/过渡效果生成",
            "响应式设计支持",
            "布局转换（Flexbox）",
            "颜色/圆角/阴影转换",
            "组件识别",
            "输入数据验证",
            "TypeScript 支持",
            "CSS Modules 支持"
        ]
    }
