#!/usr/bin/env python3
"""Compare two SwissADME CSV exports and generate a report and SVG charts."""

from __future__ import annotations

import argparse
import csv
import html
import io
import math
import re
import sys
from pathlib import Path


ROOT = Path(__file__).resolve().parent
DEFAULT_ORIGINAL = ROOT / "inhibitor_35" / "swissadme.csv"
DEFAULT_MODIFIED = ROOT / "mod_inhibitor_35" / "swissadme.csv"
DEFAULT_OUTPUT = ROOT / "outputs"

RADAR_FIELDS = (
    ("LIPO", ("XLOGP3", "XLOGP"), -0.7, 5.0, "XLOGP3", ""),
    ("SIZE", ("MW", "Molecular weight"), 150.0, 500.0, "MW", "g/mol"),
    ("POLAR", ("TPSA",), 20.0, 130.0, "TPSA", "Å²"),
    ("INSOLU", ("ESOL Log S", "ESOL LogSolubility"), -6.0, None, "ESOL Log S", ""),
    ("INSATU", ("Fraction Csp3",), 0.25, None, "Fraction Csp3", ""),
    ("FLEX", ("#Rotatable bonds", "Rotatable bonds"), None, 9.0, "#Rotatable bonds", ""),
)

SOLUBILITY_FIELDS = (
    ("ESOL", "ESOL Log S", "ESOL Solubility (mg/ml)"),
    ("Ali", "Ali Log S", "Ali Solubility (mg/ml)"),
    ("Silicos-IT", "Silicos-IT LogSw", "Silicos-IT Solubility (mg/ml)"),
)


def normalize_header(value: str) -> str:
    return re.sub(r"[^a-z0-9]", "", value.casefold())


def read_csv(path: Path) -> tuple[list[str], list[dict[str, str]]]:
    text = None
    for encoding in ("utf-8-sig", "cp1252"):
        try:
            text = path.read_text(encoding=encoding)
            break
        except UnicodeDecodeError:
            continue
    if text is None:
        raise ValueError(f"Não foi possível descodificar {path} como UTF-8 ou cp1252.")

    sample = text[:8192]
    try:
        delimiter = csv.Sniffer().sniff(sample, delimiters=",;\t|").delimiter
    except csv.Error:
        delimiter = ","

    reader = csv.DictReader(io.StringIO(text), delimiter=delimiter)
    if not reader.fieldnames:
        raise ValueError(f"CSV sem cabeçalho: {path}")
    headers = [header.strip() for header in reader.fieldnames if header is not None]
    rows = []
    for row in reader:
        cleaned = {
            key.strip(): (value.strip() if value is not None else "")
            for key, value in row.items()
            if key is not None
        }
        if any(cleaned.values()):
            rows.append(cleaned)
    if not rows:
        raise ValueError(f"CSV sem linhas de dados: {path}")
    return headers, rows


def field_name(headers: list[str], *candidates: str) -> str | None:
    lookup = {normalize_header(header): header for header in headers}
    for candidate in candidates:
        found = lookup.get(normalize_header(candidate))
        if found is not None:
            return found
    return None


def parse_number(value: str | None) -> float | None:
    if value is None or not value.strip():
        return None
    try:
        number = float(value.strip())
    except ValueError:
        return None
    return number if math.isfinite(number) else None


def display_number(value: float | None, digits: int = 4) -> str:
    if value is None:
        return "sem dado"
    return f"{value:.{digits}f}".rstrip("0").rstrip(".")


def row_key(headers: list[str], row: dict[str, str], index: int) -> str:
    molecule_column = field_name(headers, "Molecule")
    if molecule_column and row.get(molecule_column, "").strip():
        return row[molecule_column].strip()
    return f"Linha {index + 1}"


