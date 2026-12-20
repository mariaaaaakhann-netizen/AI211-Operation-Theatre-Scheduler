from time import perf_counter

MODES = ['Backtracking', 'MRV', 'MRV + LCV', 'MRV + LCV + FC']

def make_domains(surgeries, theatres, slots, locks, closed, absent):
    domains = {}
    for variable in surgeries:
        surgeon, team = surgeries[variable]
        domains[variable] = []
        for theatre in theatres:
            for slot in slots:
                value = (theatre, slot)
                if theatres[theatre] >= team and value not in closed and (surgeon, slot) not in absent:
                    if variable not in locks or locks[variable] == value:
                        domains[variable].append(value)
    return domains

def compatible(variable, value, neighbor, other, surgeries):
    if value[1] == other[1]:
        if value[0] == other[0] or surgeries[variable][0] == surgeries[neighbor][0]:
            return False
    return True

def is_valid(variable, value, assignment, surgeries):
    for neighbor in assignment:
        if not compatible(variable, value, neighbor, assignment[neighbor], surgeries):
            return False
    return True


def degree(variable, remaining, legal, surgeries):
    count = 0
    for neighbor in remaining:
        if neighbor != variable:
            if any(not compatible(variable, v, neighbor, w, surgeries)
                   for v in legal[variable] for w in legal[neighbor]):
                count += 1
    return count

def select_variable(remaining, legal, surgeries, mode):
    best = remaining[0]
    if mode == 'Backtracking':
        return best
    for variable in remaining:
        if len(legal[variable]) < len(legal[best]):
            best = variable
        elif len(legal[variable]) == len(legal[best]):
            if degree(variable, remaining, legal, surgeries) > degree(best, remaining, legal, surgeries):
                best = variable
    return best

def order_values(variable, remaining, legal, surgeries):
    scores = {}
    for value in legal[variable]:
        count = 0
        for neighbor in remaining:
            if neighbor != variable:
                for other in legal[neighbor]:
                    if not compatible(variable, value, neighbor, other, surgeries):
                        count += 1
        scores[value] = count
    return sorted(scores, key=scores.get)

def forward_check(variable, value, remaining, domains, surgeries):
    new_domains = domains.copy()
    for neighbor in remaining:
        if neighbor != variable:
            new_domains[neighbor] = []
            for other in domains[neighbor]:
                if compatible(variable, value, neighbor, other, surgeries):
                    new_domains[neighbor].append(other)
            if not new_domains[neighbor]:
                return None
    return new_domains

def backtracking(assignment, domains, surgeries, mode, stats, solutions, limit):
    stats['nodes'] += 1
    # Base case: all variables assigned
    if len(assignment) == len(surgeries):
        solutions.append(assignment.copy())
        return
    remaining = [v for v in surgeries if v not in assignment]
    legal = {}
    for variable in remaining:
        legal[variable] = [v for v in domains[variable] if is_valid(variable, v, assignment, surgeries)]
    variable = select_variable(remaining, legal, surgeries, mode)
    values = legal[variable]
    if mode in ['MRV + LCV', 'MRV + LCV + FC']:
        values = order_values(variable, remaining, legal, surgeries)
    before = len(solutions)
    for value in values:
        assignment[variable] = value
        new_domains = domains
        if mode == 'MRV + LCV + FC':
            new_domains = forward_check(variable, value, remaining, domains, surgeries)
        if new_domains is not None:
            backtracking(assignment, new_domains, surgeries, mode, stats, solutions, limit)
        else:
            stats['backtracks'] += 1
        # Undo assignment and try another value
        del assignment[variable]
        if len(solutions) >= limit:
            return
    if len(solutions) == before:
        stats['backtracks'] += 1


def solve(surgeries, rooms, slots, mode=MODES[3], locks=None, limit=1, unavailable=(), surgeon_unavailable=()):
    start = perf_counter()
    domains = make_domains(surgeries, rooms, slots, locks or {}, unavailable, surgeon_unavailable)
    stats = {'nodes': 0, 'backtracks': 0}
    solutions = []
    backtracking({}, domains, surgeries, mode, stats, solutions, limit)
    stats['ms'] = (perf_counter() - start) * 1000
    return solutions, stats

def combinations(items, count):
    # Build subsets using simple recursive search.
    items = list(items)
    results = []
    def choose(start, selected):
        if len(selected) == count:
            results.append(selected.copy())
            return
        for i in range(start, len(items)):
            selected.append(items[i])
            choose(i + 1, selected)
            selected.pop()
    choose(0, [])
    return results


def check(surgeries, rooms, slots, schedule, complete=True):
    errors = []
    for s in surgeries:
        if s not in schedule:
            if complete: errors.append(f'{s}: missing assignment')
            continue
        r,t = schedule[s]
        if r not in rooms or t not in slots: errors.append(f'{s}: invalid room or slot')
        elif rooms[r] < surgeries[s][1]: errors.append(f'{s}: insufficient capacity in {r}')
    for a,b in combinations(schedule,2):
        if a not in surgeries or b not in surgeries: continue
        r,t = schedule[a]; q,u = schedule[b]
        if t == u:
            if r == q: errors.append(f'{a}, {b}: theatre clash')
            if surgeries[a][0] == surgeries[b][0]: errors.append(f'{a}, {b}: surgeon clash')
    errors.extend(f'{s}: unknown surgery' for s in schedule if s not in surgeries)
    return errors

def repair(surgeries,rooms,slots,previous,unavailable=(),surgeon_unavailable=()):
    locks={s:v for s,v in previous.items() if v not in unavailable and (surgeries[s][0],v[1]) not in surgeon_unavailable}
    # Try every subset at each release count, preserving as many assignments as possible.
    for n in range(len(locks)+1):
        for released in combinations(locks,n):
            result,_=solve(surgeries,rooms,slots,locks={s:v for s,v in locks.items() if s not in released},unavailable=unavailable,surgeon_unavailable=surgeon_unavailable)
            if result: return result[0]
    return None
