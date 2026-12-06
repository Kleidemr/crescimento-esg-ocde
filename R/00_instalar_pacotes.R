# =============================================================================
# 00 — Instalação dos pacotes (rodar UMA vez)
# Dissertação: Crescimento Econômico e Variáveis ESG (UCB) — Kleide Melo Rodrigues
# =============================================================================
pacotes <- c("plm", "sandwich", "lmtest", "car", "ggplot2", "dplyr", "readr", "tidyr")
faltando <- pacotes[!pacotes %in% rownames(installed.packages())]
if (length(faltando) > 0) install.packages(faltando, repos = "https://cloud.r-project.org")
invisible(lapply(pacotes, library, character.only = TRUE))
cat("Pacotes prontos:", paste(pacotes, collapse = ", "), "\n")
cat("Versões usadas na validação: R 4.3.3, plm 2.6.3, sandwich 3.1.0, lmtest 0.9.40, car 3.1.2\n")
