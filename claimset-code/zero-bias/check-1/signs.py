# Sign of L'(mu) for sMAPE (and MAE, MAPE) on Lemma B families and on symmetric actuals, by quadrature.
import numpy as np
from scipy import stats, integrate
def w(y, f): return np.where(y > 0, y/np.maximum(y+f,1e-300)**2, 0.0)
def dsmape(dist, mu, lo, hi):
    pts = [mu]
    a = integrate.quad(lambda y: 2*w(y,mu)*dist.pdf(y), lo, mu, limit=500, points=None)[0]
    b = integrate.quad(lambda y: 2*w(y,mu)*dist.pdf(y), mu, hi, limit=500)[0]
    return a - b
def dmape(dist, mu, lo, hi):
    a = integrate.quad(lambda y: dist.pdf(y)/abs(y), lo, mu, limit=500)[0]
    b = integrate.quad(lambda y: dist.pdf(y)/abs(y), mu, hi, limit=500)[0]
    return a - b
mu = 100.0
print("Right-skewed (expect all > 0):")
for c in (0.1, 0.5, 1.0, 2.0, 4.0):
    s2 = np.log(1+c*c); ln = stats.lognorm(s=np.sqrt(s2), scale=mu*np.exp(-s2/2))
    k = 1/c**2; ga = stats.gamma(a=k, scale=mu/k)
    lam = mu/c**2; ig = stats.invgauss(mu=mu/lam, scale=lam)
    for name, d in (("lognormal", ln), ("gamma", ga), ("invgauss", ig)):
        assert abs(d.mean()-mu) < 1e-6*mu
        hi = d.ppf(1-1e-14)
        mae = 2*d.cdf(mu)-1
        sm = dsmape(d, mu, 0, hi)
        mp = dmape(d, mu, 0, hi) if not (name=="gamma" and k<=1) else float('nan')
        print(f"  {name:9s} c={c}: MAE' {mae:+.4e}  MAPE' {mp:+.4e}  sMAPE' {sm:+.4e}")
print("Symmetric (expect sMAPE' < 0):")
for c in (0.05, 0.3, 1.0, 3.0, 10.0):
    sd = c*mu
    for name, d in (("normal", stats.norm(mu, sd)), ("laplace", stats.laplace(mu, sd/np.sqrt(2))),
                    ("logistic", stats.logistic(mu, sd*np.sqrt(3)/np.pi)), ("uniform", stats.uniform(mu-np.sqrt(3)*sd, 2*np.sqrt(3)*sd))):
        lo, hi = d.ppf(1e-15), d.ppf(1-1e-15)
        sm = dsmape(d, mu, max(lo,0), hi)
        print(f"  {name:8s} c={c}: sMAPE' {sm:+.4e}")
