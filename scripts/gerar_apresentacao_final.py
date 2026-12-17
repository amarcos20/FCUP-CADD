#!/usr/bin/env python3
"""Gera a apresentação final do Work 7 (template 4:3 do grupo) com as alterações escolhidas.

Estrutura: análise do enol (06) e do N-OH (35), conclusões revistas, um slide para a
alteração escolhida do 06 (azetidina) e outro para o 35, ambos com DOI, e apêndice.

    python scripts/gerar_apresentacao_final.py [--output documentos/Apresentacao_Work7_Abl.pptx]

Requer python-pptx. As estruturas 2D vêm de figuras/estruturas/ (geradas com RDKit
para a versão anterior da apresentação).
"""

from __future__ import annotations

import argparse
import re
from pathlib import Path

from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import MSO_ANCHOR, PP_ALIGN
from pptx.util import Inches, Pt

ROOT = Path(__file__).resolve().parents[1]
FIG = ROOT / "figuras" / "estruturas"
DEFAULT_OUTPUT = ROOT / "documentos" / "Apresentacao_Work7_Abl.pptx"

NAVY, NAVY2, BLUE, LAV = "19206A", "53588F", "4472C4", "B9C1EA"
GREY, G5, CARD, WHITE, AMBER, PALE = "D3D3D3", "555555", "E9EDF7", "FFFFFF", "D97706", "F6F7FB"
GREEN = "0B7A4B"
META = "Work 7 · CADD · 2026/2027\nGrupo 1_PL2"


def rgb(h: str) -> RGBColor:
    return RGBColor.from_string(h)


def rect(slide, x, y, w, h, fill, *, rounded=False, line=None):
    shape = slide.shapes.add_shape(
        MSO_SHAPE.ROUNDED_RECTANGLE if rounded else MSO_SHAPE.RECTANGLE,
        Inches(x), Inches(y), Inches(w), Inches(h),
    )
    if rounded:
        shape.adjustments[0] = 0.06
    if fill is None:
        shape.fill.background()
    else:
        shape.fill.solid()
        shape.fill.fore_color.rgb = rgb(fill)
    shape.line.color.rgb = rgb(line or fill or WHITE)
    shape.shadow.inherit = False
    return shape


def text(slide, s, x, y, w, h, *, size=13, fg=NAVY, bold=False, italic=False,
         align=PP_ALIGN.LEFT, valign=MSO_ANCHOR.TOP, space=2, margin=0):
    """Caixa de texto. '**x**' = negrito, '__x__' = itálico; '\\n' = novo parágrafo."""
    box = slide.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
    f = box.text_frame
    f.word_wrap = True
    f.margin_left = f.margin_right = f.margin_top = f.margin_bottom = Inches(margin)
    f.vertical_anchor = valign
    for i, line in enumerate(s.split("\n")):
        p = f.paragraphs[0] if i == 0 else f.add_paragraph()
        p.alignment = align
        p.space_after = Pt(space)
        for part in re.split(r"(\*\*.+?\*\*|__.+?__)", line):
            if not part:
                continue
            b, it = bold, italic
            if part.startswith("**"):
                part, b = part[2:-2], True
            elif part.startswith("__"):
                part, it = part[2:-2], True
            r = p.add_run()
            r.text = part
            r.font.name = "Arial"
            r.font.size = Pt(size)
            r.font.bold = b
            r.font.italic = it
            r.font.color.rgb = rgb(fg)
    return box


def card(slide, x, y, w, h, label, body, *, fill=CARD, fg=NAVY, size=11.5, label_size=11):
    rect(slide, x, y, w, h, fill, rounded=True)
    text(slide, label.upper(), x + 0.16, y + 0.1, w - 0.32, 0.28, size=label_size, fg=fg, bold=True)
    text(slide, body, x + 0.16, y + 0.42, w - 0.32, h - 0.5, size=size, fg=fg)


def circle(slide, n, x, y, d=0.34):
    c = slide.shapes.add_shape(MSO_SHAPE.OVAL, Inches(x), Inches(y), Inches(d), Inches(d))
    c.fill.solid()
    c.fill.fore_color.rgb = rgb(NAVY)
    c.line.color.rgb = rgb(NAVY)
    f = c.text_frame
    f.margin_left = f.margin_right = f.margin_top = f.margin_bottom = 0
    f.vertical_anchor = MSO_ANCHOR.MIDDLE
    p = f.paragraphs[0]
    p.alignment = PP_ALIGN.CENTER
    r = p.add_run()
    r.text = str(n)
    r.font.name, r.font.size, r.font.bold = "Arial", Pt(12), True
    r.font.color.rgb = rgb(WHITE)


