#!/usr/bin/env python3
"""
Gera o script PyMOL que monta a sessão de um inibidor modificado de raiz:
objectos inhib / rec / int, e as medições de distância agrupadas em
inhib_ion, inhib_hb, inhib_whb e inhib_hyb.

    python3 scripts/03_gerar_pml.py 35 > mod_inhibitor_35/35_mod_d.pml

Depois, a partir da pasta do inibidor:

    ~/miniconda3/envs/pymol/bin/pymol -cq 35_mod_d.pml     # só grava
    ~/miniconda3/envs/pymol/bin/pymol 35_mod_d.pml         # abre a janela

A numeração das medições segue a ordem das secções C a F do protocolo, igual
ao que a ficha descreve.
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import pairs  # noqa: E402


def main(num):
    inib = pairs.carregar(num)
    L = []
    w = L.append

    w(f"# Sessao do inibidor {inib.num} modificado")
    w("# gerado por scripts/03_gerar_pml.py")
    w(f"# Correr a partir da pasta mod_inhibitor_{inib.num}")
    w("")
    w("reinitialize")
    w("")
    w("# --- A. Objectos estruturais ---")
    w(f"load {inib.pdb}")
    w("create inhib, resn UNL")
    w("create rec, not resn UNL")
    w(f"delete {os.path.splitext(inib.pdb)[0]}")
    w("")
    w("# --- B. Residuos envolvidos nas interaccoes ---")
    w("create int, rec and resi " + "+".join(str(r) for r in inib.residuos))
    w("")
    w("hide everything")
    w("show sticks, inhib")
    w("show sticks, int")
    w("")

    n = 0
    letras = "CDEF"
    for letra, (lista, titulo, grupo, _, _) in zip(letras, inib.seccoes()):
        w(f"# --- {letra}. {titulo} ---")
        if not lista:
            w("# nao detectadas")
            w("")
            continue
        nomes = []
        for la, resnum, resname, ra in lista:
            n += 1
            m = f"measure{n:02d}"
            nomes.append(m)
            w(f"# {la} --- {pairs.label(resnum, resname, ra)}")
            w(f"distance {m}, rec and resi {resnum} and name {ra}, "
              f"inhib and name {la}")
        w(f"group {grupo}, " + " ".join(nomes))
        w("")

    w("# --- Valores medidos, para conferir com a ficha ---")
    for la, resnum, resname, ra in inib.todos:
        w(f'print("{la} --- {pairs.label(resnum, resname, ra)}: %.2f A" % '
          f'cmd.get_distance("rec and resi {resnum} and name {ra}", '
          f'"inhib and name {la}"))')
    w("")
    w("# --- Gravar ---")
    w(f"save {inib.pse}")

    print("\n".join(L))


if __name__ == "__main__":
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    main(sys.argv[1])
