---
name: figma-to-code
description: "将 Figma 设计数据转换为前端代码 (HTML/CSS/React/Vue) - Phase 2。配合 figma-mcp-skill 使用，将设计稿元素转换为可用的前端代码。"
metadata:
  openclaw:
    emoji: "⚡"
    requires:
      config: []
    primaryEnv: ""
---

# Figma-to-Code Skill (Phase 4)

✅ **Phase 4 完成** (2026-03-11) - HTML/CSS、React/Vue、Tailwind CSS、动画/过渡效果

将 Figma 设计数据转换为前端代码。配合 [figma-mcp-skill](https://github.com/crazyma99/figma-mcp-skill) 使用。

## 目录

- [快速开始](#快速开始)
- [核心功能](#核心功能)
- [API 参考](#api-参考)
- [输入数据格式](#输入数据格式)
- [输出数据格式](#输出数据格式)
- [使用示例](#使用示例)
- [项目结构](#项目结构)

## 快速开始

### 环境要求

- **Python 版本：** 3.10+
- **依赖：** jinja2, pydantic

### 安装

```bash
pip install jinja2 pydantic
```

### 基本使用

```python
from skills.figma_to_code import generate, validate_input

# 准备设计数据（来自 figma-mcp-skill）
design_data = {
    "structure": {
        "name": "Button",
        "type": "RECTANGLE",
        "id": "1:2",
        "width": 120,
        "height": 44,
        "cornerRadius": 8,
        "fills": [{"type": "SOLID", "color": {"r": 0.2, "g": 0.6, "b": 1.0, "a": 1.0}}],
        "children": []
    },
    "colors": [
        {"hex": "#3399FF", "rgba": "rgba(51,153,255,1.00)", "node": "Button", "role": "fill"}
    ],
    "effects": [
        {"node": "Button", "type": "DROP_SHADOW", "offset_y": 4, "radius": 8, "color": "rgba(0,0,0,0.25)"}
    ]
}

# 验证输入
validation = validate_input(design_data)
if not validation["valid"]:
    print("Errors:", validation["errors"])

# 生成代码
result = generate(design_data, format="html")

# 输出结果
print(result["code"]["component"])  # HTML
print(result["code"]["styles"])     # CSS
```

## 核心功能

### 1. HTML/CSS 生成器

将 Figma 设计数据转换为语义化 HTML 和 CSS。

**特性：**
- 生成完整的 HTML 文档（含 head/body）
- 内联 CSS 样式
- 语义化标签（button, nav, div 等）
- 自动生成类名

### 2. 布局转换

将 Figma auto-layout 转换为 CSS Flexbox。

**支持：**
- `layoutMode: HORIZONTAL` → `flex-direction: row`
- `layoutMode: VERTICAL` → `flex-direction: column`
- `primaryAxisAlign` → `justify-content`
- `counterAxisAlign` → `align-items`
- `gap` → `gap`
- `padding` → `padding`

### 3. 样式处理

- **颜色：** fills/strokes → background/border
- **圆角：** cornerRadius → border-radius
- **阴影：** DROP_SHADOW → box-shadow
- **模糊：** LAYER_BLUR → filter: blur()
- **透明度：** opacity → opacity

### 4. 组件识别

自动识别常见 UI 组件类型：

| 识别条件 | 组件类型 | HTML 标签 |
|----------|----------|-----------|
| 名称含 "button" | button | `<button>` |
| 名称含 "input" | input | `<input>` |
| 名称含 "card" | card | `<div class="card">` |
| 名称含 "image" | image | `<img>` |
| TEXT 类型 | text | `<span>`（自动提取文字内容） |
| FRAME 类型 | container | `<div>` |

### 5. 自动优化

- **坐标归一化：** 自动将 Figma 原始绝对坐标平移到 (0, 0)，解决打开 HTML 空白问题
- **弹出元素修复：** 自动给 Badge/通知角标添加 `z-index`，父容器设置 `overflow: visible` 防止裁剪
- **文字提取：** TEXT 节点自动提取 characters 文字内容放入 HTML

## API 参考

### `generate(design_data, format="html", options=None)`

主入口函数，从设计数据生成代码。

| 参数 | 类型 | 默认值 | 说明 |
|------|------|--------|------|
| design_data | dict | 必填 | 设计数据（figma-mcp-skill 输出） |
| format | str | "html" | 输出格式（Phase 1 仅支持 html） |
| options | dict | None | 生成选项 |

**options 参数：**

| 选项 | 类型 | 默认值 | 说明 |
|------|------|--------|------|
| classNamePrefix | str | "figma-" | CSS 类名前缀 |
| includeWrapper | bool | True | 是否包含完整 HTML 包装 |
| normalizeCoordinates | bool | True | **自动归一化坐标** 到 (0, 0)，解决 Figma 原始绝对坐标导致打开空白问题 |

**返回值：**

```python
{
    "status": "success",
    "format": "html",
    "target": "index.html",
    "code": {
        "component": "<!DOCTYPE html>...",
        "styles": ".figma-button { ... }",
        "metadata": {
            "componentName": "Button",
            "props": [],
            "dependencies": []
        }
    },
    "preview": {
        "html": "...",
        "css": "..."
    },
    "warnings": [],
    "stats": {
        "lines_of_code": 50,
        "components_count": 3,
        "css_rules_count": 5
    }
}
```

### `validate_input(design_data)`

验证输入数据是否符合规范。

| 参数 | 类型 | 说明 |
|------|------|------|
| design_data | dict | 输入数据 |

**返回值：**

```python
{
    "valid": True,
    "errors": []
}
```

### `get_info()`

获取技能信息。

## 输入数据格式

figma-to-code-skill 接收 figma-mcp-skill 的输出作为输入：

```json
{
    "structure": {
        "name": "Frame 1",
        "type": "FRAME",
        "id": "0:1",
        "width": 375,
        "height": 812,
        "children": [...]
    },
    "colors": [
        {"hex": "#3399FF", "node": "Button", "role": "fill"}
    ],
    "effects": [
        {"node": "Button", "type": "DROP_SHADOW", "offset_y": 4, "radius": 8}
    ],
    "spacing": [
        {"node": "Frame 1", "gap": 16, "padding": {"top": 20, "right": 20, "bottom": 20, "left": 20}}
    ],
    "opacities": [
        {"node": "Header", "opacity": 0.8}
    ]
}
```

## 输出数据格式

```json
{
    "status": "success",
    "format": "html",
    "code": {
        "component": "<!DOCTYPE html>...",
        "styles": ".figma-button { background: #3399FF; }"
    },
    "stats": {
        "lines_of_code": 50,
        "components_count": 1,
        "css_rules_count": 2
    }
}
```

## 使用示例

### 完整流程：Figma URL → HTML

```python
from skills.figma_mcp import get_node_structure, get_colors, get_effects
from skills.figma_to_code import generate

url = "https://www.figma.com/design/xxx/Button?node-id=0-1"

# Step 1: 提取数据
structure = get_node_structure(url)
colors = get_colors(url)
effects = get_effects(url)

# Step 2: 生成代码
result = generate({
    "structure": structure,
    "colors": colors,
    "effects": effects
}, format="html")

# Step 3: 保存文件
with open("output/index.html", "w") as f:
    f.write(result["code"]["component"])

print(f"Generated {result['stats']['components_count']} components")
print(f"Total lines: {result['stats']['lines_of_code']}")
```

### 在 OpenClaw 中使用

```
用户: "把这个 Figma 设计转成 HTML"
      https://www.figma.com/design/xxx/Button?node-id=0-1

AI: 1. 调用 figma-mcp-skill 提取数据
    2. 调用 figma-to-code-skill 生成代码
    3. 返回 HTML 文件
```

## 项目结构

```
figma-to-code/
├── SKILL.md                    # 技能主文件
├── skill.yaml                  # 技能元数据
├── __init__.py                 # Python 模块入口
├── generators/
│   ├── __init__.py
│   └── html_generator.py       # HTML/CSS 生成器
├── processors/
│   ├── __init__.py
│   ├── layout_processor.py     # 布局处理器
│   ├── style_processor.py      # 样式处理器
│   └── component_processor.py  # 组件识别器
├── utils/
│   └── __init__.py             # 工具函数
├── schemas/
│   ├── input_schema.json       # 输入数据 JSON Schema
│   └── output_schema.json      # 输出数据 JSON Schema
├── example.py                  # 使用示例
└── requirements.txt            # 依赖列表
```

## 限制与注意事项

### Phase 1 限制

1. 仅支持 HTML 输出（React/Vue 在 Phase 2）
2. 不支持响应式设计（Phase 3）
3. 不支持动画/过渡效果
4. 组件识别基于名称关键词，可能不准确

### 最佳实践

1. **使用描述性命名：** Figma 中的图层命名会影响组件识别
2. **保持结构清晰：** 避免过深的嵌套（建议 ≤ 5 层）
3. **提供完整数据：** 传入 colors/effects/spacing 以获得更好的输出

## 下一步

- **Phase 2：** React/Vue 组件生成器
- **Phase 3：** Tailwind CSS + 响应式设计
- **Phase 4：** 动画/过渡效果支持

---

⚡ Created by 亏贼马的强壮大龙虾 · Phase 1 MVP · 2026-03-11