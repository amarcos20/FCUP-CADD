#!/usr/bin/env python3
"""Gera uma apresentação PowerPoint para o Work 7 (inibidores Abl 06 e 35)."""

from __future__ import annotations

import argparse
import csv
from pathlib import Path

from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import MSO_ANCHOR, PP_ALIGN
from pptx.util import Inches, Pt


ROOT = Path(__file__).resolve().parents[1]
DEFAULT_OUTPUT = ROOT / "outputs" / "Work7_ADMET_Abl.pptx"

NAVY = RGBColor(20, 38, 66)
BLUE = RGBColor(38, 120, 181)
TEAL = RGBColor(31, 151, 145)
ORANGE = RGBColor(226, 130, 53)
RED = RGBColor(194, 73, 73)
GREEN = RGBColor(43, 139, 87)
PALE = RGBColor(242, 246, 250)
PALE_BLUE = RGBColor(229, 239, 248)
PALE_ORANGE = RGBColor(252, 240, 226)
PALE_GREEN = RGBColor(229, 243, 234)
MID = RGBColor(93, 108, 126)
DARK = RGBColor(35, 48, 62)
WHITE = RGBColor(255, 255, 255)
FONT = "Aptos"


def read_swissadme(folder: str) -> dict[str, str]:
    path = ROOT / folder / "swissadme.csv"
    with path.open(newline="", encoding="utf-8-sig") as file:
        rows = list(csv.DictReader(file))
    if len(rows) != 1:
        raise ValueError(f"{path}: esperava uma linha de molécula; obtidas {len(rows)}")
    return {key.strip(): (value or "").strip() for key, value in rows[0].items()}


def add_text(slide, x, y, w, h, text, size=16, color=DARK, bold=False,
             align=PP_ALIGN.LEFT, valign=MSO_ANCHOR.TOP, margin=0.06):
    box = slide.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
    tf = box.text_frame
    tf.clear()
    tf.word_wrap = True
    tf.margin_left = Inches(margin)
    tf.margin_right = Inches(margin)
    tf.margin_top = Inches(margin)
    tf.margin_bottom = Inches(margin)
    tf.vertical_anchor = valign
    for index, line in enumerate(text.split("\n")):
        paragraph = tf.paragraphs[0] if index == 0 else tf.add_paragraph()
        paragraph.text = line
        paragraph.alignment = align
        paragraph.space_after = Pt(3)
        paragraph.font.name = FONT
        paragraph.font.size = Pt(size)
        paragraph.font.bold = bold
        paragraph.font.color.rgb = color
    return box


def add_rect(slide, x, y, w, h, fill, *, line=None, radius=False):
    kind = MSO_SHAPE.ROUNDED_RECTANGLE if radius else MSO_SHAPE.RECTANGLE
    shape = slide.shapes.add_shape(kind, Inches(x), Inches(y), Inches(w), Inches(h))
    shape.fill.solid()
    shape.fill.fore_color.rgb = fill
    shape.line.fill.background() if line is None else None
    if line is not None:
        shape.line.color.rgb = line
    if radius:
        shape.adjustments[0] = 0.12
    return shape


def add_footer(slide, page, source="Fonte: exportações SwissADME e fichas/PDB do projeto"):
    add_text(slide, 0.55, 7.12, 10.7, 0.2, source, size=8, color=MID)
    add_text(slide, 12.15, 7.08, 0.55, 0.24, str(page), size=9, color=MID, align=PP_ALIGN.RIGHT)


def new_slide(prs, title, kicker=None):
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    slide.background.fill.solid()
    slide.background.fill.fore_color.rgb = WHITE
    add_rect(slide, 0, 0, 13.333, 0.12, TEAL)
    if kicker:
        add_text(slide, 0.55, 0.30, 12.2, 0.24, kicker.upper(), size=9, color=TEAL, bold=True)
        title_y = 0.60
    else:
        title_y = 0.42
    add_text(slide, 0.55, title_y, 12.2, 0.55, title, size=27, color=NAVY, bold=True)
    return slide


