from pathlib import Path

from models import Instance

# ---------------------

def read_bppfi(path):
    """Read an instance file and return its elements ordered for the model"""
    items_parser = Path(path).read_text().split()
    n = int(items_parser[0])
    C = int(items_parser[1])

    # Number of sol_n_bins expected after the header
    total_items = 2 + 2 * n
    # Parse each element as a weight-fragility pair
    vals = list(map(int, items_parser[2:total_items]))

    assert len(vals) == 2 * n, "malformed file"

    # List of elements, where an element is composed by his weight, fragility and file position
    elements = [(vals[2*i], vals[2*i+1], i) for i in range(n)]

    assert all(weight <= fragility for weight, fragility, _ in elements)

    # Sort by non-decreasing fragility and, on ties, by non-increasing weight.
    elements.sort(key=lambda t: (t[1], -t[0]))

    return Instance(Path(path).stem, n, C, 
                    [t[0] for t in elements], [t[1] for t in elements], [t[2] for t in elements])

# ---------------------

def check(I, bins):
    """Check every element exactly once and, in every bin, sum of weights <= minimum fragility."""
    if any(len(b) == 0 for b in bins): return False
    seen = sorted(j for b in bins for j in b)
    return seen == list(range(I.n_elements)) and all(
        sum(I.weight[j] for j in b) <= min(I.fragility[j] for j in b) for b in bins)

# ---------------------

def gap(r):
    """Percentage gap between the solution found and the lower bound, as a string.

        gap = 100 * (sol_n_bin - l_bound) / sol_n_bin

    0.00% means optimality is proven (sol_n_bin == l_bound). The larger the gap, the less
    the solver knows about how far the solution is from the optimum.
    Returns "-" when sol_n_bin or l_bound is missing (-1.0).
    """
    if r.sol_n_bin <= 0 or r.l_bound < 0: return "None"
    gap_percent = 100 * (r.sol_n_bin - r.l_bound) / r.sol_n_bin
    return f"{max(gap_percent, 0.0):.2f}%" # Returns the gap percentage or 0 if the value is negative