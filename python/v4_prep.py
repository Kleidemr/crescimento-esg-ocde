"""Preparação do painel de cinco anos (v4, 127 países) para o SYS-GMM em forma de nível."""
import sys
sys.path.insert(0, "/home/claude")
import numpy as np, pandas as pd
import etapa1_build_panel_v4 as B


def load(raw="/home/claude/raw"):
    inc, _ = B.select_codes(raw); B.set_codes(inc)
    full, p, _ = B.build(raw)
    f = B.five_year(full, p)
    f = f[f.periodo_curto == 0].copy()
    f["id"] = f.Code.astype("category").cat.codes + 1
    f["lsk"] = np.log(f.sk_med); f["lopen"] = np.log(f.open_med); f["lngd"] = f.ln_ngd_med
    f["linf"] = 100 * np.log(1 + f.INF_defl_med / 100)
    f["fdi"] = f.FDI_med; f["g"] = f.dlny_med
    f["lpm25_0"] = f.ln_pm25_0
    f["t"] = (f.ano_ini - 2000) // 5 + 3                    # 2000–04 = 3 … 2015–19 = 6
    gi = full.set_index(["Code", "Year"])
    f["lny"] = [gi.loc[(c, a + 4), "ln_y"] for c, a in zip(f.Code, f.ano_ini)]
    # linhas auxiliares: t = 2 (ln y em 1999) e t = 1 (ln y em 1994 = ln y 1995 − ln(1 + g_pc 1995))
    first = f[f.t == 3]
    r2 = first[["Code", "id"]].assign(t=2, lny=first.ln_y0.values)
    y95 = np.array([gi.loc[(c, 1995), "ln_y"] for c in first.Code])
    g95 = np.array([gi.loc[(c, 1995), "gdppc_growth"] for c in first.Code])
    r1 = first[["Code", "id"]].assign(t=1, lny=y95 - np.log(1 + g95 / 100))
    L = pd.concat([r1, r2, f], ignore_index=True).sort_values(["id", "t"]).reset_index(drop=True)
    # atributos fixos do país em todas as linhas
    fix = f.drop_duplicates("Code").set_index("Code")[["OCDE_2000", "income_fy99", "pop2000", "Region", "Country"]]
    for c in fix.columns:
        L[c] = L.Code.map(fix[c])
    assert np.allclose(L[L.t >= 3].ln_y0.values,
                       L.groupby("id").lny.shift(1)[L.t >= 3].values), "ln y inicial ≠ ln y do fim do período anterior"
    return L, full, p
