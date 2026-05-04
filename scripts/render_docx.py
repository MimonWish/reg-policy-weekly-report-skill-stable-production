"""
render_docx.py — 将周报 JSON 渲染为带格式的 Word 文档

格式标注约定（在 paragraph1/paragraph2 字段中使用）：
  [[R:文字]]  → 红色加粗
  [[B:文字]]  → 仅加粗
  其余文字    → 普通样式

用法：
  python render_docx.py --input report.json --output 监管政策周报_2026.05.03.docx
  python render_docx.py --input report.json  # 自动按 report_date 命名输出文件
"""

import argparse
import json
import re
import sys
from pathlib import Path
from docx import Document
from docx.shared import Pt, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH

RED = RGBColor(0xFF, 0x00, 0x00)
FONT_SIZE = Pt(11)
TITLE_SIZE = Pt(14)

# 解析 [[R:...]] / [[B:...]] 标注
_TAG = re.compile(r'\[\[([RB]):(.+?)\]\]')

def _parse_segments(text):
    """返回 [(str, bold, red), ...]"""
    segments = []
    pos = 0
    for m in _TAG.finditer(text):
        if m.start() > pos:
            segments.append((text[pos:m.start()], False, False))
        tag, content = m.group(1), m.group(2)
        segments.append((content, True, tag == 'R'))
        pos = m.end()
    if pos < len(text):
        segments.append((text[pos:], False, False))
    return segments or [(text, False, False)]

def _add_run(para, text, bold=False, red=False):
    run = para.add_run(text)
    run.bold = bold
    run.font.size = FONT_SIZE
    if red:
        run.font.color.rgb = RED

def _add_formatted_para(doc, text, space_after=6):
    p = doc.add_paragraph()
    p.paragraph_format.space_after = Pt(space_after)
    for seg_text, bold, red in _parse_segments(text):
        _add_run(p, seg_text, bold, red)

def render(report: dict, output_path: str):
    doc = Document()
    doc.styles['Normal'].font.size = FONT_SIZE

    # 周报标题
    for line in ['监管政策周报', f"#{report['report_date']}".replace('-', '.')]:
        p = doc.add_paragraph()
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        run = p.add_run(line)
        run.bold = True
        run.font.size = TITLE_SIZE

    doc.add_paragraph()

    for item in report['items']:
        # 条目标题
        p = doc.add_paragraph()
        run = p.add_run(f"{item['index']}. {item['title']}")
        run.bold = True
        run.font.size = FONT_SIZE

        # 第一段
        _add_formatted_para(doc, item['paragraph1'])

        # 第二段（仅重点文件）
        if item.get('paragraph2'):
            _add_formatted_para(doc, item['paragraph2'])

        doc.add_paragraph()

    doc.save(output_path)
    print(f'saved: {output_path}')

SKILL_ROOT = Path(__file__).parent.parent
OUTPUT_DIR = SKILL_ROOT / "output"

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--input', required=True)
    parser.add_argument('--output', default=None)
    args = parser.parse_args()

    with open(args.input, encoding='utf-8') as f:
        report = json.load(f)

    if args.output:
        out = args.output
    else:
        date = report.get('report_date', 'YYYY.MM.DD').replace('-', '.')
        OUTPUT_DIR.mkdir(exist_ok=True)
        out = str(OUTPUT_DIR / f"监管政策周报_{date}.docx")

    render(report, out)

if __name__ == '__main__':
    main()
