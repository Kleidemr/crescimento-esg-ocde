# =============================================================================
# 09 — Curva de especificação
# 4 proxies ambientais × 3 sociais × 4 de governança × estimadores × 2 amostras.
# Efeitos padronizados: p.p. de crescimento médio anual por +1 desvio-padrão da proxy
# (desvio-padrão entre países no ano inicial, calculado na cross-section).
# RODAR_GMM = TRUE inclui o SYS-GMM (mais lento: ~100 estimações).
# =============================================================================
source("01_carregar_dados.R"); source("funcao_gmm.R")
RODAR_GMM <- TRUE
ENV <- c("ln_co2_int_0", "ln_co2pc_0", "lpm25_0", "ren_fec_0")
SOC <- c("nihdi_0", "mys_0", "le_0")
GOV <- c("GE_0", "WGI_pc1_0", "RL_0", "CC_0")
DP <- sapply(c(ENV, SOC, GOV), function(v) sd(cs[[v]], na.rm = TRUE))
pequenos <- unique(cs$Code[cs$pop2000 < 1e6])
cs$regiao <- relevel(factor(cs$regiao), ref = "DEV")

linhas <- list()
reg <- function(est, amostra, X, b, se, extra = NA) {
  pil <- c("Social", "Governança", "Ambiental")
  data.frame(pilar = pil, proxy = X, estimador = est, amostra = amostra, efeito_1dp = b[X] * DP[X], ep_1dp = se[X] * DP[X],
             z = b[X] / se[X], hansen_p = extra, row.names = NULL)
}
combos <- expand.grid(env = ENV, soc = SOC, gov = GOV, stringsAsFactors = FALSE)
for (i in seq_len(nrow(combos))) {
  X <- c(combos$soc[i], combos$gov[i], combos$env[i])
  for (amostra in c("todos", "sem pequenos")) {
    csx <- if (amostra == "todos") cs else cs[!(cs$Code %in% pequenos), ]
    p5x <- if (amostra == "todos") p5 else p5[!(p5$Code %in% pequenos), ]
    fb <- as.formula(paste("g ~ ln_y0 +", paste(c(X, CTRL), collapse = " + ")))
    m <- lm(fb, data = csx); V <- vcovHC(m, type = "HC3")
    linhas[[length(linhas) + 1]] <- reg("Barro (OLS)", amostra, X, coef(m), sqrt(diag(V)))
    m <- lm(update(fb, . ~ . + regiao), data = csx); V <- vcovHC(m, type = "HC3")
    linhas[[length(linhas) + 1]] <- reg("Barro + regiões", amostra, X, coef(m), sqrt(diag(V)))
    fe <- plm(as.formula(paste("lny ~ ln_y0 +", paste(c(X, CTRL), collapse = " + "))),
              data = pdata.frame(as.data.frame(p5x), index = c("Code", "t")), model = "within", effect = "twoways")
    V <- vcovHC(fe, method = "arellano", type = "HC1", cluster = "group")
    linhas[[length(linhas) + 1]] <- reg("FE two-way 5 anos", amostra, X, 20 * coef(fe), 20 * sqrt(diag(V)))
    if (RODAR_GMM) {
      dg <- if (amostra == "todos") p5_gmm else p5_gmm[!(p5_gmm$Code %in% pequenos), ]
      r <- tryCatch(rodar_gmm(esg = X, dados = dg), error = function(e) NULL)
      if (!is.null(r)) linhas[[length(linhas) + 1]] <- reg("SYS-GMM 5 anos", amostra, X, 20 * r$coefs[, 1], 20 * r$coefs[, 2], r$info$hansen_p)
    }
  }
  if (i %% 8 == 0) cat("combinações estimadas:", i, "de", nrow(combos), "\n")
}
curva <- bind_rows(linhas) %>% mutate(p = 2 * pnorm(-abs(z)))
salvar(curva, "09a_curva_especificacao.csv")
resumo <- curva %>% group_by(pilar, estimador) %>%
  summarise(especificacoes = n(), positivas_sig = sum(z > 1.96), negativas_sig = sum(z < -1.96),
            mediana_efeito = median(efeito_1dp), .groups = "drop")
print(resumo, n = 20); salvar(resumo, "09b_curva_resumo.csv")
print(curva %>% group_by(pilar, proxy) %>% summarise(n = n(), pos = sum(z > 1.96), neg = sum(z < -1.96), .groups = "drop"))

# Gráfico
g <- curva %>% group_by(pilar) %>% arrange(efeito_1dp, .by_group = TRUE) %>% mutate(ordem = row_number(),
       sig = ifelse(p < 0.05, "significativo (p < 0,05)", "não significativo")) %>% ungroup() %>%
  mutate(pilar = factor(pilar, levels = c("Social", "Governança", "Ambiental")))
grafico <- ggplot(g, aes(ordem, efeito_1dp)) +
  geom_linerange(aes(ymin = efeito_1dp - 1.96 * ep_1dp, ymax = efeito_1dp + 1.96 * ep_1dp), colour = "#e7e6e2") +
  geom_hline(yintercept = 0, colour = "#52514e", linewidth = 0.4) +
  geom_point(aes(colour = sig), size = 0.9) +
  scale_colour_manual(values = c("significativo (p < 0,05)" = "#2a78d6", "não significativo" = "#b9b8b1"), name = NULL) +
  facet_wrap(~pilar, ncol = 1, scales = "free_x") + coord_cartesian(ylim = c(-4, 4)) +
  labs(x = "Especificações ordenadas pelo efeito estimado (barras = IC de 95%)", y = "p.p. a.a. por +1 desvio-padrão",
       title = "Curva de especificação — efeito de +1 dp de cada proxy no crescimento médio anual") +
  theme_minimal(base_size = 10) + theme(legend.position = "top", axis.text.x = element_blank(), panel.grid.major.x = element_blank())
ggsave(file.path(RES, "09c_curva_especificacao.png"), grafico, width = 10, height = 8, dpi = 200, bg = "white")
cat("  -> resultados/09c_curva_especificacao.png\n")
