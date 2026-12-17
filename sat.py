php_bool = [
    [1, 2, 3],
    [4, 5, 6],
    [7, 8, 9],
    [10, 11, 12],

    [-1, -4], [-1, -7], [-1, -10],
    [-4, -7], [-4, -10],
    [-7, -10],

    [-2, -5], [-2, -8], [-2, -11],
    [-5, -8], [-5, -11],
    [-8, -11],

    [-3, -6], [-3, -9], [-3, -12],
    [-6, -9], [-6, -12],
    [-9, -12]
]

def unit_propagate(bool_lst: list[list[int]], x: int) -> tuple[list, list] | None:
    forced = [x]
    propagated = []
    for clause in bool_lst:
        # x resolves this clause
        if x in clause:
            continue
        # x is forced so remove negation from any clauses
        if -x in clause:
            imposed = [y for y in clause if y != -x]
            if not imposed:
                return None
            propagated.append(imposed)
        else:
            propagated.append(clause)
    for i in range(len(propagated)):
        # if propagating forces any other literals, propagate again with this new info
        if len(propagated[i]) == 1:
            y = propagated.pop(i)[0]
            deeper = unit_propagate(propagated, y)
            if deeper is None:
                return None
            deeper_lst, deeper_forced = deeper
            return deeper_lst, forced + deeper_forced
    return propagated, forced

def solve(bool_lst: list[list[int]], chosen: list[int]) -> list[int] | None:
    """ Finds a solution to an SAT problem. For root calls, use 'chosen = []'. """
    # solving resolved on this branch
    if not bool_lst:
        return list(set(chosen))
    # most restricted value heuristic
    idx = min(range(len(bool_lst)), key=lambda i: len(bool_lst[i]))
    mrv = bool_lst[idx]
    rest = bool_lst[:idx] + bool_lst[idx + 1:]
    for x in mrv:
        # conflicting choices
        if -x in chosen:
            continue
        # solve again using literals forced from propagation
        propagated = unit_propagate(rest, x)
        if propagated is not None:
            result = solve(propagated[0], chosen + propagated[1])
            # the result of this branch
            if result is not None:
                return result
        # propagate forward that x is false in this tree
        neg = unit_propagate(rest, -x)
        if neg is None:
            return None
        rest, neg_forced = neg
        chosen = chosen + neg_forced
    # solving never resolved
    return None

def solve_all(bool_lst: list[list[int]], chosen: list[int], sols: list[list[int]]) \
        -> list[int] | None:
    """ Finds all valid solutions to an SAT problem. For root calls, use '[]' as chosen. """
    if not bool_lst:
        return list(set(chosen))
    idx = min(range(len(bool_lst)), key=lambda i: len(bool_lst[i]))
    mrv = bool_lst[idx]
    rest = bool_lst[:idx] + bool_lst[idx + 1:]
    for x in mrv:
        if -x not in chosen:
            propagated = unit_propagate(rest, x)
            if propagated is not None:
                new_clauses, forced = propagated
                result = solve_all(new_clauses, chosen + forced, sols)
                if result is not None:
                    sols.append(result)
            # propagate blocking clauses to find new entries
            neg = unit_propagate(rest, -x)
            if neg is None:
                break
            rest, neg_forced = neg
            chosen = chosen + neg_forced
    return None