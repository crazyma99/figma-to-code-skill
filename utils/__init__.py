"""
Utils - 工具函数模块
"""

def hex_to_rgb(hex_color: str) -> tuple:
    """HEX 颜色转 RGB"""
    hex_color = hex_color.lstrip('#')
    return tuple(int(hex_color[i:i+2], 16) for i in (0, 2, 4))


def rgb_to_hex(r: int, g: int, b: int) -> str:
    """RGB 颜色转 HEX"""
    return f"#{r:02x}{g:02x}{b:02x}"


def rgba_to_css(r: int, g: int, b: int, a: float = 1.0) -> str:
    """RGBA 转 CSS 颜色字符串"""
    if a == 1.0:
        return f"rgb({r}, {g}, {b})"
    return f"rgba({r}, {g}, {b}, {a})"


def normalize_class_name(name: str) -> str:
    """规范化类名"""
    import re
    # 替换空格和特殊字符为连字符
    name = re.sub(r'[^\w\s-]', '', name)
    name = re.sub(r'[\s]+', '-', name)
    return name.lower()


__all__ = [
    "hex_to_rgb",
    "rgb_to_hex",
    "rgba_to_css",
    "normalize_class_name",
]
