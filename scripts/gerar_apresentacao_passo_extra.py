#!/usr/bin/env python3
"""Generate the extra-step analogue analysis slides in the original 4:3 style."""

from __future__ import annotations

import argparse
import csv
from pathlib import Path

from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import MSO_ANCHOR, PP_ALIGN
from pptx.util import Inches, Pt
from rdkit import Chem
from rdkit.Chem import Draw, rdDepictor, rdMolDescriptors


ROOT = Path(__file__).resolve().parents[1]
ADMET_FILE = ROOT / "passo_extra" / "swissadme.csv"
FIGURES_DIR = ROOT / "passo_extra" / "figuras_rdkit"
DEFAULT_OUTPUT = ROOT / "documentos" / "propostas-alternativas" / "Apresentacao_Passo_Extra_Abl.pptx"

NAVY = "19206A"
NAVY2 = "53588F"
BLUE = "4472C4"
LAV = "B9C1EA"
GREY = "D3D3D3"
G5 = "555555"
CARD = "E9EDF7"
WHITE = "FFFFFF"
AMBER = "D97706"
PALE = "F6F7FB"
META = "Work 7 · CADD · 2026/2027\nGrupo 1_PL2"


STRUCTURES = [
    {
        "key": "06_original_AST487",
        "file": "06_original_AST487.sdf",
        "label": "AST-487 · referência",
        "caption": "Estrutura inicial\nC26H30F3N7O2 · 38 átomos pesados",
        "patterns": [],
    },
    {
        "key": "06_prop1_morfolina",
        "file": "06_prop1_morfolina.sdf",
        "label": "Proposta 1 · morfolina",
        "caption": "Piperazina N-etilada substituída\npor morfolina · −27,07 Da",
        "patterns": ["N1CCOCC1"],
    },
    {
        "key": "06_prop2_6NH2",
        "file": "06_prop2_6NH2.sdf",
        "label": "Proposta 2 · 6-NH2",
        "caption": "Grupo N-metilamino convertido\nem amino · −14,03 Da",
        "patterns": ["[c][NH2]"],
    },
    {
        "key": "06_prop3_morfolina_e_6NH2",
        "file": "06_prop3_morfolina_e_6NH2.sdf",
        "label": "Proposta 3 · dupla",
        "caption": "Combina as propostas 1 e 2\nC23H23F3N6O3 · −41,10 Da",
        "patterns": ["N1CCOCC1", "[c][NH2]"],
    },
    {
        "key": "35_original_palbociclib",
        "file": "35_original_palbociclib.sdf",
        "label": "Palbociclib · referência",
        "caption": "Estrutura inicial\nC24H29N7O2 · 33 átomos pesados",
        "patterns": [],
    },
    {
        "key": "35_prop_NOH_acetil_metilo",
        "file": "35_prop_NOH_acetil_metilo.sdf",
        "label": "Proposta 35 · N-OH / metilo",
        "caption": "N-hidroxilação da piperazina e\nacetilo → metilo · −12,01 Da",
        "patterns": ["N1CCN(O)CC1", "[CH3]-c:c"],
    },
]


def color(hex_color: str) -> RGBColor:
    return RGBColor.from_string(hex_color)


def load_admet() -> dict[str, dict[str, str]]:
    with ADMET_FILE.open(newline="", encoding="utf-8-sig") as source:
        rows = list(csv.DictReader(source))
    return {row["Molecule"]: row for row in rows}


def draw_structures(admet: dict[str, dict[str, str]]) -> dict[str, Path]:
    FIGURES_DIR.mkdir(parents=True, exist_ok=True)
    paths: dict[str, Path] = {}
    for spec in STRUCTURES:
        source = ROOT / "passo_extra" / spec["file"]
        supplier = Chem.SDMolSupplier(str(source), removeHs=True)
        mol = supplier[0] if supplier else None
        if mol is None:
            raise ValueError(f"RDKit não conseguiu ler {source}")

        calculated_formula = rdMolDescriptors.CalcMolFormula(mol)
        expected_formula = admet[spec["key"]]["Formula"]
        if calculated_formula != expected_formula:
            raise ValueError(
                f"Fórmula RDKit divergente para {spec['key']}: "
                f"{calculated_formula} != {expected_formula}"
            )

        highlight_atoms: set[int] = set()
        for smarts in spec["patterns"]:
            query = Chem.MolFromSmarts(smarts)
            if query is None:
                raise ValueError(f"SMARTS inválido: {smarts}")
            matches = mol.GetSubstructMatches(query)
            if not matches:
                raise ValueError(f"Não foi possível localizar {smarts} em {spec['key']}")
            for match in matches:
                if spec["key"] == "35_prop_NOH_acetil_metilo" and smarts == "[CH3]-c:c(=O)":
                    highlight_atoms.update(match[:2])
                else:
                    highlight_atoms.update(match)

        depiction = Chem.Mol(mol)
        rdDepictor.Compute2DCoords(depiction)
        path = FIGURES_DIR / f"{spec['key']}.png"
        Draw.MolToFile(
            depiction,
            str(path),
            size=(760, 420),
            highlightAtoms=sorted(highlight_atoms),
            highlightColor=(0.91, 0.55, 0.16),
            fitImage=True,
        )
        paths[spec["key"]] = path
    return paths