def table(slide, headers, rows, x, y, widths, row_h, *, size=10.5, hl=None, first_left=True):
    hl = hl or {}
    shape = slide.shapes.add_table(len(rows) + 1, len(headers), Inches(x), Inches(y),
                                   Inches(sum(widths)), Inches(row_h * (len(rows) + 1)))
    t = shape.table
    for col, w in zip(t.columns, widths):
        col.width = Inches(w)
    for r in t.rows:
        r.height = Inches(row_h)
    for ri, vals in enumerate([headers, *rows]):
        for ci, v in enumerate(vals):
            cell = t.cell(ri, ci)
            cell.text = v
            cell.margin_left = cell.margin_right = Inches(0.06)
            cell.margin_top = cell.margin_bottom = Inches(0.02)
            cell.vertical_anchor = MSO_ANCHOR.MIDDLE
            cell.fill.solid()
            head = ri == 0
            cell.fill.fore_color.rgb = rgb(NAVY if head else WHITE)
            colr = WHITE if head else NAVY
            bold = head
            if (ri, ci) in hl:
                colr, bold = hl[(ri, ci)], True
            p = cell.text_frame.paragraphs[0]
            p.alignment = PP_ALIGN.LEFT if (ci == 0 and first_left) else PP_ALIGN.CENTER
            for run in p.runs:
                run.font.name, run.font.size, run.font.bold = "Arial", Pt(size), bold
                run.font.color.rgb = rgb(colr)


class Deck:
    def __init__(self):
        self.pres = Presentation()
        self.pres.slide_width = Inches(10)
        self.pres.slide_height = Inches(7.5)
        self.pres.core_properties.author = "Afonso Marcos; Pedro Afonso"
        self.pres.core_properties.title = "Work 7 - Inibidores da Abl tirosina cinase 06 e 35"
        self.n = 0

    def blank(self):
        s = self.pres.slides.add_slide(self.pres.slide_layouts[6])
        self.n += 1
        return s

    def content(self, title, source=None, meta=META, headline=None):
        s = self.blank()
        rect(s, 0, 0, 10, 0.94, NAVY)
        text(s, title, 0.39, 0.15, 7.4, 0.64, size=28 if len(title) < 30 else 24,
             fg=WHITE, bold=True, valign=MSO_ANCHOR.MIDDLE)
        text(s, meta, 7.3, 0.22, 2.3, 0.5, size=10, fg=LAV, bold=True, align=PP_ALIGN.RIGHT)
        if headline:
            text(s, headline, 0.39, 1.02, 9.22, 0.56, size=15, bold=True, valign=MSO_ANCHOR.MIDDLE)
        if source:
            text(s, source, 0.39, 7.1, 8.6, 0.3, size=9, fg=NAVY2, italic=True)
        text(s, str(self.n), 9.1, 7.0, 0.5, 0.32, size=16, bold=True, align=PP_ALIGN.RIGHT)
        return s

    def cover(self, subtitle=None):
        s = self.blank()
        rect(s, 0, 0, 10, 3.75, NAVY)
        rect(s, 0, 3.75, 10, 3.75, GREY)
        text(s, "Descoberta de Fármacos\nAuxiliado por Computador", 0.5, 0.95, 9, 1.4, size=36,
             fg=WHITE, bold=True, align=PP_ALIGN.CENTER)
        text(s, "2026/2027", 2, 2.6, 6, 0.4, size=18, fg=LAV, align=PP_ALIGN.CENTER)
        if subtitle:
            text(s, subtitle, 2, 3.1, 6, 0.4, size=20, fg=LAV, italic=True, align=PP_ALIGN.CENTER)
        text(s, "Inibidores da Abl tirosina cinase\n06 (AST-487) e 35 (palbociclib)", 0.5, 4.85, 9, 1.0,
             size=22, fg=G5, bold=True, align=PP_ALIGN.CENTER)
        text(s, "Afonso Marcos (202404088) · Pedro Afonso (202404125)\nGrupo 1_PL2", 0.5, 6.05, 9, 0.7,
             size=14, fg=G5, align=PP_ALIGN.CENTER)


