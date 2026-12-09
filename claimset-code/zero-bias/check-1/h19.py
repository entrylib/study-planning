# H19: ties make "the minimiser moved into the interval" ill-defined, and the selected forecast can be far from it.
import numpy as np
y = np.array([1.0, 3.0]); ybar = y.mean(); delta = 0.5; h = 0.1
grid = np.round(np.arange(0, 5 + h/2, h), 10)
adm = grid[(grid >= ybar*(1-delta)-1e-12) & (grid <= ybar*(1+delta)+1e-12)]
mae = np.array([np.mean(np.abs(y-g)) for g in adm])
ties = adm[np.isclose(mae, mae.min())]
print("admissible interval", ybar*(1-delta), ybar*(1+delta), "; MAE minimisers among admissible grid points:", ties.min(), "...", ties.max(), f"({len(ties)} tied)")
print("np.argmin picks", adm[np.argmin(mae)], "; the conventional median (midpoint) is", np.median(y), "-> distance", abs(adm[np.argmin(mae)]-np.median(y)), "> h =", h)
# MAPE with a zero actual in the test set: every candidate is infinite
y2 = np.array([0.0, 2.0, 4.0]); ybar2 = y2.mean()
with np.errstate(divide='ignore'):
    mape = [np.mean(np.abs(y2-g)/np.abs(y2)) for g in np.arange(1.0, 3.01, 0.5)]
print("MAPE with a zero actual:", mape)
# delta = 0 and ybar off the grid: no admissible candidate
y3 = np.array([1.0, 2.0, 2.05]); yb3 = y3.mean()
print("delta=0, ybar =", yb3, "on grid of step 0.1?", np.any(np.isclose(np.arange(0,5,0.1), yb3)))
