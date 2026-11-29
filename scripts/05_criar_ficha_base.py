#!/usr/bin/env python3
"""
Cria a base da ficha de um inibidor modificado, a partir do modelo do 06.

    python3 scripts/05_criar_ficha_base.py 35

Produz mod_inhibitor_35/Ficha_35.docx com a mesma estrutura e formatação da
ficha do 06, mas com os campos por preencher e os nomes dos ficheiros já
trocados para o inibidor pedido.

As secções C em diante do protocolo do PyMOL não vão aqui: dependem das
interacções que o SeamDock encontrar. Depois do docking, o
04_actualizar_ficha.py escreve-as a partir do pairs.py.
"""
import copy
import os
import sys

import docx
from docx.text.paragraph import Paragraph

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
MODELO = os.path.join(RAIZ, "mod_inhibitor_06", "Ficha_06.docx.bak")

# Compostos de partida do grupo 1_PL2, segundo a lista da disciplina
# (04_cadd_ffup_res/04_lista_de_inibidores/
#  ligands_to_dock_students_2026_2027_groups.xls).
# O derivado não tem ID ChEMBL próprio, regista-se o do composto de partida.
BASE = {
    "06": ("CHEMBL574738", "AST-487 (modificado)"),
    "35": ("CHEMBL189963", "PALBOCICLIB (modificado)"),
}


def escrever_celula(celula, texto):
    paragrafo = celula.paragraphs[0]
    if paragrafo.runs:
        paragrafo.runs[0].text = texto
        for run in paragrafo.runs[1:]:
            run.text = ""
    else:
        paragrafo.add_run(texto)
    for extra in celula.paragraphs[1:]:
        extra._element.getparent().remove(extra._element)


def ajustar_linhas(tabela, n_dados):
    while len(tabela.rows) - 1 > n_dados:
        ultima = tabela.rows[-1]._element
        ultima.getparent().remove(ultima)
    while len(tabela.rows) - 1 < n_dados:
        nova = copy.deepcopy(tabela.rows[-1]._element)
        tabela.rows[-1]._element.addnext(nova)


def preencher(tabela, linhas):
    ajustar_linhas(tabela, len(linhas))
    for linha_tabela, valores in zip(tabela.rows[1:], linhas):
        for celula, valor in zip(linha_tabela.cells, valores):
            escrever_celula(celula, valor)


def clonar_paragrafo(modelo, texto, depois_de):
    novo = copy.deepcopy(modelo._element)
    paragrafo = Paragraph(novo, modelo._parent)
    if paragrafo.runs:
        paragrafo.runs[0].text = texto
        for run in paragrafo.runs[1:]:
            run.text = ""
    elif texto:
        paragrafo.add_run(texto)
    depois_de.addnext(novo)
    return novo


def protocolo_base(num, pse, pdb):
    r, t = "_" * 81, "-" * 81
    return [
        r,
        "A. Defining the structural objects",
        t,
        "",
        f"A1.  Open the file {pdb}",
        "",
        "A2.  Select the inhibitor.",
        "     sele resn UNL",
        '     Copy it to the object "inhib".',
        "     Delete the original representation.",
        "     (sele) -> delete selection",
        "",
        "A3.  Select the receptor.",
        "     sele not resn UNL",
        '     Copy it to the object "rec".',
        "     Delete the original representation.",
        "     (sele) -> delete selection",
        "",
        f"A4.  Save the session file {pse}.",
        "",
        "",
        r,
        "B. Defining an object associated with the interactions identified in "
        "the SeamDock",
        "simulation",
        t,
        "",
        "B1.  Select the residues involved in interactions with the inhibitor.",
        "     sele resid [residuos]",
        '     Copy it to the object "int".',
        "     Delete the original representation.",
        "     (sele) -> delete selection",
        "",
        f"B2.  Save the session file {pse}.",
        "",
        "",
        r,
        "C em diante: interaccoes, por preencher depois do docking",
        t,
        "",
        "Preencher a partir das tabelas do relatorio do SeamDock, ou correr",
        f"scripts/04_actualizar_ficha.py mod_inhibitor_{num}/Ficha_{num}.docx",
        f"depois de pôr os pares em scripts/pairs.py.",
        "",
    ]


def main(num):
    pasta = os.path.join(RAIZ, f"mod_inhibitor_{num}")
    destino = os.path.join(pasta, f"Ficha_{num}.docx")
    sdf = f"{num}_mod_i.sdf"
    pdb = f"dock_{num}.pdb"
    pdf = f"{num}_d.pdf"
    pse = f"{num}_mod_d.pse"

    if not os.path.isdir(pasta):
        os.makedirs(pasta)
    if os.path.exists(destino):
        sys.exit(f"já existe: {destino}")

    doc = docx.Document(MODELO)
    paragrafos = [Paragraph(c, doc) for c in doc.element.body.iterchildren()
                  if c.tag.endswith("}p")]
    tabelas = doc.tables

    tpl_texto = next(p for p in paragrafos if p.text.startswith("A1."))
    tpl_vazio = next(p for p in paragrafos if not p.text.strip())

    chembl, nome = BASE.get(num, ("[CHEMBL]", "[Name]"))
    preencher(tabelas[0], [[num, chembl, nome, sdf]])
    preencher(tabelas[1], [[pdb, pdf]])
    preencher(tabelas[2], [["[score]"]])
    preencher(tabelas[3], [["1", "[lig]", "[rec]", "[d]", "[A / WA]"]])
    preencher(tabelas[4], [["[lig]", "[rec]"]])
    preencher(tabelas[5], [["[lig]", "[rec]"]])

    marcador = next(p for p in paragrafos if p.text.strip() == "PyMol")
    elemento = marcador._element.getnext()
    while elemento is not None:
        a_seguir = elemento.getnext()
        elemento.getparent().remove(elemento)
        elemento = a_seguir

    anterior = marcador._element
    for texto in ["", ""] + protocolo_base(num, pse, pdb):
        modelo = tpl_vazio if not texto.strip() else tpl_texto
        anterior = clonar_paragrafo(modelo, texto, anterior)

    doc.save(destino)
    print(f"criado: {destino}")
    print(f"  ficheiros esperados na pasta: {sdf}, {pdb}, {pdf}, {pse}")


if __name__ == "__main__":
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    main(sys.argv[1])
