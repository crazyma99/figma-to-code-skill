"""
Animation Generator
生成动画和过渡效果的 CSS 代码
Phase 4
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


# 预定义动画
PREDEFINED_ANIMATIONS = {
    "fade-in": {
        "name": "fadeIn",
        "keyframes": """
@keyframes fadeIn {
  from { opacity: 0; }
  to { opacity: 1; }
}""",
        "class": "animate-fade-in",
        "css": "animation: fadeIn 0.5s ease-in-out;"
    },
    "slide-in-left": {
        "name": "slideInLeft",
        "keyframes": """
@keyframes slideInLeft {
  from { transform: translateX(-100%); opacity: 0; }
  to { transform: translateX(0); opacity: 1; }
}""",
        "class": "animate-slide-in-left",
        "css": "animation: slideInLeft 0.5s ease-out;"
    },
    "slide-in-right": {
        "name": "slideInRight",
        "keyframes": """
@keyframes slideInRight {
  from { transform: translateX(100%); opacity: 0; }
  to { transform: translateX(0); opacity: 1; }
}""",
        "class": "animate-slide-in-right",
        "css": "animation: slideInRight 0.5s ease-out;"
    },
    "slide-in-up": {
        "name": "slideInUp",
        "keyframes": """
@keyframes slideInUp {
  from { transform: translateY(100%); opacity: 0; }
  to { transform: translateY(0); opacity: 1; }
}""",
        "class": "animate-slide-in-up",
        "css": "animation: slideInUp 0.5s ease-out;"
    },
    "slide-in-down": {
        "name": "slideInDown",
        "keyframes": """
@keyframes slideInDown {
  from { transform: translateY(-100%); opacity: 0; }
  to { transform: translateY(0); opacity: 1; }
}""",
        "class": "animate-slide-in-down",
        "css": "animation: slideInDown 0.5s ease-out;"
    },
    "scale-in": {
        "name": "scaleIn",
        "keyframes": """
@keyframes scaleIn {
  from { transform: scale(0); opacity: 0; }
  to { transform: scale(1); opacity: 1; }
}""",
        "class": "animate-scale-in",
        "css": "animation: scaleIn 0.3s ease-out;"
    },
    "bounce-in": {
        "name": "bounceIn",
        "keyframes": """
@keyframes bounceIn {
  0% { transform: scale(0.3); opacity: 0; }
  50% { transform: scale(1.05); }
  70% { transform: scale(0.9); }
  100% { transform: scale(1); opacity: 1; }
}""",
        "class": "animate-bounce-in",
        "css": "animation: bounceIn 0.6s ease-out;"
    },
    "pulse": {
        "name": "pulse",
        "keyframes": """
@keyframes pulse {
  0%, 100% { transform: scale(1); }
  50% { transform: scale(1.05); }
}""",
        "class": "animate-pulse",
        "css": "animation: pulse 2s ease-in-out infinite;"
    },
    "shake": {
        "name": "shake",
        "keyframes": """
@keyframes shake {
  0%, 100% { transform: translateX(0); }
  10%, 30%, 50%, 70%, 90% { transform: translateX(-5px); }
  20%, 40%, 60%, 80% { transform: translateX(5px); }
}""",
        "class": "animate-shake",
        "css": "animation: shake 0.5s ease-in-out;"
    },
    "float": {
        "name": "float",
        "keyframes": """