def align_rows(
    original_headers: list[str],
    original_rows: list[dict[str, str]],
    modified_headers: list[str],
    modified_rows: list[dict[str, str]],
) -> list[tuple[str, dict[str, str] | None, dict[str, str] | None]]:
    original = {
        row_key(original_headers, row, index): row
        for index, row in enumerate(original_rows)
    }
    modified = {
        row_key(modified_headers, row, index): row
        for index, row in enumerate(modified_rows)
    }
    if len(original) != len(original_rows) or len(modified) != len(modified_rows):
        raise ValueError("O campo Molecule (ou o número da linha) tem identificadores duplicados.")
    keys = list(original)
    keys.extend(key for key in modified if key not in original)
    return [(key, original.get(key), modified.get(key)) for key in keys]


def write_comparison_csv(
    output_path: Path,
    original_headers: list[str],
    modified_headers: list[str],
    aligned: list[tuple[str, dict[str, str] | None, dict[str, str] | None]],
) -> list[dict[str, str]]:
    original_fields = {normalize_header(name): name for name in original_headers}
    modified_fields = {normalize_header(name): name for name in modified_headers}
    normalized_fields = list(original_fields)
    normalized_fields.extend(key for key in modified_fields if key not in original_fields)
    comparisons: list[dict[str, str]] = []
    for molecule, original, modified in aligned:
        for normalized in normalized_fields:
            original_field = original_fields.get(normalized)
            modified_field = modified_fields.get(normalized)
            original_value = original.get(original_field, "") if original and original_field else ""
            modified_value = modified.get(modified_field, "") if modified and modified_field else ""
            original_number = parse_number(original_value)
            modified_number = parse_number(modified_value)
            is_numeric = original_number is not None or modified_number is not None
            changed = original_value.strip() != modified_value.strip()
            row = {
                "molecule": molecule,
                "field": original_field or modified_field or normalized,
                "original": original_value,
                "modified": modified_value,
                "type": "numeric" if is_numeric else "categorical",
                "delta_modified_minus_original": "",
                "absolute_difference": "",
                "relative_change_pct": "",
                "changed": str(changed).lower(),
            }
            if is_numeric and original_number is not None and modified_number is not None:
                delta = modified_number - original_number
                row["delta_modified_minus_original"] = f"{delta:.10g}"
                row["absolute_difference"] = f"{abs(delta):.10g}"
                if original_number != 0:
                    row["relative_change_pct"] = (
                        f"{delta / abs(original_number) * 100:.10g}"
                    )
            comparisons.append(row)

    with output_path.open("w", newline="", encoding="utf-8") as file:
        writer = csv.DictWriter(file, fieldnames=list(comparisons[0]))
        writer.writeheader()
        writer.writerows(comparisons)
    return comparisons


def resolve_radar_values(
    headers: list[str], rows: list[dict[str, str]], source: str
) -> tuple[dict[str, float | None], dict[str, str | None]]:
    if len(rows) != 1:
        raise ValueError(
            f"{source}: esperava-se uma molécula por exportação para o perfil de radar; "
            f"foram encontradas {len(rows)}."
        )
    values: dict[str, float | None] = {}
    resolved: dict[str, str | None] = {}
    for axis, candidates, _, _, _, _ in RADAR_FIELDS:
        column = field_name(headers, *candidates)
        resolved[axis] = column
        values[axis] = parse_number(rows[0].get(column, "")) if column else None
    missing = [axis for axis, value in values.items() if value is None]
    if missing:
        raise ValueError(f"{source}: não foi possível ler os descritores {', '.join(missing)}.")
    return values, resolved


def acceptable(value: float, lower: float | None, upper: float | None) -> bool:
    return (lower is None or value >= lower) and (upper is None or value <= upper)


def fmt_bound(lower: float | None, upper: float | None) -> str:
    if lower is not None and upper is not None:
        return f"[{display_number(lower)}, {display_number(upper)}]"
    if lower is not None:
        return f"≥ {display_number(lower)}"
    return f"≤ {display_number(upper)}"


def svg_text(x: float, y: float, text: str, *, size: int = 14, color: str = "#263238",
             weight: str = "normal", anchor: str = "start") -> str:
    return (
        f'<text x="{x:.1f}" y="{y:.1f}" font-family="Arial, sans-serif" '
        f'font-size="{size}" fill="{color}" font-weight="{weight}" '
        f'text-anchor="{anchor}">{html.escape(text)}</text>'
    )


