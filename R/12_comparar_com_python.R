# =============================================================================
# 12 — Conferência: compara os coeficientes do R com os estimados em Python
# Barro e POLS devem coincidir; FE coincide nos coeficientes (erros-padrão ~14% menores no R
# pela correção de graus de liberdade); GMM difere um pouco (convenção de instrumentos).
# =============================================================================
source("01_carregar_dados.R")
mapa <- list(c("03a_barro_coeficientes.csv", "(2) Com ESG", "Barro 2000–2019", 1),
             c("04_pols_fe.csv", "POLS", "POLS", 1), c("04_pols_fe.csv", "FE two-way", "FE", 1),
             c("05a_gmm_coeficientes.csv", "SYS-GMM (central)", "SYS-GMM", 1))
comp <- bind_rows(lapply(mapa, function(x) {
  if (!file.exists(file.path(RES, x[1]))) return(NULL)
  r <- read_csv(file.path(RES, x[1]), show_col_types = FALSE) %>% filter(modelo == x[2]) %>%
    mutate(variavel = recode(variavel, "lag(lny, 1)" = "L1.lny", ln_y0 = "L1.lny"))
  py <- ref_py %>% filter(modelo == x[3]) %>% mutate(variavel = recode(variavel, ln_y0 = "L1.lny"))
  inner_join(r %>% select(variavel, coef_R = coef, ep_R = ep), py %>% select(variavel, coef_Python = coef, ep_Python = ep), by = "variavel") %>%
    mutate(modelo = x[2], dif_coef = coef_R - coef_Python, .before = 1)
}))
print(comp, n = 50); salvar(comp, "12_comparacao_R_Python.csv")
