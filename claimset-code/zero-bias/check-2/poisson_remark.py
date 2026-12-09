# R2 remark: "Poisson(4) ... its mean 4 ... is the constrained target of every measure (RN3)".
import numpy as np
from scipy import stats
ys=np.arange(0,200); p=stats.poisson(4).pmf(ys); mu=4.0
def s(y,f): return np.where((y==0)&(f==0),0.0,np.abs(y-f)/(np.abs(y)+np.abs(f)))
def snu(y,f,nu): return np.abs(f-y)/(f+np.maximum(y,nu))
meas={'MAE':lambda f:(p*np.abs(ys-f)).sum(),
      'sMAPE':lambda f:(p*s(ys,f)).sum(),
      'msMAPE nu=0.5':lambda f:(p*snu(ys,f,0.5)).sum(),
      'msMAPE nu=1':lambda f:(p*snu(ys,f,1.0)).sum()}
print("P(y=0) =",p[0],"-> MAPE infinite/undefined for every forecast")
for d in [0.01,0.05,0.1,0.2,0.3,0.5,0.9]:
    A=np.linspace(mu*(1-d),mu*(1+d),40001)
    row=[]
    for k,L in meas.items():
        v=np.array([L(f) for f in A]); row.append(f"{k}: {A[np.argmin(v)]:.4f}")
    print(f"delta {d}: "+"; ".join(row))
