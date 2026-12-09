# R8 (d) / H18: y ~ 0.55 U[0.9,1.1] + 0.45 U[9,11]; exact antiderivatives for the sMAPE term on uniforms.
import numpy as np
from scipy.optimize import brentq, minimize_scalar
comps=[(0.55,0.9,1.1),(0.45,9.0,11.0)]
mu=sum(w*(a+b)/2 for w,a,b in comps)
def I_above(a,b,f):  # int_a^b (y-f)/(y+f) dy, y>=f
    return (b-a)-2*f*(np.log(b+f)-np.log(a+f))
def L(f):
    t=0
    for w,a,b in comps:
        lo,hi=a,b
        m=min(max(f,a),b)
        # y in [a,m]: y<=f -> (f-y)/(y+f) = -(above)
        t+=w/(b-a)*(-I_above(a,m,f)+I_above(m,b,f))
    return t
def dL(f):  # 2 E[w sgn], w=y/(y+f)^2 ; int y/(y+f)^2 = ln(y+f)+f/(y+f)
    G=lambda y: np.log(y+f)+f/(y+f)
    t=0
    for w,a,b in comps:
        m=min(max(f,a),b)
        t+=w/(b-a)*2*((G(m)-G(a))-(G(b)-G(m)))
    return t
print("mu",mu,"L'(mu)",dL(mu))
fs=np.linspace(0.01,40,400001); Ls=np.array([L(f) for f in fs])
idx=[i for i in range(1,len(fs)-1) if Ls[i]<=Ls[i-1] and Ls[i]<=Ls[i+1]]
print("local minima:",[(round(fs[i],4),round(Ls[i],5)) for i in idx])
d=0.1; lo,hi=mu*(1-d),mu*(1+d)
A=np.linspace(lo,hi,20001); LA=np.array([L(f) for f in A])
print("L decreasing on A_delta:",np.all(np.diff(LA)<0)," f*=",A[np.argmin(LA)], "L(f*)",LA.min(), "L(mu(1-d))",LA[0])
fstar=hi; lam=-mu*dL(fstar)
print("lambda*",lam)
P=lambda f: L(f)+lam*abs(f-mu)/mu
Pv=Ls+lam*np.abs(fs-mu)/mu
print("P(f*)",P(fstar),"min P",Pv.min(),"at",fs[np.argmin(Pv)])
# For any other lambda, f* is not stationary (L differentiable at f*, penalty linear there) -> not a local min.
