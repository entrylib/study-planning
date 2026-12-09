# Derivatives at the mean by quadrature (Lemma A formulas) cross-checked with finite differences of L.
import numpy as np
from scipy import stats, integrate
def smape_terms(y,f): return np.abs(y-f)/(np.abs(y)+f)
def msm(y,f,nu): return np.abs(f-y)/(f+np.maximum(y,nu))
def EL(dist,term,f,lo,hi,pts):
    return integrate.quad(lambda y: term(y,f)*dist.pdf(y),lo,hi,points=pts,limit=500)[0]
def fd(dist,term,mu,lo,hi):
    h=1e-4*mu; pts=[mu]
    return (EL(dist,term,mu+h,lo,hi,pts)-EL(dist,term,mu-h,lo,hi,pts))/(2*h)
mu=100.
for c in [0.5,1,2,3]:
    k=1/c**2; s2=np.log(1+c**2)
    fams={'gamma':stats.gamma(k,scale=mu/k),'lognormal':stats.lognorm(np.sqrt(s2),scale=mu*np.exp(-s2/2)),
          'IG':stats.invgauss(c**2,scale=mu/c**2)}
    for nm,D in fams.items():
        hi=D.ppf(1-1e-13)
        ds=fd(D,smape_terms,mu,0,hi)
        out=[f"{nm} c={c}: sMAPE' {ds:+.3e}"]
        for nu in [1,mu/3]:
            dn=fd(D,lambda y,f: msm(y,f,nu),mu,0,hi); out.append(f"msMAPE(nu={nu:.3g})' {dn:+.3e}")
        print("; ".join(out))
# R4: symmetric normal, negative actuals, sMAPE' at mu < 0
for c in [0.2,1,3,10]:
    D=stats.norm(mu,c*mu); lo,hi=D.ppf(1e-14),D.ppf(1-1e-14)
    print(f"normal c={c}: sMAPE'(mu) = {fd(D,smape_terms,mu,lo,hi):+.3e}")
# R5: y = B Z, Z = 1 + NB; check msMAPE formula L_nu'(mu) = L_s'(mu) + (1-p) nu/(mu+nu)^2 (nu <= 1)
for p,(r,q) in [(0.3,(2,0.5)),(0.7,(1,0.6)),(0.9,(1,0.8))]:
    zs=np.arange(1,2000); pz=stats.nbinom(r,q).pmf(zs-1); EZ=(zs*pz).sum(); m=p*EZ
    ys=np.concatenate([[0],zs]); py=np.concatenate([[1-p],p*pz])
    for nu in [0.5,1.0]:
        Ls=lambda f:(py*smape_terms(ys,f)).sum(); Ln=lambda f:(py*msm(ys,f,nu)).sum()
        h=1e-6; dS=(Ls(m+h)-Ls(m-h))/(2*h); dN=(Ln(m+h)-Ln(m-h))/(2*h)
        print(f"BZ p={p} mu={m:.3f}: sMAPE' {dS:+.5f}, msMAPE' {dN:+.5f}, formula {dS+(1-p)*nu/(m+nu)**2:+.5f}")
