# CADD — Inibidores da tirosina cinase Abl

Projeto académico de **Descoberta de Fármacos Auxiliada por Computador**,
centrado nos inibidores Abl 06 (AST-487) e 35 (Palbociclib), nos respetivos
análogos modificados, nas interações de docking e na comparação de propriedades
ADMET previstas pelo SwissADME.

> **Limitação:** docking e SwissADME são ferramentas de triagem computacional.
> Os resultados não demonstram atividade biológica, segurança, absorção ou
> biodisponibilidade experimental.

**Apresentação e relatório online:** https://amarcos20.github.io/FCUP-CADD/ (gerados a partir dos PDFs de `documentos/`)

## Conteúdo

| Pasta/ficheiro | Conteúdo |
|---|---|
| `inhibitor_06/`, `inhibitor_35/` | Estruturas, resultados de docking e fichas dos inibidores originais; incluem os CSV exportados do SwissADME. |
| `mod_inhibitor_06/`, `mod_inhibitor_35/` | Estruturas modificadas, poses de docking, sessões PyMOL, fichas e CSV SwissADME. |
| `scripts/` | Ferramentas para calcular distâncias, auditar sessões PyMOL, gerar sessões e fichas, e criar a apresentação. |
| `outputs/inhibitor_06/`, `outputs/inhibitor_35/` | Comparações ADMET, resumo em Markdown e gráficos SVG por inibidor. |
| `outputs/Work7_ADMET_Abl.pptx` | Apresentação PowerPoint comparativa do Work 7. |
| `documentos/` | Apresentação e relatório do Work 7 em PDF (e a apresentação editável em PPTX), `enunciado/` e `versoes-anteriores/`. |
| `docs/` | Site do GitHub Pages, gerado por `scripts/build_pages.py` a partir dos PDFs. |
| `compare_admet.py` | Comparador reprodutível dos CSV SwissADME. |

## Requisitos

- Python 3.10 ou superior para `compare_admet.py` e para os scripts em `scripts/`.
- `python-docx` para criar/atualizar fichas DOCX.
- `python-pptx` para gerar a apresentação.
- PyMOL para executar scripts de auditoria ou criar sessões `.pse`.

Instalação das dependências Python opcionais:

```bash
python -m pip install python-docx python-pptx
```

O comparador ADMET usa apenas a biblioteca padrão do Python. Para gerar sessões
PyMOL, é necessário executar o script no ambiente onde PyMOL está instalado.

## Comparação ADMET

Os CSV são exportações do SwissADME; não são calculados pelo repositório. Para
regenerar os resultados do inibidor 06:

```bash
python compare_admet.py \
  --original inhibitor_06/swissadme.csv \
  --modified mod_inhibitor_06/swissadme.csv \
  --output-dir outputs/inhibitor_06 \
  --label "inibidor Abl 06"
```

Para o inibidor 35:

```bash
python compare_admet.py \
  --original inhibitor_35/swissadme.csv \
  --modified mod_inhibitor_35/swissadme.csv \
  --output-dir outputs/inhibitor_35 \
  --label "inibidor Abl 35"
```

Cada execução gera:

- `admet_comparison.csv` — valores originais/modificados e diferenças por campo;
- `admet_comparison_summary.md` — relatório estruturado;
- `bioavailability_profile.svg` — comparação dos seis eixos do radar;
- `solubility_comparison.svg` — solubilidade prevista pelos modelos SwissADME.

Os seis eixos são avaliados com os critérios configurados no comparador:

| Eixo | Variável | Intervalo operacional |
|---|---|---:|
| LIPO | XLOGP3 | −0,7 a 5,0 |
| SIZE | Massa molecular (MW) | 150 a 500 g/mol |
| POLAR | TPSA | 20 a 130 Å² |
| INSOLU | ESOL Log S | ≥ −6 |
| INSATU | Fraction Csp3 | ≥ 0,25 |
| FLEX | Ligações rotativas | ≤ 9 |

Para Log S, valores menos negativos indicam maior solubilidade. O eixo INSOLU
pode aparecer com convenção de sinal diferente no guião da unidade curricular;
confirmar o limite e o sinal com o docente antes da entrega.

## Apresentação PowerPoint

