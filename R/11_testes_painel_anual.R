# =============================================================================
# 11 — Testes complementares no painel ANUAL (2000–2019, 127 países, balanceado)
#   (a) CIPS de Pesaran (2007): raiz unitária com dependência cross-section (nível e diferença)
#   (b) Teste CD de Pesaran nos resíduos do FE two-way anual
#   (c) FE two-way anual com regressores ESG defasados (t−1): Driscoll-Kraay e cluster
#   (d) CCEP e CCEMG de Pesaran (2006) — opção (a) do parecer de 06/11
# O teste de cointegração de Westerlund (2007) não está disponível no plm; ver LEIA-ME.
# =============================================================================
source("01_carregar_dados.R")
a <- anual %>% filter(Year >= 2000, Year <= 2019) %>%
  mutate(lsk = log(sk), lopen = log(open), linf = 100 * log(1 + INF_defl / 100))
a_pd <- pdata.frame(as.data.frame(a), index = c("Code", "Year"))

# (a) CIPS — valores críticos tabulados de Pesaran (2007), 1 defasagem
cips <- bind_rows(lapply(c("ln_y", "nihdi", "GE", "ln_co2_int", "lsk"), function(v) {
  x <- a_pd[[v]]
  f <- function(z, tp) tryCatch(cipstest(z, lags = 1, type = tp), error = function(e) NULL)
  n1 <- f(x, "drift"); n2 <- f(x, "trend"); d1 <- f(diff(x), "drift")
  data.frame(variavel = v,
             cips_nivel_intercepto = if (!is.null(n1)) unname(n1$statistic) else NA, p_nivel_intercepto = if (!is.null(n1)) n1$p.value else NA,
             cips_nivel_tendencia = if (!is.null(n2)) unname(n2$statistic) else NA, p_nivel_tendencia = if (!is.null(n2)) n2$p.value else NA,
             cips_diferenca = if (!is.null(d1)) unname(d1$statistic) else NA, p_diferenca = if (!is.null(d1)) d1$p.value else NA)
}))
cat("\n(a) CIPS — p-valores tabulados (≥ 0,10 indica que não se rejeita a raiz unitária)\n"); print(cips)
salvar(cips, "11a_cips.csv")

# (c) FE anual com defasagens
fa <- dlny ~ ln_y_l1 + nihdi_l1 + GE_l1 + ln_co2_int_l1 + lsk + ln_ngd + lopen + linf
fe_a <- plm(fa, data = a_pd, model = "within", effect = "twoways")
cat("\n(b) CD de Pesaran nos resíduos do FE anual:\n"); print(pcdtest(fe_a, test = "cd"))
dk2 <- coeftest(fe_a, vcov = vcovSCC(fe_a, maxlag = 2)); cl <- coeftest(fe_a, vcov = vcovHC(fe_a, method = "arellano", type = "HC1", cluster = "group"))
cat("\n(c) FE anual — Driscoll-Kraay (2 defasagens)\n"); print(dk2); cat("\n(c) FE anual — cluster por país\n"); print(cl)

# (d) CCE — médias cross-section de y e dos regressores (especificação reduzida no MG)
fr <- dlny ~ ln_y_l1 + nihdi_l1 + GE_l1 + ln_co2_int_l1 + lsk
ccep <- pcce(fa, data = a_pd, model = "p"); ccemg <- pcce(fr, data = a_pd, model = "mg")
cat("\n(d) CCEP\n"); print(summary(ccep)$CoefTable); cat("\n(d) CCEMG (reduzido)\n"); print(summary(ccemg)$CoefTable)
salvar(bind_rows(tabela(dk2, "FE anual (Driscoll-Kraay)"), tabela(cl, "FE anual (cluster)"),
                 tabela(summary(ccep)$CoefTable, "CCEP"), tabela(summary(ccemg)$CoefTable, "CCEMG reduzido")), "11b_painel_anual.csv")
