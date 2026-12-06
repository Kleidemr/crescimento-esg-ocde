"""
Etapa 1 — Base ampliada (painel v4): todos os países com dados oficiais completos
Dissertação: Crescimento Econômico e Variáveis ESG — OCDE vs. Não-OCDE (UCB)
Autora: Kleide Melo Rodrigues

Todas as séries vêm de fontes oficiais, em cópias integrais e sem alteração:
  WDI  (Banco Mundial) — espelho Datahub (github.com/datasets/world-development-indicators),
        que baixa os CSV oficiais da API do Banco Mundial (atualização de 01/07/2026);
        NY.GDP.PCAP.PP.KD — extração da API WDI feita pelo Ocean Health Index (UCSB)
        em 24/06/2025 (github.com/OHI-Science/ohiprep_v2025), usada para validação.
  WGI  (Banco Mundial) — extração do DataBank, "Last Updated: 11/05/2024" (WGI 2024 update),
        guardada pelo Ocean Health Index (ohiprep_v2025/globalprep/prs_res_wgi/v2025/raw).
  HDR  (PNUD) — HDR23-24_Composite_indices_complete_time_series.csv; duas cópias
        independentes no GitHub (openwashdata/undpcomposite e GibranDelgado/...), idênticas.
  GCP  — Global Carbon Budget 2025 (CO2 fóssil + indústria), via github.com/owid/co2-data.
  Ember — participação renovável na geração elétrica, via github.com/owid/energy-data.

Nenhum valor é imputado, exceto a interpolação linear da GE em 1997, 1999 e 2001
(anos sem publicação da WGI), marcada pela coluna GE_interp.

Regra de inclusão (definida antes de estimar; função select_codes):
  (i)   país (não agregado) presente no PNUD, no WDI, na WGI e no Global Carbon Budget;
  (ii)  crescimento do PIB per capita (WDI) completo em 1996–2022 e PIB per capita PPC de 2021;
  (iii) taxa de investimento, exportações, importações, crescimento populacional e deflator
        completos em 1999–2019;
  (iv)  esperança de vida, anos esperados e anos médios de estudo (PNUD) e CO2 (GCP) nos anos
        iniciais dos períodos (1999, 2004, 2009, 2014); GE (WGI) em 1998, 2000, 2004, 2009 e 2014.
Classificação de renda: regra oficial do Banco Mundial para o ano fiscal de 1999 (RNB per capita,
método Atlas, de 1997: baixa ≤ 785; média-baixa 786–3.125; média-alta 3.126–9.655; alta > 9.655),
limiares de Fantom e Serajuddin (2016), World Bank Policy Research WP 7528, Tabela 6.
"""
import argparse
import numpy as np
import pandas as pd

CODES = []          # definido por select_codes() ou set_codes()
SAMPLE30 = ("ARG AUS BGD BRA CAN CHL CHN COL DEU EGY ESP FRA GBR IDN IND JPN KEN KOR "
            "MAR MEX NGA NLD NOR NZL PHL SWE THA USA VNM ZAF").split()
START, END, PRE = 2000, 2022, 1996
G_PLUS_DELTA = 0.05
# Datas de adesão à OCDE (oecd.org/en/about/members-partners.html)
ACCESSION = {"AUS": 1971, "AUT": 1961, "BEL": 1961, "CAN": 1961, "CHE": 1961, "CHL": 2010, "COL": 2020,
             "CRI": 2021, "CZE": 1995, "DEU": 1961, "DNK": 1961, "ESP": 1961, "EST": 2010, "FIN": 1969,
             "FRA": 1961, "GBR": 1961, "GRC": 1961, "HUN": 1996, "IRL": 1961, "ISL": 1961, "ISR": 2010,
             "ITA": 1962, "JPN": 1964, "KOR": 1996, "LTU": 2018, "LUX": 1961, "LVA": 2016, "MEX": 1994,
             "NLD": 1961, "NOR": 1961, "NZL": 1973, "POL": 1996, "PRT": 1961, "SVK": 2000, "SVN": 2010,
             "SWE": 1961, "TUR": 1961, "USA": 1961}
INCOME_FY99 = [(785, "Baixa"), (3125, "Média-baixa"), (9655, "Média-alta"), (np.inf, "Alta")]
HDR_FILE = "hdr/ow/data-raw/HDR23-24_Composite_indices_complete_time_series.csv"


def set_codes(codes):
    CODES[:] = list(codes)


