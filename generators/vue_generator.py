"""
Vue Generator
生成 Vue 单文件组件 (SFC) 代码
Phase 2
"""

from typing import Dict, List, Any, Optional
import re

try:
    from processors.layout_processor import process_spacing, generate_css_from_layout
    from processors.style_processor import (
        process_colors,
        process_effects,
        process_opacity,
        process_structure_style,
        generate_css_from_styles
    )
    from processors.component_processor import analyze_node_tree, guess_component_type, get_semantic_html_tag
except ImportError:
    import sys
    import os
    sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
    from processors.layout_processor import process_spacing, generate_css_from_layout
    from processors.style_processor import (
        process_colors,
        process_effects,
        process_opacity,
        process_structure_style,
        generate_css_from_styles
    )
    from processors.component_processor import analyze_node_tree, guess_component_type, get_semantic_html_tag


def generate_vue(design_data: Dict[str, Any], options: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
    """
    生成 Vue 单文件组件
    
    Args:
        design_data: figma-mcp-skill 的输出数据
        options: 生成选项
            - componentName: 组件名称
            - useCompositionApi: 是否使用 Composition API (默认 True)
            - styleScoped: 是否使用 scoped 样式 (默认 True)
    
    Returns:
        dict: 生成结果
    """
    options = options or {}
    use_composition_api = options.get("useCompositionApi", True)
    style_scoped = options.get("styleScoped", True)
    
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
            "format": "vue",
            "code": {"component": "", "styles": ""},
            "warnings": ["No structure data provided"],
            "stats": {"lines_of_code": 0, "components_count": 0, "css_rules_count": 0}
        }
    
    # 确定组件名称
    component_name = options.get("componentName")
    if not component_name:
        raw_name = structure.get("name", "FigmaComponent")
        component_name = _to_pascal_case(raw_name)
    
    # 分析节点树
    components = analyze_node_tree(structure)
    
    # 生成模板
    template_content, css_rules = _generate_template(
        structure=structure,
        component_name=component_name,
        colors=colors,
        effects=effects,
        opacities=opacities,
        spacing=spacing,
        style_scoped=style_scoped
    )
    
    # 生成脚本
    script_content = _generate_script(
        component_name=component_name,
        use_composition_api=use_composition_api,
        structure=structure
    )
    
    # 生成样式
    style_content = _generate_style(css_rules, style_scoped)
    
    # 组装完整的 Vue SFC
    vue_code = _wrap_in_vue_sfc(
        template=template_content,
        script=script_content,
        style=style_content
    )
    
    # 统计
    component_count = len([c for c in components if c["component"] != "unknown"])
    lines_of_code = len(vue_code.split("\n"))
    css_rules_count = len(css_rules)
    
    return {
        "status": "success",
        "format": "vue",
        "target": f"{component_name}.vue",
        "code": {
            "component": vue_code,
            "styles": style_content,
            "metadata": {
                "componentName": component_name,
                "props": _extract_props(structure),
                "dependencies": ["vue"]
            }
        },
        "preview": {
            "html": template_content,
            "css": style_content
        },
        "warnings": warnings,
        "stats": {
            "lines_of_code": lines_of_code,
            "components_count": component_count,
            "css_rules_count": css_rules_count
        }
    }


