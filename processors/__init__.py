"""
Processors - 数据处理模块
"""

from .layout_processor import process_spacing, generate_css_from_layout, build_flex_container_css
from .style_processor import (
    process_colors,
    process_effects,
    process_opacity,
    process_structure_style,
    merge_all_styles,
    generate_css_from_styles
)
from .component_processor import (
    guess_component_type,
    analyze_node_tree,
    get_semantic_html_tag,
    ComponentInfo
)
from .responsive_processor import (
    generate_responsive_classes,
    calculate_responsive_grid,
    adapt_layout_for_mobile,
    generate_media_queries,
    get_tailwind_responsive_classes,
    optimize_for_viewport,
    BREAKPOINTS
)
from .transition_processor import (
    detect_animation_candidates,
    extract_transition_properties,
    generate_animation_css_for_element,
    get_stagger_delay,
    generate_stagger_animation
)

__all__ = [
    # Layout
    "process_spacing",
    "generate_css_from_layout",
    "build_flex_container_css",
    # Style
    "process_colors",
    "process_effects",
    "process_opacity",
    "process_structure_style",
    "merge_all_styles",
    "generate_css_from_styles",
    # Component
    "guess_component_type",
    "analyze_node_tree",
    "get_semantic_html_tag",
    "ComponentInfo",
    # Responsive
    "generate_responsive_classes",
    "calculate_responsive_grid",
    "adapt_layout_for_mobile",
    "generate_media_queries",
    "get_tailwind_responsive_classes",
    "optimize_for_viewport",
    "BREAKPOINTS",
    # Transition & Animation
    "detect_animation_candidates",
    "extract_transition_properties",
    "generate_animation_css_for_element",
    "get_stagger_delay",
    "generate_stagger_animation",
]