def select_codes(raw):
    """Aplica a regra de inclusão (docstring do módulo) e devolve (incluídos, motivos de exclusão)."""
    h = pd.read_csv(f"{raw}/{HDR_FILE}", encoding="utf-8", encoding_errors="replace")
    h = h[~h.iso3.str.startswith("ZZ")].set_index("iso3")
    w = pd.read_csv(f"{raw}/wgi/P_Data_Extract_From_Worldwide_Governance_Indicators_2025.csv")
    w = w[w["Series Code"] == "GE.EST"].set_index("Country Code")
    o = pd.read_csv(f"{raw}/owid-co2-data.csv")
    o = o[o.iso_code.notna() & (o.iso_code.str.len() == 3)].drop_duplicates(["iso_code", "year"]).set_index(["iso_code", "year"]).co2.sort_index()
    def S(code):
        d = pd.read_csv(f"{raw}/wdi/dh_{code}.csv")
        return d.set_index(["Country Code", "Year"]).Value
    gpc, ppp = S("ny.gdp.pcap.kd.zg"), S("ny.gdp.pcap.pp.cd")
    flows = [S(c) for c in ("ne.gdi.totl.zs", "ne.exp.gnfs.zs", "ne.imp.gnfs.zs", "sp.pop.grow")]
    dfl = pd.read_csv(f"{raw}/dh_inf/data/inflation-consumer.csv").set_index(["Country Code", "Year"]).Inflation
    flows.append(dfl)
    has = lambda s, c, yrs: all((c, y) in s.index and pd.notna(s.loc[(c, y)]) for y in yrs)
    inc, why = [], {}
    for c in h.index:
        if c not in w.index: why[c] = "sem WGI"; continue
        if not has(gpc, c, range(PRE, END + 1)) or not has(ppp, c, [2021]): why[c] = "PIB per capita incompleto"; continue
        if not all(has(f, c, range(1999, 2020)) for f in flows): why[c] = "investimento, comércio, população ou deflator incompletos"; continue
        if h.loc[c, [f"{v}_{y}" for v in ("le", "eys", "mys") for y in (1999, 2004, 2009, 2014)]].isna().any(): why[c] = "componentes do IDH incompletos"; continue
        ge = pd.to_numeric(w.loc[c, [f"{y} [YR{y}]" for y in (1998, 2000, 2004, 2009, 2014)]], errors="coerce")
        if ge.isna().any(): why[c] = "GE incompleta"; continue
        if not all((c, y) in o.index and pd.notna(o.loc[(c, y)]) for y in (1999, 2004, 2009, 2014)): why[c] = "CO2 incompleto"; continue
        inc.append(c)
    return inc, why


def wdi(raw, code, name):
    d = pd.read_csv(f"{raw}/wdi/dh_{code}.csv")
    d = d[d["Country Code"].isin(CODES) & d.Year.between(PRE - 1, END)]
    return d.rename(columns={"Country Code": "Code", "Value": name})[["Code", "Year", name]]


