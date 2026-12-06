# =============================================================================
# 01 — Carregar os dados e as funções auxiliares
# Todos os outros scripts começam chamando este arquivo.
#
# ANTES DE RODAR: defina a pasta do projeto (a que contém este arquivo e a pasta "dados").
#   No RStudio: Session > Set Working Directory > To Source File Location
#   Ou edite a linha abaixo, por exemplo: setwd("C:/Users/kleide/Documents/dissertacao_R")
# =============================================================================
# setwd("C:/caminho/para/dissertacao_R")

suppressPackageStartupMessages({
  library(plm); library(sandwich); library(lmtest); library(car)
  library(ggplot2); library(dplyr); library(readr); library(tidyr)
})
options(scipen = 4, digits = 4, width = 140)
# Pastas: os scripts ficam em R/, os dados em ../dados e os resultados em ../resultados.
# (Também funciona se os scripts estiverem na mesma pasta que "dados".)
DADOS <- if (dir.exists("dados")) "dados" else file.path("..", "dados")
RES   <- if (dir.exists("dados")) "resultados" else file.path("..", "resultados")
dir.create(RES, showWarnings = FALSE)

# -----------------------------------------------------------------------------
# Arquivos de dados (pasta "dados")
#   painel_5anos_gmm.csv     — médias de cinco anos não sobrepostas, 127 países, 2000–04 … 2015–19
#                              (t = 3 … 6), mais as linhas auxiliares t = 1 (ln y em 1994) e
#                              t = 2 (ln y em 1999), que só servem de defasagem para o GMM.
#   cross_section_barro.csv  — 127 países: crescimento médio 2000–2019 e valores iniciais
#   painel_anual_v4.csv      — painel anual 2000–2022 (testes complementares)
#   referencia_python.csv    — coeficientes estimados em Python, para conferência
# -----------------------------------------------------------------------------
p5_bruto <- read_csv(file.path(DADOS, "painel_5anos_gmm.csv"), show_col_types = FALSE)
cs       <- read_csv(file.path(DADOS, "cross_section_barro.csv"), show_col_types = FALSE)
anual    <- read_csv(file.path(DADOS, "painel_anual_v4.csv"), show_col_types = FALSE)
ref_py   <- read_csv(file.path(DADOS, "referencia_python.csv"), show_col_types = FALSE)

# Painel de estimação (somente os quatro períodos; sem as linhas auxiliares)
p5 <- p5_bruto %>% filter(t >= 3) %>% mutate(periodo = factor(periodo))
p5_pd <- pdata.frame(as.data.frame(p5), index = c("Code", "t"))

# Painel para o GMM: mantém a linha auxiliar t = 2 (ln y em 1999), que fornece a defasagem
# de ln y para o período 2000–04. A linha t = 1 (1994) é retirada no R (ver LEIA-ME).
p5_gmm <- pdata.frame(as.data.frame(p5_bruto %>% filter(t >= 2)), index = c("Code", "t"))

# Variáveis do modelo central
ESG  <- c("nihdi_0", "GE_0", "ln_co2_int_0")      # IDH Não-Renda, Gov. Effectiveness, ln intensidade de carbono
CTRL <- c("lsk", "lngd", "lopen", "linf")          # ln s_k, ln(n+g+δ), ln abertura, inflação (deflator)

ROTULOS <- c(
  "lag(lny, 1)" = "ln y inicial (ρ)", ln_y0 = "ln y inicial", nihdi_0 = "IDH Não-Renda inicial",
  GE_0 = "Gov. Effectiveness inicial", ln_co2_int_0 = "ln intensidade de carbono inicial",
  lsk = "ln taxa de investimento", lngd = "ln(n + g + δ)", lopen = "ln abertura comercial",
  linf = "inflação (deflator)", fdi = "IED (% PIB)", ln_co2pc_0 = "ln CO2 per capita inicial",
  lpm25_0 = "ln PM2.5 inicial", ren_fec_0 = "renováveis (% cons. final) inicial",
  WGI_pc1_0 = "índice WGI (PCA) inicial", RL_0 = "Rule of Law inicial", CC_0 = "Control of Corruption inicial",
  mys_0 = "anos médios de estudo iniciais", le_0 = "esperança de vida inicial", HDI_0 = "IDH (com renda) inicial")

# -----------------------------------------------------------------------------
# Funções auxiliares
# -----------------------------------------------------------------------------
estrelas <- function(p) ifelse(p < 0.01, "***", ifelse(p < 0.05, "**", ifelse(p < 0.10, "*", "")))

# Tabela de coeficientes a partir de um coeftest (ou matriz com Estimate, Std. Error, p)
tabela <- function(ct, modelo, escala = 1, manter_rho = TRUE) {
  ct <- as.matrix(ct)
  df <- data.frame(modelo = modelo, variavel = rownames(ct),
                   coef = ct[, 1], ep = ct[, 2], p = ct[, ncol(ct)], row.names = NULL)
  df <- df[!grepl("^\\(Intercept\\)|^factor\\(|^t[0-9]|^periodo|^reg_|^regiao", df$variavel), ]
  fator <- ifelse(manter_rho & df$variavel %in% c("lag(lny, 1)", "ln_y0") & escala != 1, 1, escala)
  df$coef_escala <- df$coef * fator; df$ep_escala <- df$ep * fator
  df$rotulo <- ifelse(df$variavel %in% names(ROTULOS), ROTULOS[df$variavel], df$variavel)
  df$texto <- sprintf("%.3f%s (%.3f)", df$coef_escala, estrelas(df$p), df$ep_escala)
  df
}

# Efeito somado β + γ e seu erro-padrão: Var(β+γ) = Var β + Var γ + 2 Cov(β,γ)
efeito_somado <- function(coefs, V, b, g) {
  est <- coefs[b] + coefs[g]
  ep <- sqrt(V[b, b] + V[g, g] + 2 * V[b, g])
  data.frame(variavel = b, grupo0_beta = coefs[b], p_beta = 2 * pnorm(-abs(coefs[b] / sqrt(V[b, b]))),
             grupo1_beta_mais_gama = est, ep_soma = ep, p_soma = 2 * pnorm(-abs(est / ep)),
             gama = coefs[g], p_gama = 2 * pnorm(-abs(coefs[g] / sqrt(V[g, g]))), row.names = NULL)
}

salvar <- function(df, nome) {
  write_csv(df, file.path(RES, nome))
  cat("  -> resultados/", nome, "\n", sep = "")
}

# Teste CD de Pesaran (2004) para uma variável do painel (aceita painel desbalanceado)
cd_pesaran <- function(dados, var, id = "Code", tempo = "t") {
  w <- tidyr::pivot_wider(dados[, c(id, tempo, var)], names_from = all_of(id), values_from = all_of(var))
  m <- as.matrix(w[, -1]); N <- ncol(m); s <- 0; rabs <- c()
  for (i in 1:(N - 1)) for (j in (i + 1):N) {
    ok <- complete.cases(m[, i], m[, j])
    if (sum(ok) >= 3 && sd(m[ok, i]) > 0 && sd(m[ok, j]) > 0) {
      r <- cor(m[ok, i], m[ok, j]); s <- s + sqrt(sum(ok)) * r; rabs <- c(rabs, abs(r))
    }
  }
  cd <- sqrt(2 / (N * (N - 1))) * s
  data.frame(variavel = var, CD = cd, p = 2 * pnorm(-abs(cd)), rho_abs_medio = mean(rabs))
}

cat("Dados carregados:", n_distinct(p5$Code), "países,", nrow(p5), "observações de cinco anos;",
    nrow(cs), "países na cross-section.\n")
