#!/usr/bin/env python3
"""Converte um .pptx simples (formas, texto, tabelas e imagens) em PDF via Chrome headless.

Serve quando não há LibreOffice/PowerPoint: lê as formas com python-pptx, escreve um HTML
com uma página 10x7,5 pol por slide e imprime-o com o Chrome. Só suporta o que o
gerar_apresentacao_final.py usa (retângulos, ovais, setas, caixas de texto, tabelas, imagens).

    python scripts/pptx_para_pdf.py documentos/Apresentacao_Work7_Abl.pptx
"""

from __future__ import annotations

import argparse
import base64
import html
import shutil
import subprocess
import tempfile
from pathlib import Path

from pptx import Presentation
from pptx.enum.shapes import MSO_SHAPE_TYPE
from pptx.enum.text import MSO_ANCHOR, PP_ALIGN
from pptx.util import Emu

PX = 96 / 914400  # EMU -> px (96 dpi)


def px(v) -> float:
    return round(int(v) * PX, 2)


def hexcolor(fill) -> str | None:
    try:
        if fill.type is not None and fill.type == 1:
            return "#" + str(fill.fore_color.rgb)
    except Exception:
        pass
    return None


def paragraphs_html(tf) -> str:
    out = []
    last = len(tf.paragraphs) - 1
    for i, p in enumerate(tf.paragraphs):
        al = {PP_ALIGN.CENTER: "center", PP_ALIGN.RIGHT: "right"}.get(p.alignment, "left")
        runs = []
        size = 12
        for r in p.runs:
            f = r.font
            size = f.size.pt if f.size else 12
            style = f"font-size:{size * 96 / 72:.2f}px;color:#{f.color.rgb};"
            if f.bold:
                style += "font-weight:700;"
            if f.italic:
                style += "font-style:italic;"
            runs.append(f'<span style="{style}">{html.escape(r.text)}</span>')
        space = 0 if i == last else (p.space_after.pt * 96 / 72 if p.space_after is not None else 0)
        body = "".join(runs) or "&nbsp;"
        out.append(f'<div style="text-align:{al};margin-bottom:{space:.1f}px;line-height:1.2;'
                   f'font-size:{size * 96 / 72:.2f}px">{body}</div>')
    return "".join(out)


def text_box(shape, extra: str = "") -> str:
    tf = shape.text_frame
    anchor = {MSO_ANCHOR.MIDDLE: "center", MSO_ANCHOR.BOTTOM: "flex-end"}.get(tf.vertical_anchor, "flex-start")
    pad = f"{px(tf.margin_top)}px {px(tf.margin_right)}px {px(tf.margin_bottom)}px {px(tf.margin_left)}px"
    return (f'<div style="position:absolute;left:{px(shape.left)}px;top:{px(shape.top)}px;'
            f'width:{px(shape.width)}px;height:{px(shape.height)}px;display:flex;flex-direction:column;'
            f'justify-content:{anchor};padding:{pad};box-sizing:border-box;font-family:Arial,Helvetica,sans-serif;'
            f'overflow:hidden;{extra}">{paragraphs_html(tf)}</div>')


