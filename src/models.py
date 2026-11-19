from dataclasses import dataclass, field

# ---------------------

@dataclass
class Instance:
    file_name: str
    n_elements: int
    C: int              # start capacity of BPP -> it is not needed for the model
    weight: list
    fragility: list
    elements_file_position: list

# ---------------------

@dataclass
class Result:
    solver: str
    sol_n_bin: float = -1.0         # number of bins in the best solution found (-1.0 = no solution)
    l_bound: float = -1.0           # lower bound found by the solver (-1.0 = not available)
    status: str = "None"            # status of the solution: HEURISTIC, OPTIMAL, TIME_LIMIT, INFEASIBLE, None
    time: float = 0.0
    bin_composition: list[list[int]] = field(default_factory=list)    # composition of the best solution found (list of bins, each bin is a list of item indexes)