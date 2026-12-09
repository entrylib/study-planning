# R8 (c): "A forecast with zero percentage bias is biased downwards, the more so the larger the CV" -- not a function of CV.
import numpy as np
def two_point(c, q):  # mean 1, CV c, P(high) = q
    lo = 1 - c*np.sqrt(q/(1-q)); hi = 1 + c*np.sqrt((1-q)/q)
    hm = 1/((1-q)/lo + q/hi)
    return lo, hi, hm
for c, q in ((0.5, 0.5), (0.6, 0.1)):
    lo, hi, hm = two_point(c, q)
    m = (1-q)*lo+q*hi; sd = np.sqrt((1-q)*(lo-m)**2+q*(hi-m)**2)
    print(f"CV {sd/m:.3f}: values {lo:.4f},{hi:.4f} probs {1-q},{q}; harmonic mean {hm:.4f}, relative bias {hm-1:+.4f}")
