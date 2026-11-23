import math

# ---------------------

def L1(I): 
    """Return the basic lower bound from the total weight-to-fragility ratio"""
    el_sum = 0
    for w, f in zip(I.weight, I.fragility):
        el_sum += (w / f)
        
    return math.ceil(el_sum)

def L2(I):  
    """Return the fractional lower bound obtained by sequential bin filling"""
    lb = 1
    f_residual = I.fragility[0] - I.weight[0]  # Remaining capacity of the current bin.
    for el in range(1, I.n_elements):
        # Place the element in the current bin when its residual capacity is enough.
        if I.weight[el] <= f_residual:
            f_residual -= I.weight[el]
        # Otherwise, close the current bin and open the next one.
        else:
            w_residual = I.weight[el] - f_residual
            f_residual = I.fragility[el] - w_residual
            lb += 1

    return lb
