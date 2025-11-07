# models/optimization.py

import pulp 
from typing import Dict, Any

def optimize_routing(
    network: Any,
    trains: Dict[str, Dict[str, float]],
    predicted_delays: Dict[str, float]
) -> Dict[str, str]:
    """
    Simplistic routing optimizer:
    - `trains`: mapping train_id → { route_option: cost }
    - `predicted_delays`: mapping train_id → predicted delay
    Returns chosen route for each train.
    """
    prob = pulp.LpProblem("RailRouting", pulp.LpMinimize)

    decision_vars = {}
    for train_id, options in trains.items():
        for opt in options:
            var = pulp.LpVariable(f"x_{train_id}_{opt}", cat='Binary')
            decision_vars[(train_id, opt)] = var

    # Objective: minimize sum of predicted_delay + route_cost for each train
    objective = []
    for train_id, options in trains.items():
        for opt, cost in options.items():
            objective.append((predicted_delays.get(train_id, 0) + cost) * decision_vars[(train_id, opt)])
    prob += pulp.lpSum(objective)

    # Constraint: each train chooses exactly one option
    for train_id, options in trains.items():
        prob += pulp.lpSum([decision_vars[(train_id, opt)] for opt in options]) == 1

    prob.solve()

    plan = {}
    for (train_id, opt), var in decision_vars.items():
        if var.value() == 1:
            plan[train_id] = opt

    return plan
