# =============================================================================
# 05 — GMM no painel de cinco anos: Difference-GMM e System-GMM (two-step, Windmeijer,
#      instrumentos colapsados — Roodman, 2009), variantes de instrumentos e teste de limites
#
# ATENÇÃO — diferença em relação aos resultados em Python (pacote pydynpd):
# o plm::pgmm usa os instrumentos "normais" (controles e dummies de período) em colunas
# separadas nas equações em diferença e em nível; o pydynpd (e o xtabond2, por padrão)
# os empilha numa coluna só. Por isso o número de instrumentos e os coeficientes diferem
# um pouco (ex.: ρ = 0,864 no R contra 0,873 no Python). O diagnóstico é o mesmo:
# o teste de Hansen rejeita a validade dos instrumentos e o AR(2) fica no limite.
# No pgmm two-step, o teste rotulado "Sargan" é o J de Hansen (matriz de pesos robusta).
# =============================================================================
source("01_carregar_dados.R")
rho_lim <- if (file.exists(file.path(RES, "rho_limites.rds"))) readRDS(file.path(RES, "rho_limites.rds")) else NULL

source("funcao_gmm.R")

modelos <- list(
  "DIF-GMM"                       = list(transf = "d"),
  "SYS-GMM (central)"             = list(),
  "SYS-GMM one-step"              = list(passos = "onestep"),
  "SYS-GMM controles endógenos"   = list(controles = "2:2"),
  "SYS-GMM ESG defasagens 1–3"    = list(lag_esg = "1:3"))
res <- lapply(names(modelos), function(k) { cat("\n==========", k, "\n"); r <- do.call(rodar_gmm, c(modelos[[k]], rotulo = k)); print(r$coefs[1:8, ]); print(r$info); r })
names(res) <- names(modelos)

tab <- bind_rows(lapply(names(res), function(k) tabela(res[[k]]$coefs, k, escala = 20)))
salvar(tab, "05a_gmm_coeficientes.csv")
diag <- bind_rows(lapply(res, `[[`, "info")); salvar(diag, "05b_gmm_diagnosticos.csv")
print(diag)

# Conjuntos alternativos de instrumentos (o central e seis variantes)
variantes <- list(
  "A: y 2:3, ESG 1:2, X iv (central)" = list(),
  "B: y 3:4, ESG 1:2, X iv"           = list(lag_y = "3:4"),
  "C: y 3:4, ESG 2:3, X iv"           = list(lag_y = "3:4", lag_esg = "2:3"),
  "D: y 2:3, ESG 2:3, X iv"           = list(lag_esg = "2:3"),
  "E: y 3:4, ESG 2:3, X endóg. 2:2"   = list(lag_y = "3:4", lag_esg = "2:3", controles = "2:2"),
  "F: y 3:4, ESG 2:3, X endóg. 3:3"   = list(lag_y = "3:4", lag_esg = "2:3", controles = "3:3"),
  "G: y 2:3, ESG 1:2, X endóg. 2:2"   = list(controles = "2:2"))
inst <- bind_rows(lapply(names(variantes), function(k) {
  r <- tryCatch(do.call(rodar_gmm, c(variantes[[k]], rotulo = k)), error = function(e) NULL)
  if (is.null(r)) return(data.frame(modelo = k, erro = "não estimado"))
  cf <- r$coefs
  cbind(r$info, nihdi_20x = 20 * cf["nihdi_0", 1], p_nihdi = cf["nihdi_0", 4], GE_20x = 20 * cf["GE_0", 1], p_GE = cf["GE_0", 4],
        co2int_20x = 20 * cf["ln_co2_int_0", 1], p_co2 = cf["ln_co2_int_0", 4], lsk_20x = 20 * cf["lsk", 1], p_lsk = cf["lsk", 4])
}))
cat("\n========== Conjuntos alternativos de instrumentos\n"); print(inst)
salvar(inst, "05c_gmm_variantes_instrumentos.csv")

# Teste de limites (Bond, Hoeffler e Temple, 2001)
if (!is.null(rho_lim)) {
  for (k in c("DIF-GMM", "SYS-GMM (central)")) {
    r <- res[[k]]$info$rho
    cat(sprintf("%-20s ρ = %.3f | dentro de [FE %.3f; POLS %.3f]? %s\n", k, r, rho_lim[2], rho_lim[1],
                ifelse(r >= rho_lim[2] & r <= rho_lim[1], "sim", "não")))
  }
} else cat("Rode o script 04 antes para obter os limites de ρ.\n")
