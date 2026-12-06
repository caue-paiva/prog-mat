"""Mesmo modelo linear binário, com APIs nativas de Gurobi e SCIP."""
import math
from time import perf_counter
from .heuristic import ffd
from .validation import validate


def finite(value):
    if math.isfinite(value) and abs(value) < 1e19:
        return float(value)
    return None


def solve(instance, method, time_limit=10, reduce=True, log_path=None):
    if method not in ('gurobi', 'scip'):
        raise ValueError('Solver deve ser gurobi ou scip')
    if not math.isfinite(time_limit) or time_limit <= 0:
        raise ValueError('Limite de tempo deve ser positivo e finito')
    start = perf_counter()
    result = dict(
        instance_id=instance.id, method=method, status='error', raw_status=None,
        objective=None, bins=[], lower_bound=None, native_gap=None, gap_percent=None,
        build_seconds=None, optimization_seconds=None, total_seconds=None, validated=False,
        parameters=dict(time_limit=time_limit, threads=1, seed=0, mip_gap=0,
                        reduce_candidates=reduce, warm_start=False),
    )
    if not instance.items:
        result.update(
            status='optimal', raw_status='empty_instance_convention', objective=0,
            lower_bound=0, native_gap=0, gap_percent=0, build_seconds=0,
            optimization_seconds=0, total_seconds=perf_counter() - start, validated=True,
        )
        return result
    model = None
    env = None
    try:
        if method == 'gurobi':
            import gurobipy as gp
            env = gp.Env(empty=True)
            env.setParam('OutputFlag', 0)
            env.start()
            model = gp.Model('survival', env=env)
            model.Params.TimeLimit = time_limit
            model.Params.Threads = 1
            model.Params.Seed = 0
            model.Params.MIPGap = 0
            model.Params.MIPGapAbs = 0
            if log_path:
                model.Params.OutputFlag = 1
                model.Params.LogToConsole = 0
                model.Params.LogFile = str(log_path)
            binary_type = gp.GRB.BINARY
            minimize = gp.GRB.MINIMIZE
            add_constraint = model.addConstr
            quicksum = gp.quicksum
            result['version'] = '.'.join(map(str, gp.gurobi.version()))
        else:
            import pyscipopt as sc
            model = sc.Model('survival')
            model.hideOutput()
            model.setRealParam('limits/time', time_limit)
            model.setRealParam('limits/gap', 0)
            model.setRealParam('limits/absgap', 0)
            model.setIntParam('parallel/maxnthreads', 1)
            model.setIntParam('randomization/randomseedshift', 0)
            if log_path:
                model.setLogfile(str(log_path))
            binary_type = 'B'
            minimize = 'minimize'
            add_constraint = model.addCons
            quicksum = sc.quicksum
            version = f'{model.getMajorVersion()}.{model.getMinorVersion()}.{model.getTechVersion()}'
            result['version'] = f'PySCIPOpt {sc.__version__}; SCIP {version}'

        # Uma solução factível com U baús permite considerar só os U maiores.
        chests = list(instance.chests)
        if reduce:
            upper_bound = ffd(instance)['objective']
            if upper_bound is not None:
                chests.sort(key=lambda chest: -chest['capacity'])
                chests = chests[:upper_bound]

        n, m = len(instance.items), len(chests)
        result['candidate_chests'] = m

        x = {}
        for i, item in enumerate(instance.items):
            for j, chest in enumerate(chests):
                fits = item['size'] <= chest['capacity']
                x[i, j] = model.addVar(vtype=binary_type, ub=int(fits), name=f'x_{i}_{j}')
        y = {j: model.addVar(vtype=binary_type, ub=1, name=f'y_{j}') for j in range(m)}
        model.setObjective(quicksum(y.values()), minimize)

        # Cada item entra em exatamente um baú.
        for i in range(n):
            add_constraint(quicksum(x[i, j] for j in range(m)) == 1, name=f'assign_{i}')

        for j, chest in enumerate(chests):
            load = quicksum(item['size'] * x[i, j] for i, item in enumerate(instance.items))
            add_constraint(load <= chest['capacity'] * y[j], name=f'capacity_{j}')
            add_constraint(y[j] <= quicksum(x[i, j] for i in range(n)), name=f'nonempty_{j}')
            for i in range(n):
                add_constraint(x[i, j] <= y[j], name=f'link_{i}_{j}')

        # Pares incompatíveis não podem ocupar o mesmo baú.
        item_index = {item['id']: i for i, item in enumerate(instance.items)}
        pairs = sorted(tuple(sorted(pair)) for pair in instance.conflicts)
        for e, (first, second) in enumerate(pairs):
            i, h = item_index[first], item_index[second]
            for j in range(m):
                add_constraint(x[i, j] + x[h, j] <= 1, name=f'conflict_{e}_{j}')

        # Baús de mesma capacidade são intercambiáveis no modelo.
        last_by_capacity = {}
        for j, chest in enumerate(chests):
            capacity = chest['capacity']
            if capacity in last_by_capacity:
                add_constraint(y[last_by_capacity[capacity]] >= y[j], name=f'symmetry_{j}')
            last_by_capacity[capacity] = j

        result['build_seconds'] = perf_counter() - start
        model.optimize()
        if method == 'gurobi':
            raw = model.Status
            has_solution = model.SolCount > 0
            optimal, infeasible = raw == gp.GRB.OPTIMAL, raw == gp.GRB.INFEASIBLE
            result['raw_status'] = raw
            result['optimization_seconds'] = model.Runtime
            result['lower_bound'] = finite(model.ObjBound) if not infeasible else None
            if has_solution:
                objective, gap, value = model.ObjVal, model.MIPGap, lambda variable: variable.X
        else:
            raw = str(model.getStatus())
            has_solution = model.getNSols() > 0
            optimal, infeasible = raw == 'optimal', raw == 'infeasible'
            result['raw_status'] = raw
            result['optimization_seconds'] = model.getSolvingTime()
            result['lower_bound'] = finite(model.getDualbound()) if not infeasible else None
            if has_solution:
                objective, gap, value = model.getObjVal(), model.getGap(), model.getVal
        if optimal:
            result['status'] = 'optimal'
        elif infeasible:
            result['status'] = 'infeasible'
        else:
            result['status'] = 'feasible' if has_solution else 'no_solution'

        if has_solution:
            result['objective'] = round(objective)
            result['native_gap'] = finite(gap)
            for j, chest in enumerate(chests):
                allocated = [item for i, item in enumerate(instance.items) if value(x[i, j]) > 0.5]
                if (value(y[j]) > 0.5) != bool(allocated):
                    raise RuntimeError('Ativação inconsistente')
                if allocated:
                    result['bins'].append(dict(
                        chest_id=chest['id'],
                        items=[item['id'] for item in allocated],
                        load=sum(item['size'] for item in allocated),
                    ))
            lb = result['lower_bound']
            if lb is not None:
                result['gap_percent'] = 100 * max(0, objective - lb) / max(abs(objective), 1)
            result['validated'] = validate(instance, result)
    except ImportError as exc:
        result.update(status='unavailable', error=str(exc))
    except Exception as exc:
        # Os códigos 10009 e 10010 são falhas de licença do Gurobi.
        code = getattr(exc, 'errno', None)
        unavailable = method == 'gurobi' and code in (10009, 10010)
        result.update(status='unavailable' if unavailable else 'error', error=str(exc), error_code=code,
                      objective=None, bins=[], validated=False)
    finally:
        result['total_seconds'] = perf_counter() - start
        if model is not None:
            if method == 'gurobi':
                model.dispose()
            else:
                model.freeProb()
        if env is not None:
            env.dispose()
    return result
