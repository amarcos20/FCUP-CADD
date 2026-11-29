"""
Pares de interacção dos inibidores modificados, pose 1.

Fonte: tabelas "ionic interaction", "hydrophobic contact", "hydrogen bond" e
"weak hydrogen bond" do relatório do SeamDock de cada inibidor.

Cada par é (atomo_ligando, numero_residuo, nome_residuo, atomo_receptor).

Uma secção com lista vazia significa "não detectada" — é o que aparece quando
o SeamDock não imprime a tabela correspondente.

Os derivados não têm ID ChEMBL próprio; regista-se o do composto de partida,
segundo 04_cadd_ffup_res/04_lista_de_inibidores/
ligands_to_dock_students_2026_2027_groups.xls (grupo 1_PL2).
"""

INIBIDORES = {
    # ------------------------------------------------------------------
    "06": {
        "chembl": "CHEMBL574738",
        "nome": "AST-487 (modificado)",
        "sdf": "06_mod_i.sdf",
        "pdb": "dock_06.pdb",
        "pdf": "06_d.pdf",
        "pse": "06_mod_d.pse",
        "score": -8.4,
        "score_original": -7.7,
        "ionic": [
            ("N6", 149, "Asp", "OD1"),
            ("N7", 149, "Asp", "OD1"),
        ],
        # O SeamDock listou N5--Ser153-OG duas vezes; a duplicação foi removida.
        "hbond": [
            ("N1", 54, "Glu", "OE1"),
            ("N5", 153, "Ser", "OG"),
            ("N5", 168, "Lys", "O"),
            ("N4", 168, "Lys", "O"),
            ("O1", 39, "Lys", "NZ"),
        ],
        "weak_hbond": [],
        "hydrophobic": [
            ("F3", 53, "Lys", "CB"),
            ("C15", 54, "Glu", "CB"),
            ("C19", 54, "Glu", "CG"),
            ("F1", 57, "Val", "CG2"),
            ("C27", 61, "Ile", "CD"),
            ("C27", 66, "Leu", "CD2"),
        ],
    },
    # ------------------------------------------------------------------
    "35": {
        "chembl": "CHEMBL189963",
        "nome": "PALBOCICLIB (modificado)",
        "sdf": "35_mod_i.sdf",
        "pdb": "dock_35.pdb",
        "pdf": "35_d.pdf",
        "pse": "35_mod_d.pse",
        "score": -9.2,
        "score_original": -8.9,
        "ionic": [
            ("N1", 149, "Asp", "OD1"),
        ],
        "hbond": [
            ("N5", 149, "Asp", "OD2"),
            ("N2", 149, "Asp", "OD2"),
            ("N7", 153, "Ser", "OG"),
            ("O1", 168, "Lys", "O"),
        ],
        "weak_hbond": [
            ("C6", 54, "Glu", "OE2"),
            ("C9", 149, "Asp", "OD2"),
            ("C8", 149, "Asp", "OD2"),
        ],
        "hydrophobic": [
            ("C19", 57, "Val", "CG1"),
            ("C24", 61, "Ile", "CD"),
            ("C7", 67, "Val", "CG1"),
            ("C21", 122, "Leu", "CD1"),
            ("C20", 127, "Phe", "CB"),
            ("C3", 149, "Asp", "CB"),
        ],
    },
}

# Ordem das secções C, D, E, F do protocolo do PyMOL. A numeração das medições
# (measure01, measure02, ...) segue esta ordem.
SECCOES = [
    ("ionic", "Analysing the ionic interactions between the receptor and the "
              "inhibitor", "inhib_ion", "ion", False),
    ("hbond", "Analysing the hydrogen bonds between the receptor and the "
              "inhibitor", "inhib_hb", "hb", True),
    ("weak_hbond", "Analysing the weak hydrogen bonds between the receptor and "
                   "the inhibitor", "inhib_whb", "whb", False),
    ("hydrophobic", "Analysing the hydrophobic contacts between the receptor "
                    "and the inhibitor", "inhib_hyb", "hyb", False),
]


