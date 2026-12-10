# H14/H16: constrained path problems (average bias) solved numerically for gamma actuals;
# check common derivative -kappa, MAE common level, MAPE level 1/2(1-kappa/e_t), sMAPE weighted-quantile level.
import numpy as np
from scipy import stats, optimize, integrate
P=[(3.,10.),(5.,4.),(2.5,30.)]   # gamma (shape k, scale th); mu = 30, 20, 75
mu=np.array([k*th for k,th in P]); n=len(P)
def mae(f,k,th):
    G=stats.gamma
    return f*G.cdf(f,k,scale=th)-k*th*G.cdf(f,k+1,scale=th) + k*th*G.sf(f,k+1,scale=th)-f*G.sf(f,k,scale=th)
def mape(f,k,th):
    G=stats.gamma; e=1/(th*(k-1))
    lo=e*G.cdf(f,k-1,scale=th); hi=e*G.sf(f,k-1,scale=th)
    return f*lo-G.cdf(f,k,scale=th)+G.sf(f,k,scale=th)-f*hi
def smape(f,k,th):
    g=lambda y: abs(y-f)/(y+f)*stats.gamma.pdf(y,k,scale=th)
    return integrate.quad(g,0,f,limit=200)[0]+integrate.quad(g,f,np.inf,limit=200)[0]
def d_mae(f,k,th): return 2*stats.gamma.cdf(f,k,scale=th)-1
def d_mape(f,k,th): e=1/(th*(k-1)); return e*(2*stats.gamma.cdf(f,k-1,scale=th)-1)
def w(y,f): return y/(y+f)**2
def d_smape(f,k,th):
    p=lambda y: stats.gamma.pdf(y,k,scale=th)
    a=integrate.quad(lambda y:2*w(y,f)*p(y),0,f,limit=200)[0]; b=integrate.quad(lambda y:2*w(y,f)*p(y),f,np.inf,limit=200)[0]
    return a-b, a, a+b    # derivative, E[a 1{y<f}], abar
for name,L,dL in [('MAE',mae,d_mae),('MAPE',mape,d_mape),('sMAPE',smape,lambda f,k,th:d_smape(f,k,th)[0])]:
  for delta,side in [(0.05,'low'),(0.02,'up')]:
    if side=='low': cons={'type':'ineq','fun':lambda f: f.sum()-(1-delta)*mu.sum()}   # force lower bound only (upper inactive here)
    else: cons={'type':'ineq','fun':lambda f: (1+delta)*mu.sum()-f.sum()}
    obj=lambda f: sum(L(max(f[t],1e-9),*P[t]) for t in range(n))
    # pick start; for 'up' tests modify problem: shift means artificially? use reversed: require sum >= (1+delta)*mu (forces upper-type active binding)
    if side=='up': cons={'type':'ineq','fun':lambda f: f.sum()-(1+delta)*mu.sum()}
    r=optimize.minimize(obj,mu.copy(),constraints=[cons],bounds=[(1e-6,None)]*n,method='SLSQP',options={'ftol':1e-13,'maxiter':500})
    f=r.x; g=np.array([dL(f[t],*P[t]) for t in range(n)])
    print(name,side,'f=',np.round(f,4),'sum/musum=',round(f.sum()/mu.sum(),5),'derivs=',np.round(g,5))
    kap=-g.mean()
    if name=='MAE': print('   F_t(f_t)=',np.round([stats.gamma.cdf(f[t],*P[t][:1],scale=P[t][1]) for t in range(n)],5),'(1-k)/2=',round((1-kap)/2,5))
    if name=='MAPE':
        e=np.array([1/(th*(k-1)) for k,th in P])
        print('   G_t(f_t)=',np.round([stats.gamma.cdf(f[t],P[t][0]-1,scale=P[t][1]) for t in range(n)],5),'pred=',np.round(0.5*(1-kap/e),5))
    if name=='sMAPE':
        out=[d_smape(f[t],*P[t]) for t in range(n)]
        print('   Q_t(f_t)=',np.round([o[1]/o[2] for o in out],5),'pred=',np.round([0.5*(1-kap/o[2]) for o in out],5))
