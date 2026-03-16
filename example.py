#!/usr/bin/env python3
"""
Figma-to-Code Skill 使用示例
Phase 1 MVP
"""

import json
import sys
import os

# 添加父目录到路径
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from __init__ import generate, validate_input, get_info


def example_basic():
    """基本示例：生成按钮组件"""
    print("=" * 50)
    print("示例 1：基本按钮组件")
    print("=" * 50)
    
    design_data = {
        "structure": {
            "name": "Primary Button",
            "type": "RECTANGLE",
            "id": "1:2",
            "width": 120,
            "height": 44,
            "cornerRadius": 8,
            "opacity": 1.0,
            "fills": [
                {
                    "type": "SOLID",
                    "color": {"r": 0.2, "g": 0.6, "b": 1.0, "a": 1.0}
                }
            ],
            "children": []
        },
        "colors": [
            {
                "hex": "#3399FF",
                "rgba": "rgba(51,153,255,1.00)",
                "node": "Primary Button",
                "type": "RECTANGLE",
                "path": "Page 1/Frame 1/Primary Button",
                "role": "fill"
            }
        ],
        "effects": [
            {
                "node": "Primary Button",
                "type": "DROP_SHADOW",
                "path": "Page 1/Frame 1/Primary Button",
                "color": "rgba(0,0,0,0.25)",
                "hex": "#000000",
                "offset_x": 0,
                "offset_y": 4,
                "radius": 8,
                "spread": 0
            }
        ]
    }
    
    # 验证输入
    validation = validate_input(design_data)
    print(f"输入验证: {'✅ 通过' if validation['valid'] else '❌ 失败'}")
    if not validation["valid"]:
        print(f"错误: {validation['errors']}")
        return
    
    # 生成代码
    result = generate(design_data, format="html")
    
    print(f"\n状态: {result['status']}")
    print(f"格式: {result['format']}")
    print(f"\n生成的 HTML:")
    print("-" * 40)
    print(result["code"]["component"][:500] + "...")
    print(f"\n生成的 CSS:")
    print("-" * 40)
    print(result["code"]["styles"])
    print(f"\n统计:")
    print(f"  - 代码行数: {result['stats']['lines_of_code']}")
    print(f"  - 组件数: {result['stats']['components_count']}")
    print(f"  - CSS 规则数: {result['stats']['css_rules_count']}")


def example_with_layout():
    """带布局的示例：卡片容器"""
    print("\n" + "=" * 50)
    print("示例 2：带布局的卡片容器")
    print("=" * 50)
    
    design_data = {
        "structure": {
            "name": "Card Container",
            "type": "FRAME",
            "id": "2:1",
            "width": 375,
            "height": 200,
            "cornerRadius": 12,
            "opacity": 1.0,
            "children": [
                {
                    "name": "Card Title",
                    "type": "TEXT",
                    "id": "2:2",
                    "width": 200,
                    "height": 24,
                    "characters": "Hello World",
                    "children": []
                },
                {
                    "name": "Card Image",
                    "type": "RECTANGLE",
                    "id": "2:3",
                    "width": 100,
                    "height": 100,
                    "children": []
                }
            ]
        },
        "colors": [
            {
                "hex": "#FFFFFF",
                "rgba": "rgba(255,255,255,1.00)",
                "node": "Card Container",
                "role": "fill"
            },
            {
                "hex": "#333333",
                "rgba": "rgba(51,51,51,1.00)",
                "node": "Card Title",
                "role": "fill"
            }
        ],
        "spacing": [
            {
                "node": "Card Container",
                "type": "FRAME",
                "path": "Page 1/Card Container",
                "gap": 16,
                "padding": {"top": 20, "right": 20, "bottom": 20, "left": 20},
                "layoutMode": "VERTICAL",
                "primaryAxisAlign": "SPACE_BETWEEN",
                "counterAxisAlign": "CENTER"
            }
        ],
        "effects": []
    }
    
    result = generate(design_data, format="html")
    
    print(f"状态: {result['status']}")
    print(f"组件数: {result['stats']['components_count']}")
    print(f"\nHTML 预览:")
    print("-" * 40)
    # 显示部分内容
    html = result["code"]["component"]
    lines = html.split("\n")
    for line in lines[:20]:
        print(line)


def example_skill_info():
    """显示技能信息"""
    print("\n" + "=" * 50)
    print("技能信息")
    print("=" * 50)
    
    info = get_info()
    print(json.dumps(info, indent=2, ensure_ascii=False))


if __name__ == "__main__":
    print("Figma-to-Code Skill 示例")
    print("Phase 1 MVP")
    print()
    
    example_skill_info()
    example_basic()
    example_with_layout()
    
    print("\n" + "=" * 50)
    print("示例完成！")
    print("=" * 50)
