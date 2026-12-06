# =============================================================================
# 14 — Figura 5.1 da dissertação: curva de especificação por pilar (versão para impressão)
# Lê o resultado do script 09 (resultados/09a_curva_especificacao.csv). Rode o 09 antes.
# =============================================================================
source("01_carregar_dados.R")
arq <- file.path(RES, "09a_curva_especificacao.csv")
if (!file.exists(arq)) stop("Rode antes o script 09_curva_especificacao.R")
d <- read_csv(arq, show_col_types = FALSE) %>%
  mutate(sig = p < 0.05, lo = efeito_1dp - 1.96 * ep_1dp, hi = efeito_1dp + 1.96 * ep_1dp,
         pilar = factor(pilar, levels = c("Social", "Governança", "Ambiental"),
                        labels = c("Social (IDH Não-Renda, anos de estudo, esperança de vida)",
                                   "Governança (GE, Rule of Law, Control of Corruption, índice WGI)",
                                   "Ambiental (intensidade de carbono, CO2 per capita, PM2.5, renováveis)"))) %>%
  group_by(pilar) %>% arrange(efeito_1dp, .by_group = TRUE) %>% mutate(ordem = row_number()) %>% ungroup()
rot <- d %>% group_by(pilar) %>%
  summarise(txt = sprintf("significativas a 5%%: %d positivas, %d negativas (de %d)",
                          sum(sig & efeito_1dp > 0), sum(sig & efeito_1dp < 0), n()), .groups = "drop")
fig <- ggplot(d, aes(ordem, efeito_1dp)) +
  geom_hline(yintercept = 0, linewidth = 0.4) +
  geom_linerange(aes(ymin = pmax(lo, -5), ymax = pmin(hi, 7)), colour = "grey83", linewidth = 0.3) +
  geom_point(aes(colour = sig), size = 0.7) +
  scale_colour_manual(values = c(`FALSE` = "grey55", `TRUE` = "#1f5fbf"),
                      labels = c("não significativa", "significativa a 5%"), name = NULL) +
  geom_text(data = rot, aes(x = 384, y = 6.6, label = txt), hjust = 1, size = 3.3, family = "serif", inherit.aes = FALSE) +
  facet_wrap(~pilar, ncol = 1) + coord_cartesian(ylim = c(-5, 7)) +
  scale_x_continuous(breaks = c(1, 96, 192, 288, 384)) + scale_y_continuous(breaks = seq(-4, 6, 2)) +
  labs(x = "Especificações, ordenadas pelo efeito estimado",
       y = "Efeito de +1 desvio-padrão no crescimento médio anual (p.p.)") +
  theme_minimal(base_family = "serif", base_size = 11) +
  theme(legend.position = "bottom", strip.text = element_text(hjust = 0, size = 10.5),
        panel.grid.minor = element_blank(), panel.grid.major.x = element_blank())
ggsave(file.path(RES, "figura_5_1.png"), fig, width = 16, height = 19.3, units = "cm", dpi = 300, bg = "white")
cat("  -> figura_5_1.png\n")
