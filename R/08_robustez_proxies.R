# =============================================================================
# 08 — Robustez do SYS-GMM: uma proxy trocada por vez e amostras alternativas
# =============================================================================
source("01_carregar_dados.R"); source("funcao_gmm.R")
trocas <- list("CO2 per capita" = c("ln_co2_int_0", "ln_co2pc_0"), "PM2.5" = c("ln_co2_int_0", "lpm25_0"),
               "Renováveis (cons. final)" = c("ln_co2_int_0", "ren_fec_0"), "Índice WGI (PCA)" = c("GE_0", "WGI_pc1_0"),
               "Rule of Law" = c("GE_0", "RL_0"), "Control of Corruption" = c("GE_0", "CC_0"),
               "Anos médios de estudo" = c("nihdi_0", "mys_0"), "Esperança de vida" = c("nihdi_0", "le_0"),
               "IDH com renda" = c("nihdi_0", "HDI_0"))
saida <- list(); infos <- list()
for (k in names(trocas)) {
  esg <- replace(ESG, ESG == trocas[[k]][1], trocas[[k]][2])
  r <- tryCatch(rodar_gmm(esg = esg, rotulo = k), error = function(e) { cat(k, "— erro:", conditionMessage(e), "\n"); NULL })
  if (is.null(r)) next
  cat("\n==========", k, "\n"); print(r$coefs[1:8, ]); print(r$info)
  saida[[k]] <- tabela(r$coefs, k, escala = 20); infos[[k]] <- r$info
}
# Amostras alternativas
pequenos <- unique(p5$Code[p5$pop2000 < 1e6])
r <- rodar_gmm(dados = p5_gmm[!(p5_gmm$Code %in% pequenos), ], rotulo = "Sem países < 1 milhão de hab.")
saida$pequenos <- tabela(r$coefs, r$info$modelo, escala = 20); infos$pequenos <- r$info
r <- rodar_gmm(ctrl = c(CTRL, "fdi"), rotulo = "Com IED")
saida$ied <- tabela(r$coefs, r$info$modelo, escala = 20); infos$ied <- r$info
amostra29 <- c("ARG","AUS","BGD","BRA","CAN","CHL","CHN","COL","DEU","EGY","ESP","FRA","GBR","IDN","IND",
               "JPN","KEN","KOR","MAR","MEX","NLD","NOR","NZL","PHL","SWE","THA","USA","VNM","ZAF")
r <- tryCatch(rodar_gmm(dados = p5_gmm[p5_gmm$Code %in% amostra29, ], rotulo = "Amostra original (29 países)"), error = function(e) NULL)
if (!is.null(r)) { saida$s29 <- tabela(r$coefs, r$info$modelo, escala = 20); infos$s29 <- r$info; print(r$info) }
salvar(bind_rows(saida), "08a_robustez_coeficientes.csv"); salvar(bind_rows(infos), "08b_robustez_diagnosticos.csv")
print(bind_rows(infos))