class Inibidor:
    """Dados de um inibidor modificado, acessíveis como atributos."""

    def __init__(self, num):
        if num not in INIBIDORES:
            raise KeyError(f"inibidor {num} não está no pairs.py; "
                           f"conhecidos: {', '.join(sorted(INIBIDORES))}")
        self.num = num
        for chave, valor in INIBIDORES[num].items():
            setattr(self, chave, valor)

    @property
    def todos(self):
        """Todos os pares, pela ordem das secções do protocolo."""
        pares = []
        for chave, _, _, _, _ in SECCOES:
            pares += getattr(self, chave)
        return pares

    @property
    def residuos(self):
        """Resíduos envolvidos em qualquer interacção, para o sele do PyMOL."""
        return sorted({r for _, r, _, _ in self.todos})

    def seccoes(self):
        """(lista_de_pares, título, grupo, sufixo, classificar_A_WA)."""
        return [(getattr(self, chave), titulo, grupo, sufixo, tipo)
                for chave, titulo, grupo, sufixo, tipo in SECCOES]


def carregar(num):
    return Inibidor(str(num))


# ----------------------------------------------------------------------
# Inibidores POR MODIFICAR (originais).
#
# Acrescentado para a apresentação do Work 7: permite calcular as distâncias
# dos compostos de partida a partir dos PDB (inhibitor_06/06_d.pdb e
# inhibitor_35/35_d.pdb) em vez de as copiar à mão para os slides.
#
# Os pares vêm das tabelas das fichas já corrigidas, inhibitor_06.docx e
# inhibitor_35.docx. Duas selecções de átomo tinham sido corrigidas nessas
# fichas e são estas que valem: N7--Met58-SD = 3,91 A no 06 e
# N4--Ser153-OG = 2,90 A no 35 (e não os antigos 6,44 e 5,19 A).
#
# Estrutura igual à de INIBIDORES, para reutilizar `02_distancias.ler_pose`.
# Não é usado pelos scripts 01-05, que tratam apenas dos modificados.
# ----------------------------------------------------------------------

ORIGINAIS = {
    "06": {
        "chembl": "CHEMBL574738",
        "nome": "AST-487",
        "pasta": "inhibitor_06",
        "pdb": "06_d.pdb",
        "score": -7.7,
        "ionic": [],
        "hbond": [
            ("N7", 58, "Met", "SD"),
            ("O1", 149, "Asp", "OD2"),
        ],
        "weak_hbond": [
            ("C25", 58, "Met", "SD"),
            ("C25", 149, "Asp", "O"),
            ("C2", 153, "Ser", "OG"),
            ("C2", 168, "Lys", "O"),
        ],
        "hydrophobic": [
            ("C23", 61, "Ile", "CD"),
            ("C11", 130, "Arg", "CB"),
            ("F3", 131, "Asp", "CB"),
            ("F2", 169, "Phe", "CD2"),
        ],
    },
    "35": {
        "chembl": "CHEMBL189963",
        "nome": "PALBOCICLIB",
        "pasta": "inhibitor_35",
        "pdb": "35_d.pdb",
        "score": -8.9,
        "ionic": [
            ("N1", 149, "Asp", "OD1"),
        ],
        "hbond": [
            ("N7", 149, "Asp", "OD2"),
            ("N2", 149, "Asp", "OD2"),
            ("N6", 149, "Asp", "OD2"),
            ("N4", 153, "Ser", "OG"),
        ],
        "weak_hbond": [
            ("C11", 54, "Glu", "OE2"),
            ("C11", 149, "Asp", "O"),
            ("C21", 149, "Asp", "OD2"),
            ("C16", 149, "Asp", "OD2"),
            ("O2", 148, "Ala", "CA"),
        ],
        "hydrophobic": [
            ("C2", 57, "Val", "CG1"),
            ("C20", 61, "Ile", "CD"),
            ("C12", 67, "Val", "CG1"),
            ("C5", 122, "Leu", "CD1"),
            ("C4", 127, "Phe", "CB"),
            ("C8", 149, "Asp", "CB"),
        ],
    },
}


def carregar_original(num):
    """Dados do inibidor por modificar, com a mesma interface de `carregar`."""
    num = str(num)
    if num not in ORIGINAIS:
        raise KeyError(f"inibidor {num} não está em ORIGINAIS; "
                       f"conhecidos: {', '.join(sorted(ORIGINAIS))}")
    inib = Inibidor.__new__(Inibidor)
    inib.num = num
    for chave, valor in ORIGINAIS[num].items():
        setattr(inib, chave, valor)
    return inib


def label(resnum, resname, atom):
    """Etiqueta no formato usado nas fichas, ex. 'Asp149-OD1'."""
    return f"{resname}{resnum}-{atom}"
