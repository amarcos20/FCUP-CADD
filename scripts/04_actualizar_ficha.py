#!/usr/bin/env python3
"""
Preenche a ficha de um inibidor modificado com os dados reais do docking:
tabelas de interacções e protocolo do PyMOL, a partir do pairs.py.

    pip install python-docx
    python3 scripts/04_actualizar_ficha.py 35

Mantém a formatação do modelo: as linhas novas das tabelas e os parágrafos do
protocolo são clonados a partir dos que já lá estavam.
"""
import copy
import importlib.util
import os
import sys

import docx
from docx.table import Table
from docx.text.paragraph import Paragraph

AQUI = os.path.dirname(os.path.abspath(__file__))
RAIZ = os.path.dirname(AQUI)
sys.path.insert(0, AQUI)
import pairs  # noqa: E402

_spec = importlib.util.spec_from_file_location(
    "distancias", os.path.join(AQUI, "02_distancias.py"))
d02 = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(d02)

LIMITE_A = d02.LIMITE_A


# --------------------------------------------------------------------------
# utilitários de edição preservando formatação
# --------------------------------------------------------------------------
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


# --------------------------------------------------------------------------
# protocolo do PyMOL
# --------------------------------------------------------------------------
REGUA = "_" * 81
TRACEJADO = "-" * 81


def seccao(letra, titulo, lista, grupo, sufixo, n_inicial, medidas,
           mostrar_tipo, pse):
    linhas = [REGUA, f"{letra}. {titulo}", TRACEJADO, ""]
    passo = 1

    def numerado(texto):
        nonlocal passo
        linhas.append(f"{letra}{passo}.".ljust(5) + texto)
        passo += 1

    if not lista:
        linhas += ["Not detected", ""]
        return linhas, n_inicial

    numerado('Show the objects "inhib" and "int".')
    linhas.append("")
    numerado('Activate the "Distances" analysis.')
    linhas += ["     Main menu -> Wizard -> Measurement -> Distances",
               "     Selecting -> Atoms", "", ""]

    n = n_inicial
    for i, (la, resnum, resname, ra) in enumerate(lista, 1):
        etiqueta = pairs.label(resnum, resname, ra)
        d = medidas[(la, resnum, ra)]
        tipo = ""
        if mostrar_tipo:
            tipo = "  " + ("A" if d <= LIMITE_A else "WA")
        medida = f"measure{n:02d}"
        linhas += [f"({i}) {la} --- {etiqueta} {sufixo}   {d:.2f} A{tipo}", ""]
        numerado(f'Click on the atom "{ra}" of {resname}{resnum} (first atom).')
        linhas.append("")
        numerado(f'Click on the atom "{la}" of inhibitor (second atom).')
        linhas.append("")
        numerado(f'It is generated the geometric entity "{medida}".')
        linhas.append("")
        if i == 1:
            numerado("Save this entity as a group.")
            linhas += [f"     Object menu -> {medida} -> group -> new", ""]
            numerado(f'Rename this group as "{grupo}".')
        else:
            numerado(f'Save this entity within the group "{grupo}".')
            linhas.append(f"     Object menu -> {medida} -> group -> {grupo}")
        linhas += ["", ""]
        n += 1

    numerado(f"Save the session file {pse}.")
    linhas.append("")
    return linhas, n


def protocolo(inib, medidas):
    linhas = [
        REGUA,
        "A. Defining the structural objects",
        TRACEJADO,
        "",
        f"A1.  Open the file {inib.pdb}",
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
        f"A4.  Save the session file {inib.pse}.",
        "",
        "",
        REGUA,
        "B. Defining an object associated with the interactions identified in "
        "the SeamDock",
        "simulation",
        TRACEJADO,
        "",
        "B1.  Select the residues involved in interactions with the inhibitor.",
        "     sele resid " + "+".join(str(r) for r in inib.residuos),
        '     Copy it to the object "int".',
        "     Delete the original representation.",
        "     (sele) -> delete selection",
        "",
        f"B2.  Save the session file {inib.pse}.",
        "",
        "",
    ]
    n = 1
    for letra, (lista, titulo, grupo, sufixo, tipo) in zip("CDEF",
                                                           inib.seccoes()):
        bloco, n = seccao(letra, titulo, lista, grupo, sufixo, n, medidas,
                          tipo, inib.pse)
        linhas += bloco + ["", ""]
    return linhas


# --------------------------------------------------------------------------
def tabela_pares(lista):
    return [[la, pairs.label(resnum, resname, ra)]
            for la, resnum, resname, ra in lista]


def substituir_por_nao_detectado(tabela, tpl_nao):
    """Troca uma tabela por um parágrafo 'Not detected'."""
    elemento = tabela._element
    clonar_paragrafo(tpl_nao, "Not detected", elemento)
    elemento.getparent().remove(elemento)


def tabela_apos_titulo(doc, texto):
    """Devolve a tabela que segue um título, se existir."""
    titulo = next(
        (p for p in doc.paragraphs if p.text.strip() == texto),
        None,
    )
    if titulo is None:
        raise ValueError(f"título não encontrado na ficha: {texto}")
    seguinte = titulo._element.getnext()
    if seguinte is not None and seguinte.tag.endswith("}tbl"):
        return Table(seguinte, doc)
    return None


