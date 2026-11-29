#!/usr/bin/env python
"""
Lê uma sessão do PyMOL (.pse) e lista todas as medições de distância que lá
estão, par de átomos identificado e valor em cada uma das poses (estados).

Serve para auditar uma sessão já feita: confirmar que cada "measureNN" liga
mesmo os átomos que a ficha diz, e em que pose o valor faz sentido.

Precisa do PyMOL. Correr com o python do ambiente onde o PyMOL está instalado:

    ~/miniconda3/envs/pymol/bin/python -I scripts/01_dump_session.py <ficheiro.pse>

Foi assim que se descobriu que as medições de 06_mod_d.pse tinham sido feitas
entre os átomos do inibidor original, dando 6-11 A em vez de ~3 A.
"""
import math
import sys

from pymol import cmd

TIPO_MEDICAO = 4  # código interno do PyMOL para object:measurement


def tabela_atomos(objectos, estado):
    """Lista (objecto, resn, resi, nome, coordenada) de um dado estado."""
    saida = []
    for obj in objectos:
        for a in cmd.get_model(obj, state=estado).atom:
            saida.append((obj, a.resn, a.resi, a.name, a.coord))
    return saida


def atomo_mais_proximo(coord, atomos):
    melhor, melhor_d2 = None, float("inf")
    for a in atomos:
        d2 = sum((a[4][i] - coord[i]) ** 2 for i in range(3))
        if d2 < melhor_d2:
            melhor_d2, melhor = d2, a
    return melhor, math.sqrt(melhor_d2)


def main(caminho_pse):
    cmd.load(caminho_pse)

    moleculas = [n for n in cmd.get_names("all")
                 if cmd.get_type(n) == "object:molecule"]
    # inhib e rec chegam para identificar os átomos; os outros são duplicados
    alvo = [n for n in ("inhib", "rec") if n in moleculas] or moleculas
    n_estados = max(cmd.count_states(n) for n in alvo)
    print(f"objectos: {', '.join(moleculas)}")
    print(f"estados (poses): {n_estados}\n")

    atomos = {st: tabela_atomos(alvo, st) for st in range(1, n_estados + 1)}

    for obj in cmd.get_session()["names"]:
        if obj is None or obj[4] != TIPO_MEDICAO:
            continue
        nome, blocos = obj[0], obj[5][2]
        print("===", nome)
        if not blocos[0][1]:
            print("    (vazia - nunca foram clicados os atomos)\n")
            continue
        for st in range(1, n_estados + 1):
            pts = blocos[st - 1][1]
            c1, c2 = pts[0:3], pts[3:6]
            d = math.sqrt(sum((c1[k] - c2[k]) ** 2 for k in range(3)))
            a1, e1 = atomo_mais_proximo(c1, atomos[st])
            a2, e2 = atomo_mais_proximo(c2, atomos[st])
            par = (f"{a1[1]}{a1[2]}-{a1[3]} <--> {a2[1]}{a2[2]}-{a2[3]}")
            aviso = "  <-- atomos nao batem certo" if max(e1, e2) > 0.3 else ""
            print(f"    pose {st:2d}: {d:6.2f} A   {par}{aviso}")
        print()


if __name__ == "__main__":
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    main(sys.argv[1])
