# Função de estimação GMM usada pelos scripts 05 a 09 (carregada automaticamente)
rodar_gmm <- function(lag_y = "2:3", lag_esg = "1:2", controles = "iv", transf = "ld", passos = "twosteps",
                      esg = ESG, ctrl = CTRL, dados = p5_gmm, rotulo = "") {
  reg <- paste("lny ~ lag(lny, 1) +", paste(c(esg, ctrl), collapse = " + "))
  gmm_inst <- paste0("lag(lny, ", lag_y, ") + ", paste0("lag(", esg, ", ", lag_esg, ")", collapse = " + "))
  if (controles == "iv") {
    f <- as.formula(paste(reg, "|", gmm_inst, "|", paste(ctrl, collapse = " + ")))
  } else {                       # controles endógenos: instrumentados por defasagens (ex.: "2:2")
    f <- as.formula(paste(reg, "|", gmm_inst, "+", paste0("lag(", ctrl, ", ", controles, ")", collapse = " + ")))
  }
  m <- pgmm(f, data = dados, effect = "twoways", model = passos, transformation = transf, collapse = TRUE)
  s <- summary(m, robust = TRUE)
  ar1 <- mtest(m, order = 1, vcov = vcovHC(m)); ar2 <- tryCatch(mtest(m, order = 2, vcov = vcovHC(m)), error = function(e) NULL)
  info <- data.frame(modelo = rotulo, N = length(m$residuals), instrumentos = ncol(m$W[[1]]),
                     hansen = unname(s$sargan$statistic), hansen_gl = unname(s$sargan$parameter), hansen_p = s$sargan$p.value,
                     ar1_p = ar1$p.value, ar2_p = if (is.null(ar2)) NA else ar2$p.value,
                     rho = coef(m)["lag(lny, 1)"])
  list(modelo = m, coefs = s$coefficients, info = info)
}

