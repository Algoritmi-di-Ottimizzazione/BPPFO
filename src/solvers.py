import time

from models import Result

# ---------------------

def first_fit(I, order=None):
    """Pack elements into the first feasible bin according to the given order."""
    order = order or range(I.n_elements)
    bins = []  # List of bin[bin_weight, minimum_fragility, [item indexes]]
    for el in order: 
        for b in bins: # Try to fit the current element into the existing bins otherwise use a new bin
            if b[0] + I.weight[el] <= min(b[1], I.fragility[el]):
                b[0] += I.weight[el] 
                b[1] = min(b[1], I.fragility[el]) 
                b[2].append(el)
                break
        else:
            bins.append([I.weight[el], I.fragility[el], [el]])
    return [b[2] for b in bins] # Returns the bins' composition solution


def best_upper(I, lb):
    """Return the best solution (the fewest list of bins) found by First Fit with three item orders"""

    t0 = time.time()

    n = I.n_elements
    orders = [
        list(range(n)),                                                          # Non-decreasing fragility (default instance ordering)
        sorted(range(n), key=lambda j: (-I.weight[j], I.fragility[j])),          # Non-increasing weight
        sorted(range(n), key=lambda j: I.fragility[j] / I.weight[j]),            # Non-decreasing fragility-to-weight ratio
    ]
    
    bf_sol = min((first_fit(I, o) for o in orders), key=len)
    return Result("Best Upper First Fit", len(bf_sol), lb, "HEURISTIC", time.time() - t0, bf_sol)

# ---------------------

def warm_values(n_elements, warm):
    """Maps a heuristic bin partition into complete warm-start values for the compact model.

    In the compact formulation, items are sorted by non-decreasing fragility.
    For each bin:
      - The item with the smallest index is the bin "leader" (y[i] = 1), representing
        the item with the minimum fragility that determines the bin's capacity.
      - Every other item j in the bin is assigned to its leader (x[j, i] = 1, where j > i).

    All remaining decision variables are explicitly set to 0 so the start is complete,
    allowing Gurobi (MIP start) and CP-SAT (search hints) to immediately evaluate a full
    feasible solution.

    Args:
        n_elements (int): Total number of items in the problem instance.
        warm (list[list[int]]): Initial feasible partition of items into bins (e.g. from best_upper).

    Returns:
        tuple[list[int], dict[tuple[int, int], int]]:
            - val_y: Full assignment list for leader indicators y[i].
            - val_x: Full assignment dict for item-to-leader variables x[j, i] for all j > i.
    """
    val_y = [0] * n_elements
    val_x = {(j, i): 0 for i in range(n_elements) for j in range(i + 1, n_elements)}
    for b in warm:
        lead = min(b)
        val_y[lead] = 1
        for j in b:
            if j != lead:
                val_x[j, lead] = 1
    return val_y, val_x

# ---------------------

def solve_gurobi(I, time_limit=300, warm=None, lb=None, log=False, workers=1):
    """Solves the compact BPPFO formulation using Gurobi.

    Builds and optimizes the 0-1 Integer Linear Programming (ILP) model:
      - Objective: Minimize the total number of active bin leaders (sum(y)).
      - Assignment: Each item is either a leader or assigned to a preceding leader.
      - Capacity: Cumulative assigned weight cannot exceed the leader's residual fragility.
      - Relaxation tightening: x[j, i] <= y[i] and optional lower bound cut sum(y) >= lb.
      - Warm start: Complete variable assignment (y.Start, x.Start) if provided.

    Args:
        I (Instance): Problem instance containing sorted weights and fragilities.
        time_limit (int, optional): Maximum solver execution time in seconds. Defaults to 300.
        warm (list[list[int]], optional): Feasible initial solution for MIP start. Defaults to None.
        lb (float, optional): Valid lower bound to prune the search space. Defaults to None.
        log (bool, optional): Whether to display Gurobi solver output. Defaults to False.
        workers (int, optional): Number of parallel threads for Gurobi (defaults 1 or to CPU count).

    Returns:
        Result: Solution summary containing solver name, best objective value,
                best lower bound, termination status, and elapsed runtime.
    """

    # Deferred import so Gurobi is only required when invoked
    import gurobipy as gp
    from gurobipy import GRB

    t0 = time.time()

    n = I.n_elements
    w = I.weight 
    f = I.fragility

    m = gp.Model("bppfo")
    m.Params.TimeLimit = time_limit
    m.Params.Threads = workers or 1
    m.Params.OutputFlag = int(log)

    # y[i] = 1 if item i is chosen as bin leader (smallest fragility item)
    y = m.addVars(n, vtype=GRB.BINARY, name="y")
    # x[j, i] = 1 if item j is assigned to bin leader i (j > i)
    x = m.addVars([(j, i) for i in range(n) for j in range(i + 1, n)], vtype=GRB.BINARY, name="x")
    
    # Objective: minimize total open bins -> (2)
    m.setObjective(y.sum(), GRB.MINIMIZE)
    
    # Partitioning constraint: each item is a leader or assigned to an earlier leader -> (3)
    for j in range(n):                                                            
        m.addConstr(y[j] + gp.quicksum(x[j, i] for i in range(j)) == 1)
    
    # Capacity constraint: total weight <= leader's residual fragility -> (4)
    for i in range(n):
        m.addConstr(gp.quicksum(w[j] * x[j, i] for j in range(i + 1, n)) <= (f[i] - w[i]) * y[i])
    
    # Linking constraints: x[j, i] <= y[i] -> (5)
    for (j, i) in x.keys():
        m.addConstr(x[j, i] <= y[i])

    # Apply lower bound cut
    if lb: m.addConstr(y.sum() >= lb)

    # Inject complete MIP warm start + heuristic upper bound cut
    if warm:
        m.addConstr(y.sum() <= len(warm))

        val_y, val_x = warm_values(n, warm)
        for i in range(n): y[i].Start = val_y[i]
        for k, v in x.items(): v.Start = val_x[k]
    
    m.optimize()

    names = {GRB.OPTIMAL: "OPTIMAL", GRB.TIME_LIMIT: "TIME_LIMIT", GRB.INFEASIBLE: "INFEASIBLE"}

    value = m.ObjVal if m.SolCount > 0 else -1.0
    bound = m.ObjBound if m.Status in (GRB.OPTIMAL, GRB.TIME_LIMIT) else -1.0

    return Result("Gurobi", value, bound, names.get(m.Status, str(m.Status)), time.time() - t0)