def inserir_tabela(doc, titulo, modelo_tbl, linhas):
    """Põe uma tabela a seguir a um título que tinha 'Not detected'.

    Se já existir uma tabela nesse sítio — o script correu antes nesta ficha —
    reaproveita-a, em vez de acrescentar uma segunda.
    """
    seguinte = titulo._element.getnext()
    if seguinte is not None and seguinte.tag.endswith("}tbl"):
        preencher(Table(seguinte, doc), linhas)
        return
    nova = copy.deepcopy(modelo_tbl._element)
    titulo._element.addnext(nova)
    preencher(Table(nova, doc), linhas)
    seguinte = nova.getnext()
    if (seguinte is not None and seguinte.tag.endswith("}p")
            and Paragraph(seguinte, doc).text.strip() == "Not detected"):
        seguinte.getparent().remove(seguinte)


def main(num):
    inib = pairs.carregar(num)
    pasta = os.path.join(RAIZ, f"mod_inhibitor_{inib.num}")
    caminho = os.path.join(pasta, f"Ficha_{inib.num}.docx")
    if not os.path.exists(caminho):
        sys.exit(f"não existe: {caminho}\n"
                 f"criar primeiro com 05_criar_ficha_base.py {inib.num}")

    medidas = d02.medir(inib)

    doc = docx.Document(caminho)
    paragrafos = [Paragraph(c, doc) for c in doc.element.body.iterchildren()
                  if c.tag.endswith("}p")]

    tpl_texto = next(p for p in paragrafos if p.text.startswith("A1."))
    tpl_vazio = next(p for p in paragrafos if not p.text.strip())
    tpl_nao = next((p for p in paragrafos if p.text.strip() == "Not detected"),
                   tpl_texto)
    tabela_hb = tabela_apos_titulo(doc, "Hydrogen bonds identified by SeamDock")
    tabela_weak = tabela_apos_titulo(doc, "Weak hydrogen bonds")
    tabela_hydrophobic = tabela_apos_titulo(doc, "Hydrophobic contacts")
    if tabela_hb is None or tabela_hydrophobic is None:
        raise ValueError("não foi possível localizar as tabelas de ligações H e hidrofóbicas")

    # --- dados gerais ---
    tabelas = doc.tables
    preencher(tabelas[0], [[f"{inib.num}_mod", inib.chembl, inib.nome,
                            inib.sdf]])
    preencher(tabelas[1], [[inib.pdb, inib.pdf]])
    preencher(tabelas[2], [[f"{inib.score}"]])

    # --- ligações de hidrogénio ---
    preencher(tabela_hb, [
        [str(i), la, pairs.label(resnum, resname, ra),
         f"{medidas[(la, resnum, ra)]:.2f}",
         "A" if medidas[(la, resnum, ra)] <= LIMITE_A else "WA"]
        for i, (la, resnum, resname, ra) in enumerate(inib.hbond, 1)
    ])

    # --- hidrofóbicos ---
    preencher(tabela_hydrophobic, tabela_pares(inib.hydrophobic))

    # --- ligações de hidrogénio fracas ---
    if inib.weak_hbond:
        if tabela_weak is None:
            titulo = next(p for p in paragrafos
                          if p.text.strip() == "Weak hydrogen bonds")
            tabela_weak = Table(
                copy.deepcopy(tabela_hydrophobic._element), doc
            )
            titulo._element.addnext(tabela_weak._element)
            seguinte = tabela_weak._element.getnext()
            if (seguinte is not None and seguinte.tag.endswith("}p")
                    and Paragraph(seguinte, doc).text.strip() == "Not detected"):
                seguinte.getparent().remove(seguinte)
        preencher(tabela_weak, tabela_pares(inib.weak_hbond))
    elif tabela_weak is not None:
        substituir_por_nao_detectado(tabela_weak, tpl_nao)

    # --- iónicas: o modelo traz só "Not detected" ---
    if inib.ionic:
        titulo = next(p for p in paragrafos
                      if p.text.strip() == "Ionic interactions")
        inserir_tabela(doc, titulo, tabela_hydrophobic,
                       tabela_pares(inib.ionic))

    # --- protocolo do PyMOL ---
    marcador = next(p for p in paragrafos if p.text.strip() == "PyMol")
    elemento = marcador._element.getnext()
    while elemento is not None:
        a_seguir = elemento.getnext()
        elemento.getparent().remove(elemento)
        elemento = a_seguir

    anterior = marcador._element
    for texto in ["", ""] + protocolo(inib, medidas):
        modelo = tpl_vazio if not texto.strip() else tpl_texto
        anterior = clonar_paragrafo(modelo, texto, anterior)

    doc.save(caminho)
    print(f"actualizado: {caminho}")
    print(f"  score {inib.score} kcal/mol (por modificar: "
          f"{inib.score_original})")
    print(f"  {len(inib.ionic)} iónicas, {len(inib.hbond)} ligações de H, "
          f"{len(inib.weak_hbond)} fracas, "
          f"{len(inib.hydrophobic)} contactos hidrofóbicos")


if __name__ == "__main__":
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    main(sys.argv[1])
