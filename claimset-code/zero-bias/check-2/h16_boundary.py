# H16 (and the MAE clause of H14): a constrained target path with a zero forecast is not a common-level quantile path.
# MAE, two periods, forecasts f_t >= 0, constraint |sum(f_t - mu_t)| <= delta * sum(mu_t), delta = 0.1.
# y1 ~ 0.7 U[-1,-0.5] + 0.3 U[10,12]  (mu1 = 2.775 > 0, median < 0, P(y1 = 0) = 0)
# y2 ~ 0.3 U[0,2]     + 0.7 U[20,22]  (mu2 = 15.0)
import numpy as np
def mix(comps):
    mu=sum(w*(a+b)/2 for w,a,b in comps)
    def F(x): return sum(w*np.clip((x-a)/(b-a),0,1) for w,a,b in comps)
    def L(f):  # E|y-f| exactly for uniform mixture
        t=0
        for w,a,b in comps:
            m=np.clip(f,a,b)
            t+=w/(b-a)*(((m-a)*(f-(a+m)/2))+((b-m)*((m+b)/2-f)))  # int_a^m (f-y) + int_m^b (y-f)
            t+=w*np.where(f>b,0,0)
        return t
    return mu,F,L
c1=[(0.7,-1,-0.5),(0.3,10,12)]; c2=[(0.3,0,2),(0.7,20,22)]
mu1,F1,L1=mix(c1); mu2,F2,L2=mix(c2)
# note: L above is exact for f inside or outside [a,b] because m = clip(f,a,b) and the off-range part is linear:
def Lex(comps,f):
    t=0
    for w,a,b in comps:
        ys=np.linspace(a,b,200001); t+=w*np.mean(np.abs(ys-f))
    return t
assert abs(L1(3.0)-Lex(c1,3.0))<1e-4 and abs(L2(19.0)-Lex(c2,19.0))<1e-4
C=mu1+mu2; d=0.1
print("mu1,mu2,C",mu1,mu2,C,"bounds",(1-d)*C,(1+d)*C)
best=None
f1g=np.linspace(0,25,2501)
for f1 in f1g:
    # for given f1, optimal f2 within feasible range is clip(median-ish) -> scan
    lo=max(0,(1-d)*C-f1); hi=(1+d)*C-f1
    if hi<lo: continue
    f2s=np.linspace(lo,hi,4001); v=L1(f1)+L2(f2s); i=np.argmin(v)
    if best is None or v[i]<best[0]: best=(v[i],f1,f2s[i])
v,f1,f2=best
print(f"constrained target path: f1={f1:.4f}, f2={f2:.4f}, value {v:.5f}")
print(f"F1(f1)={F1(f1):.4f}, F2(f2)={F2(f2):.4f}  (H16 claims a common level (1-kappa)/2)")
print("kappa from period 2: L2'(f2)=2F2(f2)-1 =",2*F2(f2)-1,"-> kappa =",1-2*F2(f2))