def add_text(
    slide,
    text: str,
    x: float,
    y: float,
    w: float,
    h: float,
    *,
    size: float = 13,
    fg: str = NAVY,
    bold: bool = False,
    align=PP_ALIGN.LEFT,
    valign=MSO_ANCHOR.TOP,
    italic: bool = False,
    margin: float = 0,
) -> None:
    box = slide.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
    frame = box.text_frame
    frame.clear()
    frame.word_wrap = True
    frame.margin_left = Inches(margin)
    frame.margin_right = Inches(margin)
    frame.margin_top = Inches(margin)
    frame.margin_bottom = Inches(margin)
    frame.vertical_anchor = valign
    for index, line in enumerate(text.split("\n")):
        paragraph = frame.paragraphs[0] if index == 0 else frame.add_paragraph()
        paragraph.text = line
        paragraph.alignment = align
        paragraph.space_after = Pt(2)
        for run in paragraph.runs:
            run.font.name = "Arial"
            run.font.size = Pt(size)
            run.font.bold = bold
            run.font.italic = italic
            run.font.color.rgb = color(fg)


def add_card(
    slide,
    x: float,
    y: float,
    w: float,
    h: float,
    label: str,
    body: str,
    *,
    fill: str = CARD,
    fg: str = NAVY,
    body_size: float = 12.5,
) -> None:
    shape = slide.shapes.add_shape(
        MSO_SHAPE.ROUNDED_RECTANGLE,
        Inches(x),
        Inches(y),
        Inches(w),
        Inches(h),
    )
    shape.fill.solid()
    shape.fill.fore_color.rgb = color(fill)
    shape.line.color.rgb = color(fill)
    add_text(slide, label.upper(), x + 0.16, y + 0.12, w - 0.32, 0.24, size=10.5, fg=fg, bold=True)
    add_text(slide, body, x + 0.16, y + 0.43, w - 0.32, h - 0.55, size=body_size, fg=fg)


def add_content_slide(pres, title: str, takeaway: str, source: str):
    slide = pres.slides.add_slide(pres.slide_layouts[6])
    slide.background.fill.solid()
    slide.background.fill.fore_color.rgb = color(WHITE)
    header = slide.shapes.add_shape(
        MSO_SHAPE.RECTANGLE, Inches(0), Inches(0), Inches(10), Inches(0.94)
    )
    header.fill.solid()
    header.fill.fore_color.rgb = color(NAVY)
    header.line.color.rgb = color(NAVY)
    add_text(slide, title, 0.39, 0.19, 6.75, 0.55, size=26, fg=WHITE, bold=True, valign=MSO_ANCHOR.MIDDLE)
    add_text(slide, META, 7.3, 0.22, 2.3, 0.5, size=10, fg=LAV, bold=True, align=PP_ALIGN.RIGHT)
    add_text(slide, takeaway, 0.39, 1.08, 9.22, 0.42, size=16, fg=NAVY, bold=True, valign=MSO_ANCHOR.MIDDLE)
    add_text(slide, source, 0.39, 7.07, 9.22, 0.2, size=9, fg=NAVY2, italic=True)
    return slide


