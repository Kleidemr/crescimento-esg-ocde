"""Estimações com a base ampliada (v4, 127 países), opção (c): médias de cinco anos, 2000–04 … 2015–19."""
import sys, warnings
warnings.filterwarnings("ignore")
sys.path.insert(0, "/home/claude/est")
import numpy as np, pandas as pd
import statsmodels.api as sm
from statsmodels.stats.outliers_influence import variance_inflation_factor
from linearmodels.panel import PanelOLS, PooledOLS
from scipy import stats
from gmm import run
from analise_cd import pesaran_cd

L = pd.read_pickle("/home/claude/est/v4_L.pkl")
E = L[L.t >= 3].copy()
ESG = ["nihdi_0", "GE_0", "ln_co2_int_0"]
CTRL = ["lsk", "lngd", "lopen", "linf"]
COLS = ["id", "t", "lny"] + ESG + CTRL
N = L.id.nunique()


def cmd_of(esg, ctrl=CTRL, extra_gmm=None, gmm_esg="1:2", opts="timedumm collapse", ctrl_endog=False):
    s = "lny L1.lny " + " ".join(esg + (extra_gmm or []) + ctrl) + " | gmm(lny, 2:3) gmm(" + " ".join(esg) + f", {gmm_esg})"
    if extra_gmm: s += " gmm(" + " ".join(extra_gmm) + ", 1:1)"
    s += (" gmm(" + " ".join(ctrl) + ", 2:2)") if ctrl_endog else (" iv(" + " ".join(ctrl) + ")")
    return s + " | " + opts


def gmm(cmd, data, label):
    r, _ = run(cmd, data)
    m = r.models[0]; s = m.step_results[-1]
    tab = m.regression_table.copy()
    names = list(tab.variable)
    vc = pd.DataFrame(np.asarray(s.vcov), index=names, columns=names)
    ar = {a.lag: (a.AR, a.P_value) for a in m.AR_list}
    info = {"model": label, "N": int(m.N), "n_instr": int(m.z_information.num_instr),
            "hansen": float(m.hansen.test_value), "hansen_df": int(m.hansen.df), "hansen_p": float(m.hansen.p_value),
            "ar1_p": ar[1][1], "ar2_p": ar[2][1], "cmd": cmd}
    return tab.set_index("variable"), vc, info


def ols_panel(data, y, X, fe):
    d = data.set_index(["id", "t"])
    if fe:
        res = PanelOLS(d[y], d[X], entity_effects=True, time_effects=True).fit(cov_type="clustered", cluster_entity=True)
    else:
        td = pd.get_dummies(d.index.get_level_values("t"), prefix="t", drop_first=True).astype(float); td.index = d.index
        res = PooledOLS(d[y], sm.add_constant(pd.concat([d[X], td], axis=1))).fit(cov_type="clustered", cluster_entity=True)
    tab = pd.DataFrame({"coefficient": res.params, "std_err": res.std_errors, "p_value": res.pvalues})
    return tab.rename(index={"ln_y0": "L1.lny"}), res


OUT = {"tabs": {}, "vcs": {}, "infos": {}}
def keep(k, tab, vc, info):
    OUT["tabs"][k], OUT["vcs"][k], OUT["infos"][k] = tab, vc, info

# ------------------------------------------------------------------ Etapa 2: diagnósticos
M = E.dropna(subset=["lny", "ln_y0"] + ESG + CTRL).copy()
diag = {f"CD {v}": pesaran_cd(M, v) for v in ["g", "ln_y0"] + ESG + CTRL}
fe0, res0 = ols_panel(M, "lny", ["ln_y0"] + ESG + CTRL, fe=True)
M["e"] = res0.resids.values
diag["CD resíduos FE two-way"] = pesaran_cd(M, "e")
Xv = sm.add_constant(M[["ln_y0"] + ESG + CTRL])
vif = {c: variance_inflation_factor(Xv.values, i) for i, c in enumerate(Xv.columns) if c != "const"}
within = {v: float((M[v] - M.groupby("id")[v].transform("mean")).var(ddof=0) / M[v].var(ddof=0)) for v in ["g", "ln_y0"] + ESG + CTRL}
corr = M[["g", "ln_y0"] + ESG + CTRL].corr()