def make_profile_svg(
    path: Path,
    original_values: dict[str, float | None],
    modified_values: dict[str, float | None],
) -> None:
    width, height = 980, 660
    left, right = 280, 820
    track_width = right - left
    pieces = [
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" '
        f'viewBox="0 0 {width} {height}">',
        '<rect width="100%" height="100%" fill="#ffffff"/>',
        svg_text(36, 38, "Bioavailability Radar — comparação dos descritores", size=22, weight="bold"),
        svg_text(36, 64, "A zona verde representa o intervalo aceite indicado no guião.", size=13, color="#52616b"),
        '<circle cx="45" cy="94" r="6" fill="#2878b5"/>',
        svg_text(58, 99, "Original", size=13),
        '<circle cx="150" cy="94" r="6" fill="#e07a2d"/>',
        svg_text(163, 99, "Modificado", size=13),
        svg_text(left, 130, "Escala própria por descritor", size=12, color="#52616b"),
    ]

    for index, (axis, _, lower, upper, label, unit) in enumerate(RADAR_FIELDS):
        y = 172 + index * 75
        original_value = original_values[axis]
        modified_value = modified_values[axis]
        assert original_value is not None and modified_value is not None
        data_low, data_high = min(original_value, modified_value), max(original_value, modified_value)
        data_padding = max((data_high - data_low) * 0.12, abs(data_low) * 0.05, 0.1)
        if lower is not None and upper is not None:
            domain_low, domain_high = lower, upper
            plot_low = min(lower, data_low - data_padding)
            plot_high = max(upper, data_high + data_padding)
        elif lower is not None:
            plot_low = min(lower, data_low - data_padding)
            plot_high = max(data_high + data_padding, lower + 0.1)
            domain_low, domain_high = lower, plot_high
        else:
            assert upper is not None
            default_low = -6.0 if data_low < 0 else 0.0
            plot_low = min(default_low, data_low - data_padding)
            plot_high = max(upper, data_high + data_padding)
            domain_low, domain_high = plot_low, upper
        span = max(domain_high - domain_low, 1e-9)
        plot_span = max(plot_high - plot_low, 1e-9)
        x0 = left + (domain_low - plot_low) / plot_span * track_width
        x1 = left + (domain_high - plot_low) / plot_span * track_width
        pieces.append(svg_text(36, y + 5, f"{axis} — {label}", size=14, weight="bold"))
        pieces.append(svg_text(36, y + 25, f"Aceite: {fmt_bound(lower, upper)} {unit}".rstrip(), size=12, color="#52616b"))
        pieces.append(f'<rect x="{left}" y="{y - 7}" width="{track_width}" height="28" rx="8" fill="#eef1f3"/>')
        pieces.append(f'<rect x="{x0:.1f}" y="{y - 7}" width="{max(x1 - x0, 1):.1f}" height="28" rx="8" fill="#d9efdf"/>')
        pieces.append(f'<line x1="{left}" y1="{y + 28}" x2="{right}" y2="{y + 28}" stroke="#c7cdd1"/>')
        for value, marker_y, color in (
            (original_value, y, "#2878b5"),
            (modified_value, y + 11, "#e07a2d"),
        ):
            x = left + (value - plot_low) / plot_span * track_width
            pieces.append(f'<circle cx="{x:.1f}" cy="{marker_y:.1f}" r="6" fill="{color}" stroke="#fff" stroke-width="1.5"/>')
        pieces.append(svg_text(right + 18, y + 2, f"O: {display_number(original_value)}", size=12, color="#2878b5"))
        pieces.append(svg_text(right + 18, y + 19, f"M: {display_number(modified_value)}", size=12, color="#e07a2d"))
        pieces.append(svg_text(left, y + 43, display_number(plot_low), size=10, color="#65727a"))
        pieces.append(svg_text(right, y + 43, display_number(plot_high), size=10, color="#65727a", anchor="end"))

    pieces.extend([
        svg_text(36, 635, "INSOLU: ESOL Log S ≥ −6.0; os valores menos negativos indicam maior solubilidade.", size=12, color="#52616b"),
        "</svg>",
    ])
    path.write_text("\n".join(pieces), encoding="utf-8")