def add_cover(pres) -> None:
    slide = pres.slides.add_slide(pres.slide_layouts[6])
    slide.background.fill.solid()
    slide.background.fill.fore_color.rgb = color(WHITE)
    upper = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, 0, 0, Inches(10), Inches(3.75))
    upper.fill.solid()
    upper.fill.fore_color.rgb = color(NAVY)
    upper.line.color.rgb = color(NAVY)
    lower = slide.shapes.add_shape(
        MSO_SHAPE.RECTANGLE, 0, Inches(3.75), Inches(10), Inches(3.75)
    )
    lower.fill.solid()
    lower.fill.fore_color.rgb = color(GREY)
    lower.line.color.rgb = color(GREY)
    add_text(
        slide,
        "Descoberta de Fármacos\nAuxiliada por Computador",
        1,
        1.0,
        8,
        1.2,
        size=34,
        fg=WHITE,
        bold=True,
        align=PP_ALIGN.CENTER,
    )
    add_text(slide, "Work 7 · passo extra · 2026/2027", 2, 2.45, 6, 0.35, size=17, fg=LAV, align=PP_ALIGN.CENTER)
    add_text(
        slide,
        "Avaliação computacional de novos análogos\nInibidores Abl 06 (AST-487) e 35 (palbociclib)",
        1,
        4.75,
        8,
        0.95,
        size=21,
        fg=G5,
        bold=True,
        align=PP_ALIGN.CENTER,
    )
    add_text(
        slide,
        "Docking · ADMET previsto · estruturas analisadas com RDKit\nGrupo 1_PL2",
        1.5,
        5.9,
        7,
        0.7,
        size=14,
        fg=G5,
        align=PP_ALIGN.CENTER,
    )


def add_structure_card(slide, spec: dict, image_path: Path, x: float, y: float, w: float) -> None:
    card = slide.shapes.add_shape(
        MSO_SHAPE.ROUNDED_RECTANGLE, Inches(x), Inches(y), Inches(w), Inches(4.95)
    )
    card.fill.solid()
    card.fill.fore_color.rgb = color(PALE if "original" in spec["key"] else CARD)
    card.line.color.rgb = color("D9DEEF")
    add_text(slide, spec["label"], x + 0.1, y + 0.14, w - 0.2, 0.42, size=12, fg=NAVY, bold=True, align=PP_ALIGN.CENTER)
    slide.shapes.add_picture(
        str(image_path), Inches(x + 0.12), Inches(y + 0.68), width=Inches(w - 0.24), height=Inches(2.28)
    )
    add_text(slide, spec["caption"], x + 0.13, y + 3.1, w - 0.26, 1.48, size=10.8, fg=NAVY, align=PP_ALIGN.CENTER)


def format_table(slide, headers: list[str], rows: list[list[str]], x: float, y: float, widths: list[float], row_h: float, highlight_rows: set[int] | None = None) -> None:
    table_shape = slide.shapes.add_table(
        len(rows) + 1,
        len(headers),
        Inches(x),
        Inches(y),
        Inches(sum(widths)),
        Inches(row_h * (len(rows) + 1)),
    )
    table = table_shape.table
    for col, width in zip(table.columns, widths):
        col.width = Inches(width)
    for row in table.rows:
        row.height = Inches(row_h)
    all_rows = [headers, *rows]
    highlighted = highlight_rows or set()
    for row_index, values in enumerate(all_rows):
        for col_index, value in enumerate(values):
            cell = table.cell(row_index, col_index)
            cell.text = value
            cell.margin_left = Inches(0.045)
            cell.margin_right = Inches(0.045)
            cell.margin_top = Inches(0.025)
            cell.margin_bottom = Inches(0.025)
            cell.vertical_anchor = MSO_ANCHOR.MIDDLE
            cell.fill.solid()
            if row_index == 0:
                cell.fill.fore_color.rgb = color(NAVY)
                fg = WHITE
            elif row_index in highlighted:
                cell.fill.fore_color.rgb = color("E4EAF8")
                fg = NAVY
            else:
                cell.fill.fore_color.rgb = color(PALE if row_index % 2 else WHITE)
                fg = NAVY
            paragraph = cell.text_frame.paragraphs[0]
            paragraph.alignment = PP_ALIGN.LEFT if col_index == 0 else PP_ALIGN.CENTER
            for run in paragraph.runs:
                run.font.name = "Arial"
                run.font.size = Pt(9.2 if row_index == 0 else 10)
                run.font.bold = row_index == 0 or row_index in highlighted
                run.font.color.rgb = color(fg)


def fmt(row: dict[str, str], key: str, digits: int = 2) -> str:
    return f"{float(row[key]):.{digits}f}"


