# /// script
# requires-python = ">=3.10"
# dependencies = ["pillow>=11,<13", "resvg-py==0.5.0"]
# ///
"""从单个独立 SVG 或 PNG 导出浏览器、搜索和触屏图标。"""
import argparse
import io
from pathlib import Path
import re
import xml.etree.ElementTree as ET

from PIL import Image, ImageOps
from resvg_py import svg_to_bytes


def load_logo(source):
    if source.suffix.lower() == ".svg":
        svg = source.read_text(encoding="utf-8-sig")
        if re.search(r"<!DOCTYPE|<!ENTITY|@import", svg, re.I):
            raise ValueError("请提供不含文档类型、实体或外部样式的独立 SVG")
        root = ET.fromstring(svg)
        for node in root.iter():
            if node.tag.split("}")[-1].lower() in {"image", "feimage", "script", "foreignobject", "text"}:
                raise ValueError("请先将文字转路径，移除嵌入图像、外部资源和脚本")
            for key, value in node.attrib.items():
                if key.split("}")[-1] == "href" and not value.startswith("#"):
                    raise ValueError("不允许外部资源引用")
        data = svg_to_bytes(svg_string=svg, width=768, skip_system_fonts=True)
        image = Image.open(io.BytesIO(data))
    else:
        image = Image.open(source, formats=["PNG"])
        if max(image.size) < 192:
            raise ValueError("请提供长边至少 192 像素的 PNG 或矢量源文件")
    image = image.convert("RGBA")
    if not image.getbbox():
        raise ValueError("没有可见图形")
    return image


def square(logo, size):
    scaled = ImageOps.contain(logo, (size, size), Image.Resampling.LANCZOS)
    canvas = Image.new("RGBA", (size, size))
    canvas.paste(scaled, ((size - scaled.width) // 2, (size - scaled.height) // 2))
    return canvas


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", type=Path)
    parser.add_argument("output", type=Path, help="尚未创建的输出目录")
    args = parser.parse_args()
    logo = load_logo(args.source)
    args.output.mkdir(parents=True, exist_ok=False)
    for n in (48, 96, 192, 180):
        name = "apple-touch-icon.png" if n == 180 else f"favicon-{n}x{n}.png"
        path = args.output / name
        square(logo, n).save(path)
        with Image.open(path) as icon:
            icon.load()
            if icon.size != (n, n) or not icon.getbbox():
                raise ValueError(f"图标验证失败 {path}")
    sizes = [(16, 16), (32, 32), (48, 48)]
    ico = args.output / "favicon.ico"
    square(logo, 48).save(ico, sizes=sizes)
    with Image.open(ico) as icon:
        if icon.ico.sizes() != set(sizes):
            raise ValueError("ICO 缺少目标尺寸")
        for size in sizes:
            icon.ico.getimage(size).load()
    print(f"已校验 4 个 PNG 和 1 个多尺寸 ICO，输出目录 {args.output}")


if __name__ == "__main__":
    main()