def add_card(slide, x, y, w, h, title, body, accent=BLUE, body_size=14):
    add_rect(slide, x, y, w, h, PALE, radius=True)
    add_rect(slide, x, y, 0.08, h, accent)
    add_text(slide, x + 0.22, y + 0.16, w - 0.4, 0.35, title, size=15, color=NAVY, bold=True)
    add_text(slide, x + 0.22, y + 0.60, w - 0.4, h - 0.72, body, size=body_size, color=DARK)


def add_tag(slide, x, y, w, text, fill, color):
    add_rect(slide, x, y, w, 0.34, fill, radius=True)
    add_text(slide, x + 0.04, y + 0.02, w - 0.08, 0.27, text, size=10, color=color, bold=True,
             align=PP_ALIGN.CENTER, valign=MSO_ANCHOR.MIDDLE, margin=0.01)


def add_metric_card(slide, x, y, w, label, old, new, unit="", favorable=None):
    fill = PALE
    add_rect(slide, x, y, w, 0.93, fill, radius=True)
    add_text(slide, x + 0.13, y + 0.08, w - 0.26, 0.22, label, size=10, color=MID, bold=True)
    add_text(slide, x + 0.13, y + 0.37, w - 0.26, 0.31,
             f"{old}  →  {new}{(' ' + unit) if unit else ''}", size=14, color=NAVY, bold=True)
    if favorable is not None:
        label = "melhora" if favorable else "atenção"
        color = GREEN if favorable else RED
        add_text(slide, x + 0.13, y + 0.69, w - 0.26, 0.17, label, size=9, color=color, bold=True)


def add_score_pair(slide, x, y, label, old, new, color):
    add_text(slide, x, y, 3.45, 0.25, label, size=12, color=NAVY, bold=True)
    add_text(slide, x + 3.45, y - 0.02, 2.3, 0.3, f"{old:.1f}  →  {new:.1f} kcal/mol",
             size=13, color=color, bold=True, align=PP_ALIGN.RIGHT)
    add_text(slide, x, y + 0.31, 5.75, 0.25,
             f"Δ score: {new - old:+.1f} kcal/mol (mais negativo = score de docking mais favorável)",
             size=10, color=MID)


def add_table(slide, x, y, widths, headers, rows, row_h=0.43, font_size=11,
              status_col=None):
    total_w = sum(widths)
    for col, header in enumerate(headers):
        x0 = x + sum(widths[:col])
        add_rect(slide, x0, y, widths[col], row_h, NAVY)
        add_text(slide, x0 + 0.06, y + 0.04, widths[col] - 0.12, row_h - 0.08,
                 header, size=font_size, color=WHITE, bold=True,
                 valign=MSO_ANCHOR.MIDDLE)
    for ridx, row in enumerate(rows):
        y0 = y + row_h * (ridx + 1)
        for col, value in enumerate(row):
            x0 = x + sum(widths[:col])
            fill = WHITE if ridx % 2 == 0 else PALE
            color = DARK
            if status_col == col:
                color = GREEN if value == "Cumpre" else RED
            add_rect(slide, x0, y0, widths[col], row_h, fill, line=RGBColor(225, 231, 236))
            add_text(slide, x0 + 0.06, y0 + 0.04, widths[col] - 0.12, row_h - 0.08,
                     str(value), size=font_size, color=color, bold=status_col == col,
                     valign=MSO_ANCHOR.MIDDLE)
    return total_w


def slide_cover(prs):
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    slide.background.fill.solid()
    slide.background.fill.fore_color.rgb = NAVY
    add_rect(slide, 0, 0, 13.333, 0.18, TEAL)
    add_rect(slide, 0.8, 1.0, 0.12, 4.7, ORANGE)
    add_text(slide, 1.25, 1.05, 10.9, 0.4, "WORK 7 · DESCOBERTA DE FÁRMACOS AUXILIADA POR COMPUTADOR",
             size=12, color=RGBColor(163, 206, 214), bold=True)
    add_text(slide, 1.25, 1.85, 10.7, 1.65,
             "Inibidores da\nAbl tirosina cinase", size=36, color=WHITE, bold=True)
    add_text(slide, 1.28, 4.0, 10.2, 0.85,
             "Processo de modificação, docking e comparação de propriedades ADMET",
             size=20, color=RGBColor(221, 231, 240))
    add_tag(slide, 1.28, 5.35, 2.4, "AST-487 · Inibidor 06", PALE_BLUE, NAVY)
    add_tag(slide, 3.9, 5.35, 2.65, "Palbociclib · Inibidor 35", PALE_ORANGE, NAVY)
    add_text(slide, 0.82, 6.92, 11.6, 0.24, "Comparação computacional · resultados preditivos, não experimentais",
             size=10, color=RGBColor(185, 198, 211))
    return slide


