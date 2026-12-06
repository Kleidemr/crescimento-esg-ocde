# Dados: fontes, licenças e arquivos

Os arquivos desta pasta foram construídos pela autora a partir de bases oficiais e públicas, sem imputação de valores. A única exceção é a interpolação linear da Government Effectiveness nos anos sem publicação dos WGI (1997, 1999 e 2001), marcada na coluna `GE_interp`. Os dados derivados são disponibilizados sob a licença [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/deed.pt_BR). Quem reutilizá-los deve citar a dissertação e as fontes originais.

| Fonte | Variáveis | Licença da fonte |
| --- | --- | --- |
| Banco Mundial, World Development Indicators (atualização de julho de 2026) | PIB per capita PPC 2021 e sua taxa de crescimento; formação bruta de capital; exportações e importações; crescimento populacional; deflator do PIB; IED; RNB per capita Atlas; PM2.5; renováveis no consumo final de energia | CC BY 4.0 |
| Banco Mundial, Worldwide Governance Indicators (atualização de 2024) | Government Effectiveness, Rule of Law, Control of Corruption e os demais indicadores | CC BY 4.0 |
| PNUD, Human Development Report 2023/24 (séries históricas dos índices compostos) | Esperança de vida, anos esperados e anos médios de estudo, IDH | CC BY 3.0 IGO |
| Global Carbon Budget 2025 (Friedlingstein et al., 2026), via Our World in Data | Emissões de CO₂ fósseis e da indústria | CC BY 4.0 |

## Arquivos

| Arquivo | Conteúdo |
| --- | --- |
| `cross_section_barro.csv` | Uma linha por país (127): crescimento médio 2000–2019, valores iniciais (1998/1999) e controles médios. É a base do modelo central |
| `painel_5anos_gmm.csv` | Médias de cinco anos não sobrepostas (t = 3 a 6, de 2000–04 a 2015–19), mais as linhas auxiliares t = 1 e t = 2 (ln y em 1994 e 1999), usadas só como defasagens no GMM |
| `painel_anual_v4.csv` | Painel anual 2000–2022, usado nos testes de raiz unitária, cointegração e CCE |
| `referencia_python.csv` | Coeficientes estimados em Python, para conferência com o R (script 12) |
| `Painel_ESG_v4_127paises.xlsx` | Painéis anual e de cinco anos, com a regra de inclusão, os grupos e a lista de países incluídos e excluídos com o motivo |
| `DICIONARIO.md` | Descrição de cada variável |