def make_solubility_svg(
    path: Path,
    headers_original: list[str],
    row_original: dict[str, str],
    headers_modified: list[str],
    row_modified: dict[str, str],
) -> None:
    width, height = 920, 390
    left, right = 250, 720
    pieces = [
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" '
        f'viewBox="0 0 {width} {height}">',
        '<rect width="100%" height="100%" fill="#ffffff"/>',
        svg_text(32, 38, "Solubilidade aquosa prevista", size=22, weight="bold"),
        svg_text(32, 64, "Solubilidade (mg/ml), eixo logarítmico de base 10", size=13, color="#52616b"),
        '<circle cx="45" cy="93" r="6" fill="#2878b5"/>',
        svg_text(58, 98, "Original", size=13),
        '<circle cx="150" cy="93" r="6" fill="#e07a2d"/>',
        svg_text(163, 98, "Modificado", size=13),
    ]
    plotted: list[tuple[str, float, float]] = []
    for label, _, solubility_column in SOLUBILITY_FIELDS:
        original_column = field_name(headers_original, solubility_column)
        modified_column = field_name(headers_modified, solubility_column)
        original_value = parse_number(row_original.get(original_column, "")) if original_column else None
        modified_value = parse_number(row_modified.get(modified_column, "")) if modified_column else None
        if original_value and modified_value and original_value > 0 and modified_value > 0:
            plotted.append((label, original_value, modified_value))
    if plotted:
        min_log = min(math.log10(min(old, new)) for _, old, new in plotted)
        max_log = max(math.log10(max(old, new)) for _, old, new in plotted)
        padding = max((max_log - min_log) * 0.12, 0.25)
        low, high = min_log - padding, max_log + padding
        for index, (label, old, new) in enumerate(plotted):
            y = 150 + index * 72
            pieces.append(svg_text(32, y + 5, label, size=14, weight="bold"))
            pieces.append(f'<line x1="{left}" y1="{y}" x2="{right}" y2="{y}" stroke="#d7dde0" stroke-width="4"/>')
            for value, offset, color in ((old, -8, "#2878b5"), (new, 8, "#e07a2d")):
                x = left + (math.log10(value) - low) / (high - low) * (right - left)
                pieces.append(f'<circle cx="{x:.1f}" cy="{y + offset}" r="6" fill="{color}"/>')
            pieces.append(svg_text(right + 18, y + 4, f"{old:.3g} → {new:.3g} mg/ml", size=12))
        ticks = range(math.floor(low), math.ceil(high) + 1)
        for tick in ticks:
            x = left + (tick - low) / (high - low) * (right - left)
            if left <= x <= right:
                pieces.append(f'<line x1="{x:.1f}" y1="335" x2="{x:.1f}" y2="341" stroke="#52616b"/>')
                pieces.append(svg_text(x, 359, f"10^{tick}", size=11, color="#52616b", anchor="middle"))
    else:
        pieces.append(svg_text(32, 160, "Não há valores de solubilidade positivos comparáveis.", size=14))
    pieces.extend(["</svg>"])
    path.write_text("\n".join(pieces), encoding="utf-8")


def get_value(headers: list[str], row: dict[str, str], *candidates: str) -> str:
    column = field_name(headers, *candidates)
    return row.get(column, "") if column else ""


def md(value: str) -> str:
    return value.replace("|", r"\|").replace("\n", " ").strip()


def result_table(
    original_values: dict[str, float | None],
    modified_values: dict[str, float | None],
) -> list[str]:
    lines = [
        "| Eixo | Variável | Aceitável (guião) | Original | Modificado | Resultado original | Resultado modificado |",
        "|---|---|---:|---:|---:|---|---|",
    ]
    for axis, _, lower, upper, label, unit in RADAR_FIELDS:
        old, new = original_values[axis], modified_values[axis]
        assert old is not None and new is not None
        old_result = "Cumpre" if acceptable(old, lower, upper) else "Falha"
        new_result = "Cumpre" if acceptable(new, lower, upper) else "Falha"
        lines.append(
            f"| {axis} | {label}{f' ({unit})' if unit else ''} | {fmt_bound(lower, upper)} | "
            f"{display_number(old)} | {display_number(new)} | {old_result} | {new_result} |"
        )
    return lines


