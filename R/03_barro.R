# =============================================================================
# 03 — Regressão de Barro (cross-section, 127 países) — PROPOSTA DE MODELO CENTRAL
# Variável dependente: crescimento médio anual do PIB per capita 2000–2019 (pontos log ≈ % a.a.)
# Regressores: ln y em 1999 (convergência), ESG iniciais (IDH Não-Renda 1999, GE 1998,
# ln CO2/PIB 1999) e controles médios 2000–2019. Erros-padrão robustos HC3.
#   (1) só controles   (2) com ESG   (3) com ESG e dummies de região   (4) ESG × OCDE em 2000
# =============================================================================
source("01_carregar_dados.R")
cs <- cs %>% mutate(regiao = relevel(factor(regiao), ref = "DEV"))   # base: países desenvolvidos
f_ctrl <- paste("ln_y0 +", paste(CTRL, collapse = " + "))
f_esg  <- paste(f_ctrl, "+", paste(ESG, collapse = " + "))

m1 <- lm(as.formula(paste("g ~", f_ctrl)), data = cs)
m2 <- lm(as.formula(paste("g ~", f_esg)), data = cs)
m3 <- lm(as.formula(paste("g ~", f_esg, "+ regiao")), data = cs)
m4 <- lm(as.formula(paste("g ~", f_esg, "+", paste0(ESG, ":OCDE_2000", collapse = " + "))), data = cs)

rob <- function(m) coeftest(m, vcov = vcovHC(m, type = "HC3"))
for (k in list(list(m1, "(1) Só controles"), list(m2, "(2) Com ESG"), list(m3, "(3) ESG + regiões"), list(m4, "(4) ESG × OCDE_2000"))) {
  cat("\n==========", k[[2]], "— N =", nobs(k[[1]]), " R² =", round(summary(k[[1]])$r.squared, 3), "\n")
  print(rob(k[[1]]))
}
# Teste conjunto das dummies de região (Wald robusto)
cat("\nTeste conjunto das dummies de região (HC3):\n")
print(linearHypothesis(m3, grep("^regiao", names(coef(m3)), value = TRUE), vcov. = vcovHC(m3, type = "HC3")))

tab <- bind_rows(tabela(rob(m1), "(1) Só controles"), tabela(rob(m2), "(2) Com ESG"),
                 tabela(rob(m3), "(3) ESG + regiões"), tabela(rob(m4), "(4) ESG × OCDE_2000"))
salvar(tab, "03a_barro_coeficientes.csv")
ajuste <- data.frame(modelo = c("(1)", "(2)", "(3)", "(4)"), N = sapply(list(m1, m2, m3, m4), nobs),
                     R2 = sapply(list(m1, m2, m3, m4), function(m) summary(m)$r.squared))
salvar(ajuste, "03b_barro_ajuste.csv")

# Efeito do ESG em cada grupo no modelo (4): β (não-OCDE) e β + γ (OCDE em 2000)
V4 <- vcovHC(m4, type = "HC3"); b4 <- coef(m4)
marg <- bind_rows(lapply(ESG, function(v) efeito_somado(b4, V4, v, paste0(v, ":OCDE_2000"))))
cat("\nEfeitos por grupo (modelo 4):\n"); print(marg)
salvar(marg, "03c_barro_efeitos_por_grupo.csv")

# Velocidade de convergência implícita: g = β·ln y0 (β em p.p. por ponto log) → λ ≈ −β/100
cat("\nVelocidade de convergência implícita no modelo (2): ", round(-coef(m2)["ln_y0"], 2), "% ao ano\n")

# -----------------------------------------------------------------------------
# Tabela 5.1 — médias e desvios-padrão por grupo na cross-section (base do modelo central)
# -----------------------------------------------------------------------------
vars_51 <- c("g", "ln_y0", ESG, CTRL)
desc_cs <- cs %>% mutate(grupo = ifelse(OCDE_2000 == 1, "OCDE em 2000", "Não-OCDE")) %>%
  bind_rows(cs %>% mutate(grupo = "Total")) %>%
  pivot_longer(all_of(vars_51), names_to = "variavel") %>% group_by(variavel, grupo) %>%
  summarise(N = n(), media = mean(value), dp = sd(value), .groups = "drop")
cat("\nTabela 5.1 — médias (dp) por grupo na cross-section:\n"); print(desc_cs, n = 40)
salvar(desc_cs, "03d_descritivas_cross_section.csv")
cat("Razão de renda per capita OCDE / não-OCDE em 1999:",
    round(exp(mean(cs$ln_y0[cs$OCDE_2000 == 1]) - mean(cs$ln_y0[cs$OCDE_2000 == 0])), 2), "\n")

# -----------------------------------------------------------------------------
# Teste conjunto das três proxies ESG no modelo (2) e contribuição de cada uma ao R²
# -----------------------------------------------------------------------------
V2 <- vcovHC(m2, type = "HC3")
wald_esg <- linearHypothesis(m2, ESG, vcov. = V2, test = "F")
cat("\nTeste conjunto das proxies ESG (Wald, HC3):\n"); print(wald_esg)
r2 <- function(m) summary(m)$r.squared
contrib <- bind_rows(
  data.frame(termo = "Bloco ESG (3 variáveis)", delta_R2 = r2(m2) - r2(m1),
             R2_parcial = (deviance(m1) - deviance(m2)) / deviance(m1),
             F_HC3 = wald_esg$F[2], p_HC3 = wald_esg$`Pr(>F)`[2]),
  bind_rows(lapply(ESG, function(v) {
    mr <- lm(as.formula(paste("g ~", f_ctrl, "+", paste(setdiff(ESG, v), collapse = " + "))), data = cs)
    w <- linearHypothesis(m2, v, vcov. = V2, test = "F")
    data.frame(termo = v, delta_R2 = r2(m2) - r2(mr), R2_parcial = (deviance(mr) - deviance(m2)) / deviance(mr),
               F_HC3 = w$F[2], p_HC3 = w$`Pr(>F)`[2])
  })))
m_idh <- lm(as.formula(paste("g ~", f_ctrl, "+ nihdi_0")), data = cs)
cat("\nContribuição ao R² (queda do R² ao retirar cada proxy do modelo 2):\n"); print(contrib, digits = 3)
cat("R² só com controles:", round(r2(m1), 3), "| controles + IDH Não-Renda:", round(r2(m_idh), 3),
    "| com as três proxies:", round(r2(m2), 3), "\n")
salvar(contrib, "03e_teste_bloco_esg.csv")
