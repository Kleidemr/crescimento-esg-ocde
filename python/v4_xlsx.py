import numpy as np, pandas as pd
import statsmodels.api as sm
from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
from openpyxl.utils import get_column_letter
from openpyxl.drawing.image import Image as XLImage

R = pd.read_pickle("/home/claude/est/v4_resultados.pkl")
C = pd.read_pickle("/home/claude/est/v4_curva.pkl")
INS = pd.read_pickle("/home/claude/est/v4_instr.pkl")
R0 = pd.read_pickle("/home/claude/est/resultados.pkl")       # amostra de 29 países (rodada anterior)
tabs, infos = R["tabs"], R["infos"]
CS = R["cs"]

# Barro com dummies de região (proposta de modelo central)
reg = pd.get_dummies(CS.Region, prefix="reg", drop_first=True).astype(float)
X = ["ln_y0", "nihdi_0", "GE_0", "ln_co2_int_0", "lsk", "lngd", "lopen", "linf"]
r = sm.OLS(CS.g, sm.add_constant(pd.concat([CS[X], reg], axis=1))).fit(cov_type="HC3")
t = pd.DataFrame({"coefficient": r.params, "std_err": r.bse, "p_value": r.pvalues}).drop(["const"] + list(reg.columns)).rename(index={"ln_y0": "L1.lny"})
tabs["Barro + regiões"] = t; infos["Barro + regiões"] = {"model": "Barro 2000–2019 + dummies de região", "N": int(r.nobs), "r2": float(r.rsquared)}

F = "Arial"
fb = Font(name=F, size=10); fbb = Font(name=F, size=10, bold=True); ft = Font(name=F, size=14, bold=True)
fh = Font(name=F, size=10, bold=True, color="FFFFFF"); fs = Font(name=F, size=9, italic=True, color="555555")
HF = PatternFill("solid", fgColor="1F3864"); SIG = PatternFill("solid", fgColor="E2EFDA"); WARN = PatternFill("solid", fgColor="FCE4D6")
WR = Alignment(wrap_text=True, vertical="top"); CEN = Alignment(horizontal="center")
top = Border(top=Side(style="thin", color="808080"))
LABEL = {"L1.lny": "ln y inicial (ρ no painel; β_conv na cross-section)", "nihdi_0": "IDH Não-Renda inicial", "GE_0": "Gov. Effectiveness inicial",
         "ln_co2_int_0": "ln intensidade de carbono inicial", "lsk": "ln taxa de investimento", "lngd": "ln(n + g + δ)",
         "lopen": "ln abertura comercial", "linf": "inflação (deflator)", "fdi": "IED (% PIB)",
         "nihdi_0_x": "IDH Não-Renda × grupo", "GE_0_x": "GE × grupo", "ln_co2_int_0_x": "ln CO₂/PIB × grupo",
         "nihdi_x_ge": "IDH Não-Renda × GE inicial", "co2int_x_ge": "ln CO₂/PIB × GE inicial",
         "ln_co2pc_0": "ln CO₂ per capita inicial", "lpm25_0": "ln PM2.5 inicial", "ren_fec_0": "renováveis (% cons. final) inicial",
         "WGI_pc1_0": "índice WGI (PCA) inicial", "RL_0": "Rule of Law inicial", "CC_0": "Control of Corruption inicial",
         "mys_0": "anos médios de estudo iniciais", "le_0": "esperança de vida inicial", "HDI_0": "IDH (com renda) inicial"}
PANEL = lambda k: not (k.startswith("Barro") or "Barro" in infos.get(k, {}).get("model", "") or k.startswith("Canal: investimento (Barro"))
stars = lambda p: "***" if p < 0.01 else "**" if p < 0.05 else "*" if p < 0.10 else ""

def put(ws, r, c, v, fmt=None, font=fb, al=None):
    if isinstance(v, np.floating): v = float(v)
    if isinstance(v, np.integer): v = int(v)
    if isinstance(v, float) and np.isnan(v): v = None
    x = ws.cell(row=r, column=c, value=v); x.font = font
    if fmt: x.number_format = fmt
    if al: x.alignment = al
    return x

