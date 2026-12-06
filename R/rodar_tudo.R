# =============================================================================
# Roda todos os scripts em sequência. Resultados em CSV e PNG na pasta "resultados".
# Tempo aproximado: 5–15 minutos (o script 09 é o mais demorado).
# =============================================================================
scripts <- c("02_diagnosticos.R", "03_barro.R", "04_painel_pols_fe.R", "05_sys_gmm.R", "06_assimetrias.R",
             "07_canal_investimento.R", "08_robustez_proxies.R", "09_curva_especificacao.R",
             "10_magnitudes_IC.R", "11_testes_painel_anual.R", "12_comparar_com_python.R", "13_westerlund.R", "14_figura_5_1.R")
for (s in scripts) {
  cat("\n\n#################### ", s, " ####################\n")
  t0 <- Sys.time(); source(s, echo = FALSE)
  cat("Concluído em", round(difftime(Sys.time(), t0, units = "secs")), "s\n")
}