# ---------------------

def solve_cpsat(I, time_limit=300, warm=None, lb=None, log=False, workers=1):
    """Solves the compact BPPFO formulation using OR-Tools CP-SAT.

    Formulates and solves the problem as a Constraint Programming (CP) model:
      - Objective: Minimize the sum of active leader Boolean variables.
      - Partitioning: AddExactlyOne ensures every item is a leader or assigned to an earlier leader.
      - Capacity: Linear constraint enforcing bin weight against leader residual fragility.
      - Tightening: Implication constraints (x[j, i] => y[i]), lower bound cut (sum(y) >= lb),
        and heuristic upper bound cut (sum(y) <= len(warm)).
      - Hints: Search guidance through AddHint on all decision variables when warm is provided.

    Args:
        I (Instance): Problem instance containing sorted weights and fragilities.
        time_limit (int, optional): Maximum solver execution time in seconds. Defaults to 300.
        warm (list[list[int]], optional): Feasible initial solution for hints and UB cutoff. Defaults to None.
        lb (float, optional): Valid lower bound to prune the search space. Defaults to None.
        log (bool, optional): Whether to print CP-SAT search progress. Defaults to False.
        workers (int, optional): Number of parallel search workers (defaults 1 or to CPU count).

    Returns:
        Result: Solution summary containing solver name, best objective value,
                best bound, solver status, and elapsed runtime.
    """
    # Deferred import so OR-Tools is only required when invoked
    from ortools.sat.python import cp_model

    t0 = time.time()
    
    n = I.n_elements
    w = I.weight 
    f = I.fragility
    
    m = cp_model.CpModel()

    # y[i] = 1 if item i is chosen as bin leader (smallest fragility item)
    y = [m.NewBoolVar(f"y{i}") for i in range(n)]
    # x[j, i] = 1 if item j is assigned to bin leader i (j > i)
    x = {(j, i): m.NewBoolVar(f"x{j}_{i}") for i in range(n) for j in range(i + 1, n)}

    # Objective: minimize total open bins -> (2)
    m.Minimize(sum(y))
    
    # Partitioning constraint: each item is a leader or assigned to an earlier leader -> (3)
    for j in range(n):
        m.AddExactlyOne([y[j]] + [x[j, i] for i in range(j)])
    
    # Capacity constraint: total weight <= leader's residual fragility -> (4)
    for i in range(n - 1):
        m.Add(sum(w[j] * x[j, i] for j in range(i + 1, n)) <= (f[i] - w[i]) * y[i])
    
    # Linking constraints: x[j, i] => y[i] -> (5)
    for (j, i), v in x.items():
        m.AddImplication(v, y[i])

    # Apply lower bound cut
    if lb: m.Add(sum(y) >= lb)
    
    # Inject complete search hints + heuristic upper bound cut
    if warm:
        m.Add(sum(y) <= len(warm))

        val_y, val_x = warm_values(n, warm)
        for i in range(n): m.AddHint(y[i], val_y[i])
        for k, v in x.items(): m.AddHint(v, val_x[k])
    
    s = cp_model.CpSolver()
    s.parameters.max_time_in_seconds = time_limit
    s.parameters.num_workers = workers or 1
    s.parameters.log_search_progress = log
    st = s.Solve(m)

    if st == cp_model.MODEL_INVALID:
        print("CP-SAT model invalid:", m.Validate())
    
    has_solution = st in (cp_model.OPTIMAL, cp_model.FEASIBLE)
    has_bound = st in (cp_model.OPTIMAL, cp_model.FEASIBLE, cp_model.UNKNOWN)

    value = s.ObjectiveValue() if has_solution else -1.0
    bound = s.BestObjectiveBound() if has_bound else -1.0

    return Result("CP-SAT", value, bound, s.StatusName(st), time.time() - t0)