Para gerar `outputs/Work7_ADMET_Abl.pptx` a partir dos CSV e dados incluídos:

```bash
python scripts/gerar_apresentacao_admet.py
```

É possível indicar outro destino:

```bash
python scripts/gerar_apresentacao_admet.py --output /caminho/apresentacao.pptx
```

A apresentação resume o processo, o docking, os resultados ADMET, a comparação
dos seis descritores e as limitações da interpretação in silico.

## Distâncias e sessões PyMOL

Os pares de interação usados nas fichas dos compostos modificados estão em
`scripts/pairs.py`. Para recalcular as distâncias da pose 1 a partir do PDB:

```bash
python scripts/02_distancias.py 06
python scripts/02_distancias.py 35
```

Para comparar uma sessão PyMOL com as coordenadas e identificar os átomos
associados a cada medição:

```bash
<python-do-pymol> -I scripts/01_dump_session.py inhibitor_06/06_d.pse
<python-do-pymol> -I scripts/01_dump_session.py inhibitor_35/35_d.pse
<python-do-pymol> -I scripts/01_dump_session.py mod_inhibitor_06/06_mod_d.pse
<python-do-pymol> -I scripts/01_dump_session.py mod_inhibitor_35/35_mod_d.pse
```

Para gerar um script PyMOL de um composto modificado e abrir/guardar a sessão:

```bash
python scripts/03_gerar_pml.py 06 > mod_inhibitor_06/06_mod_d.pml
cd mod_inhibitor_06
pymol -cq 06_mod_d.pml
```

Repita com `35` e a pasta/nomes correspondentes. A opção `-cq` executa sem
interface gráfica. Sem `-cq`, o PyMOL abre a janela.

## Fichas dos compostos modificados

Para atualizar as tabelas e o protocolo PyMOL a partir de `scripts/pairs.py`:

```bash
python scripts/04_actualizar_ficha.py 06
python scripts/04_actualizar_ficha.py 35
```

Para criar uma ficha-base de outro número suportado:

```bash
python scripts/05_criar_ficha_base.py 35
```

O atualizador utiliza os PDB de docking presentes nas pastas `mod_inhibitor_*`.
Confirme que os ficheiros existem e que os pares em `pairs.py` correspondem ao
relatório SeamDock antes de atualizar uma ficha.

## Verificações e notas dos dados

- As quatro sessões PyMOL existentes foram verificadas contra os PDB
  correspondentes nas 10 poses: 340 comparações entre medições e coordenadas,
  sem divergências após correção.
- Nas fichas dos inibidores originais foram corrigidas duas seleções de átomo:
  N7–Met58-SD = 3,91 Å no 06 e N4–Ser153-OG = 2,90 Å no 35.
- Os contactos iónicos próximos de 6 Å foram mantidos como contactos
  identificados pelo SeamDock; a distância, isoladamente, não confirma uma
  ponte salina forte.
- Células vazias nos CSV representam previsões ausentes, não resultados
  negativos.
- Um score de docking mais negativo é favorável dentro do modelo usado, mas não
  equivale a uma medida experimental de afinidade ou potência.

## Documentação relacionada

- [Scripts e processo de análise](scripts/README.md)
- [Relatório ADMET do inibidor 06](outputs/inhibitor_06/admet_comparison_summary.md)
- [Relatório ADMET do inibidor 35](outputs/inhibitor_35/admet_comparison_summary.md)
- [Comparações ADMET do inibidor 06](outputs/inhibitor_06/admet_comparison.csv)
- [Comparações ADMET do inibidor 35](outputs/inhibitor_35/admet_comparison.csv)

## Atualizar o site

Depois de alterar um PDF em `documentos/`:

```bash
python scripts/build_pages.py --out docs --title "CADD: inibidores da tirosina cinase Abl" \
  --slides documentos/Apresentacao_Work7_Abl.pdf --slides-title "Apresentação do Work 7" \
  --doc documentos/Relatorio_Work7_Abl.pdf --doc-title "Relatório" \
  --download documentos/Apresentacao_Work7_Abl.pdf --download documentos/Relatorio_Work7_Abl.pdf
```

Requer `pdftoppm` e `pdfinfo` (poppler-utils).
