# R7 "A forecast at 0": MAE example y1 ~ .7U[-1,-.5]+.3U[10,12], y2 ~ .3U[0,2]+.7U[20,22], delta=.1.
# Global minimum of L1(f1)+L2(f2) over f>=0, |f1+f2-sum mu|<=delta*sum mu, by brute force.
import numpy as np
def mix(parts):
    def L(f):
        s=0
        for w,a,b in parts:
            # E|U-f| for U~U[a,b]
            if f<=a: v=(a+b)/2-f
            elif f>=b: v=f-(a+b)/2
            else: v=((f-a)**2+(b-f)**2)/(2*(b-a))
            s+=w*v
        return s
    return L
L1=mix([(.7,-1,-.5),(.3,10,12)]); L2=mix([(.3,0,2),(.7,20,22)])
mu=np.array([.7*-.75+.3*11,.3*1+.7*21]); S=mu.sum(); d=.1
print('mu=',mu,'upper=',(1+d)*S)
best=(np.inf,None)
for f1 in np.linspace(0,25,2501):
    for f2 in np.linspace(0,25,2501):
        if abs(f1+f2-S)<=d*S+1e-12:
            v=L1(f1)+L2(f2)
            if v<best[0]-1e-12: best=(v,(f1,f2))
print('brute-force best',best, ' value at (0,19.5525):',L1(0)+L2(19.5525))
