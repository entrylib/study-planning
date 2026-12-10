# H17 / R8(c): (1) right derivative of expected MAPE at f=0 when ess inf y = 0 (gamma, lognormal): equals -E[1/y]?
# (2) MAPE path under the average percentage-bias constraint |sum e_t f_t - n| <= n delta: common level G_t(f_t)=(1-kappa)/2;
#     optimiser started with one forecast at 0 never stays at 0.
# (3) harmonic mean below mean.
import numpy as np
from scipy import stats, optimize, integrate
def mape_gamma(f,k,th):
    G=stats.gamma; e=1/(th*(k-1))
    return f*e*G.cdf(f,k-1,scale=th)-G.cdf(f,k,scale=th)+G.sf(f,k,scale=th)-f*e*G.sf(f,k-1,scale=th)
for k,th in [(3,10),(1.5,10),(1.1,1)]:
    e=1/(th*(k-1))
    for eps in [1e-2,1e-4,1e-6]:
        print(f'gamma k={k}: (L(eps)-L(0))/eps at eps={eps:g}: {(mape_gamma(eps,k,th)-1)/eps:.6f}  -E[1/y]={-e:.6f}')
# lognormal sigma=1, mu_log=0: E[1/y]=exp(1/2)
s=1.0; e=np.exp(s**2/2)
def mape_ln(f):
    p=lambda y: stats.lognorm.pdf(y,s)
    return integrate.quad(lambda y:(f-y)/y*p(y),0,f,limit=300)[0]+integrate.quad(lambda y:(y-f)/y*p(y),f,np.inf,limit=300)[0]
for eps in [1e-2,1e-3,1e-4]:
    print(f'lognormal: (L(eps)-L(0))/eps at {eps:g}: {(mape_ln(eps)-1)/eps:.6f}  -E[1/y]={-e:.6f}')
P=[(3.,10.),(5.,4.),(2.5,30.)]; n=3
e=np.array([1/(th*(k-1)) for k,th in P])
for delta,start in [(0.05,'unconstrained-ish'),(0.0,'equality')]:
    obj=lambda f: sum(mape_gamma(max(f[t],0),*P[t]) for t in range(n))
    cons=[{'type':'ineq','fun':lambda f: n*delta-(e@f-n)},{'type':'ineq','fun':lambda f: n*delta+(e@f-n)}]
    x0=np.array([0.,1/e[1],1/e[2]])
    r=optimize.minimize(obj,x0,constraints=cons,bounds=[(0,None)]*n,method='SLSQP',options={'ftol':1e-14,'maxiter':1000})
    f=r.x; lev=[stats.gamma.cdf(f[t],P[t][0]-1,scale=P[t][1]) for t in range(n)]
    print('delta',delta,'f=',np.round(f,4),'pct bias avg=',round((e@f-n)/n,5),'G_t(f_t)=',np.round(lev,5))
for k,th in P: print('gamma',k,th,'harmonic',th*(k-1),'< mean',k*th)
