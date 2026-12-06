# Crescimento Econômico e Variáveis ESG: OCDE e Não-OCDE

Dados e códigos da dissertação de mestrado **"Crescimento Econômico e Variáveis ESG: Uma Análise Comparativa entre Países da OCDE e Não-OCDE"**, de Kleide Melo Rodrigues, apresentada ao Programa de Pós-Graduação Stricto Sensu em Economia de Empresas da Universidade Católica de Brasília (UCB), sob orientação da Prof.ª Dra. Paula Virgínia Tófoli (2026).

A dissertação estima se indicadores públicos dos três pilares ESG estão associados ao crescimento do PIB per capita de 127 países entre 2000 e 2019. São três indicadores:

- social: IDH Não-Renda;
- governança: Government Effectiveness;
- ambiental: intensidade de carbono do PIB.

O modelo central é a regressão de crescimento entre países de Barro (1991), na forma de Mankiw, Romer e Weil (1992). Painéis de cinco anos (POLS, efeito fixo e SYS-GMM), testes de séries temporais e uma curva de 384 especificações por pilar servem de robustez.

## Conteúdo

| Pasta | O que tem |
| --- | --- |
| `dados/` | Bases usadas nas estimações, em CSV; o dicionário de variáveis (`DICIONARIO.md`); e a planilha `Painel_ESG_v4_127paises.xlsx`, que traz a regra de inclusão, os grupos e a lista de países incluídos e excluídos com o motivo da exclusão |
| `R/` | Scripts que reproduzem todas as tabelas e figuras da dissertação (00 a 14) e o guia `LEIA-ME.txt` |
| `resultados/` | Saídas geradas pelos scripts em R (CSV e PNG), para conferência |
| `python/` | Scripts originais em Python: construção da base a partir das fontes oficiais e primeira rodada das estimações |

## Como reproduzir os resultados (R)

1. Instale o [R](https://cran.r-project.org/) e o [RStudio](https://posit.co/download/rstudio-desktop/).
2. Baixe este repositório: botão verde **Code** > **Download ZIP**. Depois, descompacte o arquivo.
3. No RStudio, defina a pasta `R` como pasta de trabalho: *Session > Set Working Directory > Choose Directory*.
4. No console, rode uma vez `source("00_instalar_pacotes.R")`.
5. Rode `source("rodar_tudo.R")`. Leva de 2 a 15 minutos, conforme o computador.

Os resultados são gravados em `resultados/`. A correspondência entre scripts e tabelas da dissertação está em `R/LEIA-ME.txt`.

| Dissertação | Script em R | Arquivo em `resultados/` |
| --- | --- | --- |
| Tabela 5.1 | 03 | `03d_descritivas_cross_section.csv` |
| Tabela 5.2 e teste do bloco ESG | 03 | `03a_barro_coeficientes.csv`, `03b_barro_ajuste.csv`, `03e_teste_bloco_esg.csv` |
| Tabela 5.3 | 04 e 05 | `04_pols_fe.csv`, `05a_gmm_coeficientes.csv`, `05b_gmm_diagnosticos.csv` |
| Tabela 5.4 | 03 | `03c_barro_efeitos_por_grupo.csv` |
| Tabela 5.5 | 07 | `07_canal_investimento.csv` |
| Tabela 5.6 e Figura 5.1 | 09 e 14 | `09b_curva_resumo.csv`, `figura_5_1.png` |
| Tabela 5.7 | 10 | `10_magnitudes_IC.csv` |
| Seção 5.2 (diagnósticos) | 02, 11 e 13 | `02*.csv`, `11a_cips.csv`, `13_westerlund.csv` |
| Seção 5.7 (robustez) | 06, 08 e 11 | `06*.csv`, `08*.csv`, `11b_painel_anual.csv` |

Versões usadas na validação: R 4.3 e 4.4, plm 2.6. Os scripts 09 (curva de especificação) e 13 (Westerlund) usam simulações ou muitas estimações e são os mais demorados.

## Fontes dos dados

Todas as variáveis vêm de fontes oficiais e públicas, sem imputação. A única exceção é a interpolação linear da Government Effectiveness em 1997, 1999 e 2001, anos sem publicação dos WGI.

- **World Development Indicators** (Banco Mundial): PIB per capita em PPC de 2021, investimento, comércio, população, deflator, investimento estrangeiro direto, RNB Atlas. Licença CC BY 4.0.
- **Worldwide Governance Indicators** (Banco Mundial), atualização de 2024. Licença CC BY 4.0.
- **Human Development Report 2023/24**, séries históricas dos índices compostos (PNUD). Licença CC BY 3.0 IGO.
- **Global Carbon Budget 2025** (emissões de CO₂), via [Our World in Data](https://github.com/owid/co2-data). Licença CC BY 4.0.

Ao reutilizar os dados, cite estas fontes e a dissertação. O detalhamento está em `dados/LICENCA_DADOS.md`.

## Como citar

RODRIGUES, Kleide Melo. **Crescimento econômico e variáveis ESG**: uma análise comparativa entre países da OCDE e não-OCDE. 2026. Dissertação (Mestrado em Economia de Empresas) – Universidade Católica de Brasília, Brasília, 2026.

## Licença

Códigos: licença MIT (arquivo `LICENSE`). Dados derivados: CC BY 4.0, com atribuição às fontes originais.