def slide_workflow(prs):
    slide = new_slide(prs, "Da estrutura à avaliação ADMET", "Processo")
    steps = [
        ("01", "Composto de partida", "Estruturas SDF dos inibidores 06 e 35."),
        ("02", "Modificação", "Geração de análogos com mudanças químicas distintas."),
        ("03", "Docking", "SeamDock; 10 poses e score de afinidade por composto."),
        ("04", "Interações", "Auditoria das distâncias no PDB/PyMOL e fichas."),
        ("05", "ADMET in silico", "SwissADME: propriedades, absorção e alertas."),
    ]
    x0, gap, w = 0.55, 0.18, 2.36
    for i, (num, title, body) in enumerate(steps):
        x = x0 + i * (w + gap)
        add_rect(slide, x, 1.65, w, 2.15, PALE, radius=True)
        add_text(slide, x + 0.18, 1.84, 0.55, 0.38, num, size=18, color=TEAL, bold=True)
        add_text(slide, x + 0.18, 2.32, w - 0.34, 0.42, title, size=15, color=NAVY, bold=True)
        add_text(slide, x + 0.18, 2.86, w - 0.34, 0.77, body, size=12, color=DARK)
        if i < len(steps) - 1:
            add_text(slide, x + w + 0.01, 2.48, gap, 0.35, "›", size=25, color=ORANGE, bold=True,
                     align=PP_ALIGN.CENTER)
    add_card(slide, 0.65, 4.35, 5.8, 1.55, "O que os dados permitem dizer",
             "Compara previsões e geometrias de docking; identifica tendências e alertas a validar.",
             accent=BLUE, body_size=13)
    add_card(slide, 6.85, 4.35, 5.8, 1.55, "O que não permitem concluir",
             "Não demonstram atividade biológica, absorção real, segurança ou biodisponibilidade experimental.",
             accent=ORANGE, body_size=13)
    add_footer(slide, 2)
    return slide


def slide_docking(prs, title, number, name, old_score, new_score, original_contacts,
                  modified_contacts, score_color):
    slide = new_slide(prs, title, f"Inibidor {number} · {name}")
    add_card(slide, 0.65, 1.48, 5.85, 1.65, "Composto de partida",
             f"Docking score: {old_score:.1f} kcal/mol\n"
             f"Contactos principais: {original_contacts}",
             accent=BLUE, body_size=12)
    add_card(slide, 6.82, 1.48, 5.85, 1.65, "Análogo modificado",
             f"Docking score: {new_score:.1f} kcal/mol\n"
             f"Contactos principais: {modified_contacts}",
             accent=ORANGE, body_size=12)
    add_score_pair(slide, 1.0, 3.55, "Score do docking", old_score, new_score, score_color)
    add_rect(slide, 0.75, 4.4, 11.8, 1.05, PALE_BLUE, radius=True)
    add_text(slide, 1.0, 4.61, 11.3, 0.67,
             "Interpretação: score mais negativo é favorável dentro do docking, mas não prova maior potência. "
             "As distâncias são da pose 1; contactos iónicos longos (≈6 Å) devem ser descritos como contactos "
             "assinalados pelo SeamDock, não como pontes salinas fortes.",
             size=12, color=NAVY)
    add_footer(slide, 1 if number == "06" else 1,
               "Fontes: PDB de docking, sessões PyMOL auditadas e fichas dos inibidores")
    return slide