def _generate_template(
    structure: Dict[str, Any],
    component_name: str,
    colors: List[Dict],
    effects: List[Dict],
    opacities: List[Dict],
    spacing: List[Dict],
    style_scoped: bool
) -> tuple:
    """
    生成 Vue 模板
    
    Returns:
        (template_string, css_rules_list)
    """
    node_name = structure.get("name", "Element")
    node_type = structure.get("type", "")
    
    # 生成类名
    safe_name = _to_kebab_case(node_name)
    
    # 收集样式
    styles = {}
    
    # 1. 结构样式
    structure_style = process_structure_style(structure)
    styles.update(structure_style)
    
    # 2. 颜色样式
    colors_style = process_colors(colors, node_name)
    styles.update(colors_style)
    
    # 3. 效果样式
    effects_style = process_effects(effects, node_name)
    styles.update(effects_style)
    
    # 4. 透明度样式
    opacity_style = process_opacity(opacities, node_name)
    styles.update(opacity_style)
    
    # 5. 布局样式
    for sp in spacing:
        if sp.get("node") == node_name:
            layout = process_spacing(sp)
            layout_css = generate_css_from_layout(layout)
            for line in layout_css.split("\n"):
                line = line.strip().rstrip(";")
                if ":" in line:
                    key, value = line.split(":", 1)
                    styles[key.strip()] = value.strip()
            break
    
    # 生成 CSS 规则
    css_rule = generate_css_from_styles(styles)
    css_list = []
    if css_rule:
        css_list.append(f".{safe_name} {{\n{css_rule}\n}}")
    
    # 获取组件类型
    component_info = guess_component_type(node_name, node_type, structure)
    tag = component_info.tag
    
    # 处理子节点
    children_template = []
    children = structure.get("children", [])
    for child in children:
        if isinstance(child, dict):
            child_template, child_css = _generate_template(
                structure=child,
                component_name=component_name,
                colors=colors,
                effects=effects,
                opacities=opacities,
                spacing=spacing,
                style_scoped=style_scoped
            )
            children_template.append(child_template)
            css_list.extend(child_css)
    
    # 构建模板
    children_content = "\n".join(children_template)
    
    # 特殊处理文本节点
    if node_type == "TEXT":
        text_content = structure.get("characters", node_name)
        template = f'<span class="{safe_name}">{{{{ "{text_content}" }}}}</span>'
    elif tag == "img":
        template = f'<img class="{safe_name}" alt="{node_name}" />'
    elif children_content:
        template = f'<{tag} class="{safe_name}">\n{children_content}\n</{tag}>'
    else:
        template = f'<{tag} class="{safe_name}" />'
    
    return template, css_list


def _generate_script(
    component_name: str,
    use_composition_api: bool,
    structure: Dict[str, Any]
) -> str:
    """
    生成 Vue 脚本部分
    """
    props = _extract_props(structure)
    
    if use_composition_api:
        # Composition API
        props_def = ""
        if props:
            props_items = [f"    {prop}: {{ type: Function }}" for prop in props]
            props_def = ",\n".join(props_items)
            script = f"""<script setup>
import {{ ref }} from 'vue';

const props = defineProps({{
{props_def}
}});

// Component logic here
</script>"""
        else:
            script = """<script setup>
// Component logic here
</script>"""
    else:
        # Options API
        props_def = ""
        if props:
            props_list = ", ".join([f"'{p}'" for p in props])
            props_def = f"  props: [{props_list}],"
        
        script = f"""<script>
export default {{
  name: '{component_name}',
{props_def}
  data() {{
    return {{
      // Component data
    }};
  }},
  methods {{
    // Component methods
  }}
}};
</script>"""
    
    return script


def _generate_style(css_rules: List[str], scoped: bool) -> str:
    """
    生成 Vue 样式部分
    """
    if not css_rules:
        return ""
    
    scoped_attr = " scoped" if scoped else ""
    css_content = "\n\n".join(css_rules)
    
    return f"""<style{scoped_attr}>
{css_content}
</style>"""


def _wrap_in_vue_sfc(template: str, script: str, style: str) -> str:
    """
    将各部分包装成完整的 Vue SFC
    """
    return f"""<template>
{template}
</template>

{script}

{style}
"""


def _to_pascal_case(name: str) -> str:
    """转换为 PascalCase"""
    words = re.split(r'[_\s\-]+', name)
    return ''.join(word.capitalize() for word in words if word)


def _to_kebab_case(name: str) -> str:
    """转换为 kebab-case"""
    name = re.sub(r'[^\w\s]', '', name)
    name = re.sub(r'[\s]+', '-', name)
    return name.lower()


def _extract_props(structure: Dict[str, Any]) -> List[str]:
    """从结构中提取可能的 props"""
    props = []
    
    children = structure.get("children", [])
    for child in children:
        if isinstance(child, dict):
            name = child.get("name", "").lower()
            if "button" in name:
                props.append("onClick")
            if "input" in name:
                props.append("value")
                props.append("onChange")
    
    return list(set(props))