def shape_html(shape) -> str:
    st = shape.shape_type
    if st == MSO_SHAPE_TYPE.TEXT_BOX:
        return text_box(shape)
    if st == MSO_SHAPE_TYPE.PICTURE:
        data = base64.b64encode(shape.image.blob).decode()
        return (f'<img src="data:image/png;base64,{data}" style="position:absolute;left:{px(shape.left)}px;'
                f'top:{px(shape.top)}px;width:{px(shape.width)}px;height:{px(shape.height)}px">')
    if shape.has_table if hasattr(shape, "has_table") else False:
        t = shape.table
        rows = []
        for ri, row in enumerate(t.rows):
            cells = []
            for ci, c in enumerate(row.cells):
                bg = hexcolor(c.fill) or "#FFFFFF"
                al = c.text_frame.paragraphs[0].alignment
                al = {PP_ALIGN.CENTER: "center", PP_ALIGN.RIGHT: "right"}.get(al, "left")
                cells.append(f'<td style="background:{bg};text-align:{al};border:1px solid #C9D3EE;'
                             f'padding:{px(c.margin_top)}px {px(c.margin_right)}px;vertical-align:middle">'
                             f'{paragraphs_html(c.text_frame)}</td>')
            rows.append(f'<tr style="height:{px(row.height)}px">{"".join(cells)}</tr>')
        cols = "".join(f'<col style="width:{px(c.width)}px">' for c in t.columns)
        return (f'<table style="position:absolute;left:{px(shape.left)}px;top:{px(shape.top)}px;'
                f'width:{px(shape.width)}px;border-collapse:collapse;table-layout:fixed;'
                f'font-family:Arial,Helvetica,sans-serif"><colgroup>{cols}</colgroup>{"".join(rows)}</table>')
    # autoforma
    fill = hexcolor(shape.fill)
    line = None
    try:
        line = "#" + str(shape.line.color.rgb)
    except Exception:
        pass
    style = (f"position:absolute;left:{px(shape.left)}px;top:{px(shape.top)}px;width:{px(shape.width)}px;"
             f"height:{px(shape.height)}px;box-sizing:border-box;")
    style += f"background:{fill};" if fill else ""
    if line and line != fill:
        style += f"border:1.5px solid {line};"
    ast = getattr(shape, "auto_shape_type", None)
    name = str(ast)
    if "OVAL" in name:
        style += "border-radius:50%;"
    elif "ROUNDED" in name:
        r = shape.adjustments[0] if len(shape.adjustments) else 0.1667
        style += f"border-radius:{min(px(shape.width), px(shape.height)) * r:.1f}px;"
    elif "RIGHT_ARROW" in name:
        style += "clip-path:polygon(0 25%,60% 25%,60% 0,100% 50%,60% 100%,60% 75%,0 75%);"
    out = f'<div style="{style}"></div>'
    if shape.has_text_frame and shape.text_frame.text.strip():
        out += text_box(shape)
    return out


def build_html(pptx: Path) -> str:
    prs = Presentation(str(pptx))
    w, h = px(prs.slide_width), px(prs.slide_height)
    pages = []
    for slide in prs.slides:
        body = "".join(shape_html(s) for s in slide.shapes)
        pages.append(f'<section style="position:relative;width:{w}px;height:{h}px;overflow:hidden;'
                     f'background:#fff;page-break-after:always;break-after:page">{body}</section>')
    return (f'<!doctype html><meta charset="utf-8"><style>@page{{size:{w}px {h}px;margin:0}}'
            f'html,body{{margin:0;padding:0}}*{{-webkit-print-color-adjust:exact;print-color-adjust:exact}}'
            f'</style>{"".join(pages)}')


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("pptx", type=Path)
    ap.add_argument("--pdf", type=Path, help="destino (por omissão, junto ao .pptx)")
    ap.add_argument("--html-only", action="store_true")
    a = ap.parse_args()
    pdf = a.pdf or a.pptx.with_suffix(".pdf")
    chrome = shutil.which("google-chrome") or shutil.which("chromium") or shutil.which("chromium-browser")
    with tempfile.TemporaryDirectory() as tmp:
        page = Path(tmp) / "slides.html"
        page.write_text(build_html(a.pptx), encoding="utf-8")
        if a.html_only or not chrome:
            print(page.read_text()[:0])
            raise SystemExit("Chrome não encontrado" if not chrome else 0)
        subprocess.run([chrome, "--headless", "--disable-gpu", "--no-sandbox", "--no-pdf-header-footer",
                        f"--print-to-pdf={pdf}", page.as_uri()], check=True, stderr=subprocess.DEVNULL)
    print("Escrito", pdf)


if __name__ == "__main__":
    main()
