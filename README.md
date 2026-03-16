# Figma-to-Code Skill

⚡ 将 Figma 设计数据转换为前端代码

![Phase](https://img.shields.io/badge/phase-MVP-green)
![Python](https://img.shields.io/badge/python-3.10+-blue)
![License](https://img.shields.io/badge/license-MIT-green)

## 快速开始

### 安装依赖

```bash
pip install jinja2 pydantic
```

### 基本使用

```python
from skills.figma_to_code import generate

design_data = {
    "structure": {
        "name": "Button",
        "type": "RECTANGLE",
        "width": 120,
        "height": 44,
        "cornerRadius": 8,
        "children": []
    },
    "colors": [{"hex": "#3399FF", "node": "Button", "role": "fill"}]
}

result = generate(design_data, format="html")
print(result["code"]["component"])
```

## 配合 figma-mcp-skill 使用

```python
from skills.figma_mcp import get_node_structure, get_colors, get_effects
from skills.figma_to_code import generate

url = "https://www.figma.com/design/xxx/Button?node-id=0-1"

# 提取设计数据
structure = get_node_structure(url)
colors = get_colors(url)
effects = get_effects(url)

# 生成代码
result = generate({
    "structure": structure,
    "colors": colors,
    "effects": effects
}, format="html")
```

## 核心功能

- ✅ HTML/CSS 生成器
- ✅ 布局转换（auto-layout → Flexbox）
- ✅ 颜色/圆角/阴影转换
- ✅ 组件识别（按钮/卡片/输入框）
- ✅ 输入数据验证

## 项目结构

```
figma-to-code/
├── SKILL.md                    # 技能主文件
├── skill.yaml                  # 技能元数据
├── __init__.py                 # Python 模块入口
├── generators/
│   └── html_generator.py       # HTML/CSS 生成器
├── processors/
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

## API 参考

### `generate(design_data, format="html", options=None)`

主入口函数，从设计数据生成代码。

| 参数 | 类型 | 说明 |
|------|------|------|
| design_data | dict | figma-mcp-skill 的输出数据 |
| format | str | 输出格式（Phase 1: "html"） |
| options | dict | 生成选项（classNamePrefix, includeWrapper） |

### `validate_input(design_data)`

验证输入数据是否符合规范。

## 路线图

- **Phase 1 (✅ 完成):** HTML/CSS 生成器
- **Phase 2 (🚧 计划中):** React/Vue 组件生成器
- **Phase 3 (📋 计划中):** Tailwind CSS + 响应式设计
- **Phase 4 (📋 计划中):** 动画/过渡效果支持

## 许可证

MIT License

---

⚡ Created by 亏贼马的强壮大龙虾 · Phase 1 MVP · 2026-03-11