def header(ws, r, names, widths=None, h=None):
    for j, n in enumerate(names, 1):
        c = ws.cell(row=r, column=j, value=n); c.font = fh; c.fill = HF; c.alignment = Alignment(wrap_text=True, horizontal="center", vertical="center")
    if widths:
        for j, w in enumerate(widths, 1): ws.column_dimensions[get_column_letter(j)].width = w
    if h: ws.row_dimensions[r].height = h

def note(ws, r, text, cols=8, h=30):
    c = put(ws, r, 1, text, font=fs); c.alignment = WR
    ws.merge_cells(start_row=r, start_column=1, end_row=r, end_column=cols); ws.row_dimensions[r].height = h

def reg_table(ws, r0, models, title, scale_panel=True):
    put(ws, r0, 1, title, font=fbb)
    header(ws, r0 + 1, ["Variável"] + [infos[m]["model"] for m in models], [44] + [17] * len(models), 45)
    vars_ = []
    for m in models:
        for v in tabs[m].index:
            if not str(v).startswith(("t_", "_con", "const")) and v not in vars_: vars_.append(v)
    r = r0 + 2
    for v in vars_:
        put(ws, r, 1, LABEL.get(v, v))
        for j, m in enumerate(models, 2):
            t = tabs[m]
            if v in t.index:
                b, se, p = t.loc[v, ["coefficient", "std_err", "p_value"]]
                k = 20.0 if (scale_panel and PANEL(m) and v != "L1.lny") else 1.0
                c = put(ws, r, j, f"{b*k:.3f}{stars(p)}", al=CEN); put(ws, r + 1, j, f"({se*k:.3f})", font=fs, al=CEN)
                if p < 0.10: c.fill = SIG
        r += 2
    for lab, key, fmt in [("Países (N)", "N", "0"), ("Instrumentos", "n_instr", "0"), ("Hansen (p-valor)", "hansen_p", "0.000"),
                          ("AR(1) (p-valor)", "ar1_p", "0.000"), ("AR(2) (p-valor)", "ar2_p", "0.000"), ("R²", "r2", "0.000"), ("R² within", "r2_within", "0.000")]:
        if any(key in infos[m] for m in models):
            c = put(ws, r, 1, lab); c.border = top
            for j, m in enumerate(models, 2):
                x = put(ws, r, j, infos[m].get(key), fmt, al=CEN); x.border = top
                if key == "hansen_p" and infos[m].get(key) is not None and infos[m][key] < 0.10: x.fill = WARN
                if key == "ar2_p" and infos[m].get(key) is not None and infos[m][key] < 0.10: x.fill = WARN
            r += 1
    put(ws, r, 1, "Erros-padrão entre parênteses (GMM: two-step, Windmeijer; painel POLS/FE: cluster por país; cross-section: HC3). *** p<0,01; ** p<0,05; * p<0,10. Verde: p < 0,10. Laranja: diagnóstico desfavorável. Modelos em painel convertidos para p.p. de crescimento médio anual (×20), exceto ρ.", font=fs)
    return r + 3