def slide_radar(prs, number, data):
    rows = []
    axes = [
        ("LIPO · XLOGP3", "XLOGP3", -0.7, 5.0, "intervalo"),
        ("SIZE · MW (g/mol)", "MW", 150.0, 500.0, "intervalo"),
        ("POLAR · TPSA (Å²)", "TPSA", 20.0, 130.0, "intervalo"),
        ("INSOLU · ESOL Log S", "ESOL Log S", -6.0, None, "lower"),
        ("INSATU · Fraction Csp3", "Fraction Csp3", 0.25, None, "lower"),
        ("FLEX · ligações rotativas", "#Rotatable bonds", None, 9.0, "upper"),
    ]

    def numeric(value):
        return float(value)

    for axis, key, low, high, _ in axes:
        old, new = numeric(data["old"][key]), numeric(data["new"][key])
        ok_old = (low is None or old >= low) and (high is None or old <= high)
        ok_new = (low is None or new >= low) and (high is None or new <= high)
        accepted = (
            f"[{low:g}, {high:g}]" if low is not None and high is not None
            else f"≥ {low:g}" if low is not None
            else f"≤ {high:g}"
        )
        rows.append((axis, accepted, f"{old:g}", "Cumpre" if ok_old else "Falha",
                     f"{new:g}", "Cumpre" if ok_new else "Falha"))

    slide = new_slide(prs, f"ADMET · Inibidor {number}", "Radar de biodisponibilidade")
    add_table(slide, 0.62, 1.43, [2.78, 1.45, 1.45, 1.46, 1.45, 1.46],
              ["Descritor", "Critério", "Original", "Avaliação", "Modificado", "Avaliação"],
              rows, row_h=0.49, font_size=10, status_col=None)
    for index, row in enumerate(rows):
        y = 1.43 + 0.49 * (index + 1)
        for col, status in ((3, row[3]), (5, row[5])):
            x = 0.62 + sum([2.78, 1.45, 1.45, 1.46, 1.45][:col])
            add_text(slide, x + 0.06, y + 0.04, 1.3, 0.38, status,
                     size=10, color=GREEN if status == "Cumpre" else RED, bold=True,
                     valign=MSO_ANCHOR.MIDDLE)
    add_text(slide, 0.7, 5.0, 11.9, 0.68,
             "Critério operacional para INSOLU: ESOL Log S ≥ −6; valores menos negativos indicam maior solubilidade. "
             "Confirmar a convenção do sinal do eixo no guião da unidade curricular.",
             size=10, color=MID)
    add_footer(slide, 1, "Fonte: CSV SwissADME; intervalos de referência do guião do Work 7")
    return slide


def slide_admet06(prs, data):
    slide = new_slide(prs, "ADMET · Inibidor 06", "SwissADME · original → modificado")
    add_metric_card(slide, 0.65, 1.45, 2.9, "Solubilidade ESOL (mg/ml)",
                    data["old"]["ESOL Solubility (mg/ml)"], data["new"]["ESOL Solubility (mg/ml)"],
                    favorable=False)
    add_metric_card(slide, 3.72, 1.45, 2.9, "Bioavailability Score",
                    data["old"]["Bioavailability Score"], data["new"]["Bioavailability Score"],
                    favorable=False)
    add_metric_card(slide, 6.79, 1.45, 2.9, "Violações Lipinski",
                    data["old"]["Lipinski #violations"], data["new"]["Lipinski #violations"],
                    favorable=False)
    add_metric_card(slide, 9.86, 1.45, 2.78, "Dadores de H",
                    data["old"]["#H-bond donors"], data["new"]["#H-bond donors"],
                    favorable=False)
    rows = [
        ("Absorção GI", data["old"]["GI absorption"], data["new"]["GI absorption"]),
        ("BBB / substrato P-gp", f'{data["old"]["BBB permeant"]} / {data["old"]["Pgp substrate"]}',
         f'{data["new"]["BBB permeant"]} / {data["new"]["Pgp substrate"]}'),
        ("CYP2C9 / CYP2D6 / CYP3A4", "Yes / Yes / Yes", "No / No / No"),
        ("Alertas PAINS / Brenk", "0 / 0", "0 / 1"),
        ("Acessibilidade sintética", data["old"]["Synthetic Accessibility"], data["new"]["Synthetic Accessibility"]),
    ]
    add_table(slide, 0.72, 2.85, [3.4, 3.8, 3.8], ["Parâmetro", "Original", "Modificado"],
              rows, row_h=0.48, font_size=11)
    add_text(slide, 0.85, 5.55, 11.8, 0.75,
             "Leitura: massa e flexibilidade falham os intervalos em ambos; o score de biodisponibilidade e "
             "ESOL pioram no análogo. A previsão GI mantém-se High, mas é uma previsão computacional.",
             size=13, color=NAVY, bold=True)
    add_footer(slide, 1, "Fonte: inhibitor_06/swissadme.csv e mod_inhibitor_06/swissadme.csv")
    return slide


