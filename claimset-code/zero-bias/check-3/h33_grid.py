# H33 / R10: (a) coarse grid: I=[ybar(1-d),ybar(1+d)] contains no grid point w.p. -> 1, so no selected forecast exists;
# (b) fine lattice grid: share of test sets on which the selected forecast is the smallest grid point in I.
import numpy as np
rng=np.random.default_rng(1)
def sel_share(draw,n,d,h,off,reps=300):
    hits=empty=0
    for _ in range(reps):
        y=draw(n); yb=y.mean(); lo,hi=yb*(1-d),yb*(1+d)
        g=off+h*np.arange(np.ceil((lo-off)/h),np.floor((hi-off)/h)+1)
        if g.size==0: empty+=1; continue
        m=np.abs(y[:,None]-g[None,:]).__truediv__(np.abs(y)[:,None]).mean(0)
        hits+= (np.argmin(m)==0)
    return hits/reps, empty/reps
d=0.1
print('(a) normal mu=100 c=0.5, delta=0.1, grid 50+100Z (h=100 > 2*delta*mu=20)')
for n in [100,1000,10000]:
    print('  n',n,'share selected=smallest, share I empty:',sel_share(lambda n: rng.normal(100,50,n),n,d,100.,50.))
print('(b) h=1, grid Z')
for name,draw in [('normal c=1',lambda n: rng.normal(100,100,n)),('normal c=0.25',lambda n: rng.normal(100,25,n)),('exponential (gamma c=1)',lambda n: rng.exponential(100,n))]:
    for n in [100,1000,10000]:
        print(' ',name,'n',n,sel_share(draw,n,d,1.,0.,reps=200))
