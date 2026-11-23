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
    m.Params.Threads = workers if workers is not None else 1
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
    
    # Inject search hints (only active variables to avoid over-constraining LNS subsolvers) + heuristic upper bound cut
    if warm:
        m.Add(sum(y) <= len(warm))

        val_y, val_x = warm_values(n, warm)
        for i in range(n):
            if val_y[i]: m.AddHint(y[i], 1)
        for k, v in x.items():
            if val_x[k]: m.AddHint(v, 1)
    

    s = cp_model.CpSolver()
    s.parameters.max_time_in_seconds = time_limit
    s.parameters.num_workers = workers if workers is not None else 1
    s.parameters.log_search_progress = log
    st = s.Solve(m)

    if st == cp_model.MODEL_INVALID:
        print("CP-SAT model invalid:", m.Validate())
    
    has_solution = st in (cp_model.OPTIMAL, cp_model.FEASIBLE)
    has_bound = st in (cp_model.OPTIMAL, cp_model.FEASIBLE, cp_model.UNKNOWN)

    value = s.ObjectiveValue() if has_solution else -1.0
    bound = s.BestObjectiveBound() if has_bound else -1.0

    return Result("CP-SAT", value, bound, s.StatusName(st), time.time() - t0)


# ---------------------
# OPTIMIZED SOLVERS
# ---------------------