wb = Workbook()
# ------------------------------------------------------------------ Leia-me
ws = wb.active; ws.title = "Leia-me"
n_soc = int((C[C.pilar == "Social"].p < 0.05).sum()); n_gov = int((C[C.pilar == "Governança"].p < 0.05).sum())
txt = [
 ("Resultados com a base ampliada (v4): 127 países, 2000–2019", ft),
 ("Base: painel v4, mesmas fontes oficiais da v3. Inclusão por regra fixada antes de estimar (aba Países do arquivo Painel_ESG_v4.xlsx): 127 países, sendo 30 membros da OCDE em 2000 e 97 não membros. Períodos de cinco anos: 2000–04, 2005–09, 2010–14 e 2015–19.", fb),
 ("", None),
 ("Principais resultados", fbb),
 (f"1. Governança: nenhuma das 384 especificações da curva encontra associação significativa entre governança (GE, índice WGI, Rule of Law, Control of Corruption) e crescimento. É o resultado mais robusto do trabalho.", fb),
 (f"2. Capital humano: associação positiva entre países. Na regressão de Barro, +0,10 de IDH Não-Renda em 1999 está associado a +0,52 p.p. de crescimento médio anual em 2000–2019 (IC 95%: 0,21 a 0,84). A associação some quando entram dummies de região e no efeito fixo: ela vem de diferenças entre regiões, não de mudanças dentro dos países ({n_soc} de 384 especificações significativas).", fb),
 ("3. Meio ambiente: as proxies refletem o estágio de desenvolvimento, não um efeito da sustentabilidade. Emissões maiores acompanham crescimento maior entre países (industrialização), e a participação de renováveis no consumo final, inflada pela biomassa tradicional nos países pobres, acompanha crescimento menor. Dentro dos países, nada.", fb),
 ("4. Assimetria OCDE × não-OCDE: não aparece em nenhum estimador, nem pela classificação de renda do Banco Mundial (FY1999).", fb),
 ("5. Canal do investimento: a intensidade de carbono inicial está associada a taxas de investimento maiores (POLS e FE, p < 0,01); governança e capital humano não.", fb),
 ("6. Investimento e convergência condicional são robustos em todos os estimadores.", fb),
 ("", None),
 ("Problema metodológico novo: o SYS-GMM não passa nos testes com N = 127", Font(name=F, size=11, bold=True, color="C00000")),
 ("Com 127 países, o teste de Hansen ganha poder e rejeita a validade dos instrumentos em todas as variantes testadas (aba GMM_instrumentos); o AR(2) também fica no limite. Com 29 países, o mesmo problema estava escondido pela falta de poder (Hansen p = 0,05). Proposta: a regressão de Barro (cross-section com valores iniciais) passa a ser o modelo central, o efeito fixo em cinco anos mostra a variação dentro dos países, e o SYS-GMM fica como robustez, com a falha dos testes declarada. A decisão é da autora com a orientadora.", fb),
 ("", None),
 ("Verificação: o SYS-GMM central foi reestimado com implementação própria (independente do pacote pydynpd): coeficientes coincidem até 10⁻¹⁰ e o Hansen é idêntico (30,33).", fb),
]
for i, (t_, f) in enumerate(txt, 1):
    c = ws.cell(row=i, column=1, value=t_); c.alignment = WR
    if f: c.font = f
ws.column_dimensions["A"].width = 160

# ------------------------------------------------------------------ Barro
ws = wb.create_sheet("Barro_central")
put(ws, 1, 1, "Regressão de Barro — crescimento médio anual do PIB per capita 2000–2019 (p.p.) contra valores iniciais", font=ft)
r = reg_table(ws, 3, ["Barro sem ESG", "Barro 2000–2019", "Barro + regiões", "Barro × OCDE_2000"], "OLS com erros robustos HC3; ESG medidos em 1998–1999, controles = médias 2000–2019")
note(ws, r, "A coluna 'Barro + regiões' inclui dummies para as seis regiões do PNUD (base: países desenvolvidos). O coeficiente do IDH Não-Renda cai de 5,25 para um valor não significativo: a associação vem de diferenças entre regiões.", 5)

