"""
React Generator
生成 React 组件代码（JSX）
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


def generate_react(design_data: Dict[str, Any], options: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
    """
    生成 React 组件代码
    
    Args:
        design_data: figma-mcp-skill 的输出数据
        options: 生成选项
            - componentName: 组件名称 (默认从结构中提取)
            - useTypeScript: 是否使用 TypeScript (默认 False)
            - styleMode: 样式模式 "css-modules" | "inline" | "tailwind" (默认 "css-modules")
            - includeWrapper: 是否包含完整组件包装 (默认 True)
    
    Returns:
        dict: 生成结果
    """
    options = options or {}
    use_typescript = options.get("useTypeScript", False)
    style_mode = options.get("styleMode", "css-modules")
    include_wrapper = options.get("includeWrapper", True)
    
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
            "format": "react",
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
    
    # 生成 JSX
    jsx_content, css_rules = _generate_component_jsx(
        structure=structure,
        component_name=component_name,
        class_prefix="",
        colors=colors,
        effects=effects,
        opacities=opacities,
        spacing=spacing,
        style_mode=style_mode,
        use_typescript=use_typescript
    )
    
    # 组装完整的组件代码
    if include_wrapper:
        component_code = _wrap_in_react_component(
            jsx_content=jsx_content,
            component_name=component_name,
            style_mode=style_mode,
            use_typescript=use_typescript,
            css_rules=css_rules
        )
    else:
        component_code = jsx_content
    
    # 生成 CSS
    if style_mode == "css-modules":
        css_code = "\n\n".join(css_rules)
    elif style_mode == "inline":
        css_code = "/* Styles are inline in JSX */"
    elif style_mode == "tailwind":
        css_code = "/* Using Tailwind CSS classes */"
    else:
        css_code = "\n\n".join(css_rules)
    
    # 统计
    component_count = len([c for c in components if c["component"] != "unknown"])
    lines_of_code = len(component_code.split("\n")) + len(css_code.split("\n"))
    css_rules_count = len(css_rules)
    
    # 构建 props 定义
    props = _extract_props(structure, use_typescript)
    
    return {
        "status": "success",
        "format": "react",
        "target": f"{component_name}.jsx" if not use_typescript else f"{component_name}.tsx",
        "code": {
            "component": component_code,
            "styles": css_code,
            "metadata": {
                "componentName": component_name,
                "props": props,
                "dependencies": ["react"] + (["react-dom"] if include_wrapper else [])
            }
        },
        "preview": {
            "html": _jsx_to_html_preview(jsx_content),
            "css": css_code[:500] if css_code else ""
        },
        "warnings": warnings,
        "stats": {
            "lines_of_code": lines_of_code,
            "components_count": component_count,
            "css_rules_count": css_rules_count
        }
    }


def _generate_component_jsx(
    structure: Dict[str, Any],
    component_name: str,
    class_prefix: str,
    colors: List[Dict],
    effects: List[Dict],
    opacities: List[Dict],
    spacing: List[Dict],
    style_mode: str,
    use_typescript: bool,
    depth: int = 0
) -> tuple:
    """
    递归生成 JSX 内容
    
    Returns:
        (jsx_string, css_rules_list)
    """
    node_name = structure.get("name", "Element")
    node_type = structure.get("type", "")
    node_id = structure.get("id", "")
    
    # 生成类名
    safe_name = _to_kebab_case(node_name)
    class_name = f"{class_prefix}{safe_name}" if class_prefix else safe_name
    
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
    if css_rule and style_mode == "css-modules":
        css_list.append(f".{class_name} {{\n{css_rule}\n}}")
    
    # 获取组件类型
    component_info = guess_component_type(node_name, node_type, structure)
    tag = component_info.tag
    
    # 处理子节点
    children_jsx = []
    children = structure.get("children", [])
    for child in children:
        if isinstance(child, dict):
            child_jsx, child_css = _generate_component_jsx(
                structure=child,
                component_name=component_name,
                class_prefix=class_prefix,
                colors=colors,
                effects=effects,
                opacities=opacities,
                spacing=spacing,
                style_mode=style_mode,
                use_typescript=use_typescript,
                depth=depth + 1
            )
            children_jsx.append(child_jsx)
            css_list.extend(child_css)
    
    # 构建 JSX
    children_content = "\n".join(children_jsx)
    
    # 根据 style_mode 生成样式属性
    if style_mode == "inline":
        style_attr = _styles_to_inline_jsx(styles)
    elif style_mode == "css-modules":
        style_attr = f'className="{class_name}"'
    elif style_mode == "tailwind":
        tailwind_classes = _styles_to_tailwind(styles)
        style_attr = f'className="{tailwind_classes}"'
    else:
        style_attr = f'className="{class_name}"'
    
    # 特殊处理文本节点
    if node_type == "TEXT":
        text_content = structure.get("characters", node_name)
        jsx = f'<span {style_attr}>{text_content}</span>'
    elif tag == "img":
        jsx = f'<img {style_attr} alt="{node_name}" />'
    elif children_content:
        indent = "  " * depth
        jsx = f'<{tag} {style_attr}>\n{children_content}\n{indent}</{tag}>'
    else:
        jsx = f'<{tag} {style_attr} />'
    
    return jsx, css_list


def _wrap_in_react_component(
    jsx_content: str,
    component_name: str,
    style_mode: str,
    use_typescript: bool,
    css_rules: List[str]
) -> str:
    """
    将 JSX 内容包装成完整的 React 组件
    """
    ext = ".module.css" if style_mode == "css-modules" else ".css"
    import_style = ""
    
    if style_mode == "css-modules":
        import_style = f'import styles from "./{component_name}{ext}";'
    elif style_mode == "tailwind":
        import_style = 'import "tailwindcss";'
    
    props_type = "FC<Props>" if use_typescript else "FC"
    
    if use_typescript:
        component = f"""import React, {{ FC }} from 'react';
{import_style}

