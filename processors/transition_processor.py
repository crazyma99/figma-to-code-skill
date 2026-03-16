"""
Transition Processor
处理设计稿中的过渡和动画相关数据
Phase 4
"""

from typing import Dict, List, Any, Optional
import re


def detect_animation_candidates(
    structure: Dict[str, Any],
    effects: List[Dict],
    spacing: List[Dict]
) -> List[Dict[str, Any]]:
    """
    从设计稿中检测可能的动画候选元素
    
    Args:
        structure: Figma 结构数据
        effects: 效果数据
        spacing: 间距数据
    
    Returns:
        list: 动画候选元素列表
    """
    candidates = []
    
    # 递归遍历节点
    def _traverse(node: Dict, path: str = ""):
        node_name = node.get("name", "")
        node_type = node.get("type", "")
        node_id = node.get("id", "")
        
        current_path = f"{path}/{node_name}" if path else node_name
        
        # 检查动画线索
        animation_hints = _check_animation_hints(node_name, node_type, effects, node_name)
        
        if animation_hints:
            candidates.append({
                "node": node_name,
                "type": node_type,
                "path": current_path,
                "hints": animation_hints,
                "suggested_animation": _suggest_animation(animation_hints)
            })
        
        # 处理子节点
        children = node.get("children", [])
        for child in children:
            if isinstance(child, dict):
                _traverse(child, current_path)
    
    _traverse(structure)
    return candidates


def _check_animation_hints(
    node_name: str,
    node_type: str,
    effects: List[Dict],
    node_id: str
) -> List[str]:
    """
    检查节点的动画线索
    """
    hints = []
    name_lower = node_name.lower()
    
    # 1. 名称暗示
    animation_keywords = [
        "button", "btn", "cta", "call-to-action",
        "card", "modal", "popup", "dialog",
        "loader", "spinner", "loading",
        "slide", "scroll", "carousel",
        "hover", "click", "tap",
        "icon", "badge", "notification",
        "header", "navbar", "menu",
        "fade", "pulse", "bounce", "shake"
    ]
    
    for keyword in animation_keywords:
        if keyword in name_lower:
            hints.append(f"name_contains:{keyword}")
    
    # 2. 类型暗示
    if node_type == "TEXT":
        hints.append("type:text")
    elif node_type == "FRAME":
        hints.append("type:frame")
    elif node_type == "GROUP":
        hints.append("type:group")
    elif node_type == "INSTANCE":
        hints.append("type:instance")
    
    # 3. 效果暗示
    for effect in effects:
        if effect.get("node") == node_name:
            effect_type = effect.get("type", "")
            if effect_type == "DROP_SHADOW":
                hints.append("effect:shadow")
            elif effect_type == "LAYER_BLUR":
                hints.append("effect:blur")
    
    return hints


def _suggest_animation(hints: List[str]) -> Dict[str, Any]:
    """
    根据线索建议动画
    """
    suggestion = {
        "animation": "fade-in",
        "transition": "normal",
        "hover": False,
        "trigger": "load"
    }
    
    # 按钮类
    if any("button" in h or "btn" in h for h in hints):
        suggestion["animation"] = "scale-in"
        suggestion["hover"] = True
        suggestion["transition"] = "scale"
    
    # 卡片类
    elif any("card" in h for h in hints):
        suggestion["animation"] = "fade-in"
        suggestion["hover"] = True
        suggestion["transition"] = "shadow"
    
    # 弹窗类
    elif any("modal" in h or "popup" in h or "dialog" in h for h in hints):
        suggestion["animation"] = "scale-in"
        suggestion["transition"] = "fast"
        suggestion["trigger"] = "show"
    
    # 加载类
    elif any("loader" in h or "spinner" in h or "loading" in h for h in hints):
        suggestion["animation"] = "pulse"
        suggestion["transition"] = "none"
        suggestion["trigger"] = "continuous"
    
    # 滚动类
    elif any("slide" in h or "scroll" in h for h in hints):
        suggestion["animation"] = "slide-in-up"
        suggestion["transition"] = "slide"
    
    # 有阴影效果
    elif any("shadow" in h for h in hints):
        suggestion["hover"] = True
        suggestion["transition"] = "shadow"
    
    # 文本类
    elif any("type:text" in h for h in hints):
        suggestion["animation"] = "fade-in"
        suggestion["transition"] = "fade"
    
    return suggestion


def extract_transition_properties(
    spacing: List[Dict],
    node_name: str
) -> Dict[str, Any]:
    """
    从间距数据中提取过渡相关属性
    """
    props = {
        "duration": "0.3s",
        "timing": "ease",
        "delay": "0s"
    }
    
    for sp in spacing:
        if sp.get("node") == node_name:
            # 根据布局模式推断过渡类型
            layout_mode = sp.get("layoutMode", "")
            if layout_mode == "HORIZONTAL":
                props["property"] = "transform"
            elif layout_mode == "VERTICAL":
                props["property"] = "transform"
    
    return props


def generate_animation_css_for_element(
    element: Dict[str, Any],
    animation_type: str = "fade-in",
    include_hover: bool = True
) -> Dict[str, str]:
    """
    为元素生成动画 CSS
    
    Args:
        element: 元素信息
        animation_type: 动画类型
        include_hover: 是否包含悬停效果
    
    Returns:
        dict: CSS 类名和规则
    """
    node_name = element.get("node", "element")
    safe_name = re.sub(r'[^\w]', '-', node_name).lower()
    
    result = {
        "class": f"anim-{safe_name}",
        "base_css": "",
        "hover_css": ""
    }
    
    # 基础动画
    if animation_type == "fade-in":
        result["base_css"] = "animation: fadeIn 0.5s ease-in-out;"
    elif animation_type == "scale-in":
        result["base_css"] = "animation: scaleIn 0.3s ease-out;"
    elif animation_type == "slide-in-up":
        result["base_css"] = "animation: slideInUp 0.5s ease-out;"
    elif animation_type == "slide-in-left":
        result["base_css"] = "animation: slideInLeft 0.5s ease-out;"
    elif animation_type == "pulse":
        result["base_css"] = "animation: pulse 2s ease-in-out infinite;"
    elif animation_type == "bounce-in":
        result["base_css"] = "animation: bounceIn 0.6s ease-out;"
    
    # 悬停效果
    if include_hover:
        result["hover_css"] = """
  transition: all 0.2s ease;
  &:hover {
    transform: scale(1.02);
    box-shadow: 0 4px 12px rgba(0,0,0,0.15);
  }"""
    
    return result


def get_stagger_delay(
    index: int,
    base_delay: float = 0.1,
    max_delay: float = 1.0
) -> str:
    """
    计算交错延迟
    用于列表项的依次动画
    
    Args:
        index: 元素索引
        base_delay: 基础延迟 (秒)
        max_delay: 最大延迟 (秒)
    
    Returns:
        CSS 延迟值
    """
    delay = min(index * base_delay, max_delay)
    return f"{delay}s"


def generate_stagger_animation(
    elements: List[Dict[str, Any]],
    animation_type: str = "fade-in",
    base_delay: float = 0.1
) -> List[Dict[str, Any]]:
    """
    生成交错动画配置
    
    Args:
        elements: 元素列表
        animation_type: 动画类型
        base_delay: 基础延迟
    
    Returns:
        list: 带延迟的动画配置
    """
    result = []
    
    for i, elem in enumerate(elements):
        delay = get_stagger_delay(i, base_delay)
        result.append({
            **elem,
            "animation": animation_type,
            "delay": delay,
            "animation_css": f"animation: {animation_type} 0.5s ease-out {delay};"
        })
    
    return result