# ------------------------------------------------------------------ Painel
ws = wb.create_sheet("Painel_5anos")
put(ws, 1, 1, "Painel de cinco anos — forma dinâmica (coeficientes em p.p. de crescimento médio anual, ρ sem conversão)", font=ft)
r = reg_table(ws, 3, ["POLS", "FE", "DIF-GMM", "SYS-GMM", "SYS-GMM one-step", "SYS-GMM controles endógenos", "SYS-GMM ESG defasagens 1–3"], "Variável dependente: ln PIB per capita no fim do período")
rho = {k: tabs[k].loc["L1.lny", "coefficient"] for k in ["POLS", "FE", "DIF-GMM", "SYS-GMM"]}
put(ws, r, 1, "Teste de limites para ρ (Bond, Hoeffler e Temple, 2001): FE ≤ ρ ≤ POLS", font=fbb); r += 1
header(ws, r, ["Estimador", "ρ", "Velocidade de convergência λ = −ln(ρ)/5", "Dentro dos limites?"]); r += 1
for k, v in rho.items():
    put(ws, r, 1, infos[k]["model"]); put(ws, r, 2, v, "0.000"); put(ws, r, 3, -np.log(v) / 5, "0.0%")
    if k in ("DIF-GMM", "SYS-GMM"):
        ok = rho["FE"] <= v <= rho["POLS"]; c = put(ws, r, 4, "sim" if ok else "não"); c.fill = SIG if ok else WARN
    r += 1

ws = wb.create_sheet("GMM_instrumentos")
put(ws, 1, 1, "SYS-GMM: conjuntos alternativos de instrumentos (Roodman, 2009) — nenhum passa em Hansen e AR(2) ao mesmo tempo", font=ft)
cols = ["spec", "instr", "Hansen p", "AR1 p", "AR2 p", "rho", "nihdi", "p nihdi", "GE", "p GE", "co2int", "p co2", "lsk", "p lsk"]
heads = ["Especificação (y = ln PIB per capita; ESG; X = controles)", "Instrumentos", "Hansen p", "AR(1) p", "AR(2) p", "ρ",
         "IDH N-R", "p", "GE", "p", "ln CO₂/PIB", "p", "ln s_k", "p"]
header(ws, 3, heads, [44, 12, 10, 9, 9, 8, 10, 8, 10, 8, 11, 8, 10, 8], 30)
for i, row in enumerate(INS[cols].itertuples(index=False), 4):
    for j, v in enumerate(row, 1):
        c = put(ws, i, j, v, "0.000" if j > 2 else None)
        if j == 3 and v < 0.10: c.fill = WARN
        if j == 5 and v < 0.10: c.fill = WARN
note(ws, 4 + len(INS) + 1, "Coeficientes em p.p. de crescimento médio anual (×20). Laranja: Hansen ou AR(2) com p < 0,10. A variante F passa no Hansen a 5%, mas tem AR(2) p = 0,012 e ρ > 1.", 14)

# ------------------------------------------------------------------ Assimetrias
ws = wb.create_sheet("Assimetrias")
put(ws, 1, 1, "Assimetrias: OCDE em 2000, classificação de renda do Banco Mundial (FY1999) e moderação pela GE inicial", font=ft)
r = reg_table(ws, 3, ["SYS-GMM × OCDE_2000", "SYS-GMM × renda alta (FY1999)", "SYS-GMM × renda baixa ou média-baixa (FY1999)", "SYS-GMM × GE inicial"], "SYS-GMM com interações (robustez)")
put(ws, r, 1, "Efeito em cada grupo, com Var(β+γ) = Var β + Var γ + 2 Cov(β,γ) — escala original do modelo (painel: nível; Barro: p.p.)", font=fbb); r += 1
header(ws, r, ["Modelo", "Variável", "Grupo 0 (β)", "ep", "p", "Grupo 1 (β+γ)", "ep", "p", "Diferença γ", "p de γ"], [44, 22, 12, 9, 9, 13, 9, 9, 12, 9]); r += 1
for m in R["marg"]:
    vals = [m["modelo"], LABEL.get(m["variável"], m["variável"]), m["grupo 0 (β)"], m["ep β"], m["p β"], m["grupo 1 (β+γ)"], m["ep β+γ"], m["p β+γ"], m["γ"], m["p γ"]]
    for j, v in enumerate(vals, 1):
        c = put(ws, r, j, v, "0.000" if j > 2 else None)
        if j == 10 and v < 0.10: c.fill = SIG
    r += 1
