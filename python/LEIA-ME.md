# Scripts em Python

Estes scripts são a primeira versão das estimações. Os resultados foram depois reproduzidos em R, na pasta `R/`. **Para reproduzir as tabelas da dissertação, use os scripts em R**, que leem diretamente as bases da pasta `dados/`.

Os scripts em Python ficam aqui como documentação. Eles mostram como a base foi construída a partir das fontes oficiais e como foi feita a primeira rodada das estimações. Foram escritos para o ambiente de trabalho em que a análise foi feita, por isso alguns caminhos de arquivo (`/home/claude/...`) precisam ser ajustados para rodar em outro computador.

| Script | Conteúdo |
| --- | --- |
| `etapa1_build_panel_v4.py` | Constrói a base a partir das fontes oficiais e aplica a regra de inclusão dos 127 países. A regra e as fontes estão descritas no cabeçalho. Uso: `python etapa1_build_panel_v4.py --raw <pasta com os arquivos brutos>` |
| `v4_prep.py` | Prepara o painel de cinco anos e a cross-section |
| `analise_v4.py` | Regressão de Barro, POLS, efeito fixo, SYS-GMM, assimetrias, canal do investimento e magnitudes |
| `gmm.py` | Função auxiliar de estimação GMM (pacote `pydynpd`) |
| `verifica_gmm_v4.py` | Conferência independente do SYS-GMM: monta o estimador do zero e compara com o `pydynpd` |
| `v4_curva.py` | Curva de especificação (384 especificações por pilar) |
| `v4_xlsx.py` | Gera a planilha de resultados |
| `figura_5_1.py` | Desenha a Figura 5.1 a partir de `resultados/09a_curva_especificacao.csv` (rode a partir desta pasta) |

Arquivos brutos esperados por `etapa1_build_panel_v4.py` (pasta `--raw`):

- CSVs do WDI por indicador (`wdi/dh_<código>.csv`), do espelho [datasets/world-development-indicators](https://github.com/datasets/world-development-indicators);
- extração do DataBank dos WGI (`wgi/`), guardada pelo [Ocean Health Index](https://github.com/OHI-Science/ohiprep_v2025);
- série histórica do HDR 2023/24 (`hdr/`), do repositório [openwashdata/undpcomposite](https://github.com/openwashdata/undpcomposite);
- `owid-co2-data.csv` e `owid-energy-data.csv`, do [Our World in Data](https://github.com/owid);
- deflator do PIB (`dh_inf/`), do repositório [datasets/inflation](https://github.com/datasets/inflation). Atenção: nesse repositório, o arquivo `inflation-consumer.csv` contém, na verdade, o deflator do PIB.

Pacotes: `pandas`, `numpy`, `statsmodels`, `linearmodels`, `scipy`, `pydynpd` e `openpyxl`. Com `numpy` 2, o `pydynpd` precisa de pequenos ajustes de compatibilidade (`np.in1d` e conversões de matrizes 1×1 para `float`).

Dois scripts auxiliares da primeira rodada não foram preservados: o das variantes de instrumentos do GMM e o dos testes CIPS e Westerlund no painel anual. Os scripts 05, 11 e 13 em R reproduzem essas análises.
