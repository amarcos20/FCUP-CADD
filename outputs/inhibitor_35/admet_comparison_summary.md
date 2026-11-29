# Comparação ADMET — inibidor Abl 35

## Âmbito e método

Comparação dos CSV exportados do SwissADME em `inhibitor_35/swissadme.csv` (original) e `mod_inhibitor_35/swissadme.csv` (modificado). Os cabeçalhos são resolvidos sem sensibilidade a maiúsculas/minúsculas ou espaços; células vazias permanecem como dados ausentes. O ficheiro `admet_comparison.csv` inclui diferença assinada (modificado − original), diferença absoluta e variação percentual para campos numéricos. Percentagens de variáveis logarítmicas são apenas diferenças numéricas relativas, não razões físicas.

Identificadores exportados: `Molecule 1` → `Molecule 1`.

## Identidade química

| Propriedade | Original | Modificado |
|---|---|---|
| Fórmula | C24H29N7O2 | C24H36N7O3 |
| Massa molecular (g/mol) | 447.53 | 470.59 |
| SMILES canónico | `CC(=O)c1c(C)c2cnc(nc2n(c1=O)C1CCCC1)Nc1ccc(cn1)N1CCNCC1` | `O[NH]1CCN(CC1)C1=CNC(C=C1)NC1NC=C2C(N1)N(C1CCCC1)C(=O)C(=C2C)C(=O)C` |

A fórmula e o SMILES mudaram, pelo que a molécula modificada é uma entidade química diferente, não apenas uma alteração de previsão.

## Bioavailability Radar — critérios fornecidos

INSOLU é avaliado operacionalmente como `ESOL Log S ≥ −6.0`: para log S, valores menos negativos correspondem a maior solubilidade. Se o guião representar o eixo como magnitude de insolubilidade (−log S), confirme a convenção do sinal com o docente. Um valor de Log S menos negativo indica maior solubilidade prevista.

| Eixo | Variável | Aceitável (guião) | Original | Modificado | Resultado original | Resultado modificado |
|---|---|---:|---:|---:|---|---|
| LIPO | XLOGP3 | [-0.7, 5] | 3.29 | 0.45 | Cumpre | Cumpre |
| SIZE | MW (g/mol) | [150, 500] | 447.53 | 470.59 | Cumpre | Cumpre |
| POLAR | TPSA (Å²) | [20, 130] | 105.04 | 121 | Cumpre | Cumpre |
| INSOLU | ESOL Log S | ≥ -6 | -4.72 | -2.71 | Cumpre | Cumpre |
| INSATU | Fraction Csp3 | ≥ 0.25 | 0.46 | 0.58 | Cumpre | Cumpre |
| FLEX | #Rotatable bonds | ≤ 9 | 5 | 5 | Cumpre | Cumpre |

![Perfil comparativo dos seis descritores](bioavailability_profile.svg)

## Solubilidade prevista em água

| Modelo | log S original | log S modificado | Solubilidade original (mg/ml) | Solubilidade modificada (mg/ml) |
|---|---:|---:|---:|---:|
| ESOL | -4.72 | -2.71 | 8.60e-03 | 9.15e-01 |
| Ali | -5.17 | -2.56 | 3.02e-03 | 1.30e+00 |
| Silicos-IT | -6.13 | -2.61 | 3.32e-04 | 1.15e+00 |

No modelo ESOL, o log S aumentou 2.01 unidades; a razão entre as solubilidades molares previstas (modificado/original) é cerca de 102.33×. Os valores de mg/ml diferem também por causa da massa molecular.

![Comparação de solubilidade](solubility_comparison.svg)

## Parâmetros ADMET complementares

| Parâmetro | Original | Modificado |
|---|---|---|
| Absorção GI | High | sem dado |
| Permeabilidade BBB | No | sem dado |
| Substrato de P-gp | Yes | sem dado |
| Inibidor CYP1A2 | No | sem dado |
| Inibidor CYP2C19 | No | sem dado |
| Inibidor CYP2C9 | Yes | sem dado |
| Inibidor CYP2D6 | Yes | sem dado |
| Inibidor CYP3A4 | No | sem dado |
| Bioavailability Score | 0.55 | sem dado |
| Violações Lipinski | 0 | 1 |
| Violações Ghose / Veber / Egan / Muegge | 1 / 0 / 0 / 0 | 2 / 0 / 0 / 1 |
| Alertas PAINS / Brenk | 0 / 0 | 0 / 1 |
| Violações Leadlikeness | 1 | 1 |
| Acessibilidade sintética | 3.57 | 6.11 |
| Dadores / aceitadores de H | 2 / 6 | 6 / 5 |
| Permeabilidade cutânea log Kp | -6.69 | -8.85 |

Quaisquer células vazias nos CSV significam **sem previsão disponível**, não resultado negativo. Consulte `admet_comparison.csv` para todas as diferenças categóricas e numéricas.

## Interpretação prática

Face ao original, XLOGP3 diminui (3.29 → 0.45), MW aumenta (447.53 → 470.59), TPSA aumenta (105.04 → 121), ESOL Log S aumenta (-4.72 → -2.71), Fraction Csp3 aumenta (0.46 → 0.58), #Rotatable bonds mantém (5 → 5). No modelo ESOL, a solubilidade prevista aumentou; GI absorption é `High` → `sem dado`, Bioavailability Score sem dados comparáveis, e as violações Lipinski são 0 → 1. A TPSA é 105.04 → 121 Å² e dadores de H 2 → 6.

A conclusão sobre biodisponibilidade oral deve considerar em conjunto solubilidade, permeabilidade e os indicadores previstos. Estas previsões in silico não demonstram por si só absorção ou biodisponibilidade experimentalmente melhores; se os indicadores se contradizem ou faltam, o impacto oral é inconclusivo.

## Ficheiros gerados

- `admet_comparison.csv` — diferenças por campo, incluindo campos ausentes.
- `bioavailability_profile.svg` — seis eixos e limites aceitáveis.
- `solubility_comparison.svg` — solubilidade prevista em escala logarítmica.
- `admet_comparison_summary.md` — este resumo.