def docking_slide(d, title, headline, source, orig, mod, orig_rows, mod_rows, banner, change,
                  img_o, img_m, img_h, lab_o, lab_m):
    s = d.content(f"{title}", source, headline=headline)
    # esquerda
    rect(s, 0.39, 1.65, 4.3, 0.95, WHITE, rounded=True, line=NAVY)
    text(s, orig[0], 0.55, 1.72, 4.0, 0.26, size=9.5, bold=True)
    text(s, orig[1], 0.55, 1.98, 4.0, 0.55, size=28, bold=True)
    rect(s, 5.31, 1.65, 4.3, 0.95, NAVY, rounded=True)
    text(s, "MODIFICADO", 5.47, 1.72, 4.0, 0.26, size=9.5, fg=LAV, bold=True)
    text(s, mod, 5.47, 1.98, 4.0, 0.55, size=28, fg=WHITE, bold=True)
    table(s, ["Ligação H", "d / Å", "Tipo"], orig_rows, 0.39, 2.75, [2.4, 0.95, 0.95], 0.29, size=10)
    table(s, ["Ligação H", "d / Å", "Tipo"], mod_rows, 5.31, 2.75, [2.4, 0.95, 0.95], 0.29, size=10)
    arrow = s.shapes.add_shape(MSO_SHAPE.RIGHT_ARROW, Inches(4.78), Inches(3.2), Inches(0.45), Inches(0.5))
    arrow.fill.solid()
    arrow.fill.fore_color.rgb = rgb(BLUE)
    arrow.line.color.rgb = rgb(BLUE)
    rect(s, 0.39, 4.6, 9.22, 2.4, CARD, rounded=True)
    text(s, change, 0.55, 4.67, 8.9, 0.3, size=11, bold=True, align=PP_ALIGN.CENTER)
    ih = img_h
    s.shapes.add_picture(str(img_o), Inches(1.0), Inches(5.0), height=Inches(ih))
    s.shapes.add_picture(str(img_m), Inches(5.3), Inches(5.0), height=Inches(ih))
    text(s, lab_o, 1.0, 6.78, 3.7, 0.2, size=9, fg=NAVY2, bold=True, align=PP_ALIGN.CENTER)
    text(s, lab_m, 5.3, 6.78, 3.7, 0.2, size=9, fg=NAVY2, bold=True, align=PP_ALIGN.CENTER)
    return s


def lipinski_slide(d, headline_title, rows, orig_h, mod_h, reading, why, rows2, reading2, hl=None, hl2=None):
    s = d.content("Lipinski e Farmacocinética prevista",
                  "Fonte: SwissADME; critérios de Lipinski (MW, logP, dadores, aceitadores) e de Veber (ligações rotativas, TPSA)")
    table(s, ["Parâmetro", "Critério", orig_h, mod_h], rows, 0.3, 1.15, [1.95, 1.2, 1.55, 1.55], 0.31,
          size=10.5, hl=hl)
    rect(s, 6.75, 1.15, 2.95, 2.5, NAVY, rounded=True)
    text(s, "LEITURA", 6.93, 1.25, 2.6, 0.3, size=13, fg=WHITE, bold=True)
    text(s, reading, 6.93, 1.6, 2.62, 2.0, size=11, fg=WHITE)
    rect(s, 0.3, 3.85, 9.4, 1.1, CARD, rounded=True)
    text(s, "PORQUE É QUE ISTO IMPORTA", 0.5, 3.93, 8, 0.28, size=12, bold=True)
    text(s, why, 0.5, 4.25, 9.0, 0.7, size=11)
    table(s, ["Parâmetro", orig_h.replace("orig.", "orig."), mod_h], rows2, 0.3, 5.15, [2.2, 1.3, 1.3], 0.3,
          size=10.5, hl=hl2)
    rect(s, 5.3, 5.15, 4.4, 1.8, NAVY, rounded=True)
    text(s, "LEITURA ADMET", 5.48, 5.23, 4.0, 0.28, size=12, fg=WHITE, bold=True)
    text(s, reading2, 5.48, 5.55, 4.05, 1.4, size=10.5, fg=WHITE)
    return s


