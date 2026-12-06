# =============================================================================
# 13 — Teste de cointegração de Westerlund (2007): estatísticas Gt e Pt
# Painel anual 2000–2019, 127 países (balanceado)
# Variáveis: ln PIB per capita (y) e, como regressores, IDH Não-Renda, GE,
#            ln intensidade de carbono e ln taxa de investimento.
#
# Modelo de correção de erros estimado país a país (1 defasagem):
#   Δy_it = d_i + α_i·y_i,t−1 + λ_i'x_i,t−1 + a_i·Δy_i,t−1 + Σ_{j=0..1} γ_ij'Δx_i,t−j + e_it
#   H0: α_i = 0 para todo i (ausência de cointegração)
#   Gt = média das estatísticas t de α_i (por país)
#   Pt = estatística t do α agrupado (Westerlund, 2007, eq. 8)
#
# Dependência cross-section: as séries têm a média cross-section de cada ano removida.
# Valores críticos: simulados para o mesmo N, T e número de regressores, sob H0 (passeios
# aleatórios independentes), com a mesma remoção de médias — em vez das tabelas assintóticas,
# que pressupõem T grande. Rejeita-se H0 quando a estatística é MENOR (mais negativa) que o
# valor crítico; p-valor = fração das simulações com estatística ≤ à observada.
#
# Observação: com T = 20 e 4 regressores, cada regressão por país tem 15 parâmetros para
# 18 observações. A simulação usa exatamente o mesmo desenho, então o tamanho do teste
# está correto, mas o poder é baixo — dizer isso no texto.
#
# Resultado de referência (Python): Gt = −1,370 (p = 0,99); Pt = −16,831 (p = 0,93).
# Os p-valores do R podem diferir na 2ª casa porque a simulação usa outro gerador aleatório.
# =============================================================================
source("01_carregar_dados.R")
REPLICAS <- 1000          # aumente para 2000 ou 5000 se quiser p-valores mais estáveis (mais lento)
set.seed(20261122)

VARS <- c("ln_y", "nihdi", "GE", "ln_co2_int", "lsk")
a <- anual %>% filter(Year >= 2000, Year <= 2019) %>% mutate(lsk = log(sk)) %>%
  select(Code, Year, all_of(VARS)) %>% arrange(Code, Year)
completos <- a %>% group_by(Code) %>% summarise(ok = all(complete.cases(across(all_of(VARS)))) && n() == 20) %>% filter(ok)
a <- a %>% filter(Code %in% completos$Code)
matriz <- function(v) { w <- tidyr::pivot_wider(a[, c("Year", "Code", v)], names_from = Code, values_from = all_of(v)); as.matrix(w[order(w$Year), -1]) }
M <- lapply(VARS, matriz); names(M) <- VARS
TT <- nrow(M$ln_y); N <- ncol(M$ln_y)
cat("Painel:", N, "países ×", TT, "anos\n")

remove_media <- function(m) m - rowMeans(m)

westerlund <- function(y, xs, p = 1) {
  Tn <- nrow(y); Nn <- ncol(y)
  dy <- diff(y); dx <- lapply(xs, diff)
  ts <- numeric(Nn); num <- 0; den <- 0
  linhas <- (p + 2):Tn                                   # períodos usados (índice de y)
  for (i in 1:Nn) {
    Y <- y[linhas, i] - y[linhas - 1, i]
    Z <- cbind(1, y[linhas - 1, i], sapply(xs, function(x) x[linhas - 1, i]))
    for (j in 1:p) Z <- cbind(Z, dy[linhas - 1 - j, i])
    for (d in dx) for (j in 0:p) Z <- cbind(Z, d[linhas - 1 - j, i])
    q <- qr(Z); b <- qr.coef(q, Y); e <- Y - Z %*% b
    s2 <- sum(e^2) / (length(Y) - ncol(Z))
    V <- s2 * chol2inv(qr.R(q))
    ts[i] <- b[2] / sqrt(V[2, 2])
    Mo <- qr(Z[, -2, drop = FALSE])
    yt <- qr.resid(Mo, Z[, 2]); Yt <- qr.resid(Mo, Y)
    num <- num + sum(yt * Yt) / s2; den <- den + sum(yt^2) / s2
  }
  c(Gt = mean(ts), Pt = (num / den) / sqrt(1 / den))
}

X <- c("nihdi", "GE", "ln_co2_int", "lsk")
obs <- westerlund(remove_media(M$ln_y), lapply(M[X], remove_media))
cat("\nEstatísticas observadas:\n"); print(round(obs, 3))

cat("\nSimulando valores críticos (", REPLICAS, " réplicas)...\n", sep = "")
rw <- function() remove_media(apply(matrix(rnorm(TT * N), TT, N), 2, cumsum))
sim <- t(replicate(REPLICAS, westerlund(rw(), lapply(X, function(k) rw()))))

res <- data.frame(estatistica = c("Gt (por país)", "Pt (agrupada)"), valor = obs,
                  p_valor = c(mean(sim[, "Gt"] <= obs["Gt"]), mean(sim[, "Pt"] <= obs["Pt"])),
                  vc_1pct = apply(sim, 2, quantile, 0.01), vc_5pct = apply(sim, 2, quantile, 0.05),
                  vc_10pct = apply(sim, 2, quantile, 0.10), row.names = NULL)
cat("\nTeste de Westerlund (2007) — H0: ausência de cointegração\n"); print(res, digits = 3)
cat(ifelse(all(res$p_valor > 0.10), "\nNão se rejeita H0: não há evidência de cointegração.\n",
           "\nRejeita-se H0 em pelo menos uma estatística: há evidência de cointegração.\n"))
salvar(res, "13_westerlund.csv")
