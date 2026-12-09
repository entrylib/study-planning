# Lemma D table: P(y < 1) for mean 100 gamma, lognormal, inverse Gaussian at CV 0.5..3
import numpy as np
from scipy import stats
mu=100.
for c in [0.5,1,1.5,2,3]:
    k=1/c**2; g=stats.gamma(k,scale=mu/k).cdf(1)
    s2=np.log(1+c**2); ln=stats.lognorm(np.sqrt(s2),scale=mu*np.exp(-s2/2)).cdf(1)
    lam=mu/c**2  # IG shape; scipy invgauss(mu=m/lam, scale=lam)
    ig=stats.invgauss(mu/lam,scale=lam).cdf(1)
    # IG cdf via logcdf for tiny values
    igl=stats.invgauss(mu/lam,scale=lam).logcdf(1)/np.log(10)
    print(f"CV {c}: gamma {g:.3g}  lognormal {ln:.3g}  IG {ig:.3g} (log10 {igl:.1f})")
