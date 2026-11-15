import os, time

from models import Result

# ---------------------

def warm_values(n, warm):
    """Convert a list of bins into starting values (y, x) of the compact model.

    warm: list of bins, each bin a list of element indices (sorted-instance indices,
          NOT file positions), e.g. the output of best_upper().
    The "leader" of a bin is its element with the smallest index: because elements are
    sorted by fragility, that is the element with the smallest fragility, i.e. the
    element i with y_i = 1; every other element j of the bin gets x_{j,i} = 1.
    Returns val_y (list) and val_x (dict) covering ALL variables, so the start is complete.
    """
    val_y = [0] * n
    val_x = {(j, i): 0 for i in range(n) for j in range(i + 1, n)}
    for b in warm:
        lead = min(b)
        val_y[lead] = 1
        for j in b:
            if j != lead:
                val_x[j, lead] = 1
    return val_y, val_x

# ---------------------

def solve_gurobi(I, time_limit=300, warm=None, lb=None, log=False):
    """Solve the compact model with Gurobi and return objective information"""

    # imported here only when needed, to avoid requiring Gurobi for the whole project
    import gurobipy as gp
    from gurobipy import GRB

    t0 = time.time()

    n = I.n_elements
    w = I.weight 
    f = I.fragility

    m = gp.Model("bppfo")
    m.Params.TimeLimit = time_limit
    m.Params.OutputFlag = int(log)

    # y[i] selects i as a bin leader (is the item with smallest fragility in the bin)
    y = m.addVars(n, vtype=GRB.BINARY, name="y")
    # x[j, i] = 1 if item j is assigned to the bin having item i as item with smallest fragility
    x = m.addVars([(j, i) for i in range(n) for j in range(i + 1, n)], vtype=GRB.BINARY, name="x")
    
    # Minimize the number of selected leaders, hence the number of bins -> (2)
    m.setObjective(y.sum(), GRB.MINIMIZE)
    
    # Each element is either a leader or assigned to exactly one earlier leader -> (3)
    for j in range(n):                                                            
        m.addConstr(y[j] + gp.quicksum(x[j, i] for i in range(j)) == 1)
    
    # The sum of the weights of the items packed in a bin does not exceed 
    # the smallest fragility in the bin (leader's bin) -> (4)
    for i in range(n):
        m.addConstr(gp.quicksum(w[j] * x[j, i] for j in range(i + 1, n)) <= (f[i] - w[i]) * y[i])
    
    # An assignment is possible only when its target is an active leader -> (5)
    # These constraints are used to tighten the model linear relaxation.
    for (j, i) in x.keys():
        m.addConstr(x[j, i] <= y[i])

    # Tighten the search with a valid lower bound
    if lb: m.addConstr(y.sum() >= lb)

    if warm:  # MIP start COMPLETO: tutte le variabili
        val_y, val_x = warm_values(n, warm)
        for i in range(n): y[i].Start = val_y[i]
        for k, v in x.items(): v.Start = val_x[k]
    
    m.optimize()

    names = {GRB.OPTIMAL: "OPTIMAL", GRB.TIME_LIMIT: "TIME_LIMIT", GRB.INFEASIBLE: "INFEASIBLE"}

    # check if a solution was found
    if m.SolCount > 0:  value = m.ObjVal
    else:               value = -1.0

    # check if the bound is defined
    if m.Status in (GRB.OPTIMAL, GRB.TIME_LIMIT):   bound = m.ObjBound
    else:                                           bound = -1.0

    return Result("Gurobi", value, bound, names.get(m.Status, str(m.Status)), time.time() - t0)


# ---------------------

def solve_cpsat(I, time_limit=300, workers=None, warm=None, lb=None, log=False):
    """Solve the compact model with CP-SAT and return objective information."""

    # imported here only when needed, to avoid requiring OR-Tools for the whole project
    from ortools.sat.python import cp_model

    t0 = time.time();
    
    n = I.n_elements
    w = I.weight 
    f = I.fragility
    
    m = cp_model.CpModel()

    # y[i] selects i as a bin leader (is the item with smallest fragility in the bin)
    y = [m.NewBoolVar(f"y{i}") for i in range(n)]
    # x[j, i] = 1 if item j is assigned to the bin having item i as item with smallest fragility
    x = {(j, i): m.NewBoolVar(f"x{j}_{i}") for i in range(n) for j in range(i + 1, n)}

    # Minimize the number of active leaders -> (2)
    m.Minimize(sum(y))
    
    # Each element is either a leader or assigned to exactly one earlier leader -> (3)
    for j in range(n):
        m.AddExactlyOne([y[j]] + [x[j, i] for i in range(j)])
    
    # Enforce the leader's residual-fragility constraint through a linear form  -> (4)
    for i in range(n - 1):
        m.Add(sum(w[j] * x[j, i] for j in range(i + 1, n)) <= (f[i] - w[i]) * y[i])
    
    # An assignment can activate only its target leader -> (5)
    for (j, i), v in x.items():
        m.AddImplication(v, y[i])

    # Tighten the search with a valid lower bound and the heuristic upper bound
    if lb: m.Add(sum(y) >= lb)
    if warm: m.Add(sum(y) <= len(warm))
    
    if warm:
        val_y, val_x = warm_values(n, warm)
        for i in range(n): m.AddHint(y[i], val_y[i])
        for k, v in x.items(): m.AddHint(v, val_x[k])
    
    s = cp_model.CpSolver()
    s.parameters.max_time_in_seconds = time_limit
    s.parameters.num_workers = workers or os.cpu_count() or 8
    s.parameters.log_search_progress = log
    st = s.Solve(m)

    if st == cp_model.MODEL_INVALID:
        print("CP-SAT model invalid:", m.Validate())    # tells exactly what is wrong
    
    has_solution = st in (cp_model.OPTIMAL, cp_model.FEASIBLE)
    has_bound = st in (cp_model.OPTIMAL, cp_model.FEASIBLE, cp_model.UNKNOWN)

    # check if a solution was found
    if has_solution:    value = s.ObjectiveValue()
    else:               value = -1.0

    # check if the bound is defined
    if has_bound:       bound = s.BestObjectiveBound()
    else:               bound = -1.0

    return Result("CP-SAT", value, bound, s.StatusName(st), time.time() - t0)