# Figma-to-Code Skill ⚡

将 Figma 设计数据转换为前端代码 (HTML/CSS/React/Vue/Tailwind)，配合 [figma-mcp-skill](https://github.com/crazyma99/figma-mcp-skill) 使用。

## 目录 (Table of Contents)

- [功能特性](#功能特性)
- [快速开始](#快速开始)
  - [环境要求](#环境要求)
  - [安装依赖](#安装依赖)
  - [安装](#安装)
  - [方式一：让龙虾帮你部署（推荐）](#方式一让龙虾帮你部署推荐给-openclaw-用户)
  - [方式二：手动克隆](#方式二手动克隆)
- [使用方法](#使用方法)
  - [在 OpenClaw 中使用](#在-openclaw-中使用)
  - [Python 调用](#python-调用)
  - [完整流程示例](#完整流程示例)
- [API 参考](#api-参考)
  - [generate](#generate)
  - [validate_input](#validate_input)
  - [get_info](#get_info)
- [支持输出格式](#支持输出格式)
- [输入数据格式](#输入数据格式)
- [项目结构](#项目结构)
- [自动优化](#自动优化)
- [常见问题](#常见问题)
- [许可](#许可)

---

## 功能特性

### Phase 1 - HTML/CSS
- **语义化 HTML** — 自动识别组件类型，生成对应标签
- **完整 CSS** — 颜色、尺寸、位置、阴影、透明度都转换为 CSS
- **坐标归一化** — 自动将 Figma 绝对坐标平移到 (0, 0)，解决打开空白问题
- **Badge 自动修复** — 弹出元素不会被父容器裁剪，自动设置 z-index

### Phase 2 - React/Vue
- **React 组件** — TypeScript 支持，CSS Modules / 内联样式
- **Vue 组件** — Composition API / Options API 支持，scoped 样式
- **Tailwind 转换** — 将绝对尺寸转换为 Tailwind 类（Phase 3）

### Phase 4 - 动画/过渡
- **支持 Figma 动画过渡效果**提取
- 生成 CSS transition/animation

### 核心特性
- **自动文字提取** — Figma TEXT 节点自动提取文字内容放入 HTML
- **Badge 裁剪修复** — 自动识别 badge 节点，设置 `z-index` 和 `overflow: visible`
- **语义化组件识别** — button/input/card/image 自动识别对应标签
- **Flexbox 布局转换** — Figma auto-layout → CSS Flexbox

---

## 快速开始

### 环境要求

- **Python** 3.10+
- **依赖：** jinja2, pydantic

### 安装依赖

```bash
pip install jinja2 pydantic
```

### 安装

#### 方式一：让龙虾帮你部署（推荐给 OpenClaw 用户）

如果你正在使用 OpenClaw，直接把下面这句话发给你的龙虾：

> **请按照这个 SKILL.md 帮我完成 figma-to-code-skill 的安装：**
> **https://github.com/crazyma99/figma-to-code-skill/blob/master/SKILL.md**

龙虾会自动完成：

- Clone 仓库
- Skill 安装部署
- 验证依赖
- 修改完成后同步提交到远程仓库

#### 方式二：手动克隆

```bash
cd ~/.openclaw/workspace/skills
git clone https://github.com/crazyma99/figma-to-code-skill.git
mv figma-to-code-skill figma_to_code
pip install -r figma_to_code/requirements.txt
```

---

## 使用方法

### 在 OpenClaw 中使用

直接在聊天中发送 Figma 链接，并说明需要转换为什么格式：

```
把这个 Figma 设计转换成 HTML：
https://www.figma.com/design/xxx/Title?node-id=0-1
```

龙虾会自动：
1. 调用 figma-mcp-skill 提取结构/颜色/效果/间距
2. 调用 figma-to-code-skill 生成代码
3. 返回完整 HTML 文件可直接下载打开

### Python 调用

```python
from skills.figma_to_code import generate, validate_input

# 准备设计数据（来自 figma-mcp-skill）
design_data = {
    "structure": structure,      # from get_node_structure
    "colors": colors,           # from get_colors
    "effects": effects,         # from get_effects
    "spacing": spacing,         # from get_spacing
    "opacities": opacities      # from get_opacity
}

# 验证输入
validation = validate_input(design_data)
if not validation["valid"]:
    print("Errors:", validation["errors"])

# 生成 HTML
result = generate(design_data, format="html")

# 保存文件
with open("index.html", "w") as f:
    f.write(result["code"]["component"])

print(f"Generated {result['stats']['components_count']} components")
print(f"Total lines: {result['stats']['lines_of_code']}")
```

### 完整流程示例

```python
# Step 1: 从 Figma 提取数据
from skills.figma_mcp import get_node_structure, get_colors, get_effects, get_spacing, get_opacity

url = "https://www.figma.com/design/k5ailjnwwBVTzzRYCpaaVP/iOS-and-iPadOS-26--Community-?node-id=8402-1661"

structure = get_node_structure(url)
colors = get_colors(url)
effects = get_effects(url)
spacing = get_spacing(url)
opacities = get_opacity(url)

# Step 2: 生成代码
from skills.figma_to_code import generate

result = generate({
    "structure": structure,
    "colors": colors,
    "effects": effects,
    "spacing": spacing,
    "opacities": opacities
}, format="html")

# Step 3: 保存
with open("index.html", "w") as f:
    f.write(result["code"]["component"])

print("Done!")
```

---

## API 参考

### generate

从设计数据生成前端代码。

```python
generate(design_data: dict, format: str = "html", options: dict = None) -> dict
```

**参数：**

| 参数 | 类型 | 默认值 | 说明 |
|------|------|--------|------|
| design_data | dict | 必填 | 设计数据（来自 figma-mcp-skill） |
| format | str | "html" | 输出格式 (html/react/vue/tailwind) |
| options | dict | None | 生成选项 |

**options：**

| 选项 | 类型 | 默认 | 说明 |
|------|------|------|------|
| classNamePrefix | str | "figma-" | CSS 类名前缀 |
| includeWrapper | bool | True | 包含完整 HTML 包装 |
| normalizeCoordinates | bool | True | 自动归一化坐标到 (0, 0) |

**返回：**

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
        "lines_of_code": 150,
        "components_count": 12,
        "css_rules_count": 25
    }
}
```

### validate_input

验证输入数据是否符合规范。

```python
validate_input(design_data: dict) -> dict
```

**返回：**
```python
{
    "valid": True/False,
    "errors": []
}
```

### get_info

获取技能信息，版本，支持格式。

---

## 支持输出格式

| 格式 | 状态 | 说明 |
|------|------|------|
| `html` | ✅ 完成 | 完整 HTML + CSS 单文件 |
| `react` | ✅ 完成 | React 组件 (TypeScript) |
| `vue` | ✅ 完成 | Vue 组件 (Composition API) |
| `tailwind` | 🏗️ Phase 3 | Tailwind CSS 类 |
| `animated` | 🏗️ Phase 4 | 带动画/过渡 |

---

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
        "x": 0,
        "y": 0,
        "children": [...]
    },
    "colors": [
        {"hex": "#3399FF", "rgba": "rgba(51,153,255,1.00)", "node": "Button", "role": "fill"}
    ],
    "effects": [
        {"node": "Button", "type": "DROP_SHADOW", "offset_y": 4, "radius": 8}
    ],
    "spacing": [
        {"node": "Container", "gap": 16, "padding": {"top": 20, ...}}
    ],
    "opacities": [
        {"node": "Header", "opacity": 0.8}
    ]
}
```

---

## 自动优化

figma-to-code 自动解决常见问题：

### 1. 坐标归一化

**问题：** Figma 返回原始画布绝对坐标，如果设计不在原点，HTML 内容会全部跑出视口，打开空白。

**解决：** `normalizeCoordinates: true` 自动平移所有节点坐标到原点，生成就能直接看。

### 2. Badge 裁剪修复

**问题：** 通知角标设计上超出图标容器，父容器默认 `overflow: hidden` 会裁剪角标。

**解决：** 自动识别名称含 "icon" / "badge" 的节点：
- 图标容器设置 `overflow: visible`
- Badge 节点设置 `z-index: 5`

### 3. 文字自动提取

**问题：** Figma TEXT 节点有文字内容，之前需要手动添加到 HTML。

**解决：** 自动读取 `characters` 字段，放到 `<span>` 中。

---

## 项目结构

```
figma-to-code-skill/
├── SKILL.md              # 技能主文件（<500行，一层引用）
├── skill.yaml            # 技能元数据
├── README.md             # 详细文档（含 TOC，本文件）
├── __init__.py           # Python 模块入口
├── example.py            # 使用示例
├── requirements.txt      # 依赖列表
├── generators/
│   ├── html_generator.py     # HTML/CSS 生成器
│   ├── react_generator.py    # React 组件生成器
│   ├── vue_generator.py      # Vue 组件生成器
│   ├── tailwind_generator.py # Tailwind 生成器 (Phase 3)
│   └── animation_generator.py # 动画生成器 (Phase 4)
├── processors/
│   ├── layout_processor.py    # 布局处理器 (auto-layout → Flexbox)
│   ├── style_processor.py     # 样式处理器 (颜色/效果/透明度)
│   ├── component_processor.py # 组件识别器
│   ├── responsive_processor.py # 响应式处理 (Phase 3)
│   └── transition_processor.py # 动画处理 (Phase 4)
├── utils/
│   └── __init__.py
├── schemas/
│   ├── input_schema.json
│   └── output_schema.json
└── LICENSE           # MIT 许可证
```

---

## 常见问题

### Q: 为什么生成的 HTML 打开是空白？

A: 检查是否开启了 `normalizeCoordinates: true`（默认开启）。如果设计在 Figma 画布的负坐标位置，必须开启归一化才能看到内容。

### Q: 通知角标被裁剪怎么办？

A: 已经自动修复，确保图层名称包含 "badge" 或 "icon"，生成器会自动设置 `overflow: visible`。如果还有问题，手动给容器加一行 CSS `overflow: visible;`。

### Q: 文字内容不对怎么办？

A: 检查 Figma 节点类型是否为 TEXT，生成器会自动读取 `characters` 字段。如果是矩形占位，需要手动改文字。

### Q: 需要 figma-mcp 吗？

A: **必须配合 [figma-mcp-skill](https://github.com/crazyma99/figma-mcp-skill) 使用**，figma-to-code 只做代码生成，不做 Figma API 数据提取。

### Q: 支持批量导出图片吗？

A: 批量导出是 figma-mcp-skill 的功能，figma-to-code 只生成代码。

---

## 许可

MIT License
