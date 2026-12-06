# =============================================================================
# 10 — O que os intervalos de confiança descartam: efeitos em p.p. de crescimento médio anual
#   +0,10 no IDH Não-Renda · +1 desvio-padrão na GE · intensidade de carbono 10% menor
# =============================================================================
source("01_carregar_dados.R"); source("funcao_gmm.R")
dp_ge <- sd(cs$GE_0)
mag <- c(nihdi_0 = 0.10, GE_0 = dp_ge, ln_co2_int_0 = log(0.9))
desc <- c(nihdi_0 = "+0,10 no IDH Não-Renda", GE_0 = sprintf("+1 dp na GE (%.2f)", dp_ge), ln_co2_int_0 = "intensidade de carbono 10% menor")
fe_f <- as.formula(paste("lny ~ ln_y0 +", paste(c(ESG, CTRL), collapse = " + ")))
barro <- lm(as.formula(paste("g ~ ln_y0 +", paste(c(ESG, CTRL), collapse = " + "))), data = cs)
fe <- plm(fe_f, data = p5_pd, model = "within", effect = "twoways")
gmm <- rodar_gmm(rotulo = "SYS-GMM (central)")
fontes <- list("Barro 2000–2019 (HC3)" = list(b = coef(barro), se = sqrt(diag(vcovHC(barro, type = "HC3"))), k = 1),
               "FE two-way 5 anos" = list(b = coef(fe), se = sqrt(diag(vcovHC(fe, method = "arellano", type = "HC1", cluster = "group"))), k = 20),
               "SYS-GMM 5 anos" = list(b = gmm$coefs[, 1], se = gmm$coefs[, 2], k = 20))
ic <- bind_rows(lapply(names(fontes), function(m) bind_rows(lapply(ESG, function(v) {
  e <- fontes[[m]]$b[v] * fontes[[m]]$k * mag[v]; s <- fontes[[m]]$se[v] * fontes[[m]]$k * abs(mag[v])
  data.frame(modelo = m, variacao = desc[v], efeito_pp = e, ic95_inf = e - 1.96 * s, ic95_sup = e + 1.96 * s,
             p = 2 * pnorm(-abs(e / s)), row.names = NULL)
}))))
print(ic); salvar(ic, "10_magnitudes_IC.csv")
