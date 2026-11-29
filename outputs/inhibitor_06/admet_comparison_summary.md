# Comparação ADMET — inibidor Abl 06

## Âmbito e método

Comparação dos CSV exportados do SwissADME em `inhibitor_06/swissadme.csv` (original) e `mod_inhibitor_06/swissadme.csv` (modificado). Os cabeçalhos são resolvidos sem sensibilidade a maiúsculas/minúsculas ou espaços; células vazias permanecem como dados ausentes. O ficheiro `admet_comparison.csv` inclui diferença assinada (modificado − original), diferença absoluta e variação percentual para campos numéricos. Percentagens de variáveis logarítmicas são apenas diferenças numéricas relativas, não razões físicas.

Identificadores exportados: `Molecule 1` → `Molecule 1`.

## Identidade química

| Propriedade | Original | Modificado |
|---|---|---|
| Fórmula | C26H30F3N7O2 | C27H36F3N7O2 |
| Massa molecular (g/mol) | 529.56 | 547.62 |
| SMILES canónico | `CCN1CCN(CC1)Cc1ccc(c(c1)C(F)(F)F)NC(=O)Nc1ccc(cc1)Oc1ccnc(n1)NC` | `CCN1CCN(CC1)Cc1ccc(cc1C(F)(F)F)N/C(=C/O)/Nc1ccc(cc1)OC1NCNC(=C1)NC` |

A fórmula e o SMILES mudaram, pelo que a molécula modificada é uma entidade química diferente, não apenas uma alteração de previsão.

## Bioavailability Radar — critérios fornecidos

INSOLU é avaliado operacionalmente como `ESOL Log S ≥ −6.0`: para log S, valores menos negativos correspondem a maior solubilidade. Se o guião representar o eixo como magnitude de insolubilidade (−log S), confirme a convenção do sinal com o docente. Um valor de Log S menos negativo indica maior solubilidade prevista.

| Eixo | Variável | Aceitável (guião) | Original | Modificado | Resultado original | Resultado modificado |
|---|---|---:|---:|---:|---|---|
| LIPO | XLOGP3 | [-0.7, 5] | 3.84 | 4.43 | Cumpre | Cumpre |
| SIZE | MW (g/mol) | [150, 500] | 529.56 | 547.62 | Falha | Falha |
| POLAR | TPSA (Å²) | [20, 130] | 94.65 | 96.09 | Cumpre | Cumpre |
| INSOLU | ESOL Log S | ≥ -6 | -5.17 | -5.53 | Cumpre | Cumpre |
| INSATU | Fraction Csp3 | ≥ 0.25 | 0.35 | 0.41 | Cumpre | Cumpre |
| FLEX | #Rotatable bonds | ≤ 9 | 11 | 11 | Falha | Falha |

![Perfil comparativo dos seis descritores](bioavailability_profile.svg)

## Solubilidade prevista em água

| Modelo | log S original | log S modificado | Solubilidade original (mg/ml) | Solubilidade modificada (mg/ml) |
|---|---:|---:|---:|---:|
| ESOL | -5.17 | -5.53 | 3.61e-03 | 1.62e-03 |
| Ali | -5.52 | -6.17 | 1.59e-03 | 3.74e-04 |
| Silicos-IT | -8.57 | -7.08 | 1.43e-06 | 4.60e-05 |

No modelo ESOL, o log S diminuiu 0.36 unidades; a razão entre as solubilidades molares previstas (modificado/original) é cerca de 0.44×. Os valores de mg/ml diferem também por causa da massa molecular.

![Comparação de solubilidade](solubility_comparison.svg)

## Parâmetros ADMET complementares

| Parâmetro | Original | Modificado |
|---|---|---|
| Absorção GI | High | High |
| Permeabilidade BBB | No | No |
| Substrato de P-gp | No | No |
| Inibidor CYP1A2 | No | No |
| Inibidor CYP2C19 | Yes | Yes |
| Inibidor CYP2C9 | Yes | No |
| Inibidor CYP2D6 | Yes | No |
| Inibidor CYP3A4 | Yes | No |
| Bioavailability Score | 0.55 | 0.17 |
| Violações Lipinski | 1 | 2 |
| Violações Ghose / Veber / Egan / Muegge | 2 / 1 / 0 / 0 | 3 / 1 / 0 / 1 |
| Alertas PAINS / Brenk | 0 / 0 | 0 / 1 |
| Violações Leadlikeness | 3 | 3 |
| Acessibilidade sintética | 3.92 | 4.95 |
| Dadores / aceitadores de H | 3 / 9 | 6 / 8 |
| Permeabilidade cutânea log Kp | -6.80 | -6.50 |

Quaisquer células vazias nos CSV significam **sem previsão disponível**, não resultado negativo. Consulte `admet_comparison.csv` para todas as diferenças categóricas e numéricas.

## Interpretação prática

Face ao original, XLOGP3 aumenta (3.84 → 4.43), MW aumenta (529.56 → 547.62), TPSA aumenta (94.65 → 96.09), ESOL Log S diminui (-5.17 → -5.53), Fraction Csp3 aumenta (0.35 → 0.41), #Rotatable bonds mantém (11 → 11). No modelo ESOL, a solubilidade prevista diminuiu; GI absorption é `High` → `High`, Bioavailability Score 0.55 → 0.17, e as violações Lipinski são 1 → 2. A TPSA é 94.65 → 96.09 Å² e dadores de H 3 → 6.

A conclusão sobre biodisponibilidade oral deve considerar em conjunto solubilidade, permeabilidade e os indicadores previstos. Estas previsões in silico não demonstram por si só absorção ou biodisponibilidade experimentalmente melhores; se os indicadores se contradizem ou faltam, o impacto oral é inconclusivo.

## Ficheiros gerados

- `admet_comparison.csv` — diferenças por campo, incluindo campos ausentes.
- `bioavailability_profile.svg` — seis eixos e limites aceitáveis.
- `solubility_comparison.svg` — solubilidade prevista em escala logarítmica.
- `admet_comparison_summary.md` — este resumo.
