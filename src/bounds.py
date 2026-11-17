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
            lb += 1
            f_residual = I.fragility[el] - w_residual
    return lb

# ---------------------

def first_fit(I, order=None):
    """Pack elements into the first feasible bin according to the given order."""
    order = order or range(I.n_elements)
    bins = []  #List of bin[bin_weight, minimum_fragility, [item indexes]]
    for el in order: 
        for b in bins: #Try to fit the current element into the existing bins otherwise use a new bin
            if b[0] + I.weight[el] <= min(b[1], I.fragility[el]):
                b[0] += I.weight[el] 
                b[1] = min(b[1], I.fragility[el]) 
                b[2].append(el)
                break
        else:
            bins.append([I.weight[el], I.fragility[el], [el]])
    return [b[2] for b in bins] #Returns the bins' composition solution


def best_upper(I):
    """Return the best solution (the fewest list of bins) found by First Fit with three item orders"""
    n = I.n_elements
    orders = [
        list(range(n)),                                                          # Non-decreasing fragility (default instance ordering)
        sorted(range(n), key=lambda j: (-I.weight[j], I.fragility[j])),          # Non-increasing weight
        sorted(range(n), key=lambda j: I.fragility[j] / I.weight[j]),            # Non-decreasing fragility-to-weight ratio
    ]
    return min((first_fit(I, o) for o in orders), key=len)
