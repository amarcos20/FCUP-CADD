# Scripts — análise dos inibidores modificados

Código usado para preencher as fichas dos inibidores modificados do grupo
1_PL2: o **06** (AST-487) e o **35** (palbociclib).

## O problema que isto resolveu

A `Ficha_06.docx` do modificado tinha sido preenchida por cópia da ficha do
inibidor por modificar: mesmos átomos, mesmos resíduos, mesmo score. Mas o
ligando modificado liga-se noutro sítio da cavidade. As medições guardadas em
`06_mod_d.pse` davam 6–11 Å, ou seja, não eram interacções nenhumas, e quatro
delas (`measure17`–`measure20`) estavam vazias.

## Ficheiros

| Ficheiro | O que faz |
|---|---|
| `pairs.py` | Os pares de interacção lidos dos relatórios SeamDock, por inibidor. É daqui que tudo o resto parte — é o único ficheiro a editar quando há dados novos. |
| `01_dump_session.py` | Audita uma sessão `.pse`: para cada `measureNN`, diz que átomos liga e quanto mede em cada uma das 10 poses. Precisa do PyMOL. |
| `02_distancias.py` | Calcula as distâncias de cada par a partir do PDB do docking, na pose 1. Não precisa do PyMOL. |
| `03_gerar_pml.py` | Gera o script PyMOL que monta a sessão de raiz com as medições agrupadas. |
| `04_actualizar_ficha.py` | Preenche o `.docx`: tabelas e protocolo do PyMOL. Precisa de `python-docx`. Pode correr-se as vezes que forem precisas. |
| `05_criar_ficha_base.py` | Cria a base de uma ficha nova, com a formatação do modelo e os campos por preencher. |
| `gerar_apresentacao_final.py` | Gera a apresentação final do Work 7 (15 slides, `documentos/Apresentacao_Work7_Abl.pptx`). Precisa de `python-pptx`. |
| `pptx_para_pdf.py` | Exporta um `.pptx` simples para PDF com o Chrome (sem LibreOffice/PowerPoint). |
| `build_pages.py` | Gera o site do GitHub Pages (`docs/`) a partir dos PDFs. Precisa de `pdftoppm`. |
| `gerar_apresentacao_passo_extra.py` | Gera slides adicionais de docking, ADMET e estruturas 2D RDKit para as propostas do passo extra. Precisa de `python-pptx` e RDKit. |

Todos os que recebem um inibidor tomam o número como argumento: `02`, `03` e
`04` aceitam `06` ou `35`.

## Um inibidor novo, do princípio ao fim

```bash
cd ~/bioinf/cadd
N=35                      # número do inibidor

# 1. criar a pasta e a base da ficha
python3 scripts/05_criar_ficha_base.py $N

# 2. pôr na pasta mod_inhibitor_$N:
#      ${N}_mod_i.sdf   o ligando modificado
#      receptor_to_docking.pdb
#    correr o docking no SeamDock e guardar lá
#      dock_${N}.pdb    e    ${N}_d.pdf

# 3. passar as tabelas do PDF para o pairs.py (secção do inibidor $N)

# 4. conferir as distâncias
python3 scripts/02_distancias.py $N

# 5. montar a sessão do PyMOL
python3 scripts/03_gerar_pml.py $N > mod_inhibitor_$N/${N}_mod_d.pml
cd mod_inhibitor_$N && ~/miniconda3/envs/pymol/bin/pymol -cq ${N}_mod_d.pml

# 6. preencher a ficha
cd ~/bioinf/cadd
python3 scripts/04_actualizar_ficha.py $N
```

Para abrir a sessão em vez de só a gravar, tirar o `-cq`.

## Apresentação final — Work 7

Com `python-pptx` instalado e o Chrome disponível:

```bash
python3 scripts/gerar_apresentacao_final.py
python3 scripts/pptx_para_pdf.py documentos/Apresentacao_Work7_Abl.pptx
```

