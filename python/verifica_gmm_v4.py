"""Conferência independente do SYS-GMM (two-step, colapsado) do pydynpd no modelo central.
Monta y, X, Z e o estimador do zero, seguindo a convenção descrita em Roodman (2009)."""
import sys; sys.path.insert(0, "/home/claude/est")
import numpy as np, pandas as pd

from gmm import run
L = pd.read_pickle("/home/claude/est/v4_L.pkl")
NGA = -1
D = L[L.id != NGA].sort_values(["id", "t"])
ESG = ["nihdi_0", "GE_0", "ln_co2_int_0"]; CTRL = ["lsk", "lngd", "lopen", "linf"]
TD = [3, 4, 5, 6]; K = ["L1.lny"] + ESG + CTRL
nz = lambda v: 0.0 if (v is None or np.isnan(v)) else float(v)

def mats(g):
    g = g.set_index("t"); G = lambda v, t: g[v].get(t, np.nan)
    dumm = lambda t: [float(t == s) for s in TD]
    rows_y, rows_x, rows_z = [], [], []
    for t in TD:   # bloco em diferença
        y = G("lny", t) - G("lny", t - 1)
        x = [G("lny", t - 1) - G("lny", t - 2)] + [G(v, t) - G(v, t - 1) for v in ESG + CTRL]
        x += [a - b for a, b in zip(dumm(t), dumm(t - 1))] + [0.0]
        z = [G("lny", t - 2), G("lny", t - 3)] + sum([[G(v, t - 1), G(v, t - 2)] for v in ESG], [])
        z += [0.0] * 4                                                  # instrumentos de nível
        z += [G(v, t) - G(v, t - 1) for v in CTRL] + [a - b for a, b in zip(dumm(t), dumm(t - 1))] + [0.0]
        bad = np.isnan([y] + x).any()
        rows_y.append(0.0 if bad else y); rows_x.append([0.0] * len(x) if bad else x)
        rows_z.append([0.0] * len(z) if bad else [nz(a) for a in z])
    for t in TD:   # bloco em nível
        y = G("lny", t)
        x = [G("lny", t - 1)] + [G(v, t) for v in ESG + CTRL] + dumm(t) + [1.0]
        z = [0.0] * 8 + [G("lny", t - 1) - G("lny", t - 2)] + [G(v, t) - G(v, t - 1) for v in ESG]
        z += [G(v, t) for v in CTRL] + dumm(t) + [1.0]
        bad = np.isnan([y] + x).any()
        rows_y.append(0.0 if bad else y); rows_x.append([0.0] * len(x) if bad else x)
        rows_z.append([0.0] * len(z) if bad else [nz(a) for a in z])
    return np.array(rows_y), np.array(rows_x), np.array(rows_z)

M = [mats(g) for _, g in D.groupby("id")]
dw = len(TD); W = 2 * dw
H = np.zeros((W, W))
for i in range(dw):
    H[i, i] = 2
    if i + 1 < dw: H[i, i + 1] = H[i + 1, i] = -1
for i in range(dw, W): H[i, i] = 1
for d in range(dw):              # Cov(Δε_t, ε_t) = +σ², Cov(Δε_t, ε_{t−1}) = −σ²
    H[dw + d, d] = H[d, dw + d] = 1
    if d >= 1: H[dw + d - 1, d] = H[d, dw + d - 1] = -1
ZX = sum(Z.T @ X for y, X, Z in M); Zy = sum(Z.T @ y for y, X, Z in M)
W1 = np.linalg.pinv(sum(Z.T @ H @ Z for y, X, Z in M))
b1 = np.linalg.pinv(ZX.T @ W1 @ ZX) @ (ZX.T @ W1 @ Zy)
S = sum(np.outer(Z.T @ (y - X @ b1), Z.T @ (y - X @ b1)) for y, X, Z in M)
W2 = np.linalg.pinv(S)
b2 = np.linalg.pinv(ZX.T @ W2 @ ZX) @ (ZX.T @ W2 @ Zy)
gbar = sum(Z.T @ (y - X @ b2) for y, X, Z in M); J = float(gbar @ W2 @ gbar)

cmd = ("lny L1.lny " + " ".join(ESG + CTRL) + " | gmm(lny, 2:3) gmm(" + " ".join(ESG) + ", 1:2) iv(" + " ".join(CTRL) + ") | timedumm collapse")
r2, _ = run(cmd, D[["id", "t", "lny"] + ESG + CTRL]); r1, _ = run(cmd.replace("collapse", "collapse onestep"), D[["id", "t", "lny"] + ESG + CTRL])
p2 = r2.models[0].regression_table.set_index("variable").coefficient[K].values
p1 = r1.models[0].regression_table.set_index("variable").coefficient[K].values
out = pd.DataFrame({"pydynpd one-step": p1, "própria one-step": b1[:len(K)], "pydynpd two-step": p2, "própria two-step": b2[:len(K)]}, index=K)
pd.set_option("display.width", 200); print(out.round(6)); print("instrumentos:", M[0][2].shape[1], " Hansen próprio:", round(J, 4), " pydynpd:", round(r2.models[0].hansen.test_value, 4))
print("max |Δ| one-step:", np.abs(p1 - b1[:len(K)]).max(), " two-step:", np.abs(p2 - b2[:len(K)]).max())