@keyframes float {
  0%, 100% { transform: translateY(0); }
  50% { transform: translateY(-10px); }
}""",
        "class": "animate-float",
        "css": "animation: float 3s ease-in-out infinite;"
    }
}

# 预定义过渡
PREDEFINED_TRANSITIONS = {
    "fast": "transition: all 0.15s ease;",
    "normal": "transition: all 0.3s ease;",
    "slow": "transition: all 0.5s ease;",
    "fade": "transition: opacity 0.3s ease;",
    "slide": "transition: transform 0.3s ease;",
    "scale": "transition: transform 0.2s ease-out;",
    "color": "transition: background-color 0.3s ease, color 0.3s ease;",
    "shadow": "transition: box-shadow 0.3s ease;",
    "all": "transition: all 0.3s cubic-bezier(0.4, 0, 0.2, 1);"
}


def generate_animation_css(
    design_data: Dict[str, Any],
    options: Optional[Dict[str, Any]] = None
) -> Dict[str, Any]:
    """
    生成动画 CSS 代码
    
    Args:
        design_data: figma-mcp-skill 的输出数据
        options: 生成选项
            - animations: 预定义动画列表 ["fade-in", "slide-in-up"]
            - transitions: 预定义过渡列表 ["normal", "fade"]
            - hoverEffects: 悬停效果 bool (默认 True)
            - includeKeyframes: 是否包含关键帧定义 (默认 True)
            - outputFormat: "css" | "tailwind" (默认 "css")
    
    Returns:
        dict: 生成结果
    """
    options = options or {}
    animations = options.get("animations", ["fade-in"])
    transitions = options.get("transitions", ["normal"])
    hover_effects = options.get("hoverEffects", True)
    include_keyframes = options.get("includeKeyframes", True)
    output_format = options.get("outputFormat", "css")
    
    warnings = []
    
    # 提取数据
    structure = design_data.get("structure", {})
    
    if not structure:
        return {
            "status": "error",
            "format": "animation",
            "code": {"component": "", "styles": ""},
            "warnings": ["No structure data provided"],
            "stats": {"lines_of_code": 0, "components_count": 0, "css_rules_count": 0}
        }
    
    # 分析节点树
    components = analyze_node_tree(structure)
    
    # 生成动画 CSS
    css_parts = []
    keyframes_parts = []
    class_map = {}
    
    # 1. 添加过渡
    for trans_name in transitions:
        trans_css = PREDEFINED_TRANSITIONS.get(trans_name)
        if trans_css:
            if output_format == "css":
                css_parts.append(f"/* Transition: {trans_name} */\n{trans_css}")
            else:
                # Tailwind 格式
                class_map[f"transition-{trans_name}"] = trans_css
    
    # 2. 添加动画
    for anim_name in animations:
        anim = PREDEFINED_ANIMATIONS.get(anim_name)
        if anim:
            if include_keyframes:
                keyframes_parts.append(anim["keyframes"])
            
            if output_format == "css":
                css_parts.append(f"/* Animation: {anim_name} */\n.{anim['class']} {{\n  {anim['css']}\n}}")
            else:
                class_map[anim["class"]] = anim["css"]
    
    # 3. 悬停效果
    if hover_effects:
        hover_css = _generate_hover_effects(components, output_format)
        if output_format == "css":
            # hover_css is a dict, convert to string
            for name, css in hover_css.items():
                css_parts.append(css)
        else:
            class_map.update(hover_css)
    
    # 4. 生成完整的 CSS
    keyframes_css = "\n\n".join(keyframes_parts) if keyframes_parts else ""
    
    if output_format == "css":
        styles_css = "\n\n".join(css_parts)
        full_css = f"""/* Animation & Transition Styles - Phase 4 */

{keyframes_css}

