"""Curva de especificação: proxies (4 ambientais × 3 sociais × 4 de governança) × estimadores × amostras.
Efeitos padronizados: p.p. de crescimento médio anual por +1 desvio-padrão (entre países, no ano inicial)."""
import sys, warnings, itertools
warnings.filterwarnings("ignore"); sys.path.insert(0, "/home/claude/est")
import numpy as np, pandas as pd
import statsmodels.api as sm
from linearmodels.panel import PanelOLS
from gmm import run

R = pd.read_pickle("/home/claude/est/v4_resultados.pkl"); CS = R["cs"].copy()
L = pd.read_pickle("/home/claude/est/v4_L.pkl")
CTRL = ["lsk", "lngd", "lopen", "linf"]
ENV = ["ln_co2_int_0", "ln_co2pc_0", "lpm25_0", "ren_fec_0"]
SOC = ["nihdi_0", "mys_0", "le_0"]
GOV = ["GE_0", "WGI_pc1_0", "RL_0", "CC_0"]
SD = {v: float(CS[v].std()) for v in ENV + SOC + GOV}
small = set(CS.loc[CS.pop2000 < 1e6, "Code"])
reg_d = pd.get_dummies(CS.Region, prefix="reg", drop_first=True).astype(float)
CSr = pd.concat([CS, reg_d], axis=1); REG = list(reg_d.columns)


def barro(df, X, regions):
    Xs = X + CTRL + (REG if regions else [])
    d = df.dropna(subset=["g"] + Xs)
    r = sm.OLS(d.g, sm.add_constant(d[["ln_y0"] + Xs])).fit(cov_type="HC3")
    return {v: (r.params[v], r.bse[v]) for v in X}, int(r.nobs)


def fe(df, X):
    d = df[df.t >= 3].dropna(subset=["lny", "ln_y0"] + X + CTRL).set_index(["id", "t"])
    r = PanelOLS(d.lny, d[["ln_y0"] + X + CTRL], entity_effects=True, time_effects=True).fit(cov_type="clustered", cluster_entity=True)
    return {v: (20 * r.params[v], 20 * r.std_errors[v]) for v in X}, int(d.index.get_level_values(0).nunique())


def sysgmm(df, X):
    c = "lny L1.lny " + " ".join(X + CTRL) + " | gmm(lny, 2:3) gmm(" + " ".join(X) + ", 1:2) iv(" + " ".join(CTRL) + ") | timedumm collapse"
    r, _ = run(c, df[["id", "t", "lny"] + X + CTRL]); m = r.models[0]; t = m.regression_table.set_index("variable")
    return {v: (20 * t.loc[v, "coefficient"], 20 * t.loc[v, "std_err"]) for v in X}, int(m.N), float(m.hansen.p_value)


rows = []
for env, soc, gov in itertools.product(ENV, SOC, GOV):
    X = [soc, gov, env]
    for sample in ("todos", "sem pequenos"):
        cs = CSr[~CSr.Code.isin(small)] if sample == "sem pequenos" else CSr
        Ls = L[~L.Code.isin(small)] if sample == "sem pequenos" else L
        res = {}
        res["Barro (OLS)"] = barro(cs, X, False) + (np.nan,)
        res["Barro + regiões"] = barro(cs, X, True) + (np.nan,)
        res["FE two-way 5 anos"] = fe(Ls, X) + (np.nan,)
        res["SYS-GMM 5 anos"] = sysgmm(Ls, X)
        for est, (eff, n, hp) in res.items():
            for pillar, v in (("Social", soc), ("Governança", gov), ("Ambiental", env)):
                b, se = eff[v]
                rows.append({"pilar": pillar, "proxy": v, "estimador": est, "amostra": sample, "N": n, "hansen_p": hp,
                             "efeito_1dp": b * SD[v], "ep_1dp": se * SD[v], "z": b / se,
                             "proxies": f"{soc} | {gov} | {env}"})
C = pd.DataFrame(rows)
C["p"] = 2 * (1 - __import__("scipy").stats.norm.cdf(C.z.abs()))
C.to_pickle("/home/claude/est/v4_curva.pkl")
s = C.groupby(["pilar", "estimador"]).agg(n=("p", "size"), positivo_sig=("z", lambda z: int((z > 1.96).sum())),
                                          negativo_sig=("z", lambda z: int((z < -1.96).sum())), mediana=("efeito_1dp", "median"))
print(s.round(3).to_string())
print(C.groupby(["pilar", "proxy"]).agg(n=("p", "size"), pos=("z", lambda z: int((z > 1.96).sum())), neg=("z", lambda z: int((z < -1.96).sum())), med=("efeito_1dp", "median")).round(3).to_string())
print({k: round(v, 3) for k, v in SD.items()})