def build_summary(
    headers_original: list[str],
    row_original: dict[str, str],
    headers_modified: list[str],
    row_modified: dict[str, str],
    original_values: dict[str, float | None],
    modified_values: dict[str, float | None],
    label: str,
    original_source: str,
    modified_source: str,
) -> str:
    old_molecule = get_value(headers_original, row_original, "Molecule") or "Molecule 1"
    new_molecule = get_value(headers_modified, row_modified, "Molecule") or "Molecule 1"
    old_formula = get_value(headers_original, row_original, "Formula") or "sem dado"
    new_formula = get_value(headers_modified, row_modified, "Formula") or "sem dado"
    old_smiles = get_value(headers_original, row_original, "Canonical SMILES") or "sem dado"
    new_smiles = get_value(headers_modified, row_modified, "Canonical SMILES") or "sem dado"
    old_esol = parse_number(get_value(headers_original, row_original, "ESOL Log S"))
    new_esol = parse_number(get_value(headers_modified, row_modified, "ESOL Log S"))
    solubility_factor = (
        10 ** (new_esol - old_esol)
        if old_esol is not None and new_esol is not None
        else None
    )
    solubility_change = (
        "aumentou"
        if solubility_factor is not None and solubility_factor > 1.05
        else "diminuiu"
        if solubility_factor is not None and solubility_factor < 1 / 1.05
        else "manteve-se semelhante"
    )
    old_gi = get_value(headers_original, row_original, "GI absorption") or "sem dado"
    new_gi = get_value(headers_modified, row_modified, "GI absorption") or "sem dado"
    old_score = parse_number(get_value(headers_original, row_original, "Bioavailability Score"))
    new_score = parse_number(get_value(headers_modified, row_modified, "Bioavailability Score"))
    old_lipinski = get_value(headers_original, row_original, "Lipinski #violations") or "sem dado"
    new_lipinski = get_value(headers_modified, row_modified, "Lipinski #violations") or "sem dado"
    old_tpsa = original_values["POLAR"]
    new_tpsa = modified_values["POLAR"]
    old_donors = parse_number(get_value(headers_original, row_original, "#H-bond donors"))
    new_donors = parse_number(get_value(headers_modified, row_modified, "#H-bond donors"))

    lines = [
        f"# Comparação ADMET — {md(label)}",
        "",
        "## Âmbito e método",
        "",
        f"Comparação dos CSV exportados do SwissADME em `{md(original_source)}` "
        f"(original) e `{md(modified_source)}` (modificado). Os cabeçalhos são resolvidos sem "
        "sensibilidade a maiúsculas/minúsculas ou espaços; células vazias permanecem "
        "como dados ausentes. O ficheiro `admet_comparison.csv` inclui diferença "
        "assinada (modificado − original), diferença absoluta e variação percentual "
        "para campos numéricos. Percentagens de variáveis logarítmicas são apenas "
        "diferenças numéricas relativas, não razões físicas.",
        "",
        f"Identificadores exportados: `{md(old_molecule)}` → `{md(new_molecule)}`.",
        "",
        "## Identidade química",
        "",
        "| Propriedade | Original | Modificado |",
        "|---|---|---|",
        f"| Fórmula | {md(old_formula)} | {md(new_formula)} |",
        f"| Massa molecular (g/mol) | {md(get_value(headers_original, row_original, 'MW'))} | {md(get_value(headers_modified, row_modified, 'MW'))} |",
        f"| SMILES canónico | `{md(old_smiles)}` | `{md(new_smiles)}` |",
        "",
        "A fórmula e o SMILES mudaram, pelo que a molécula modificada é uma entidade "
        "química diferente, não apenas uma alteração de previsão.",
        "",
        "## Bioavailability Radar — critérios fornecidos",
        "",
        "INSOLU é avaliado operacionalmente como `ESOL Log S ≥ −6.0`: para log S, "
        "valores menos negativos correspondem a maior solubilidade. Se o guião "
        "representar o eixo como magnitude de insolubilidade (−log S), confirme a "
        "convenção do sinal com o docente. "
        "Um valor de Log S menos negativo indica maior solubilidade prevista.",
        "",
        *result_table(original_values, modified_values),
        "",
        "![Perfil comparativo dos seis descritores](bioavailability_profile.svg)",
        "",
        "## Solubilidade prevista em água",
        "",
        "| Modelo | log S original | log S modificado | Solubilidade original (mg/ml) | Solubilidade modificada (mg/ml) |",
        "|---|---:|---:|---:|---:|",
    ]
    for label, log_column, sol_column in SOLUBILITY_FIELDS:
        old_log = get_value(headers_original, row_original, log_column)
        new_log = get_value(headers_modified, row_modified, log_column)
        old_sol = get_value(headers_original, row_original, sol_column)
        new_sol = get_value(headers_modified, row_modified, sol_column)
        lines.append(
            f"| {label} | {md(old_log) or 'sem dado'} | {md(new_log) or 'sem dado'} | "
            f"{md(old_sol) or 'sem dado'} | {md(new_sol) or 'sem dado'} |"
        )
    if old_esol is not None and new_esol is not None:
        lines.extend([
            "",
            f"No modelo ESOL, o log S {solubility_change} "
            f"{abs(new_esol - old_esol):.2f} unidades; a razão entre as solubilidades "
            f"molares previstas (modificado/original) é cerca de {solubility_factor:.2f}×. "
            "Os valores de mg/ml diferem também por causa da massa molecular.",
        ])
    lines.extend([
        "",
        "![Comparação de solubilidade](solubility_comparison.svg)",
        "",
        "## Parâmetros ADMET complementares",
        "",
        "| Parâmetro | Original | Modificado |",
        "|---|---|---|",
    ])
    fields = (
        ("Absorção GI", ("GI absorption",)),
        ("Permeabilidade BBB", ("BBB permeant",)),
        ("Substrato de P-gp", ("Pgp substrate",)),
        ("Inibidor CYP1A2", ("CYP1A2 inhibitor",)),
        ("Inibidor CYP2C19", ("CYP2C19 inhibitor",)),
        ("Inibidor CYP2C9", ("CYP2C9 inhibitor",)),
        ("Inibidor CYP2D6", ("CYP2D6 inhibitor",)),
        ("Inibidor CYP3A4", ("CYP3A4 inhibitor",)),
        ("Bioavailability Score", ("Bioavailability Score",)),
        ("Violações Lipinski", ("Lipinski #violations",)),
        ("Violações Ghose / Veber / Egan / Muegge", ("Ghose #violations", "Veber #violations", "Egan #violations", "Muegge #violations")),
        ("Alertas PAINS / Brenk", ("PAINS #alerts", "Brenk #alerts")),
        ("Violações Leadlikeness", ("Leadlikeness #violations",)),
        ("Acessibilidade sintética", ("Synthetic Accessibility",)),
        ("Dadores / aceitadores de H", ("#H-bond donors", "#H-bond acceptors")),
        ("Permeabilidade cutânea log Kp", ("log Kp (cm/s)",)),
    )
    for label, candidates in fields:
        if len(candidates) == 1:
            old = get_value(headers_original, row_original, *candidates)
            new = get_value(headers_modified, row_modified, *candidates)
        else:
            old_parts = [get_value(headers_original, row_original, name) or "sem dado" for name in candidates]
            new_parts = [get_value(headers_modified, row_modified, name) or "sem dado" for name in candidates]
            old = " / ".join(old_parts)
            new = " / ".join(new_parts)
        lines.append(f"| {label} | {md(old) or 'sem dado'} | {md(new) or 'sem dado'} |")
    radar_changes = []
    for axis, _, _, _, field, _ in RADAR_FIELDS:
        old, new = original_values[axis], modified_values[axis]
        assert old is not None and new is not None
        direction = "aumenta" if new > old else "diminui" if new < old else "mantém"
        radar_changes.append(
            f"{field} {direction} ({display_number(old)} → {display_number(new)})"
        )
    score_change = (
        f"Bioavailability Score {old_score:.2f} → {new_score:.2f}"
        if old_score is not None and new_score is not None
        else "Bioavailability Score sem dados comparáveis"
    )
    donor_change = (
        f"dadores de H {old_donors:g} → {new_donors:g}"
        if old_donors is not None and new_donors is not None
        else "dadores de H sem dados comparáveis"
    )
    lines.extend([
        "",
        "Quaisquer células vazias nos CSV significam **sem previsão disponível**, "
        "não resultado negativo. Consulte `admet_comparison.csv` para todas as "
        "diferenças categóricas e numéricas.",
        "",
        "## Interpretação prática",
        "",
        f"Face ao original, {', '.join(radar_changes)}. No modelo ESOL, a solubilidade "
        f"prevista {solubility_change}; GI absorption é `{md(old_gi)}` → "
        f"`{md(new_gi)}`, {score_change}, e as violações Lipinski são "
        f"{md(old_lipinski)} → {md(new_lipinski)}. A TPSA é "
        f"{display_number(old_tpsa)} → {display_number(new_tpsa)} Å² e {donor_change}.",
        "",
        "A conclusão sobre biodisponibilidade oral deve considerar em conjunto "
        "solubilidade, permeabilidade e os indicadores previstos. Estas previsões "
        "in silico não demonstram por si só absorção ou biodisponibilidade "
        "experimentalmente melhores; se os indicadores se contradizem ou faltam, "
        "o impacto oral é inconclusivo.",
        "",
        "## Ficheiros gerados",
        "",
        "- `admet_comparison.csv` — diferenças por campo, incluindo campos ausentes.",
        "- `bioavailability_profile.svg` — seis eixos e limites aceitáveis.",
        "- `solubility_comparison.svg` — solubilidade prevista em escala logarítmica.",
        "- `admet_comparison_summary.md` — este resumo.",
        "",
    ])
    return "\n".join(lines)


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--original", type=Path, default=DEFAULT_ORIGINAL, help="CSV do inibidor original")
    parser.add_argument("--modified", type=Path, default=DEFAULT_MODIFIED, help="CSV do inibidor modificado")
    parser.add_argument("--output-dir", type=Path, default=DEFAULT_OUTPUT, help="Pasta para os resultados")
    parser.add_argument("--label", help="Identificação para o título do relatório")
    args = parser.parse_args()
    try:
        headers_original, rows_original = read_csv(args.original)
        headers_modified, rows_modified = read_csv(args.modified)
        aligned = align_rows(headers_original, rows_original, headers_modified, rows_modified)
        args.output_dir.mkdir(parents=True, exist_ok=True)
        comparison_path = args.output_dir / "admet_comparison.csv"
        write_comparison_csv(
            comparison_path, headers_original, headers_modified, aligned
        )

        if len(aligned) != 1 or aligned[0][1] is None or aligned[0][2] is None:
            raise ValueError("Para gerar relatório e gráficos, os CSV devem conter uma molécula correspondente.")
        original_values, _ = resolve_radar_values(headers_original, rows_original, "original")
        modified_values, _ = resolve_radar_values(headers_modified, rows_modified, "modificado")
        make_profile_svg(
            args.output_dir / "bioavailability_profile.svg",
            original_values,
            modified_values,
        )
        make_solubility_svg(
            args.output_dir / "solubility_comparison.svg",
            headers_original,
            rows_original[0],
            headers_modified,
            rows_modified[0],
        )
        summary = build_summary(
            headers_original,
            rows_original[0],
            headers_modified,
            rows_modified[0],
            original_values,
            modified_values,
            args.label or args.original.parent.name.replace("_", " "),
            str(args.original.relative_to(ROOT)) if args.original.is_relative_to(ROOT) else str(args.original),
            str(args.modified.relative_to(ROOT)) if args.modified.is_relative_to(ROOT) else str(args.modified),
        )
        (args.output_dir / "admet_comparison_summary.md").write_text(
            summary, encoding="utf-8"
        )
    except (OSError, ValueError, csv.Error) as error:
        print(f"Erro: {error}", file=sys.stderr)
        return 1
    print(f"Resultados escritos em {args.output_dir}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
