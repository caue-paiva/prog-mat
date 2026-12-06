from time import perf_counter
from .validation import validate, volume_bound


def ffd(instance):
    start = perf_counter()
    items = sorted(instance.items, key=lambda item: -item['size'])
    available = iter(sorted(instance.chests, key=lambda chest: -chest['capacity']))
    opened = []
    complete = True
    for item in items:
        for chest, allocation in opened:
            fits = allocation['load'] + item['size'] <= chest['capacity']
            if not fits:
                continue
            compatible = all(
                frozenset((item['id'], other)) not in instance.conflicts
                for other in allocation['items']
            )
            if compatible:
                break
        else:
            # Se o maior baú fechado não serve, nenhum dos demais serve.
            chest = next(available, None)
            if chest is None or item['size'] > chest['capacity']:
                complete = False
                break
            allocation = {'chest_id': chest['id'], 'items': [], 'load': 0}
            opened.append((chest, allocation))
        allocation['items'].append(item['id'])
        allocation['load'] += item['size']

    bins = [allocation for _, allocation in opened] if complete else []
    bound = volume_bound(instance)
    objective = len(bins) if complete else None
    distance = None
    if complete:
        distance = 100 * (objective - bound) / bound if bound else 0

    result = dict(
        instance_id=instance.id,
        method='ffd',
        status='feasible' if complete else 'heuristic_failed',
        raw_status='complete' if complete else 'no_complete_assignment',
        objective=objective,
        bins=bins,
        lower_bound=bound,
        native_gap=None,
        gap_percent=None,
        distance_to_bound_percent=distance,
        optimization_seconds=None,
        build_seconds=None,
        total_seconds=perf_counter() - start,
        validated=False,
    )
    if complete:
        result['validated'] = validate(instance, result)
    return result