def slide_admet35(prs, data):
    slide = new_slide(prs, "ADMET · Inibidor 35", "SwissADME · original → modificado")
    add_metric_card(slide, 0.65, 1.45, 2.9, "Solubilidade ESOL (mg/ml)",
                    data["old"]["ESOL Solubility (mg/ml)"], data["new"]["ESOL Solubility (mg/ml)"],
                    favorable=True)
    add_metric_card(slide, 3.72, 1.45, 2.9, "Log P XLOGP3",
                    data["old"]["XLOGP3"], data["new"]["XLOGP3"], favorable=True)
    add_metric_card(slide, 6.79, 1.45, 2.9, "TPSA (Å²)",
                    data["old"]["TPSA"], data["new"]["TPSA"], favorable=None)
    add_metric_card(slide, 9.86, 1.45, 2.78, "Dadores de H",
                    data["old"]["#H-bond donors"], data["new"]["#H-bond donors"],
                    favorable=False)
    rows = [
        ("Absorção GI / Bioavailability Score", "High / 0.55", "sem dado / sem dado"),
        ("Violações Lipinski", data["old"]["Lipinski #violations"], data["new"]["Lipinski #violations"]),
        ("Alertas PAINS / Brenk", "0 / 0", "0 / 1"),
        ("P-gp / CYPs", "P-gp Yes; CYP2C9/2D6 Yes", "sem previsões"),
        ("Acessibilidade sintética", data["old"]["Synthetic Accessibility"], data["new"]["Synthetic Accessibility"]),
    ]
    add_table(slide, 0.72, 2.85, [3.4, 3.8, 3.8], ["Parâmetro", "Original", "Modificado"],
              rows, row_h=0.48, font_size=11)
    add_text(slide, 0.85, 5.55, 11.8, 0.75,
             "Leitura: os seis descritores do radar passam nos dois; solubilidade prevista melhora muito, "
             "mas TPSA/dadores aumentam e faltam previsões GI e Bioavailability Score para o modificado.",
             size=13, color=NAVY, bold=True)
    add_footer(slide, 1, "Fonte: inhibitor_35/swissadme.csv e mod_inhibitor_35/swissadme.csv")
    return slide


def slide_comparison(prs):
    slide = new_slide(prs, "Comparação integrada", "Docking e previsões ADMET")
    rows = [
        ("Docking score · 06", "−7.7 → −8.4", "−0.7 kcal/mol"),
        ("Docking score · 35", "−8.9 → −9.2", "−0.3 kcal/mol"),
        ("Radar · 06", "4/6 eixos", "SIZE e FLEX falham"),
        ("Radar · 35", "6/6 eixos", "cumpre os intervalos"),
        ("ESOL · 06", "0.00361 → 0.00162 mg/ml", "diminui"),
        ("ESOL · 35", "0.00860 → 0.915 mg/ml", "aumenta ≈106× em mg/ml"),
    ]
    add_table(slide, 0.75, 1.45, [3.0, 4.4, 4.4],
              ["Indicador", "Original → modificado", "Síntese"], rows, row_h=0.56, font_size=12)
    add_card(slide, 0.78, 5.55, 5.7, 0.92, "06 · trade-off desfavorável",
             "Score de docking melhora, mas solubilidade ESOL e Bioavailability Score diminuem.",
             accent=RED, body_size=11)
    add_card(slide, 6.78, 5.55, 5.7, 0.92, "35 · ganho de solubilidade previsto",
             "Score de docking melhora ligeiramente; ADMET oral permanece inconclusivo.",
             accent=TEAL, body_size=11)
    add_footer(slide, 1, "Docking: score mais negativo é favorável no modelo; não equivale a afinidade experimental")
    return slide