note(ws, r + 1, "Grupo 1 = membro da OCDE em 2000 / renda alta / renda baixa ou média-baixa, conforme o modelo. Nenhuma diferença γ é significativa a 10%. A interação da intensidade de carbono com a GE inicial é negativa (p = 0,02), mas o modelo rejeita o Hansen (p = 0,03).", 10)

# ------------------------------------------------------------------ Canal
ws = wb.create_sheet("Canal_investimento")
put(ws, 1, 1, "Canal do investimento: o ESG inicial prevê a taxa de investimento?", font=ft)
reg_table(ws, 3, ["Canal: investimento (Barro)", "Canal: investimento (POLS 5 anos)", "Canal: investimento (FE 5 anos)"], "Variável dependente: ln da taxa de investimento (s_k)", scale_panel=False)

# ------------------------------------------------------------------ Robustez de proxies (GMM)
ws = wb.create_sheet("Robustez_GMM")
put(ws, 1, 1, "Robustez do SYS-GMM: uma proxy trocada por vez, amostras alternativas", font=ft)
rob = [k for k in tabs if k.startswith("Robustez")]
r = reg_table(ws, 3, ["SYS-GMM"] + rob[:6], "Proxies ambientais e de governança")
reg_table(ws, r, ["SYS-GMM"] + rob[6:] + ["Amostra original (29 países)"], "Proxies sociais e amostras")

# ------------------------------------------------------------------ Curva de especificação
ws = wb.create_sheet("Curva_especificação")
put(ws, 1, 1, "Curva de especificação — 4 proxies ambientais × 3 sociais × 4 de governança × 4 estimadores × 2 amostras = 384 por pilar", font=ft)
s = C.groupby(["pilar", "estimador"]).agg(n=("p", "size"), pos=("z", lambda z: int((z > 1.96).sum())), neg=("z", lambda z: int((z < -1.96).sum())),
                                          med=("efeito_1dp", "median")).reset_index()
header(ws, 3, ["Pilar", "Estimador", "Especificações", "Positivas e significativas (5%)", "Negativas e significativas (5%)", "Mediana do efeito (p.p. a.a. por +1 dp)"], [14, 22, 14, 18, 18, 20], 45)
for i, row in enumerate(s.itertuples(index=False), 4):
    for j, v in enumerate(row, 1):
        c = put(ws, i, j, v, "0.000" if j == 6 else None)
        if j in (4, 5) and v > 0: c.fill = SIG
r = 4 + len(s) + 1
p2 = C.groupby(["pilar", "proxy"]).agg(n=("p", "size"), pos=("z", lambda z: int((z > 1.96).sum())), neg=("z", lambda z: int((z < -1.96).sum())), med=("efeito_1dp", "median")).reset_index()
header(ws, r, ["Pilar", "Proxy", "Especificações", "Positivas e significativas", "Negativas e significativas", "Mediana do efeito"]); r += 1
for row in p2.itertuples(index=False):
    for j, v in enumerate(row, 1):
        c = put(ws, r, j, LABEL.get(v, v) if j == 2 else v, "0.000" if j == 6 else None)
        if j in (4, 5) and v > 0: c.fill = SIG
    r += 1
note(ws, r + 1, "Estimadores: Barro (OLS, HC3), Barro com dummies de região, FE two-way em cinco anos (cluster) e SYS-GMM em cinco anos. Amostras: todos os países e sem países com menos de 1 milhão de habitantes em 2000. Efeitos padronizados por um desvio-padrão entre países da proxy no ano inicial.", 6, 42)
img = XLImage("/home/claude/out/curva_especificacao_v4.png"); img.width, img.height = 1000, 820
ws.add_image(img, "H3")

# ------------------------------------------------------------------ Magnitudes
ws = wb.create_sheet("Magnitudes_IC")
put(ws, 1, 1, "O que os intervalos de confiança descartam — efeitos em p.p. de crescimento médio anual", font=ft)
ci = R["ci"].copy()
header(ws, 3, ["Modelo", "Variação no regressor", "Efeito estimado", "IC 95% inferior", "IC 95% superior", "p"], [30, 40, 14, 14, 14, 9])
for i, row in enumerate(ci.itertuples(index=False), 4):
    for j, v in enumerate(row, 1):
        c = put(ws, i, j, v, "0.00" if j in (3, 4, 5) else "0.000" if j == 6 else None)
        if j == 6 and v < 0.05: c.fill = SIG
