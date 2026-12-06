# =============================================================================
# 04 — Painel de cinco anos: POLS e efeito fixo two-way (forma dinâmica em nível)
#   ln y(fim do período) = ρ·ln y(início) + θ'X + μ_i + γ_t + ε
# Coeficientes também convertidos para p.p. de crescimento médio anual (×20 = 100/5), exceto ρ.
# Erros-padrão agrupados por país.
# =============================================================================
source("01_carregar_dados.R")
f <- as.formula(paste("lny ~ ln_y0 +", paste(c(ESG, CTRL), collapse = " + ")))

# POLS com dummies de período, erro-padrão cluster por país
pols <- lm(update(f, . ~ . + factor(t)), data = p5)
ct_pols <- coeftest(pols, vcov = vcovCL(pols, cluster = ~Code, type = "HC1"))
# FE two-way (efeitos de país e de período)
fe <- plm(f, data = p5_pd, model = "within", effect = "twoways")
ct_fe <- coeftest(fe, vcov = vcovHC(fe, method = "arellano", type = "HC1", cluster = "group"))

cat("\n========== POLS (cluster por país)\n"); print(ct_pols[!grepl("factor|Intercept", rownames(ct_pols)), ])
cat("\n========== FE two-way (cluster por país)  R² within =", round(summary(fe)$r.squared["rsq"], 3), "\n"); print(ct_fe)

tab <- bind_rows(tabela(ct_pols, "POLS", escala = 20), tabela(ct_fe, "FE two-way", escala = 20))
print(tab[, c("modelo", "rotulo", "texto")])
salvar(tab, "04_pols_fe.csv")

# Limites de Bond, Hoeffler e Temple (2001): o ρ do GMM confiável fica entre FE (para baixo) e POLS (para cima)
rho <- c(POLS = coef(pols)["ln_y0"], FE = coef(fe)["ln_y0"])
cat("\nρ POLS =", round(rho[1], 3), " | ρ FE =", round(rho[2], 3), " → intervalo de referência para o GMM (script 05)\n")
saveRDS(rho, file.path(RES, "rho_limites.rds"))