def build(output: Path):
    d = Deck()

    # 1 · capa
    d.cover()

    # 2 · introdução
    s = d.content("Introdução", "Fonte: guião do Work 7", meta="CADD · 2026/2027\nGrupo 1_PL2")
    text(s, "ÍNDICE", 0.2, 1.1, 3, 0.35, size=15, fg=NAVY2, bold=True)
    items = [(1, "O alvo: Abl tirosina cinase", 0.2, 1.5), (2, "Métodos: docking e SwissADME", 0.2, 1.95),
             (3, "Resultados: afinidade e interações", 3.45, 1.5), (4, "Resultados: ADMET previsto", 3.45, 1.95),
             (5, "Conclusão", 6.85, 1.5)]
    for n, t, x, y in items:
        circle(s, n, x, y)
        text(s, t, x + 0.42, y, 2.9, 0.34, size=12, valign=MSO_ANCHOR.MIDDLE)
    for x in (3.3, 6.7):
        rect(s, x, 1.5, 0.04, 0.85, BLUE)
    card(s, 0.2, 2.75, 2.9, 2.2, "Objetivo",
         "Avaliar __in silico__ se uma modificação estrutural no AST-487 (06) e no palbociclib (35) melhora a afinidade para a Abl sem piorar o perfil ADMET previsto.", size=12.5, label_size=14)
    card(s, 3.25, 2.75, 3.6, 2.2, "Alvo principal",
         "**Função**: tirosina cinase que regula a proliferação celular.\n**Patologia (LMC)**: fusão BCR-ABL mantém atividade catalítica constitutiva.\n**Mecanismo**: inibição competitiva no sítio de ligação do ATP.", size=12, label_size=14)
    card(s, 7.0, 2.75, 2.8, 2.2, "O que medimos",
         "**Docking e ligações de H** (__alvo certo__).\n**SwissADME**: MW, TPSA, Lipinski/Veber, BHE, P-gp e CYP (__concentração e duração__).", size=12, label_size=14)
    rect(s, 1.9, 5.65, 6.2, 1.2, NAVY, rounded=True)
    text(s, "LIMITE DO MÉTODO", 1.9, 5.72, 6.2, 0.4, size=20, fg=WHITE, bold=True, align=PP_ALIGN.CENTER)
    text(s, "Modelos __in silico__ (Docking e SwissADME) estimam encaixe e ADMET, mas não validam eficácia, toxicidade ou farmacocinética __in vivo__.",
         2.05, 6.15, 5.9, 0.65, size=12, fg=WHITE, align=PP_ALIGN.CENTER)

    # 3 · métodos
    s = d.content("Métodos", "Fonte: ficheiros SDF/PDB do projeto, SeamDock e SwissADME")
    text(s, "Do composto de partida às previsões ADMET", 0.39, 1.08, 9, 0.4, size=17, bold=True)
    steps = [
        "**Compostos de partida**: AST-487 (__CHEMBL574738__) e palbociclib (__CHEMBL189963__) (__ficheiros SDF__).",
        "**Modificação**: construção de 1 análogo por composto no PyMOL.",
        "**Docking**: SeamDock (__Vina__) no sítio de ligação do ATP da Abl; análise da pose 1 (__interações não covalentes__).",
        "**Interações**: medições em PyMOL (__A ≤ 3,5 Å; WA 3,5–4,0 Å__) e sobreposição das poses.",
        "**ADMET**: SwissADME (__propriedades físico-químicas, Lipinski, Veber, BOILED-Egg, P-gp e CYP__).",
    ]
    for i, t in enumerate(steps):
        y = 1.7 + i * 0.68
        circle(s, i + 1, 0.39, y, 0.4)
        text(s, t, 0.95, y, 8.7, 0.5, size=12.5, valign=MSO_ANCHOR.MIDDLE)
    card(s, 1.9, 5.3, 6.4, 1.65, "O que é docking?",
         "• Apenas interações não covalentes no sítio de ligação.\n• Score mais negativo = encaixe mais estável.\n• Diferenças < 1 kcal/mol podem ser ruído/margem do modelo.\n• Complementado por ligações de H para avaliar a fixação.",
         size=11.5, label_size=14)

    # 4 · 06 docking
    docking_slide(
        d, "Inibidor 06 · Docking", "−7,7 → −8,4 kcal/mol, mas com ligações de hidrogénio diferentes",
        "Fonte: sessões PyMOL de docking, pose 1. A ≤ 3,5 Å; WA 3,5–4,0 Å. Imagens geradas pelo RDKit em Python",
        ("ORIGINAL · AST-487 CHEMBL574738 · Novartis", "−7,7 kcal/mol"), "−8,4 kcal/mol",
        [["N7 – Met58-SD", "3,91", "WA"], ["O1 – Asp149-OD2", "3,34", "A"]],
        [["N1 – Glu54-OE1", "3,16", "A"], ["N5 – Ser153-OG", "3,14", "A"], ["N5 – Lys168-O", "2,81", "A"],
         ["N4 – Lys168-O", "3,15", "A"], ["O1 – Lys39-NZ", "3,17", "A"]],
        None,
        "ALTERAÇÃO 1: ureia (C=O) → enol (C=CH–OH)  (dadores de H: 3 → 4; MW: 529,6 → 543,6 g/mol)",
        FIG / "06_original.png", FIG / "06_enol.png", 1.75, "ORIGINAL", "MODIFICADO (ENOL)")

    # 5 · 06 lipinski
    lipinski_slide(
        d, "06",
        [["Fórmula molecular", "—", "C26H30F3N7O2", "C27H32F3N7O2"], ["MW (g/mol)", "≤ 500", "529,6 ✗", "543,6 ✗"],
         ["TPSA (Å²)", "20 a 130", "94,65 ✓", "97,81 ✓"], ["Dadores de H", "≤ 5", "3 ✓", "4 ✓"],
         ["Aceitadores (N+O)", "≤ 10", "9 ✓", "9 ✓"], ["Ligações rotativas", "≤ 10 (Veber)", "11 ✗", "11 ✗"],
         ["Violações de Lipinski", "≤ 1", "1", "1"]],
        "06 orig.", "06 mod.",
        "**Uma violação de Lipinski nos dois estados**: peso molecular acima de 500 g/mol.\n\n**Falha também Veber**, com 11 ligações rotativas.",
        "Por via oral, o fármaco atravessa a mucosa sobretudo por difusão passiva: moléculas grandes e muito flexíveis absorvem-se mal. O inibidor 06 falha Lipinski e Veber antes e depois; o enol ainda lhe adiciona 14 g/mol.",
        [["Absorção GI", "Alta", "Alta"], ["Permeante da BBB", "Não", "Não"], ["Substrato de P-gp", "Sim", "Não"],
         ["Inibidor de CYP3A4", "Sim", "Sim"], ["CYP inibidas (de 5)", "4", "3"]],
        "**Deixa de ser substrato de P-gp**, a bomba de efluxo que expulsa o fármaco da célula e favorece a resistência tumoral.\n\nCom isso, **reduz-se o efluxo** e o composto tende a manter-se mais tempo dentro da célula tumoral para atuar.",
        hl2={(3, 3): AMBER})

    # 6 · 35 docking
    docking_slide(
        d, "Inibidor 35 · Docking", "−8,9 → −9,2 kcal/mol; Asp149 e Ser153 mantêm-se, surge Lys168",
        "Fonte: sessões PyMOL de docking, pose 1. A ≤ 3,5 Å; WA 3,5–4,0 Å.",
        ("ORIGINAL · Palbociclib CHEMBL189963 · Pfizer", "−8,9 kcal/mol"), "−9,2 kcal/mol",
        [["N7 – Asp149-OD2", "3,14", "A"], ["N2 – Asp149-OD2", "3,09", "A"], ["N6 – Asp149-OD2", "3,33", "A"],
         ["N4 – Ser153-OG", "2,90", "A"]],
        [["N5 – Asp149-OD2", "3,12", "A"], ["N2 – Asp149-OD2", "3,12", "A"], ["N7 – Ser153-OG", "2,83", "A"],
         ["O1 – Lys168-O", "2,81", "A"]],
        None,
        "ALTERAÇÃO: N–H da piperazina → N–OH  (MW 447,5 → 463,5; TPSA 105,0 → 116,5 Å²)",
        FIG / "35_original.png", FIG / "35_NOH.png", 1.7, "ORIGINAL", "MODIFICADO (N-OH)")

    # 7 · 35 lipinski
    lipinski_slide(
        d, "35",
        [["Fórmula molecular", "—", "C24H29N7O2", "C24H29N7O3"], ["MW (g/mol)", "≤ 500", "447,5 ✓", "463,5 ✓"],
         ["TPSA (Å²)", "20 a 130", "105,04 ✓", "116,48 ✓"], ["Dadores de H", "≤ 5", "2 ✓", "2 ✓"],
         ["Aceitadores (N+O)", "≤ 10", "9 ✓", "10 ✓"], ["Ligações rotativas", "≤ 10 (Veber)", "5 ✓", "5 ✓"],
         ["Violações de Lipinski", "≤ 1", "0", "0"]],
        "35 orig.", "35 mod.",
        "**Zero violações de Lipinski e de Veber**, antes e depois.\n\nA modificação sobe a TPSA e um aceitador, sem sair dos limites.",
        "O 35 entra no exercício com margem: MW 447,5, cinco ligações rotativas e nenhuma violação. Por isso suporta uma modificação polar sem perder a absorção oral prevista, ao contrário do 06, que já partia de fora dos limites.",
        [["Absorção GI", "Alta", "Alta"], ["Permeante da BBB", "Não", "Não"], ["Substrato de P-gp", "Sim", "Sim"],
         ["Inibidor de CYP3A4", "Não", "Não"], ["CYP inibidas (de 5)", "2", "2"]],
        "**Perfil igual ao do original em tudo**: absorção GI alta, sem BBB, não inibe a CYP3A4.\n\n**Continua substrato de P-gp** (__o ponto a melhorar a seguir__).\n\nA CYP3A4 prevista pelo SwissADME é inibição reversível; não cobre inativação dependente de metabolismo (ver slide 10).")

    # 8 · conclusões
    s = d.content("Conclusões", "Resultados computacionais: não demonstram eficácia, segurança nem biodisponibilidade real",
                  headline="Ambos os análogos melhoram o score previsto. Escolhemos a azetidina para o 06 e mantemos o N-OH no 35, com novo enquadramento.")
    card(s, 0.39, 1.7, 4.55, 2.15, "06 · alteração escolhida", 
         "O enol melhora o encaixe (−8,4) e deixa de ser substrato de P-gp, mas mantém as violações de Lipinski e Veber. **Etilpiperazina → azetidina**, mantendo o enol: MW 486,5, 10 lig. rotativas, **0 violações** e P-gp = Não.",
         fill=NAVY, fg=WHITE, size=11)
    card(s, 5.06, 1.7, 4.55, 2.15, "35 · alteração mantida",
         "**N-OH** mantido: score −8,9 → −9,2, conserva Asp149 e Ser153 e ganha Lys168, com perfil previsto igual ao do original. Passa a ser apresentado como **sondagem do N secundário da piperazina**, e não como oxidação de Fase I do palbociclib; a ligação N–O é um alerta estrutural.",
         fill=BLUE, fg=WHITE, size=11)
    card(s, 0.39, 4.0, 3.0, 1.85, "06 · porquê a azetidina",
         "Mantém o CH₂ e a amina básica da cauda e encolhe só o anel (−57 Da face ao enol). A morfolina, sozinha, ficaria em 516,5 Da (> 500).", fill=NAVY, fg=WHITE, size=10.5, label_size=10.5)
    card(s, 3.5, 4.0, 3.0, 1.85, "06 · ressalvas",
         "XLOGP3 sobe para 4,75 e surge CYP1A2. A pose perde Asp149, Lys168 e Lys39 (contactos SeamDock, sem distâncias): confirmar em PyMOL.", fill=NAVY, fg=WHITE, size=10.5, label_size=10.5)
    card(s, 6.61, 4.0, 3.0, 1.85, "35 · alerta N–O",
         "Amina secundária → hidroxilamina → nitrona → nitroso (lapatinib). Alerta, não exclusão; o score e a ancoragem mantêm-se.", fill=BLUE, fg=WHITE, size=10.5, label_size=10.5)
    rect(s, 0.39, 6.0, 9.22, 0.95, CARD, rounded=True)
    text(s, "PRÓXIMOS PASSOS", 0.55, 6.05, 8.9, 0.26, size=11, bold=True)
    text(s, "Medir as distâncias da azetidina no PyMOL e sobrepor à pose do enol; correr a N-metilação do 35 (sem ligação N–O) como alternativa; ensaio de atividade (IC50) se o resultado se mantiver.",
         0.55, 6.33, 8.9, 0.6, size=10.5)

    # 9 · 06 alteração escolhida
    s = d.content("06 · Alteração escolhida", "Docking: SeamDock/Vina, pose 1. ADMET: SwissADME. Previsões in silico; DOI verificados no PubMed.",
                  headline="Etilpiperazina → azetidina: a única proposta sem violações de Lipinski nem de Veber")
    G = {(2, 3): GREEN, (3, 3): GREEN, (4, 3): GREEN, (5, 3): GREEN}
    table(s, ["Parâmetro", "AST-487", "Enol", "Azetidina"],
          [["Score de docking (kcal/mol)", "−7,7", "−8,4", "−8,3"],
           ["MW (g/mol) ≤ 500", "529,6 ✗", "543,6 ✗", "486,5 ✓"],
           ["Ligações rotativas ≤ 10", "11 ✗", "11 ✗", "10 ✓"],
           ["Violações de Lipinski", "1", "1", "0"],
           ["Violações de Veber", "1", "1", "0"],
           ["TPSA (Å²)", "94,65", "97,81", "94,57"],
           ["XLOGP3", "3,84", "4,80", "4,75"],
           ["ESOL Log S", "−5,17", "−5,85", "−5,57"],
           ["Substrato de P-gp", "Sim", "Não", "Não"],
           ["CYP inibidas (de 5)", "4", "3", "4"]],
          0.39, 1.7, [2.45, 0.95, 0.95, 1.05], 0.295, size=9.8, hl={**G, (1, 3): GREEN, (9, 3): AMBER, (7, 3): AMBER})
    card(s, 5.95, 1.7, 3.66, 1.5, "Alteração",
         "Cauda 4-etilpiperazin-1-ilmetilo → **azetidin-1-ilmetilo**, mantendo o enol, o CF₃, o CH₂ e uma amina básica. Uma só alteração, num só ponto.\n__Custos previstos: XLOGP3 4,75 e CYP1A2.__", size=10.5)
    card(s, 5.95, 3.3, 3.66, 1.4, "Contactos (SeamDock, pose 1)",
         "Glu54 (N6), Ile128 (N3, O2 ×2). Sem Asp149, Lys168 e Lys39. Sem distâncias: __a medir em PyMOL__.", size=10.5)
    card(s, 0.39, 5.05, 4.55, 1.95, "Literatura · SAR da cauda",
         "**El-Damasy et al., J Enzyme Inhib Med Chem 2023.** Num inibidor pan-BCR-ABL, trocar a morfolina pela cauda (4-etilpiperazin-1-il)metilo deu IC50 < 0,5 nM (WT) e 9 nM (T315I): o CH₂ com amina básica é o motivo a preservar.\n**doi:10.1080/14756366.2023.2228515**",
         fill=NAVY, fg=WHITE, size=10)
    card(s, 5.06, 5.05, 4.55, 1.95, "Literatura · azetidina",
         "**Cheekatla, Future Med Chem 2026.** Azetidinas: anel sp³ e rígido que melhora solubilidade e estabilidade metabólica; presentes em fármacos aprovados (baricitinib, cobimetinib).\n**doi:10.1080/17568919.2025.2610169**\n__Apoio de princípio; sem par emparelhado na Abl.__",
         fill=BLUE, fg=WHITE, size=10)

    # 10 · 35 alteração e literatura
    s = d.content("35 · Alteração e literatura", "DOI verificados no PubMed. Resultados in silico; sujeitos a validação experimental.",
                  headline="N-hidroxilação mantida, apresentada como sondagem do N metabolicamente mole")
    card(s, 0.39, 1.7, 4.55, 1.9, "O que se mantém",
         "Score −8,9 → −9,2 kcal/mol (Δ 0,3, dentro da margem).\nAsp149 e Ser153 conservados; ganha Lys168.\n0 violações de Lipinski e de Veber (MW 463,5; TPSA 116,48).\nPerfil ADMET igual ao do original; continua substrato de P-gp.", size=11)
    card(s, 5.06, 1.7, 4.55, 1.9, "Novo enquadramento",
         "O N secundário da piperazina é o ponto metabólico da molécula (sulfonação e oxidação a ácido carboxílico; relatório TGA). A N-hidroxilação **não está descrita** como via do palbociclib, pelo que **não a apresentamos como oxidação de Fase I**. Introduz uma ligação N–O.", size=10.8)
    refs = [
        ("Princípio · Fura 2006",
         "Metabolitos ativos podem ser desenvolvidos como fármacos por direito próprio. Drug Discov Today 11:133.\n**doi:10.1016/S1359-6446(05)03681-0**", NAVY),
        ("Alerta · Paludetto 2019",
         "Alertas estruturais nos inibidores de tirosina cinase geram metabolitos reativos e inativação de CYP. Med Res Rev 39:2105.\n**doi:10.1002/med.21577**", NAVY),
        ("Via da amina secundária · Barbara 2013",
         "Lapatinib: N-hidroxilação → nitrona → nitroso → complexo com a CYP3A4. Drug Metab Dispos 41:1012.\n**doi:10.1124/dmd.113.051151**", BLUE),
        ("Ressalva · Stepan 2011",
         "Cerca de metade dos 200 fármacos mais vendidos tem alertas; a dose diária foi o fator diferenciador. Chem Res Toxicol 24:1345.\n**doi:10.1021/tx200168d**", BLUE),
    ]
    for i, (lab, body, fill) in enumerate(refs):
        x = 0.39 + (i % 2) * 4.67
        y = 3.75 + (i // 2) * 1.5
        card(s, x, y, 4.55, 1.4, lab, body, fill=fill, fg=WHITE, size=9.8, label_size=10.5)
    text(s, "O SwissADME (“não inibe a CYP3A4”) estima inibição reversível, não inativação dependente de metabolismo. Alternativa por testar: N-metilação do N–H, sem ligação N–O.",
         0.39, 6.72, 9.22, 0.34, size=9.8, fg=NAVY, bold=True)

    # 11 · perguntas
    d.cover(subtitle="Perguntas")

    # 12 · apêndice: método
    s = d.content("Apêndice", None, meta="Work 7 · CADD · 2026/2027\nGrupo 1_PL2")
    rect(s, 0.8, 1.7, 8.4, 4.6, NAVY, rounded=True)
    text(s, "Alvo biológico, limites in silico e metodologia", 1.0, 1.85, 8.0, 0.6, size=20, fg=WHITE, bold=True, align=PP_ALIGN.CENTER)
    text(s, "**Abl / BCR-ABL:** tirosina cinase citoplasmática; a translocação t(9;22) origina a fusão BCR-ABL constitutivamente ativa. Inibidores competem pelo sítio de ATP e bloqueiam a transferência do fosfato γ.\n\n**Limites das previsões __in silico__:** scores, ligações de hidrogénio e parâmetros ADMET não validam eficácia, segurança nem biodisponibilidade __in vivo__.\n\n**Fluxo e critérios:** partida de ficheiros SDF → docking no SeamDock (pose 1, interações não covalentes: ligações H fortes A ≤ 3,5 Å e fracas WA 3,5–4,0 Å) → SwissADME (Lipinski, Veber, BOILED-Egg, substrato de P-gp e isoformas CYP).",
         1.05, 2.55, 7.9, 3.6, size=12.5, fg=WHITE)

    # 13 · apêndice 06
    s = d.content("Apêndice", None)
    text(s, "Composto 06 (AST-487): docking e farmacocinética (__consulta rápida__)", 0.39, 1.05, 9.2, 0.4, size=14, bold=True, align=PP_ALIGN.CENTER)
    ap = [["Parâmetro / Aspeto", "Original", "Modificado (enol)", "Leitura / Nota técnica"],
          ["Score de docking", "−7,7 kcal/mol", "−8,4 kcal/mol", "Δ = 0,7 kcal/mol (dentro da margem de ~1 kcal/mol do método)."],
          ["Ligações de hidrogénio", "N7–Met58-SD (3,91 Å, WA); O1–Asp149-OD2 (3,34 Å, A).", "N1–Glu54-OE1; N5–Ser153-OG; N5–Lys168-O; N4–Lys168-O; O1–Lys39-NZ.", "Troca completa de parceiros e perda da ancoragem original (sugere mudança de pose)."],
          ["MW & Lipinski / Veber", "MW 529,6 g/mol (1 violação); 11 lig. rotativas (falha Veber).", "MW 543,6 g/mol (1 violação); 11 lig. rotativas (falha Veber).", "Maior peso e flexibilidade penalizam a difusão passiva GI."],
          ["BOILED-Egg & CYP", "TPSA 94,65 Å² (sem BHE, > ~79 Å²); substrato P-gp; inibe 4/5 CYP.", "TPSA 97,81 Å² (sem BHE); sem P-gp; inibe 3/5 CYP (incl. CYP3A4).", "Ausência de BHE é aceitável num alvo periférico (LMC); mantém risco de interação na Fase I."]]
    table(s, ap[0], ap[1:], 0.3, 1.6, [1.7, 2.45, 2.45, 2.8], 1.0, size=10.2)

    # 14 · apêndice 35
    s = d.content("Apêndice", None)
    text(s, "Composto 35 (Palbociclib): docking e farmacocinética (__consulta rápida__)", 0.39, 1.05, 9.2, 0.4, size=14, bold=True, align=PP_ALIGN.CENTER)
    ap = [["Parâmetro / Aspeto", "Original (palbociclib)", "Modificado (N-hidroxilado)", "Leitura / Nota técnica"],
          ["Score de docking", "−8,9 kcal/mol", "−9,2 kcal/mol", "Δ = 0,3 kcal/mol (dentro da margem do método)."],
          ["Ligações de hidrogénio", "N7, N2, N6–Asp149-OD2; N4–Ser153-OG.", "Conserva Asp149 e Ser153; nova ligação O1–Lys168-O (2,81 Å).", "Mantém âncoras centrais e ganha interação adicional."],
          ["MW & Lipinski / Veber", "0 violações; MW 447,5; 5 lig. rotativas; TPSA 105,04; 9 aceitadores; 2 dadores.", "0 violações; MW 463,5; 5 lig. rotativas; TPSA 116,48; 10 aceitadores; 2 dadores.", "Margem para modificação polar sem perder critérios."],
          ["ADMET previsto", "Absorção GI alta; sem BHE; sem inibição CYP3A4 (2/5 CYP); substrato P-gp.", "Igual ao original em GI, BHE, CYP3A4 (2/5 CYP) e P-gp.", "Melhoria de score sem custo farmacocinético previsto."]]
    table(s, ap[0], ap[1:], 0.3, 1.6, [1.7, 2.45, 2.45, 2.8], 0.85, size=10.2)
    rect(s, 0.39, 5.85, 9.22, 1.1, NAVY, rounded=True)
    text(s, "**Enquadramento:** a N-hidroxilação (N–H → N–OH) sonda o azoto secundário da piperazina, o ponto metabólico da molécula. Não é uma via documentada do palbociclib e introduz uma ligação N–O, alerta estrutural (ver slide 10). Sujeito a validação experimental.",
         0.6, 5.95, 8.8, 0.9, size=11.5, fg=WHITE, valign=MSO_ANCHOR.MIDDLE, align=PP_ALIGN.CENTER)

    # 15 · apêndice lipofilicidade
    s = d.content("Apêndice", None)
    text(s, "Lipofilicidade, Solubilidade e Perfil CYP", 0.39, 1.05, 9.2, 0.4, size=14, bold=True, align=PP_ALIGN.CENTER)
    table(s, ["Parâmetro (SwissADME)", "06 original", "06 modificado", "35 original", "35 modificado"],
          [["XLOGP3 (Lipofilicidade)", "3,84", "4,80", "3,29", "3,27"],
           ["Consensus Log P", "3,39", "2,90", "2,01", "1,72"],
           ["ESOL Log S (Solubilidade)", "−5,17", "−5,85", "−4,72", "−4,79"],
           ["Classe ESOL", "Moderada", "Pouco solúvel", "Moderada", "Moderada"],
           ["Substrato de P-gp", "Sim", "Não", "Sim", "Sim"],
           ["Isoformas CYP inibidas", "2C19, 2C9, 2D6, 3A4", "3 de 5 (incl. 3A4)", "2C9, 2D6", "2C9, 2D6 (sem 3A4)"]],
          0.3, 1.6, [2.2, 1.8, 1.8, 1.6, 2.0], 0.55, size=10.5,
          hl={(1, 2): AMBER, (3, 2): AMBER, (3, 3): AMBER, (5, 4): GREEN, (2, 4): GREEN})
    card(s, 0.39, 5.6, 4.55, 1.3, "Composto 06 (enol): ganho vs. custo",
         "Evita efluxo pela P-gp, mas torna-se mais lipofílico (XLOGP3 4,80) e menos solúvel em água. A azetidina (slide 9) não corrige a lipofilicidade (4,75).", fill=NAVY, fg=WHITE, size=10)
    card(s, 5.06, 5.6, 4.55, 1.3, "Composto 35 (N-OH): estabilidade ADMET",
         "Mantém solubilidade moderada e não inibe a CYP3A4 (reversível), mas continua substrato da bomba P-gp.", size=10)

    output.parent.mkdir(parents=True, exist_ok=True)
    d.pres.save(output)
    print("Escrito", output, "-", d.n, "slides")


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--output", type=Path, default=DEFAULT_OUTPUT)
    build(ap.parse_args().output)
