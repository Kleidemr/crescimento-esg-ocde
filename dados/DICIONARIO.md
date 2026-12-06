# Dicionário de variáveis

Vale para `cross_section_barro.csv` e `painel_5anos_gmm.csv`. Na cross-section, os valores iniciais (sufixo `_0`) são de 1999, ou de 1998 no caso dos indicadores WGI, e os controles são médias de 2000–2019. No painel de cinco anos, os valores iniciais são do ano anterior a cada período, e os controles são médias do período.

| Variável | Descrição | Fonte |
| --- | --- | --- |
| `Code`, `Country` | Código ISO3 e nome do país | — |
| `Region`, `regiao` | Região do PNUD (nome e código: DEV = desenvolvidos sem região PNUD, SSA, LAC, EAP, AS = Estados Árabes, ECA, SA) | PNUD |
| `OCDE_2000` | 1 se o país era membro da OCDE em 2000 (30 países) | OCDE |
| `income_fy99` | Grupo de renda do Banco Mundial no ano fiscal de 1999, reconstruído pela RNB per capita Atlas de 1997 | WDI; Fantom e Serajuddin (2016) |
| `pop2000` | População em 2000 | WDI |
| `g` | Crescimento médio anual do PIB per capita (%), 100 × média de Δln y | WDI |
| `ln_y0` | ln do PIB per capita inicial, US$ PPC constantes de 2021 | WDI |
| `lny` | ln do PIB per capita no fim do período (painel; forma em nível usada no GMM) | WDI |
| `nihdi_0` | IDH Não-Renda inicial: √(índice de esperança de vida × índice de educação) | PNUD, HDR 2023/24 |
| `GE_0` | Government Effectiveness inicial (escala de cerca de −2,5 a +2,5) | WGI |
| `ln_co2_int_0` | ln da intensidade de carbono inicial (kg de CO₂ por US$ de PIB PPC) | Global Carbon Budget 2025; WDI |
| `ln_co2pc_0` | ln das emissões de CO₂ per capita iniciais (robustez) | Global Carbon Budget 2025 |
| `lpm25_0` | ln da concentração média de PM2.5 inicial (robustez) | WDI |
| `ren_fec_0` | Renováveis no consumo final de energia, % (robustez) | WDI |
| `WGI_pc1_0` | Primeiro componente principal dos seis indicadores WGI (robustez) | WGI |
| `RL_0`, `CC_0` | Rule of Law e Control of Corruption iniciais (robustez) | WGI |
| `mys_0`, `le_0` | Anos médios de estudo e esperança de vida ao nascer iniciais (robustez) | PNUD |
| `HDI_0` | IDH completo inicial (só para comparação; contém a renda) | PNUD |
| `lsk` | ln da formação bruta de capital (% do PIB) | WDI |
| `lngd` | ln(n + g + δ), com n = crescimento populacional e g + δ = 0,05 | WDI |
| `lopen` | ln de (exportações + importações) / PIB, em % | WDI |
| `linf` | Inflação pelo deflator do PIB, 100 · ln(1 + π) | WDI |
| `fdi` | Investimento estrangeiro direto, entradas líquidas (% do PIB) | WDI |
| `id`, `t`, `periodo` | Identificador do país, número do período (3 a 6 = 2000–04 a 2015–19; 1 e 2 são linhas auxiliares) e rótulo do período | — |

O painel anual (`painel_anual_v4.csv`) traz as séries anuais de origem com os nomes das colunas da planilha `Painel_ESG_v4_127paises.xlsx`. A coluna `GE_interp` marca os anos em que a GE foi interpolada.
