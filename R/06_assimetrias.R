# =============================================================================
# 06 — Assimetrias: ESG × OCDE em 2000, × classificação de renda do Banco Mundial (FY1999)
#      e moderação contínua pela GE inicial (SYS-GMM; para a regressão de Barro ver script 03)
# Efeito em cada grupo: β (grupo 0) e β + γ (grupo 1), com Var(β+γ) = Var β + Var γ + 2 Cov(β,γ)
# =============================================================================
source("01_carregar_dados.R"); source("funcao_gmm.R")
d <- as.data.frame(p5_bruto %>% filter(t >= 2)) %>%
  mutate(alta_fy99 = ifelse(is.na(income_fy99), NA, as.numeric(income_fy99 == "Alta")),
         baixa_fy99 = ifelse(is.na(income_fy99), NA, as.numeric(grepl("baixa", income_fy99, ignore.case = TRUE))))

interagir <- function(grupo, rotulo) {
  dd <- d[!is.na(d[[grupo]]), ]
  for (v in ESG) dd[[paste0(v, "_x")]] <- dd[[v]] * dd[[grupo]]
  INT <- paste0(ESG, "_x")
  r <- rodar_gmm(lag_esg = "1:1", esg = c(ESG, INT), dados = pdata.frame(dd, index = c("Code", "t")), rotulo = rotulo)
  V <- vcovHC(r$modelo); b <- coef(r$modelo)
  marg <- bind_rows(lapply(ESG, function(v) efeito_somado(b, V, v, paste0(v, "_x")))) %>% mutate(modelo = rotulo, .before = 1)
  cat("\n==========", rotulo, "\n"); print(r$coefs[!grepl("^[0-9]|Intercept", rownames(r$coefs)), ]); print(r$info); print(marg)
  list(tab = tabela(r$coefs, rotulo, escala = 20), info = r$info, marg = marg)
}
a <- interagir("OCDE_2000", "SYS-GMM × OCDE_2000")
b <- interagir("alta_fy99", "SYS-GMM × renda alta (FY1999)")
c <- interagir("baixa_fy99", "SYS-GMM × renda baixa ou média-baixa (FY1999)")

# Moderação pela GE inicial
dd <- d %>% mutate(nihdi_x_ge = nihdi_0 * GE_0, co2int_x_ge = ln_co2_int_0 * GE_0)
r <- rodar_gmm(lag_esg = "1:1", esg = c(ESG, "nihdi_x_ge", "co2int_x_ge"), dados = pdata.frame(dd, index = c("Code", "t")),
               rotulo = "SYS-GMM × GE inicial")
cat("\n========== SYS-GMM × GE inicial\n"); print(r$coefs[1:10, ]); print(r$info)

salvar(bind_rows(a$tab, b$tab, c$tab, tabela(r$coefs, "SYS-GMM × GE inicial", escala = 20)), "06a_assimetrias_coeficientes.csv")
salvar(bind_rows(a$marg, b$marg, c$marg), "06b_efeitos_por_grupo.csv")
salvar(bind_rows(a$info, b$info, c$info, r$info), "06c_assimetrias_diagnosticos.csv")