def build_deck(output: Path) -> None:
    admet = load_admet()
    images = draw_structures(admet)
    pres = Presentation()
    pres.slide_width = Inches(10)
    pres.slide_height = Inches(7.5)
    pres.author = "Afonso Marcos; Pedro Afonso"
    pres.title = "Work 7 - passo extra: docking, ADMET e estruturas RDKit"
    pres.subject = "Análise computacional dos análogos propostos para os inibidores Abl 06 e 35"
    pres.core_properties.keywords = "Abl, docking, SwissADME, RDKit"

    add_cover(pres)

    slide = add_content_slide(
        pres,
        "Âmbito e método",
        "Foram avaliadas quatro estruturas novas; o registo de docking não cobre todas.",
        "Fontes: ficheiros SDF e relatórios SeamDock em passo_extra/; CSV exportado do SwissADME.",
    )
    add_card(
        slide,
        0.39,
        1.72,
        2.92,
        2.05,
        "Estruturas",
        "Três propostas para o 06 (morfolina, 6-NH2 e combinação) e uma proposta para o 35 (N-OH + acetilo→metilo).",
    )
    add_card(
        slide,
        3.54,
        1.72,
        2.92,
        2.05,
        "RDKit",
        "Leitura dos SDF, validação da fórmula molecular face ao CSV e geração das estruturas 2D. As fórmulas coincidem.",
    )
    add_card(
        slide,
        6.69,
        1.72,
        2.92,
        2.05,
        "Comparação",
        "Scores e contactos da pose 1 nos relatórios SeamDock; propriedades previstas pelo SwissADME comparadas com os originais.",
    )
    add_card(
        slide,
        0.39,
        4.02,
        4.45,
        1.75,
        "Cobertura de docking",
        "A proposta 06·6-NH2 não tem score disponível. 06_2 e 06_03 são duas corridas da mesma proposta combinada: ambas −7,8 kcal/mol e com a mesma lista de contactos.",
        fill="FFF4E5",
        fg=NAVY,
        body_size=11.6,
    )
    add_card(
        slide,
        5.02,
        4.02,
        4.59,
        1.75,
        "Identidade do 35",
        "O relatório passo_extra/35_mod/35_mod.pdf identifica o ligando como 35_prop_NOH_acetil_metilo; não é a estrutura 35_mod_NOH do trabalho anterior.",
        fill="FFF4E5",
        fg=NAVY,
        body_size=11.6,
    )
    add_text(
        slide,
        "Docking e SwissADME são ferramentas de triagem in silico; não são evidência experimental de afinidade ou farmacocinética.",
        0.58,
        6.18,
        8.85,
        0.46,
        size=12,
        fg=NAVY,
        bold=True,
        align=PP_ALIGN.CENTER,
    )

    slide = add_content_slide(
        pres,
        "Inibidor 06 · alterações estruturais",
        "A terceira proposta combina as duas alterações e reduz a massa em 41,10 Da.",
        "Estruturas 2D geradas com RDKit a partir dos SDF; realce âmbar indica a região alterada.",
    )
    card_x = [0.39, 2.72, 5.05, 7.38]
    specs = STRUCTURES[:4]
    for x, spec in zip(card_x, specs):
        add_structure_card(slide, spec, images[spec["key"]], x, 1.62, 2.23)

    parent06 = admet["06_original_AST487"]
    prop1 = admet["06_prop1_morfolina"]
    prop2 = admet["06_prop2_6NH2"]
    prop3 = admet["06_prop3_morfolina_e_6NH2"]
    docking06 = {
        "06_prop1_morfolina": "−7,9",
        "06_prop2_6NH2": "sem dado",
        "06_prop3_morfolina_e_6NH2": "−7,8",
    }
    slide = add_content_slide(
        pres,
        "Inibidor 06 · docking e ADMET",
        "A proposta 3 é o melhor compromisso previsto; a proposta 1 ganha só 0,1 kcal/mol no score.",
        "Docking: pose 1 dos relatórios SeamDock; referência AST-487: Work 7. ADMET: SwissADME; Log S menos negativo sugere maior solubilidade.",
    )
    widths = [1.73, 1.15, 1.1, 1.0, 1.08, 1.12, 0.96, 0.98]
    rows = [
        ["AST-487", "−7,7", fmt(parent06, "MW"), fmt(parent06, "XLOGP3"), fmt(parent06, "TPSA"), fmt(parent06, "ESOL Log S"), parent06["Lipinski #violations"], parent06["Veber #violations"]],
        ["Prop. 1 · morf.", docking06["06_prop1_morfolina"], fmt(prop1, "MW"), fmt(prop1, "XLOGP3"), fmt(prop1, "TPSA"), fmt(prop1, "ESOL Log S"), prop1["Lipinski #violations"], prop1["Veber #violations"]],
        ["Prop. 2 · NH2", docking06["06_prop2_6NH2"], fmt(prop2, "MW"), fmt(prop2, "XLOGP3"), fmt(prop2, "TPSA"), fmt(prop2, "ESOL Log S"), prop2["Lipinski #violations"], prop2["Veber #violations"]],
        ["Prop. 3 · dupla", docking06["06_prop3_morfolina_e_6NH2"], fmt(prop3, "MW"), fmt(prop3, "XLOGP3"), fmt(prop3, "TPSA"), fmt(prop3, "ESOL Log S"), prop3["Lipinski #violations"], prop3["Veber #violations"]],
    ]
    format_table(
        slide,
        ["Composto", "Docking\n(kcal/mol)", "MW\n(g/mol)", "XLOGP3", "TPSA\n(Å²)", "ESOL\nLog S", "Lipinski\n#viol.", "Veber\n#viol."],
        rows,
        0.39,
        1.82,
        widths,
        0.48,
        {4},
    )
    add_card(
        slide,
        0.39,
        4.42,
        4.45,
        1.82,
        "Porquê priorizar a proposta 3?",
        "MW 488,46 (abaixo de 500), 9 ligações rotativas e zero violações Lipinski/Veber. Face ao original, o Log S passa de −5,17 para −4,31.",
        body_size=11.8,
    )
    add_card(
        slide,
        5.02,
        4.42,
        4.59,
        1.82,
        "Limites que permanecem",
        "As três propostas continuam previstas como substratos P-gp e com absorção GI alta; a proposta 3 continua prevista como inibidora de CYP2C19, 2C9, 2D6 e 3A4.",
        fill="FFF4E5",
        body_size=11.6,
    )
    add_text(
        slide,
        "A proposta 1 tem o score mais negativo (−7,9); a diferença para a proposta 3 é pequena e não comprova melhor afinidade.",
        0.5,
        6.43,
        9,
        0.32,
        size=11,
        fg=NAVY2,
        italic=True,
        align=PP_ALIGN.CENTER,
    )

    slide = add_content_slide(
        pres,
        "Inibidor 35 · alteração estrutural",
        "O novo candidato combina N-hidroxilação com a substituição do grupo acetilo por metilo.",
        "Estruturas 2D geradas com RDKit a partir dos SDF; realce âmbar indica as regiões alteradas.",
    )
    structure_specs = [STRUCTURES[4], STRUCTURES[5]]
    for x, spec in zip([0.6, 5.3], structure_specs):
        shape = slide.shapes.add_shape(
            MSO_SHAPE.ROUNDED_RECTANGLE, Inches(x), Inches(1.7), Inches(4.1), Inches(4.8)
        )
        shape.fill.solid()
        shape.fill.fore_color.rgb = color(PALE if "original" in spec["key"] else CARD)
        shape.line.color.rgb = color("D9DEEF")
        add_text(slide, spec["label"], x + 0.18, 1.89, 3.74, 0.35, size=14, fg=NAVY, bold=True, align=PP_ALIGN.CENTER)
        slide.shapes.add_picture(
            str(images[spec["key"]]),
            Inches(x + 0.2),
            Inches(2.38),
            width=Inches(3.7),
            height=Inches(2.62),
        )
        add_text(slide, spec["caption"], x + 0.2, 5.2, 3.7, 0.95, size=12, fg=NAVY, align=PP_ALIGN.CENTER)
    add_text(slide, "→", 4.75, 3.48, 0.5, 0.5, size=26, fg=BLUE, bold=True, align=PP_ALIGN.CENTER)
    add_text(
        slide,
        "Como são duas alterações simultâneas, não se atribui a diferença de score ou ADMET à N-hidroxilação isoladamente.",
        0.65,
        6.62,
        8.7,
        0.28,
        size=11,
        fg=NAVY2,
        italic=True,
        align=PP_ALIGN.CENTER,
    )

    original35 = admet["35_original_palbociclib"]
    candidate35 = admet["35_prop_NOH_acetil_metilo"]
    slide = add_content_slide(
        pres,
        "Inibidor 35 · docking e ADMET",
        "O score melhora 1,0 kcal/mol, mas o ADMET previsto não melhora em todos os eixos.",
        "Docking: pose 1 do relatório SeamDock; referência palbociclib: Work 7. ADMET: SwissADME.",
    )
    rows = [
        ["Palbociclib", "−8,9", fmt(original35, "MW"), fmt(original35, "XLOGP3"), fmt(original35, "TPSA"), fmt(original35, "ESOL Log S"), original35["Lipinski #violations"], original35["Veber #violations"]],
        ["Proposta 35", "−9,9", fmt(candidate35, "MW"), fmt(candidate35, "XLOGP3"), fmt(candidate35, "TPSA"), fmt(candidate35, "ESOL Log S"), candidate35["Lipinski #violations"], candidate35["Veber #violations"]],
    ]
    format_table(
        slide,
        ["Composto", "Docking\n(kcal/mol)", "MW\n(g/mol)", "XLOGP3", "TPSA\n(Å²)", "ESOL\nLog S", "Lipinski\n#viol.", "Veber\n#viol."],
        rows,
        0.39,
        1.84,
        widths,
        0.58,
        {2},
    )
    add_card(
        slide,
        0.39,
        3.55,
        4.45,
        2.25,
        "Sinais favoráveis",
        "MW −12,01 Da; 4 ligações rotativas em vez de 5. Mantém zero violações de Lipinski/Veber, absorção GI alta, BBB não permeante e substrato P-gp previsto.",
    )
    add_card(
        slide,
        5.02,
        3.55,
        4.59,
        2.25,
        "Sinais desfavoráveis / incertos",
        "XLOGP3 sobe 3,29→3,95 e ESOL Log S desce −4,72→−5,13. Surge previsão de inibição CYP1A2. O SeamDock assinala contacto iónico N1–Asp149-OD1 (5,41 Å no PDB): não é uma ponte salina forte.",
        fill="FFF4E5",
        body_size=11.5,
    )
    add_text(
        slide,
        "O relatório lista contactos de hidrogénio perto de Asp149, Ser153 e Lys168; o score é uma previsão do modelo, não uma medida de afinidade.",
        0.5,
        6.23,
        9,
        0.48,
        size=11,
        fg=NAVY2,
        italic=True,
        align=PP_ALIGN.CENTER,
    )

    slide = add_content_slide(
        pres,
        "Conclusões do passo extra",
        "A proposta 3 do 06 é a prioridade computacional; a proposta 35 precisa de validação adicional.",
        "Resultados in silico: validar experimentalmente antes de inferir atividade, segurança ou farmacocinética.",
    )
    add_card(
        slide,
        0.39,
        1.78,
        4.45,
        2.0,
        "06 · prioridade: proposta 3",
        "É a melhor combinação de propriedades previstas: MW <500, menos ligações rotativas, zero violações Lipinski/Veber e melhor solubilidade prevista. Não tem o score mais negativo, e P-gp/CYP continuam por resolver.",
    )
    add_card(
        slide,
        5.02,
        1.78,
        4.59,
        2.0,
        "35 · sinal promissor, não conclusivo",
        "O score −9,9 é o mais favorável, mas a estrutura muda em dois locais, o Log S previsto piora e surge CYP1A2. Não é possível isolar o efeito de cada alteração.",
        fill="FFF4E5",
        body_size=11.8,
    )
    add_card(
        slide,
        0.39,
        4.1,
        9.22,
        1.6,
        "Interpretação",
        "Diferenças pequenas de score entre os ligandos não provam maior afinidade. ADMET é previsão e não demonstra absorção, biodisponibilidade, segurança ou eficácia reais. A ausência de score para 06·6-NH2 também impede uma comparação completa dessa proposta.",
        fill=NAVY,
        fg=WHITE,
        body_size=12.5,
    )

    output.parent.mkdir(parents=True, exist_ok=True)
    pres.save(output)
    print(f"Apresentação criada: {output}")
    print(f"Estruturas RDKit: {FIGURES_DIR}")


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, default=DEFAULT_OUTPUT, help="Ficheiro PPTX de destino")
    args = parser.parse_args()
    build_deck(args.output.resolve())


if __name__ == "__main__":
    main()