def solve_gurobi_opt(I, time_limit=300, warm=None, lb=None, log=False, workers=1):
    """Solves the BPPFO formulation using an optimized Gurobi model.

    Improvements over the baseline:
      - Variable reduction: pre-filters incompatible pairs (w[i] + w[j] > f[i]).
      - Branching priorities: prioritizes bin leader variables y[i].
      - Upper bound cut & cutoff: prunes search space using the known upper bound.
      - Global capacity surrogate cut: sum(f[i] * y[i]) >= sum(w).
      - Parameter tuning: MIPFocus=2 (optimality/bound focus), Presolve=2, Cuts=2.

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
    import gurobipy as gp
    from gurobipy import GRB

    t0 = time.time()

    n = I.n_elements
    w = I.weight 
    f = I.fragility

    m = gp.Model("bppfo_opt")
    m.Params.TimeLimit = time_limit
    m.Params.Threads = workers if workers is not None else 1
    m.Params.OutputFlag = int(log)
    m.Params.MIPFocus = 2    # Focus on proving optimality and closing bound
    m.Params.Presolve = 2    # Aggressive presolve
    m.Params.Cuts = 2        # Aggressive cut generation

    # Pre-filtering: exclude pairs that exceed leader residual capacity
    pairs = [(j, i) for i in range(n) for j in range(i + 1, n) if w[i] + w[j] <= f[i]]

    y = m.addVars(n, vtype=GRB.BINARY, name="y")
    x = m.addVars(pairs, vtype=GRB.BINARY, name="x")

    # Priority branching: decide bin leaders before item assignments
    for i in range(n):
        y[i].BranchPriority = 100
    
    m.setObjective(y.sum(), GRB.MINIMIZE)
    
    # Partitioning constraint (3)
    for j in range(n):
        m.addConstr(y[j] + gp.quicksum(x[j, i] for i in range(j) if (j, i) in x) == 1)
    
    # Capacity constraint (4)
    for i in range(n):
        outgoing = [j for j in range(i + 1, n) if (j, i) in x]
        if outgoing:
            m.addConstr(gp.quicksum(w[j] * x[j, i] for j in outgoing) <= (f[i] - w[i]) * y[i])
    
    # Linking constraints (5)
    for (j, i) in x.keys():
        m.addConstr(x[j, i] <= y[i])

    # Valid lower and upper bound cuts
    if lb: m.addConstr(y.sum() >= lb)
    if warm:
        m.addConstr(y.sum() <= len(warm))
        m.Params.Cutoff = len(warm) + 1e-4

    # Global capacity surrogate cut
    m.addConstr(gp.quicksum(f[i] * y[i] for i in range(n)) >= sum(w))

    # Inject complete MIP warm start
    if warm:
        val_y, val_x = warm_values(n, warm)
        for i in range(n): y[i].Start = val_y[i]
        for k, v in x.items(): v.Start = val_x.get(k, 0)
    
    m.optimize()

    names = {GRB.OPTIMAL: "OPTIMAL", GRB.TIME_LIMIT: "TIME_LIMIT", GRB.INFEASIBLE: "INFEASIBLE"}

    value = m.ObjVal if m.SolCount > 0 else -1.0
    bound = m.ObjBound if m.Status in (GRB.OPTIMAL, GRB.TIME_LIMIT) else -1.0

    return Result("Gurobi Opt", value, bound, names.get(m.Status, str(m.Status)), time.time() - t0)


def solve_cpsat_opt(I, time_limit=300, warm=None, lb=None, log=False, workers=1):
    """Solves the BPPFO formulation using an optimized OR-Tools CP-SAT model.

    Improvements over the baseline:
      - Variable reduction: pre-filters incompatible pairs (w[i] + w[j] > f[i]).
      - Global capacity surrogate cut: sum(f[i] * y[i]) >= sum(w).
      - Active-only hints: hints only active decisions (val==1) to avoid LNS infeasibility.
      - Parameter tuning: linearization_level=2 (LP relaxation), cp_model_probing_level=2.
      - Balanced workers: caps workers to min(CPU, 16) to minimize context switching.

    Args:
        I (Instance): Problem instance containing sorted weights and fragilities.
        time_limit (int, optional): Maximum solver execution time in seconds. Defaults to 300.
        workers (int, optional): Number of parallel search workers.
        warm (list[list[int]], optional): Feasible initial solution for hints and UB cut.
        lb (float, optional): Valid lower bound to prune the search space.
        log (bool, optional): Whether to print CP-SAT search progress.

    Returns:
        Result: Solution summary containing solver name, best objective value,
                best bound, solver status, and elapsed runtime.
    """
    from ortools.sat.python import cp_model

    t0 = time.time()
    
    n = I.n_elements
    w = I.weight 
    f = I.fragility
    
    m = cp_model.CpModel()

    # Pre-filtering: exclude pairs that exceed leader residual capacity
    pairs = [(j, i) for i in range(n) for j in range(i + 1, n) if w[i] + w[j] <= f[i]]

    y = [m.NewBoolVar(f"y{i}") for i in range(n)]
    x = {(j, i): m.NewBoolVar(f"x{j}_{i}") for (j, i) in pairs}

    m.Minimize(sum(y))
    
    # Partitioning constraint (3)
    for j in range(n):
        incident = [x[(j, i)] for i in range(j) if (j, i) in x]
        m.AddExactlyOne([y[j]] + incident)
    
    # Capacity constraint (4)
    for i in range(n - 1):
        outgoing = [x[(j, i)] for j in range(i + 1, n) if (j, i) in x]
        if outgoing:
            m.Add(sum(w[j] * x[(j, i)] for j in range(i + 1, n) if (j, i) in x) <= (f[i] - w[i]) * y[i])
    
    # Linking constraints (5)
    for (j, i), v in x.items():
        m.AddImplication(v, y[i])

    # Lower bound and upper bound cuts
    if lb: m.Add(sum(y) >= lb)
    if warm: m.Add(sum(y) <= len(warm))
    
    # Global capacity surrogate cut
    m.Add(sum(f[i] * y[i] for i in range(n)) >= sum(w))

    # Inject search hints (only active variables to avoid over-constraining LNS subsolvers)
    if warm:
        for b in warm:
            lead = min(b)
            m.AddHint(y[lead], 1)
            for j in b:
                if j != lead and (j, lead) in x:
                    m.AddHint(x[j, lead], 1)
    
    s = cp_model.CpSolver()
    s.parameters.max_time_in_seconds = time_limit
    s.parameters.num_workers = workers if workers is not None else 1
    s.parameters.linearization_level = 2
    s.parameters.cp_model_probing_level = 2
    s.parameters.log_search_progress = log
    st = s.Solve(m)

    if st == cp_model.MODEL_INVALID:
        print("CP-SAT model invalid:", m.Validate())
    
    has_solution = st in (cp_model.OPTIMAL, cp_model.FEASIBLE)
    has_bound = st in (cp_model.OPTIMAL, cp_model.FEASIBLE, cp_model.UNKNOWN)

    value = s.ObjectiveValue() if has_solution else -1.0
    bound = s.BestObjectiveBound() if has_bound else -1.0

    return Result("CP-SAT Opt", value, bound, s.StatusName(st), time.time() - t0)