# ------------------------------------------------------------------ Tabela central
t, r = ols_panel(M, "lny", ["ln_y0"] + ESG + CTRL, fe=False)
keep("POLS", t, None, {"model": "POLS", "N": N, "r2": float(r.rsquared)})
t, r = ols_panel(M, "lny", ["ln_y0"] + ESG + CTRL, fe=True)
keep("FE", t, None, {"model": "FE two-way", "N": N, "r2_within": float(r.rsquared_within)})
base = cmd_of(ESG)
for k, c in {"DIF-GMM": base.replace("collapse", "collapse nolevel"), "SYS-GMM": base,
             "SYS-GMM one-step": base.replace("collapse", "collapse onestep"),
             "SYS-GMM controles endógenos": cmd_of(ESG, ctrl_endog=True),
             "SYS-GMM ESG defasagens 1–3": cmd_of(ESG, gmm_esg="1:3")}.items():
    keep(k, *gmm(c, L[COLS], k))

# ------------------------------------------------------------------ Assimetrias
def interact(dummy, label):
    D = L.copy()
    ints = []
    for v in ESG:
        D[f"{v}_x"] = D[v] * D[dummy]; ints.append(f"{v}_x")
    D = D[D[dummy].notna()]
    tab, vc, info = gmm(cmd_of(ESG, extra_gmm=ints, gmm_esg="1:1"), D[COLS + ints], label)
    marg = []
    for v in ESG:
        b, g_ = tab.loc[v, "coefficient"], tab.loc[f"{v}_x", "coefficient"]
        se = np.sqrt(vc.loc[v, v] + vc.loc[f"{v}_x", f"{v}_x"] + 2 * vc.loc[v, f"{v}_x"])
        marg.append({"modelo": label, "variável": v, "grupo 0 (β)": b, "ep β": tab.loc[v, "std_err"], "p β": tab.loc[v, "p_value"],
                     "grupo 1 (β+γ)": b + g_, "ep β+γ": se, "p β+γ": 2 * stats.norm.sf(abs((b + g_) / se)),
                     "γ": g_, "p γ": tab.loc[f"{v}_x", "p_value"]})
    keep(label, tab, vc, info)
    return marg

L["alta_fy99"] = (L.income_fy99 == "Alta").astype(float).where(L.income_fy99.notna())
L["baixa_fy99"] = L.income_fy99.isin(["Baixa", "Média-baixa"]).astype(float).where(L.income_fy99.notna())
marg = interact("OCDE_2000", "SYS-GMM × OCDE_2000") + interact("alta_fy99", "SYS-GMM × renda alta (FY1999)") \
     + interact("baixa_fy99", "SYS-GMM × renda baixa ou média-baixa (FY1999)")
D = L.copy(); D["nihdi_x_ge"] = D.nihdi_0 * D.GE_0; D["co2int_x_ge"] = D.ln_co2_int_0 * D.GE_0
keep("SYS-GMM × GE inicial", *gmm(cmd_of(ESG, extra_gmm=["nihdi_x_ge", "co2int_x_ge"], gmm_esg="1:1"),
                                  D[COLS + ["nihdi_x_ge", "co2int_x_ge"]], "SYS-GMM × GE inicial"))

# ------------------------------------------------------------------ Robustez
swaps = {"CO₂ per capita": ("ln_co2_int_0", "ln_co2pc_0"), "PM2.5": ("ln_co2_int_0", "lpm25_0"),
         "Renováveis (cons. final)": ("ln_co2_int_0", "ren_fec_0"), "Índice WGI (PCA)": ("GE_0", "WGI_pc1_0"),
         "Rule of Law": ("GE_0", "RL_0"), "Control of Corruption": ("GE_0", "CC_0"),
         "Anos médios de estudo": ("nihdi_0", "mys_0"), "Esperança de vida": ("nihdi_0", "le_0"), "IDH com renda": ("nihdi_0", "HDI_0")}