note(ws, 4 + len(ci) + 1, "Leitura: na regressão de Barro, +1 desvio-padrão de GE (0,98 ponto) tem IC de −0,42 a +0,43 p.p. ao ano. Efeitos da governança maiores que cerca de 0,4 p.p. ao ano ficam descartados. Isso torna a ausência de associação informativa, e não só 'não significativa'.", 6, 42)

# ------------------------------------------------------------------ Diagnósticos
ws = wb.create_sheet("Diagnósticos")
put(ws, 1, 1, "Diagnósticos do painel de cinco anos (127 países)", font=ft)
header(ws, 3, ["Teste CD de Pesaran", "CD", "p-valor", "|ρ| médio", "Pares"], [32, 12, 10, 12, 10])
r = 4
for k, v in R["diag"].items():
    for j, x in enumerate([k.replace("CD ", "")] + list(v), 1): put(ws, r, j, x, "0.000" if j in (2, 3, 4) else None)
    r += 1
r += 1; header(ws, r, ["Variável", "VIF", "Parcela within da variância"]); r += 1
for k in R["vif"]:
    put(ws, r, 1, LABEL.get(k.replace("ln_y0", "L1.lny"), k)); put(ws, r, 2, R["vif"][k], "0.00"); put(ws, r, 3, R["within"].get(k), "0.0%")
    if R["within"].get(k, 1) < 0.10: ws.cell(row=r, column=3).fill = WARN
    r += 1
note(ws, r + 1, "Os resíduos do FE two-way não mostram dependência cross-section (p = 0,85). A colinearidade caiu em relação à amostra de 29 países (VIF máximo 7,4). A variação dentro dos países segue mínima para as proxies ESG (2–7%).", 5)

# ------------------------------------------------------------------ Comparação 29 × 127
ws = wb.create_sheet("Comparação_29x127")
put(ws, 1, 1, "Mesmo modelo SYS-GMM central: 29 países (rodada anterior) × 127 países", font=ft)
header(ws, 3, ["Variável", "29 países: coef. (p)", "127 países: coef. (p)"], [44, 22, 22])
a, b = R0["tabs"]["SYS-GMM"].set_index("variable"), tabs["SYS-GMM"]
r = 4
for v in ["L1.lny", "nihdi_0", "GE_0", "ln_co2_int_0", "lsk", "lngd", "lopen", "linf"]:
    k = 1 if v == "L1.lny" else 20
    put(ws, r, 1, LABEL.get(v, v))
    put(ws, r, 2, f"{a.loc[v,'coefficient']*k:.3f} ({a.loc[v,'p_value']:.3f})", al=CEN)
    put(ws, r, 3, f"{b.loc[v,'coefficient']*k:.3f} ({b.loc[v,'p_value']:.3f})", al=CEN); r += 1
for lab, i0, i1 in [("Hansen p", R0["infos"]["SYS-GMM"]["hansen_p"], infos["SYS-GMM"]["hansen_p"]), ("AR(2) p", R0["infos"]["SYS-GMM"]["ar2_p"], infos["SYS-GMM"]["ar2_p"])]:
    put(ws, r, 1, lab); put(ws, r, 2, float(i0), "0.000"); put(ws, r, 3, float(i1), "0.000"); r += 1
note(ws, r + 1, "Coeficientes em p.p. de crescimento médio anual (×20), ρ sem conversão. Com 127 países os erros-padrão caem pela metade, e o Hansen passa a rejeitar os instrumentos.", 3)

wb.save("/home/claude/out/Resultados_v4_127paises.xlsx")
print("ok", tabs["Barro + regiões"].round(3).to_string())