interface Props {{
  // Define your props here
}}

const {component_name}: {props_type} = () => {{
  return (
    {jsx_content}
  );
}};

export default {component_name};
"""
    else:
        component = f"""import React from 'react';
{import_style}

const {component_name} = () => {{
  return (
    {jsx_content}
  );
}};

export default {component_name};
"""
    
    return component


def _to_pascal_case(name: str) -> str:
    """转换为 PascalCase"""
    # 移除特殊字符，分割单词
    words = re.split(r'[_\s\-]+', name)
    # 过滤空字符串并首字母大写
    return ''.join(word.capitalize() for word in words if word)


def _to_kebab_case(name: str) -> str:
    """转换为 kebab-case"""
    # 移除特殊字符
    name = re.sub(r'[^\w\s]', '', name)
    # 空格替换为连字符，转小写
    name = re.sub(r'[\s]+', '-', name)
    return name.lower()


def _styles_to_inline_jsx(styles: Dict[str, str]) -> str:
    """将样式字典转换为内联 JSX style 属性"""
    if not styles:
        return ""
    
    # 转换 CSS 属性名为 camelCase
    camel_styles = {}
    for key, value in styles.items():
        camel_key = _css_to_camel_case(key)
        camel_styles[camel_key] = value
    
    # 构建 style 对象字符串
    style_items = [f'{k}: "{v}"' for k, v in camel_styles.items()]
    style_str = ", ".join(style_items)
    return f'style={{{{ {style_str} }}}}'


def _css_to_camel_case(css_prop: str) -> str:
    """CSS 属性名转 camelCase"""
    parts = css_prop.split('-')
    return parts[0] + ''.join(word.capitalize() for word in parts[1:])


def _styles_to_tailwind(styles: Dict[str, str]) -> str:
    """将样式转换为 Tailwind CSS 类名（简化版）"""
    classes = []
    
    # 尺寸
    if "width" in styles:
        width = styles["width"].replace("px", "")
        classes.append(f"w-[{width}px]")
    if "height" in styles:
        height = styles["height"].replace("px", "")
        classes.append(f"h-[{height}px]")
    
    # 背景色
    if "background" in styles:
        bg = styles["background"]
        if bg.startswith("#"):
            classes.append(f"bg-[{bg}]")
    
    # 圆角
    if "border-radius" in styles:
        radius = styles["border-radius"].replace("px", "")
        classes.append(f"rounded-[{radius}px]")
    
    # 阴影
    if "box-shadow" in styles:
        classes.append("shadow")
    
    # flex
    if styles.get("display") == "flex":
        classes.append("flex")
        if styles.get("flex-direction") == "column":
            classes.append("flex-col")
    
    return " ".join(classes) if classes else ""


def _extract_props(structure: Dict[str, Any], use_typescript: bool) -> List[str]:
    """从结构中提取可能的 props"""
    props = []
    
    # 检查是否有交互元素
    children = structure.get("children", [])
    for child in children:
        if isinstance(child, dict):
            node_type = child.get("type", "")
            name = child.get("name", "").lower()
            if "button" in name or "input" in name:
                if "button" in name:
                    props.append("onClick")
                if "input" in name:
                    props.append("value")
                    props.append("onChange")
    
    return list(set(props))


def _jsx_to_html_preview(jsx: str) -> str:
    """将 JSX 转换为 HTML 预览（移除 JSX 特有语法）"""
    # 简单替换：className → class
    html = jsx.replace("className=", "class=")
    # 移除 JSX 表达式
    html = re.sub(r'\{[^}]+\}', '', html)
    return html