{styles_css}"""
    else:
        # Tailwind 格式 - 生成自定义 CSS
        full_css = _generate_tailwind_custom_css(class_map, keyframes_parts)
    
    # 生成 HTML 预览
    html_preview = _generate_animation_preview(animations, output_format)
    
    # 统计
    component_count = len([c for c in components if c["component"] != "unknown"])
    lines_of_code = len(full_css.split("\n"))
    css_rules_count = len(css_parts) + len(keyframes_parts)
    
    return {
        "status": "success",
        "format": "animation",
        "target": "animations.css",
        "code": {
            "component": html_preview,
            "styles": full_css,
            "metadata": {
                "animations": animations,
                "transitions": transitions,
                "hoverEffects": hover_effects,
                "outputFormat": output_format,
                "keyframesCount": len(keyframes_parts)
            }
        },
        "preview": {
            "html": html_preview[:500],
            "css": full_css[:500]
        },
        "warnings": warnings,
        "stats": {
            "lines_of_code": lines_of_code,
            "components_count": component_count,
            "css_rules_count": css_rules_count
        }
    }


def _generate_hover_effects(
    components: List[Dict[str, Any]],
    output_format: str
) -> Dict[str, str]:
    """
    生成悬停效果
    """
    hover_styles = {}
    
    # 通用悬停效果
    common_hovers = {
        "hover-scale": {
            "css": "transition: transform 0.2s ease;\n  &:hover { transform: scale(1.05); }",
            "tailwind": "transition-transform hover:scale-105"
        },
        "hover-shadow": {
            "css": "transition: box-shadow 0.3s ease;\n  &:hover { box-shadow: 0 10px 25px rgba(0,0,0,0.2); }",
            "tailwind": "transition-shadow hover:shadow-xl"
        },
        "hover-lift": {
            "css": "transition: transform 0.2s ease, box-shadow 0.2s ease;\n  &:hover { transform: translateY(-4px); box-shadow: 0 8px 20px rgba(0,0,0,0.15); }",
            "tailwind": "transition-all hover:-translate-y-1 hover:shadow-lg"
        },
        "hover-opacity": {
            "css": "transition: opacity 0.2s ease;\n  &:hover { opacity: 0.8; }",
            "tailwind": "transition-opacity hover:opacity-80"
        },
        "hover-brightness": {
            "css": "transition: filter 0.2s ease;\n  &:hover { filter: brightness(1.1); }",
            "tailwind": "transition-filter hover:brightness-110"
        }
    }
    
    for name, effect in common_hovers.items():
        if output_format == "css":
            hover_styles[name] = f".{name.replace('-', '_')} {{\n  {effect['css']}\n}}"
        else:
            hover_styles[name] = effect['tailwind']
    
    return hover_styles


def _generate_tailwind_custom_css(
    class_map: Dict[str, str],
    keyframes_parts: List[str]
) -> str:
    """
    生成 Tailwind 自定义 CSS
    """
    parts = []
    
    # 添加关键帧
    if keyframes_parts:
        parts.append("\n".join(keyframes_parts))
    
    # 添加自定义类
    for cls, css in class_map.items():
        parts.append(f".{cls} {{ {css} }}")
    
    return "\n\n".join(parts)


def _generate_animation_preview(
    animations: List[str],
    output_format: str
) -> str:
    """
    生成动画预览 HTML
    """
    anim_classes = []
    for anim_name in animations:
        anim = PREDEFINED_ANIMATIONS.get(anim_name)
        if anim:
            if output_format == "css":
                anim_classes.append(anim["class"])
            else:
                anim_classes.append(anim["class"])
    
    classes = " ".join(anim_classes) if anim_classes else "animate-fade-in"
    
    return f"""<!DOCTYPE html>
<html lang="zh-CN">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0">
  <title>Animation Preview</title>
  <style>
    /* Animation styles would be loaded here */
    .preview-box {{
      width: 200px;
      height: 100px;
      background: #3B82F6;
      border-radius: 8px;
      margin: 20px;
    }}
  </style>
</head>
<body>
  <div class="preview-box {classes}">
    Animated Element
  </div>
</body>
</html>"""


def get_available_animations() -> List[str]:
    """获取可用的动画列表"""
    return list(PREDEFINED_ANIMATIONS.keys())


def get_available_transitions() -> List[str]:
    """获取可用的过渡列表"""
    return list(PREDEFINED_TRANSITIONS.keys())


def generate_custom_keyframe(
    name: str,
    keyframe_rules: Dict[str, Dict[str, str]]
) -> str:
    """
    生成自定义关键帧
    
    Args:
        name: 动画名称
        keyframe_rules: {百分比: {属性: 值}}
            例: {"0%": {"opacity": "0"}, "100%": {"opacity": "1"}}
    
    Returns:
        CSS 关键帧定义
    """
    rules = []
    for percentage, props in sorted(keyframe_rules.items(), key=lambda x: float(x[0].rstrip('%'))):
        prop_css = "; ".join([f"{k}: {v}" for k, v in props.items()])
        rules.append(f"  {percentage} {{ {prop_css}; }}")
    
    keyframe_css = "\n".join(rules)
    return f"@keyframes {name} {{\n{keyframe_css}\n}}"