Inclui o docking e o ADMET previsto do enol (06) e do N-OH (35), as conclusões com
as alterações escolhidas, um slide para a azetidina do 06 e outro para o 35 (ambos
com DOI) e o apêndice. As estruturas 2D vêm de `figuras/estruturas/`.

## Apresentação do passo extra

Com `python-pptx` e RDKit instalados:

```bash
python3 scripts/gerar_apresentacao_passo_extra.py
```

O ficheiro `documentos/propostas-alternativas/Apresentacao_Passo_Extra_Abl.pptx` usa o formato 4:3 e a
paleta da apresentação original. Valida as fórmulas dos SDF com o CSV SwissADME,
gera as estruturas 2D e resume os scores de docking e as previsões ADMET dos
análogos adicionais. A proposta 06·6-NH2 não tem docking documentado; as duas
corridas da proposta combinada 06 são tratadas como uma única molécula.

Parâmetros do docking, iguais para todos: caixa centrada em X=0, Y=8, Z=0,
tamanho 21×16×40; Vina, 10 modos, energy range 5, exhaustiveness 8.

## Resultados

### Inibidor 06 modificado — pose 1, −8.4 kcal/mol (por modificar: −7.7)

Iónicas: N6 e N7 — Asp149-OD1 (5,84 e 6,48 Å).

Ligações de hidrogénio: N1–Glu54-OE1 3,16; N5–Ser153-OG 3,14;
N5–Lys168-O 2,81; N4–Lys168-O 3,15; O1–Lys39-NZ 3,17 Å. Todas tipo A.

Hidrofóbicos: F3–Lys53-CB 3,22; C15–Glu54-CB 3,41; C19–Glu54-CG 3,90;
F1–Val57-CG2 3,23; C27–Ile61-CD 3,76; C27–Leu66-CD2 3,80 Å.

Não detectados: catião-π, π-π stacking, ligações de hidrogénio fracas.

### Inibidor 35 modificado — pose 1, −9.2 kcal/mol (por modificar: −8.9)

Iónicas: N1 — Asp149-OD1 (6,09 Å).

Ligações de hidrogénio: N5–Asp149-OD2 3,12; N2–Asp149-OD2 3,12;
N7–Ser153-OG 2,83; O1–Lys168-O 2,81 Å. Todas tipo A.

Fracas: C6–Glu54-OE2 3,37; C9–Asp149-OD2 3,06; C8–Asp149-OD2 3,10 Å.

Hidrofóbicos: C19–Val57-CG1 3,29; C24–Ile61-CD 3,62; C7–Val67-CG1 3,70;
C21–Leu122-CD1 3,69; C20–Phe127-CB 3,35; C3–Asp149-CB 3,35 Å.

Não detectados: catião-π, π-π stacking.

## Dois pontos a confirmar antes de entregar

1. **Critério A/WA.** Aqui usou-se A ≤ 3,5 Å e WA entre 3,5 e 4,0 Å. Como todas
   as ligações de hidrogénio dos dois inibidores caem entre 2,8 e 3,2 Å, são
   todas A seja qual for o limiar razoável — mas vale a pena confirmar o
   critério no protocolo global, porque nas fichas dos inibidores por modificar
   havia valores de 5,2 e 6,4 Å marcados como "A".
2. **Interacções iónicas a 5,8–6,5 Å.** O SeamDock marca-as pela distância
   entre centros de carga, não entre estes dois átomos, por isso o número na
   ficha é maior do que o habitual numa ponte salina. Convém dizê-lo na
   discussão em vez de deixar o valor sozinho.

## Cópias de segurança

`mod_inhibitor_06/Ficha_06.docx.bak` guarda a ficha do 06 como estava antes,
e `mod_inhibitor_06/06_mod_d.pse.bak` a sessão com as medições erradas. O
`.bak` da ficha serve também de modelo ao `05_criar_ficha_base.py`.
