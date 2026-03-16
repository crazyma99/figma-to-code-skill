"""
Component Processor
识别 UI 组件类型（按钮/卡片/输入框等）
"""

from typing import Dict, List, Optional, Any
from dataclasses import dataclass

try:
    from processors.layout_processor import process_spacing, generate_css_from_layout
except ImportError:
    import sys
    import os
    sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))


@dataclass
class ComponentInfo:
    """组件信息"""
    component_type: str  # button, card, input, text, image, container, etc.
    tag: str  # HTML tag
    name: str  # 组件名称
    is_interactive: bool  # 是否可交互
    props: Dict[str, Any]  # 组件属性


# 关键词匹配规则
BUTTON_KEYWORDS = ["button", "btn", "submit", "click", "press", "confirm", "cancel"]
INPUT_KEYWORDS = ["input", "text field", "textfield", "form", "search", "email", "password"]
CARD_KEYWORDS = ["card", "panel", "box", "container", "item", "tile"]
IMAGE_KEYWORDS = ["image", "img", "photo", "picture", "avatar", "icon"]
TEXT_KEYWORDS = ["text", "label", "title", "heading", "paragraph", "description"]
NAV_KEYWORDS = ["nav", "navbar", "navigation", "menu", "header", "footer", "tab"]


def guess_component_type(name: str, node_type: str, structure: Dict[str, Any]) -> ComponentInfo:
    """
    根据节点名称和结构猜测组件类型
    
    Args:
        name: 节点名称
        node_type: Figma 节点类型 (FRAME, RECTANGLE, TEXT, etc.)
        structure: 节点结构信息
    
    Returns:
        ComponentInfo 对象
    """
    name_lower = name.lower()
    width = structure.get("width", 0)
    height = structure.get("height", 0)
    corner_radius = structure.get("cornerRadius", 0)
    children = structure.get("children", [])
    
    # 文本节点
    if node_type == "TEXT":
        return ComponentInfo(
            component_type="text",
            tag="span",
            name=name,
            is_interactive=False,
            props={"text": True}
        )
    
    # 图片/图标
    if any(keyword in name_lower for keyword in IMAGE_KEYWORDS):
        return ComponentInfo(
            component_type="image",
            tag="img",
            name=name,
            is_interactive=False,
            props={"alt": name}
        )
    
    # 按钮检测
    if _is_button(name_lower, width, height, corner_radius, children):
        return ComponentInfo(
            component_type="button",
            tag="button",
            name=name,
            is_interactive=True,
            props={"type": "button"}
        )
    
    # 输入框检测
    if any(keyword in name_lower for keyword in INPUT_KEYWORDS):
        return ComponentInfo(
            component_type="input",
            tag="input",
            name=name,
            is_interactive=True,
            props={"type": "text", "placeholder": name}
        )
    
    # 卡片检测
    if any(keyword in name_lower for keyword in CARD_KEYWORDS):
        return ComponentInfo(
            component_type="card",
            tag="div",
            name=name,
            is_interactive=False,
            props={"className": "card"}
        )
    
    # 导航检测
    if any(keyword in name_lower for keyword in NAV_KEYWORDS):
        return ComponentInfo(
            component_type="navigation",
            tag="nav",
            name=name,
            is_interactive=True,
            props={}
        )
    
    # 容器（FRAME 或 GROUP）
    if node_type in ["FRAME", "GROUP", "COMPONENT", "INSTANCE"]:
        return ComponentInfo(
            component_type="container",
            tag="div",
            name=name,
            is_interactive=False,
            props={}
        )
    
    # 默认：矩形容器
    if node_type == "RECTANGLE":
        return ComponentInfo(
            component_type="container",
            tag="div",
            name=name,
            is_interactive=False,
            props={}
        )
    
    # 兜底
    return ComponentInfo(
        component_type="unknown",
        tag="div",
        name=name,
        is_interactive=False,
        props={}
    )


def _is_button(name: str, width: float, height: float, corner_radius: float, children: List) -> bool:
    """
    判断是否为按钮
    
    按钮特征：
    1. 名称包含 button/btn 等关键词
    2. 宽高比接近（不太宽或太窄）
    3. 有圆角
    4. 子元素少（通常是文本）
    """
    # 名称匹配
    if any(keyword in name for keyword in BUTTON_KEYWORDS):
        return True
    
    # 尺寸特征：典型按钮尺寸
    if 40 <= height <= 80 and 60 <= width <= 300:
        # 有圆角
        if corner_radius > 0:
            # 子元素少
            if len(children) <= 2:
                return True
    
    return False


def analyze_node_tree(structure: Dict[str, Any], depth: int = 0) -> List[Dict[str, Any]]:
    """
    递归分析节点树，生成组件列表
    
    Args:
        structure: 节点结构
        depth: 当前深度
    
    Returns:
        组件信息列表，包含层级信息
    """
    results = []
    
    name = structure.get("name", "")
    node_type = structure.get("type", "")
    node_id = structure.get("id", "")
    
    # 分析当前节点
    component = guess_component_type(name, node_type, structure)
    
    results.append({
        "depth": depth,
        "id": node_id,
        "name": name,
        "type": node_type,
        "component": component.component_type,
        "tag": component.tag,
        "is_interactive": component.is_interactive,
        "props": component.props,
        "structure": {
            "x": structure.get("x"),
            "y": structure.get("y"),
            "width": structure.get("width"),
            "height": structure.get("height"),
            "cornerRadius": structure.get("cornerRadius"),
            "opacity": structure.get("opacity")
        }
    })
    
    # 递归处理子节点
    children = structure.get("children", [])
    if children:
        for child in children:
            if isinstance(child, dict):
                results.extend(analyze_node_tree(child, depth + 1))
    
    return results


def get_semantic_html_tag(component_type: str) -> str:
    """
    获取语义化 HTML 标签
    
    Args:
        component_type: 组件类型
    
    Returns:
        HTML 标签名
    """
    tag_map = {
        "button": "button",
        "input": "input",
        "text": "p",  # 默认用 p，具体看文本类型
        "image": "img",
        "card": "div",
        "container": "div",
        "navigation": "nav",
        "unknown": "div"
    }
    return tag_map.get(component_type, "div")