for lab, (o, n) in swaps.items():
    esg = [n if e == o else e for e in ESG]
    k = f"Robustez: {lab}"
    keep(k, *gmm(cmd_of(esg), L[["id", "t", "lny"] + esg + CTRL].dropna(subset=["lny"]), k))
small = L.loc[L.pop2000 < 1e6, "id"].unique()
k = "Robustez: sem países < 1 milhão hab."
keep(k, *gmm(base, L[~L.id.isin(small)][COLS], k))
k = "Robustez: com IED"
keep(k, *gmm(cmd_of(ESG, ctrl=CTRL + ["fdi"]), L[COLS + ["fdi"]], k))
s30 = ["ARG", "AUS", "BGD", "BRA", "CAN", "CHL", "CHN", "COL", "DEU", "EGY", "ESP", "FRA", "GBR", "IDN", "IND",
       "JPN", "KEN", "KOR", "MAR", "MEX", "NLD", "NOR", "NZL", "PHL", "SWE", "THA", "USA", "VNM", "ZAF"]
k = "Amostra original (29 países)"
keep(k, *gmm(base, L[L.Code.isin(s30)][COLS], k))

# ------------------------------------------------------------------ Regressão de Barro (2000–2019)
A = pd.read_pickle("/home/claude/est/v4_full.pkl")
gi = A.set_index(["Code", "Year"])
codes = sorted(A.Code.unique())
def at(v, y): return np.array([gi.loc[(c, y), v] for c in codes])
def mean(v, a=2000, b=2019): return A[A.Year.between(a, b)].groupby("Code")[v].mean().reindex(codes).values
CS = pd.DataFrame({"Code": codes, "g": mean("dlny"), "ln_y0": at("ln_y", 1999), "nihdi_0": at("nihdi", 1999),
                   "GE_0": at("GE", 1998), "ln_co2_int_0": at("ln_co2_int", 1999), "ln_co2pc_0": at("ln_co2pc", 1999),
                   "lpm25_0": np.log(at("pm25", 2000)), "ren_fec_0": at("ren_fec", 1999),
                   "WGI_pc1_0": at("WGI_pc1", 1998), "RL_0": at("RL", 1998), "CC_0": at("CC", 1998),
                   "mys_0": at("mys", 1999), "le_0": at("le", 1999), "HDI_0": at("HDI", 1999),
                   "lsk": np.log(mean("sk")), "lngd": np.log(mean("n_pop") + 0.05), "lopen": np.log(mean("open")),
                   "linf": 100 * np.log(1 + mean("INF_defl") / 100)})
fix = L.drop_duplicates("Code").set_index("Code")
for c in ["OCDE_2000", "income_fy99", "pop2000", "Region", "Country"]:
    CS[c] = CS.Code.map(fix[c])
def barro(df, X, y="g", label=""):
    d = df.dropna(subset=[y] + X)
    r = sm.OLS(d[y], sm.add_constant(d[X])).fit(cov_type="HC3")
    tab = pd.DataFrame({"coefficient": r.params, "std_err": r.bse, "p_value": r.pvalues}).drop("const").rename(index={"ln_y0": "L1.lny"})
    return tab, r.cov_params(), {"model": label, "N": int(r.nobs), "r2": float(r.rsquared)}
