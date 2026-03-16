"""
Generators - 代码生成器模块
"""

from .html_generator import generate_html, HTMLResult
from .react_generator import generate_react
from .vue_generator import generate_vue
from .tailwind_generator import generate_tailwind
from .animation_generator import (
    generate_animation_css,
    get_available_animations,
    get_available_transitions,
    generate_custom_keyframe,
    PREDEFINED_ANIMATIONS,
    PREDEFINED_TRANSITIONS
)

__all__ = [
    "generate_html",
    "HTMLResult",
    "generate_react",
    "generate_vue",
    "generate_tailwind",
    "generate_animation_css",
    "get_available_animations",
    "get_available_transitions",
    "generate_custom_keyframe",
    "PREDEFINED_ANIMATIONS",
    "PREDEFINED_TRANSITIONS",
]
