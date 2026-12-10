# H1 MAPE clause and Lemma A's use of C1 when actuals can be negative:
# y=-1 or 10 w.p. 1/2 each (mu=4.5). 1/|y|-weighted median is -1 (C1, forecasts in R); over forecasts f>=0 the target is 0.
# Check that the constrained target over A_delta is clip(nearest target) = mu(1-delta) either way.
import numpy as np
ys=np.array([-1.,10.]); p=np.array([.5,.5]); mu=p@ys
L=lambda f: p@(np.abs(ys-f)/np.abs(ys))
fs=np.linspace(-3,15,180001); v=np.array([L(f) for f in fs])
print('mu',mu,'argmin over R',fs[v.argmin()],'argmin over f>=0',fs[fs>=0][v[fs>=0].argmin()])
for d in [0.1,0.5,0.9]:
    A=np.linspace(mu*(1-d),mu*(1+d),20001); va=np.array([L(f) for f in A])
    print('delta',d,'constrained target',A[va.argmin()],'clip',min(max(0,mu*(1-d)),mu*(1+d)))