XB = ["ln_y0"] + ESG + CTRL
keep("Barro 2000–2019", *barro(CS, XB, label="Barro 2000–2019 (OLS, HC3)"))
CSx = CS.copy()
for v in ESG: CSx[f"{v}_x"] = CSx[v] * CSx.OCDE_2000
tab, vc, info = barro(CSx, XB + [f"{v}_x" for v in ESG], label="Barro × OCDE_2000")
keep("Barro × OCDE_2000", tab, vc, info)
for v in ESG:
    b, g_ = tab.loc[v, "coefficient"], tab.loc[f"{v}_x", "coefficient"]
    se = np.sqrt(vc.loc[v, v] + vc.loc[f"{v}_x", f"{v}_x"] + 2 * vc.loc[v, f"{v}_x"])
    marg.append({"modelo": "Barro × OCDE_2000", "variável": v, "grupo 0 (β)": b, "ep β": tab.loc[v, "std_err"], "p β": tab.loc[v, "p_value"],
                 "grupo 1 (β+γ)": b + g_, "ep β+γ": se, "p β+γ": 2 * stats.norm.sf(abs((b + g_) / se)), "γ": g_, "p γ": tab.loc[f"{v}_x", "p_value"]})
keep("Barro sem ESG", *barro(CS, ["ln_y0"] + CTRL, label="Barro só com controles"))

# ------------------------------------------------------------------ Canal do investimento
keep("Canal: investimento (Barro)", *barro(CS, ["ln_y0"] + ESG + ["lngd", "lopen", "linf"], y="lsk",
                                           label="ln s_k médio 2000–19 (OLS, HC3)"))
Pk = M.copy()
t, r = ols_panel(Pk, "lsk", ["ln_y0"] + ESG + ["lngd", "lopen", "linf"], fe=False)
keep("Canal: investimento (POLS 5 anos)", t, None, {"model": "ln s_k — POLS 5 anos", "N": N, "r2": float(r.rsquared)})
t, r = ols_panel(Pk, "lsk", ["ln_y0"] + ESG + ["lngd", "lopen", "linf"], fe=True)
keep("Canal: investimento (FE 5 anos)", t, None, {"model": "ln s_k — FE two-way 5 anos", "N": N, "r2_within": float(r.rsquared_within)})

# ------------------------------------------------------------------ Intervalos de confiança em magnitudes de interesse
sd_ge = float(CS.GE_0.std())
MAG = {"nihdi_0": (0.10, "+0,10 no IDH Não-Renda"), "GE_0": (sd_ge, f"+1 desvio-padrão na GE ({sd_ge:.2f})"),
       "ln_co2_int_0": (np.log(0.9), "intensidade de carbono 10% menor")}
ci = []
for k, scale in [("SYS-GMM", 20.0), ("FE", 20.0), ("Barro 2000–2019", 1.0)]:
    tb = OUT["tabs"][k]
    for v, (dx, lab) in MAG.items():
        b, se = tb.loc[v, "coefficient"] * scale * dx, tb.loc[v, "std_err"] * scale * abs(dx)
        ci.append({"modelo": OUT["infos"][k]["model"], "variação": lab, "efeito (p.p. a.a.)": b,
                   "IC 95% inf.": b - 1.96 * se, "IC 95% sup.": b + 1.96 * se, "p": tb.loc[v, "p_value"]})

OUT.update(diag=diag, vif=vif, within=within, corr=corr, marg=marg, ci=pd.DataFrame(ci), cs=CS, N=N,
           small=list(L.loc[L.id.isin(small), "Code"].unique()))
pd.to_pickle(OUT, "/home/claude/est/v4_resultados.pkl")

pd.set_option("display.width", 220)
for k, v in OUT["infos"].items():
    t = OUT["tabs"][k]
    show = t.loc[[i for i in t.index if not str(i).startswith(("t_", "_con", "const"))], ["coefficient", "std_err", "p_value"]]
    print(f"\n== {k}  " + str({a: (round(b, 3) if isinstance(b, float) else b) for a, b in v.items() if a not in ("cmd", "model")}))
    print(show.round(4).to_string())
print("\nMARG"); print(pd.DataFrame(marg).round(4).to_string())
print("\nCI"); print(pd.DataFrame(ci).round(3).to_string())
print("\nDIAG", {k: tuple(round(x, 3) for x in v) for k, v in diag.items()})
print("VIF", {k: round(v, 2) for k, v in vif.items()}); print("WITHIN", {k: round(v, 3) for k, v in within.items()})