def build(raw, v2_path=None):
    if not CODES:
        set_codes(select_codes(raw)[0])
    hh = pd.read_csv(f"{raw}/{HDR_FILE}", encoding="utf-8", encoding_errors="replace")
    hh = hh[hh.iso3.isin(CODES)]
    REG = {"SSA": "África Subsaariana", "LAC": "América Latina e Caribe", "EAP": "Ásia Oriental e Pacífico",
           "AS": "Estados Árabes", "ECA": "Europa e Ásia Central", "SA": "Sul da Ásia"}
    ids = pd.DataFrame({"Code": hh.iso3, "Country": hh.country,
                        "Region": hh.region.map(REG).fillna("Países desenvolvidos (sem região PNUD)")})
    ids["Group"] = ["OECD" if (c in ACCESSION and ACCESSION[c] <= START) else "Non-OECD" for c in ids.Code]
    atl = pd.read_csv(f"{raw}/wdi/dh_ny.gnp.pcap.cd.csv")
    atl = atl[atl.Year == 1997].set_index("Country Code").Value
    def inc(c):
        if c not in atl.index or pd.isna(atl[c]): return np.nan
        return next(lab for cut, lab in INCOME_FY99 if atl[c] <= cut)
    ids["income_fy99"] = ids.Code.map(inc)
    ids["gni_atlas_1997"] = ids.Code.map(atl)
    v2 = None

    grid = pd.MultiIndex.from_product([CODES, range(PRE - 1, END + 1)], names=["Code", "Year"]).to_frame(index=False)
    series = [
        ("ny.gdp.mktp.kd.zg", "gdp_growth"), ("ny.gdp.pcap.kd.zg", "gdppc_growth"),
        ("ny.gdp.pcap.pp.cd", "gdppc_ppp_cur"), ("sp.pop.grow", "pop_growth"),
        ("sp.pop.totl", "pop"), ("sp.pop.1564.to.zs", "pop1564_sh"), ("sp.pop.65up.to.zs", "pop65_sh"),
        ("sl.tlf.totl.in", "labor_force"), ("bx.klt.dinv.cd.wd", "fdi_usd"),
        ("ny.gdp.mktp.cd", "gdp_usd"), ("fp.cpi.totl.zg", "INF"), ("ne.gdi.totl.zs", "sk"),
        ("eg.fec.rnew.zs", "ren_fec"),
    ]
    for code, name in series:
        grid = grid.merge(wdi(raw, code, name), on=["Code", "Year"], how="left")
    g = grid.sort_values(["Code", "Year"]).reset_index(drop=True)

    # --- PIB per capita em PPC constante de 2021: ancorado no nível PPC corrente de 2021
    #     (ano-base do ICP, em que PPC corrente = PPC constante) e encadeado pelo
    #     crescimento real oficial NY.GDP.PCAP.KD.ZG — mesma regra de construção do WDI.
    # índice de volume acumulado (log) a partir de PRE; o ano PRE-1 serve só de ponto de partida
    step = np.log(1 + g.gdppc_growth / 100).where(g.Year >= PRE, 0.0)
    if step.isna().any():
        raise ValueError("crescimento per capita faltante — encadeamento interrompido")
    cum = step.groupby(g.Code).cumsum()
    anchor_cum = cum.where(g.Year == 2021).groupby(g.Code).transform("max")
    anchor_lvl = np.log(g.gdppc_ppp_cur.where(g.Year == 2021)).groupby(g.Code).transform("max")
    g["ln_y"] = (cum - anchor_cum + anchor_lvl).where(g.Year >= PRE - 1)
    g["gdppc"] = np.exp(g.ln_y)
    g["dlny"] = 100 * np.log(1 + g.gdppc_growth / 100)
    g["ln_y_l1"] = g.groupby("Code").ln_y.shift(1)

    # --- Demografia e acumulação (Solow / MRW)
    g["n_pop"] = g.pop_growth / 100
    g["ln_ngd"] = np.log(g.n_pop + G_PLUS_DELTA)
    g["ln_sk"] = np.log(g.sk)
    # --- Controles reconstruídos pelas definições do Banco Mundial
    g["FDI"] = 100 * g.fdi_usd / g.gdp_usd                       # = BX.KLT.DINV.WD.GD.ZS
    g["LFP"] = 100 * g.labor_force / (g["pop"] * (g.pop1564_sh + g.pop65_sh) / 100)  # ≈ SL.TLF.CACT.ZS
    # Inflação pelo deflator do PIB (NY.GDP.DEFL.KD.ZG) — robustez; cobre a Argentina 2000–2017.
    # Atenção: no repositório datasets/inflation os nomes estão trocados — o script de extração
    # grava NY.GDP.DEFL.KD.ZG em "inflation-consumer.csv" (verificado no código e nos valores).
    dfl = pd.read_csv(f"{raw}/dh_inf/data/inflation-consumer.csv")
    dfl = dfl[dfl["Country Code"].isin(CODES)].rename(columns={"Country Code": "Code", "Inflation": "INF_defl"})
    g = g.merge(dfl[["Code", "Year", "INF_defl"]], on=["Code", "Year"], how="left")

    # --- Abertura comercial = exportações + importações (% PIB) — definição do NE.TRD.GNFS.ZS
    g = g.merge(wdi(raw, "ne.exp.gnfs.zs", "exp_gdp"), on=["Code", "Year"], how="left")
    g = g.merge(wdi(raw, "ne.imp.gnfs.zs", "imp_gdp"), on=["Code", "Year"], how="left")
    g["open"] = g.exp_gdp + g.imp_gdp
    g["ln_open"] = np.log(g.open)
    # --- Poluente local: PM2.5 (EN.ATM.PM25.MC.M3 e % da população acima da diretriz da OMS)
    g = g.merge(wdi(raw, "en.atm.pm25.mc.m3", "pm25"), on=["Code", "Year"], how="left")
    g = g.merge(wdi(raw, "en.atm.pm25.mc.zs", "pm25_who"), on=["Code", "Year"], how="left")
    g["ln_pm25"] = np.log(g.pm25)

    # --- WGI: os seis indicadores (estimativas .EST)
    w = pd.read_csv(f"{raw}/wgi/P_Data_Extract_From_Worldwide_Governance_Indicators_2025.csv")
    w = w[w["Series Code"].isin([f"{k}.EST" for k in WGI]) & w["Country Code"].isin(CODES)]
    w = w.melt(id_vars=["Country Code", "Series Code"], value_vars=[c for c in w.columns if "[YR" in c], var_name="y", value_name="v")
    w["Year"] = w.y.str[:4].astype(int)
    w["v"] = pd.to_numeric(w.v, errors="coerce")
    w["k"] = w["Series Code"].str[:2]
    w = w.pivot_table(index=["Country Code", "Year"], columns="k", values="v").reset_index()
    w = w.rename(columns={"Country Code": "Code"})
    g = g.merge(w, on=["Code", "Year"], how="left")
    g["GE_interp"] = (g.GE.isna() & g.Year.isin([1997, 1999, 2001])).astype(int)
    for k in WGI:
        g[k] = g.groupby("Code")[k].transform(lambda s: s.interpolate(limit_area="inside"))

    # --- PNUD: IDH e IDH Não-Renda
    h = pd.read_csv(f"{raw}/hdr/ow/data-raw/HDR23-24_Composite_indices_complete_time_series.csv", encoding="utf-8", encoding_errors="replace")
    h = h[h.iso3.isin(CODES)]
    rows = []
    for y in range(PRE - 1, END + 1):
        t = h[["iso3", f"hdi_{y}", f"le_{y}", f"eys_{y}", f"mys_{y}", f"gnipc_{y}"]].copy()
        t.columns = ["Code", "HDI", "le", "eys", "mys", "gnipc"]
        t["Year"] = y
        rows.append(t)
    h = pd.concat(rows)
    lei = ((h["le"] - 20) / 65).clip(0, 1)
    ei = ((h.mys / 15).clip(upper=1) + (h.eys.clip(upper=18) / 18)) / 2
    ii = ((np.log(h.gnipc) - np.log(100)) / (np.log(75000) - np.log(100))).clip(0, 1)
    h["nihdi"] = np.sqrt(lei * ei)
    h["hdi_recalc"] = (lei * ei * ii) ** (1 / 3)
    g = g.merge(h, on=["Code", "Year"], how="left")
    for base in ("nihdi", "HDI"):
        for k in (1, 2, 3):
            g[f"{base}_l{k}"] = g.groupby("Code")[base].shift(k)
        g[f"{base}_ma3"] = g[[f"{base}_l1", f"{base}_l2", f"{base}_l3"]].mean(axis=1, skipna=False)

    # --- Pilar ambiental (GCP 2025, Ember)
    o = pd.read_csv(f"{raw}/owid-co2-data.csv")
    o = o[o.iso_code.isin(CODES)][["iso_code", "year", "co2", "co2_per_capita"]]
    o.columns = ["Code", "Year", "co2_mt", "co2pc"]
    e = pd.read_csv(f"{raw}/owid-energy-data.csv")
    e = e[e.iso_code.isin(CODES)][["iso_code", "year", "renewables_share_elec"]]
    e.columns = ["Code", "Year", "ren_elec"]
    g = g.merge(o, on=["Code", "Year"], how="left").merge(e, on=["Code", "Year"], how="left")
    g["ln_co2pc"] = np.log(g.co2pc)
    g["co2_int"] = 1e9 * g.co2_mt / (g.gdppc * g["pop"])      # kg CO2 por US$ PPC 2021
    g["ln_co2_int"] = np.log(g.co2_int)

    # --- Grupos e adesão à OCDE
    g = g.merge(ids, on="Code", how="left")
    g["OCDE"] = (g.Group == "OECD").astype(int)
    g["OCDE_member_t"] = [int(c in ACCESSION and y >= ACCESSION[c]) for c, y in zip(g.Code, g.Year)]
    g["OCDE_2000"] = [int(c in ACCESSION and ACCESSION[c] <= START) for c in g.Code]

    # --- Regressores ESG defasados um ano (modelo central com regressores predeterminados)
    for v in LAGS:
        g[f"{v}_l1"] = g.groupby("Code")[v].shift(1)

    # --- Amostra 2000–2022 e winsorização P1/P99 da inflação na amostra
    p = g[g.Year.between(START, END)].copy()
    lo, hi = p.INF.quantile([0.01, 0.99])
    p["INF_wins"] = p.INF.clip(lo, hi)

    # --- Índice composto de governança: 1º componente principal dos seis WGI (amostra 2000–2022)
    Z = p[WGI].apply(lambda s: (s - s.mean()) / s.std())
    vals, vecs = np.linalg.eigh(np.cov(Z.T))
    v1 = vecs[:, -1] * np.sign(vecs[WGI.index("GE"), -1])
    p["WGI_pc1"] = Z.values @ v1
    load = dict(zip(WGI, v1)); share = vals[-1] / vals.sum()
    mu, sd = p[WGI].mean(), p[WGI].std()
    g["WGI_pc1"] = ((g[WGI] - mu) / sd).values @ v1
    g["WGI_pc1_l1"] = g.groupby("Code").WGI_pc1.shift(1)
    p["WGI_pc1_l1"] = p[["Code", "Year"]].merge(g[["Code", "Year", "WGI_pc1_l1"]], how="left").WGI_pc1_l1.values
    p.attrs.update(wins=(lo, hi), pca_load=load, pca_share=share)
    return g, p, v2


