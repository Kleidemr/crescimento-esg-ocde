# =============================================================================
# 02 — Etapa 2: diagnósticos do painel de cinco anos
#   (a) estatísticas descritivas por grupo
#   (b) dependência cross-section: teste CD de Pesaran nas variáveis e nos resíduos do FE two-way
#   (c) colinearidade: VIF
#   (d) parcela da variância dentro dos países (within)
#   (e) matriz de correlação
# Observação: com T = 4 períodos, CIPS, Westerlund e Pesaran-Yamagata não se aplicam
# (exigem T grande). Para o painel anual, ver o script 11.
# =============================================================================
source("01_carregar_dados.R")
vars <- c("g", "ln_y0", ESG, CTRL)

# (a) Descritivas por grupo (OCDE em 2000)
desc <- p5 %>% mutate(grupo = ifelse(OCDE_2000 == 1, "OCDE", "Não-OCDE")) %>%
  pivot_longer(all_of(vars), names_to = "variavel") %>% group_by(variavel, grupo) %>%
  summarise(N = sum(!is.na(value)), media = mean(value, na.rm = TRUE), dp = sd(value, na.rm = TRUE),
            min = min(value, na.rm = TRUE), max = max(value, na.rm = TRUE), .groups = "drop")
print(desc, n = 50); salvar(desc, "02a_descritivas.csv")

# (b) Dependência cross-section
fe0 <- plm(as.formula(paste("lny ~ ln_y0 +", paste(c(ESG, CTRL), collapse = " + "))),
           data = p5_pd, model = "within", effect = "twoways")
res <- data.frame(Code = index(fe0)$Code, t = index(fe0)$t, e = as.numeric(residuals(fe0)))
cd <- bind_rows(lapply(vars, function(v) cd_pesaran(as.data.frame(p5), v)),
                cd_pesaran(res, "e") %>% mutate(variavel = "resíduos do FE two-way"))
print(cd); salvar(cd, "02b_teste_CD_pesaran.csv")
# Conferência com a implementação do plm (resíduos):
print(pcdtest(fe0, test = "cd"))

# (c) VIF (regressão agrupada com os regressores do modelo central)
ols <- lm(as.formula(paste("g ~ ln_y0 +", paste(c(ESG, CTRL), collapse = " + "))), data = p5)
vif_tab <- data.frame(variavel = names(vif(ols)), VIF = as.numeric(vif(ols)))
print(vif_tab); salvar(vif_tab, "02c_VIF.csv")

# (d) Parcela within da variância
within_tab <- bind_rows(lapply(c("ln_y0", ESG, CTRL, "g"), function(v) {
  x <- p5[[v]]; m <- ave(x, p5$Code, FUN = function(z) mean(z, na.rm = TRUE))
  data.frame(variavel = v, parcela_within = mean((x - m)^2, na.rm = TRUE) / mean((x - mean(x, na.rm = TRUE))^2, na.rm = TRUE))
}))
print(within_tab); salvar(within_tab, "02d_variancia_within.csv")

# (e) Correlações
corr <- round(cor(p5[, vars], use = "pairwise.complete.obs"), 3)
print(corr); salvar(as.data.frame(corr) %>% mutate(variavel = rownames(corr), .before = 1), "02e_correlacoes.csv")
