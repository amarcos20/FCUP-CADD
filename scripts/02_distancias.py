#!/usr/bin/env python3
"""
Calcula as distâncias de cada par de interacção directamente do PDB do docking,
na pose indicada (por omissão a pose 1, a de melhor afinidade).

Não precisa de PyMOL — lê o PDB à mão:

    python3 scripts/02_distancias.py 35
    python3 scripts/02_distancias.py 35 3      # outra pose
    python3 scripts/02_distancias.py 35 1 --original   # composto por modificar

Classificação das ligações de hidrogénio: A (aceitável) até 3,5 A,
WA (weakly acceptable) entre 3,5 e 4,0 A. Confirmar o critério no protocolo
global da disciplina antes de entregar.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import pairs  # noqa: E402

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
LIMITE_A = 3.5
LIMITE_WA = 4.0


def ler_pose(caminho_pdb, pose=1):
    """Devolve (átomos do ligando, átomos do receptor) de um dado MODEL."""
    ligando, receptor = {}, {}
    modelo_actual = 0
    with open(caminho_pdb) as fh:
        for linha in fh:
            if linha.startswith("MODEL"):
                modelo_actual = int(linha.split()[1])
            if modelo_actual != pose:
                continue
            if not linha.startswith(("ATOM", "HETATM")):
                continue
            nome = linha[12:16].strip()
            resn = linha[17:20].strip()
            resi = int(linha[22:26])
            coord = (float(linha[30:38]), float(linha[38:46]),
                     float(linha[46:54]))
            if resn == "UNL":
                ligando[nome] = coord
            else:
                receptor[(resi, nome)] = coord
    return ligando, receptor


def distancia(a, b):
    return math.sqrt(sum((a[i] - b[i]) ** 2 for i in range(3)))


def tipo_hb(d):
    if d <= LIMITE_A:
        return "A"
    if d <= LIMITE_WA:
        return "WA"
    return "fora do critério"


def medir(inib, pose=1):
    """{(lig, resnum, atomo_rec): distância} para todos os pares."""
    # Os originais trazem a sua própria pasta (inhibitor_NN) no pairs.py.
    pasta = getattr(inib, "pasta", f"mod_inhibitor_{inib.num}")
    caminho = os.path.join(RAIZ, pasta, inib.pdb)
    ligando, receptor = ler_pose(caminho, pose)
    if not ligando:
        raise SystemExit(f"nenhum átomo UNL na pose {pose} de {caminho}")
    medidas = {}
    for la, resnum, _, ra in inib.todos:
        if la not in ligando:
            raise SystemExit(f"átomo {la} não existe no ligando de {caminho}")
        if (resnum, ra) not in receptor:
            raise SystemExit(f"átomo {resnum}-{ra} não existe no receptor")
        medidas[(la, resnum, ra)] = distancia(ligando[la], receptor[(resnum, ra)])
    return medidas


def main(num, pose=1, original=False):
    inib = pairs.carregar_original(num) if original else pairs.carregar(num)
    medidas = medir(inib, pose)

    estado = "por modificar" if original else "modificado"
    print(f"inibidor {inib.num} {estado} — {inib.pdb}, pose {pose}")
    if original:
        print(f"score SeamDock: {inib.score} kcal/mol\n")
    else:
        print(f"score SeamDock: {inib.score} kcal/mol "
              f"(por modificar: {inib.score_original})\n")

    for lista, titulo, _, _, classificar in inib.seccoes():
        print(titulo.replace("Analysing the ", "").capitalize())
        if not lista:
            print("    não detectadas\n")
            continue
        for i, (la, resnum, resname, ra) in enumerate(lista, 1):
            d = medidas[(la, resnum, ra)]
            etiqueta = pairs.label(resnum, resname, ra)
            extra = f"   {tipo_hb(d)}" if classificar else ""
            print(f"    {i}. {la:4} {etiqueta:14} {d:5.2f} A{extra}")
        print()

    print("Resíduos para o sele do PyMOL: "
          + "+".join(str(r) for r in inib.residuos))


if __name__ == "__main__":
    args = [a for a in sys.argv[1:] if a != "--original"]
    if not args:
        sys.exit(__doc__)
    main(args[0], int(args[1]) if len(args) > 1 else 1,
         original="--original" in sys.argv)