def slide_conclusion(prs):
    slide = new_slide(prs, "Conclusões e próximos passos", "Síntese")
    add_card(slide, 0.68, 1.45, 5.8, 1.52, "Inibidor 06",
             "A modificação não resolve as falhas de massa/flexibilidade; as previsões apontam piora de "
             "solubilidade ESOL e Bioavailability Score. Não há evidência computacional de melhoria oral.",
             accent=ORANGE, body_size=12)
    add_card(slide, 6.82, 1.45, 5.8, 1.52, "Inibidor 35",
             "A modificação melhora a solubilidade prevista e mantém os seis descritores dentro dos limites, "
             "mas pode haver contrapartida na permeabilidade; faltam previsões de GI e score.",
             accent=TEAL, body_size=12)
    add_text(slide, 0.78, 3.35, 11.7, 0.38, "Próximas validações recomendadas", size=18, color=NAVY, bold=True)
    bullets = [
        "Confirmar estruturas, protonação e tautómeros dos análogos antes de interpretar previsões.",
        "Tratar docking e SwissADME como triagem: validar atividade/afinidade e ADME experimentalmente.",
        "Medir solubilidade e permeabilidade (por exemplo, PAMPA/Caco-2) para avaliar o trade-off.",
        "Rever no guião a convenção do eixo INSOLU; nesta apresentação usa-se ESOL Log S ≥ −6.",
    ]
    for index, text in enumerate(bullets):
        y = 3.92 + index * 0.48
        add_text(slide, 0.95, y, 0.27, 0.28, "•", size=18, color=TEAL, bold=True)
        add_text(slide, 1.28, y, 11.3, 0.37, text, size=13, color=DARK)
    add_rect(slide, 0.78, 6.02, 11.6, 0.56, PALE_ORANGE, radius=True)
    add_text(slide, 0.98, 6.12, 11.2, 0.3,
             "Mensagem final: melhores scores de docking ou maior solubilidade previstos não significam, por si sós, melhor biodisponibilidade oral.",
             size=12, color=NAVY, bold=True, align=PP_ALIGN.CENTER)
    add_footer(slide, 9, "Interpretação baseada apenas nos dados computacionais disponíveis neste projeto")
    return slide


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, default=DEFAULT_OUTPUT)
    args = parser.parse_args()

    data = {
        "06": {
            "old": read_swissadme("inhibitor_06"),
            "new": read_swissadme("mod_inhibitor_06"),
        },
        "35": {
            "old": read_swissadme("inhibitor_35"),
            "new": read_swissadme("mod_inhibitor_35"),
        },
    }
    prs = Presentation()
    prs.slide_width = Inches(13.333)
    prs.slide_height = Inches(7.5)
    prs.core_properties.title = "Work 7 — Inibidores da Abl tirosina cinase: docking e ADMET"
    prs.core_properties.subject = "Comparação dos inibidores 06 e 35, originais e modificados"
    prs.core_properties.author = "Work 7 · CADD"

    slide_cover(prs)
    slide_workflow(prs)
    slide_docking(
        prs, "Docking · Inibidor 06", "06", "AST-487",
        -7.7, -8.4,
        "N7–Met58-SD 3,91 Å; O1–Asp149-OD2 3,34 Å.",
        "5 ligações H (2,81–3,17 Å); contactos iónicos indicados a 5,84 e 6,48 Å.",
        BLUE,
    )
    slide_admet06(prs, data["06"])
    slide_radar(prs, "06", data["06"])
    slide_docking(
        prs, "Docking · Inibidor 35", "35", "Palbociclib",
        -8.9, -9.2,
        "N7/N2/N6–Asp149-OD2 (3,09–3,33 Å); N4–Ser153-OG 2,90 Å.",
        "4 ligações H (2,81–3,12 Å); 3 contactos fracos registados (3,06–3,37 Å).",
        TEAL,
    )
    slide_admet35(prs, data["35"])
    slide_radar(prs, "35", data["35"])
    slide_comparison(prs)
    slide_conclusion(prs)

    args.output.parent.mkdir(parents=True, exist_ok=True)
    prs.save(args.output)
    print(f"Apresentação criada: {args.output} ({len(prs.slides)} slides)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
