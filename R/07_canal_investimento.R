# =============================================================================
# 07 — Canal do investimento: o ESG inicial prevê a taxa de investimento?
#   (1) cross-section: ln s_k médio 2000–2019 contra valores iniciais (HC3)
#   (2) painel de cinco anos, POLS com dummies de período (cluster por país)
#   (3) painel de cinco anos, FE two-way (cluster por país)
# Coeficientes = elasticidades (ln s_k contra ln das proxies) ou semielasticidades.
# =============================================================================
source("01_carregar_dados.R")
f <- as.formula(paste("lsk ~ ln_y0 +", paste(c(ESG, "lngd", "lopen", "linf"), collapse = " + ")))
m1 <- lm(f, data = cs)
m2 <- lm(update(f, . ~ . + factor(t)), data = p5)
m3 <- plm(f, data = p5_pd, model = "within", effect = "twoways")
c1 <- coeftest(m1, vcov = vcovHC(m1, type = "HC3"))
c2 <- coeftest(m2, vcov = vcovCL(m2, cluster = ~Code, type = "HC1"))
c3 <- coeftest(m3, vcov = vcovHC(m3, method = "arellano", type = "HC1", cluster = "group"))
cat("\n========== (1) Cross-section\n"); print(c1)
cat("\n========== (2) POLS 5 anos\n"); print(c2[!grepl("factor", rownames(c2)), ])
cat("\n========== (3) FE two-way 5 anos\n"); print(c3)
salvar(bind_rows(tabela(c1, "Cross-section (HC3)"), tabela(c2, "POLS 5 anos"), tabela(c3, "FE two-way 5 anos")), "07_canal_investimento.csv")