def five_year(g, p):
    """Médias de cinco anos não sobrepostas (opção A: 2000–04 … 2015–19 + 2020–22 curto)."""
    bins = [(2000, 2004), (2005, 2009), (2010, 2014), (2015, 2019), (2020, 2022)]
    gi = g.set_index(["Code", "Year"])
    rows = []
    for code in CODES:
        for a, b in bins:
            s = p[(p.Code == code) & p.Year.between(a, b)]
            r = {"Code": code, "Country": s.Country.iloc[0], "Group": s.Group.iloc[0], "Region": s.Region.iloc[0],
                 "income_fy99": s.income_fy99.iloc[0], "pop2000": gi.loc[(code, 2000), "pop"],
                 "OCDE": s.OCDE.iloc[0], "OCDE_2000": s.OCDE_2000.iloc[0],
                 "periodo": f"{a}–{str(b)[2:]}", "ano_ini": a, "n_anos": b - a + 1, "periodo_curto": int(b - a + 1 < 5)}
            r["dlny_med"] = s.dlny.mean()                       # crescimento médio anual (pontos log)
            r["gdp_growth_med"] = s.gdp_growth.mean()
            r["ln_y0"] = gi.loc[(code, a - 1), "ln_y"]          # renda inicial (ano anterior ao período)
            for v in INITIAL:                                  # estoques/ESG: valor no ano anterior ao período
                r[f"{v}_0"] = gi.loc[(code, a - 1), v] if v in gi.columns else np.nan
            r["WGI_pc1_0"] = gi.loc[(code, a - 1), "WGI_pc1"]
            for v in MEANS:                                    # fluxos: média do período
                r[f"{v}_med"] = s[v].mean()
                r[f"{v}_nobs"] = s[v].notna().sum()
            r["ln_ngd_med"] = np.log(s.n_pop.mean() + G_PLUS_DELTA)
            rows.append(r)
    return pd.DataFrame(rows)


WGI = ["VA", "PV", "GE", "RQ", "RL", "CC"]
LAGS = ["ln_co2pc", "ln_co2_int", "co2_int", "ln_pm25", "ren_fec", "ren_elec", "GE", "RL", "CC"]
INITIAL = ["nihdi", "le", "eys", "mys", "HDI", "GE", "RL", "CC", "ln_co2pc", "ln_co2_int", "ln_pm25", "ren_fec", "ren_elec"]
MEANS = ["FDI", "INF_wins", "INF_defl", "sk", "open", "LFP"]


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--raw", default="raw")
    ap.add_argument("--v2", default="data/panel_v2.xlsx")
    ap.add_argument("--out-csv", default="out/painel_v4.csv")
    ap.add_argument("--out-5y", default="out/painel_v4_5anos.csv")
    a = ap.parse_args()
    inc, why = select_codes(a.raw); set_codes(inc)
    full, panel, _ = build(a.raw)
    panel.to_csv(a.out_csv, index=False)
    five_year(full, panel).to_csv(a.out_5y, index=False)
    print(len(inc), "países;", panel.shape)
