# Facet ablation (PRE-SPECIFIED, D3)

Arms: A1 = dense:query (query text only); A2 = dense:query+facets (one embedding of query + 3 facet texts); A3 = fusion:given (0.5·cos(q,d) + 0.5·mean_f cos(f,d), the main method). A2 and A3 see exactly the same words.

| Arm | Method | nDCG@5 | S-recall@5 | α-nDCG@5 |
| --- | --- | ---: | ---: | ---: |
| A1 | dense:query | 0.823 | 0.817 | 0.669 |
| A2 | dense:query+facets | 0.934 | 0.933 | 0.837 |
| A3 | fusion:given | 0.887 | 0.883 | 0.746 |

## A2 vs A1: concatenated facets vs query only: value of adding facet text

| Metric | Mean A | Mean B | Δ (A − B) | Relative Δ | W / T / L | Improved | Worsened |
| --- | ---: | ---: | ---: | ---: | :---: | --- | --- |
| nDCG@5 | 0.934 | 0.823 | +0.110 | +13.4% | 6/3/1 | Q1, Q3, Q5, Q7, Q9, Q10 | Q2 |
| S-recall@5 | 0.933 | 0.817 | +0.117 | +14.3% | 2/8/0 | Q5, Q7 | — |
| α-nDCG@5 | 0.837 | 0.669 | +0.168 | +25.1% | 6/0/4 | Q1, Q3, Q5, Q7, Q9, Q10 | Q2, Q4, Q6, Q8 |

| Query | Δ nDCG@5 | Δ S-recall@5 | Δ α-nDCG@5 |
| --- | ---: | ---: | ---: |
| Q1 | +0.146 | +0.000 | +0.123 |
| Q2 | -0.092 | +0.000 | -0.034 |
| Q3 | +0.015 | +0.000 | +0.212 |
| Q4 | +0.000 | +0.000 | -0.037 |
| Q5 | +0.561 | +0.667 | +0.781 |
| Q6 | +0.000 | +0.000 | -0.049 |
| Q7 | +0.163 | +0.500 | +0.259 |
| Q8 | +0.000 | +0.000 | -0.039 |
| Q9 | +0.107 | +0.000 | +0.069 |
| Q10 | +0.204 | +0.000 | +0.394 |

## A3 vs A1: static facet fusion vs query only: value of modelling facets separately

| Metric | Mean A | Mean B | Δ (A − B) | Relative Δ | W / T / L | Improved | Worsened |
| --- | ---: | ---: | ---: | ---: | :---: | --- | --- |
| nDCG@5 | 0.887 | 0.823 | +0.064 | +7.8% | 6/4/0 | Q2, Q3, Q5, Q7, Q9, Q10 | — |
| S-recall@5 | 0.883 | 0.817 | +0.067 | +8.2% | 2/7/1 | Q2, Q5 | Q6 |
| α-nDCG@5 | 0.746 | 0.669 | +0.077 | +11.5% | 6/1/3 | Q1, Q2, Q5, Q7, Q9, Q10 | Q3, Q4, Q6 |

| Query | Δ nDCG@5 | Δ S-recall@5 | Δ α-nDCG@5 |
| --- | ---: | ---: | ---: |
| Q1 | +0.000 | +0.000 | +0.028 |
| Q2 | +0.058 | +0.333 | +0.087 |
| Q3 | +0.015 | +0.000 | -0.042 |
| Q4 | +0.000 | +0.000 | -0.011 |
| Q5 | +0.281 | +0.667 | +0.361 |
| Q6 | +0.000 | -0.333 | -0.121 |
| Q7 | +0.060 | +0.000 | +0.050 |
| Q8 | +0.000 | +0.000 | +0.000 |
| Q9 | +0.107 | +0.000 | +0.091 |
| Q10 | +0.119 | +0.000 | +0.326 |

## A3 vs A2: fusion vs concatenation, same words: separate facet modelling vs one concatenated text

| Metric | Mean A | Mean B | Δ (A − B) | Relative Δ | W / T / L | Improved | Worsened |
| --- | ---: | ---: | ---: | ---: | :---: | --- | --- |
| nDCG@5 | 0.887 | 0.934 | -0.046 | -5.0% | 1/5/4 | Q2 | Q1, Q5, Q7, Q10 |
| S-recall@5 | 0.883 | 0.933 | -0.050 | -5.4% | 1/7/2 | Q2 | Q6, Q7 |
| α-nDCG@5 | 0.746 | 0.837 | -0.091 | -10.9% | 4/0/6 | Q2, Q4, Q8, Q9 | Q1, Q3, Q5, Q6, Q7, Q10 |

| Query | Δ nDCG@5 | Δ S-recall@5 | Δ α-nDCG@5 |
| --- | ---: | ---: | ---: |
| Q1 | -0.146 | +0.000 | -0.095 |
| Q2 | +0.150 | +0.333 | +0.121 |
| Q3 | +0.000 | +0.000 | -0.253 |
| Q4 | +0.000 | +0.000 | +0.026 |
| Q5 | -0.280 | +0.000 | -0.420 |
| Q6 | +0.000 | -0.333 | -0.072 |
| Q7 | -0.103 | -0.500 | -0.209 |
| Q8 | +0.000 | +0.000 | +0.039 |
| Q9 | +0.000 | +0.000 | +0.022 |
| Q10 | -0.085 | +0.000 | -0.068 |

Relative Δ = (mean A − mean B) / mean B. With 10 queries these differences are descriptive; no significance test is claimed.
