# Exploration from the conversation with the supervisor on 2026-12-03, first run in a scratch folder outside the
# record and copied here unchanged below this header so that it can be run under the lab (R, base packages only).
smape <- function(y, f) mean(2 * abs(y - f) / (abs(y) + abs(f)))
# Population target: weighted median with weight w(y,f) = y / (y + f)^2  (claim C4)
below <- function(f) integrate(function(y) y / (y + f)^2, 0, f)$value
above <- function(f) integrate(function(y) y / (y + f)^2, f, 1)$value
cat(sprintf("At f = 0.5: weight below = %.4f, weight above = %.4f\n", below(0.5), above(0.5)))
fstar <- uniroot(function(f) below(f) - above(f), c(0.3, 0.9), tol = 1e-12)$root
cat(sprintf("Population sMAPE target (weighted median): %.4f\n", fstar))
# Check against direct minimisation of the expected sMAPE (numerical integral)
Esmape <- function(f) integrate(function(y) 2 * abs(y - f) / (y + f), 0, 1, subdivisions = 1000)$value
cat(sprintf("Direct minimiser of expected sMAPE:      %.4f\n", optimize(Esmape, c(0.3, 0.9), tol = 1e-10)$minimum))
# Weight in log terms: below 0.5 the ratios y/f run from 0 to 1, above only from 1 to 2
cat(sprintf("Median of log(y): %.4f -> median 0.5; mean of log(y) = -1, i.e. log(y) is skewed left\n", log(0.5)))
# Sample minimisers for runif(1000)
set.seed(1)
m <- replicate(2000, { y <- runif(1000); optimize(function(f) smape(y, f), c(0.2, 0.9))$minimum })
cat(sprintf("Sample minimisers, n = 1000, 2000 samples: mean %.4f, sd %.4f, 95%% range %.3f to %.3f\n",
            mean(m), sd(m), quantile(m, .025), quantile(m, .975)))
