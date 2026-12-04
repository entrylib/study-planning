# Exploration from the conversation with the supervisor on 2026-12-03, first run in a scratch folder outside the
# record and copied here unchanged below this header so that it can be run under the lab (R, base packages only).
# Population minimiser of expected sMAPE, by numerical integration split at 0 and at f
term <- function(y, f) 2 * abs(y - f) / (abs(y) + abs(f))
target <- function(dens, lo, hi, qfun) {
  E <- function(f) {
    cuts <- sort(unique(c(lo, if (lo < 0 && hi > 0) 0, f, hi)))
    sum(sapply(seq_len(length(cuts) - 1), function(i)
      integrate(function(y) term(y, f) * dens(y), cuts[i], cuts[i + 1], rel.tol = 1e-12)$value))
  }
  optimize(E, c(qfun(0.3), qfun(0.8)), tol = 1e-12)$minimum
}
cat("Normal(100, sd): sMAPE target vs median 100\n  sd    CV   target  quantile level\n")
for (s in c(1, 5, 10, 15, 25, 35, 50)) {
  f <- target(function(y) dnorm(y, 100, s), 100 - 10 * s, 100 + 10 * s, function(p) qnorm(p, 100, s))
  cat(sprintf("%4g  %4.2f  %7.3f   %.4f\n", s, s / 100, f, pnorm(f, 100, s)))
}
cat("\nUniform(a, a + 1): sMAPE target vs median a + 0.5\n     a    CV   target - median  quantile level\n")
for (a in c(0, 0.1, 0.5, 1, 5, 100)) {
  f <- target(function(y) dunif(y, a, a + 1), a, a + 1, function(p) qunif(p, a, a + 1))
  cat(sprintf("%6g  %5.3f  %+.5f          %.4f\n", a, (1 / sqrt(12)) / (a + 0.5), f - (a + 0.5), f - a))
}
