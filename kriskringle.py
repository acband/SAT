from sat import solve, solve_all
from random import randint
from time import time

"""
    A CNF-powered kris kringle generator operating under special familial and recency rules
    used by my own family's holiday traditions.
    
    Use by writing the list of people partaking in the kris kringle in 'kriskringle_families', 
    with immediate families split by line breaks. In the rules of this kris kringle, 
    no member of the same family can buy for each other.
    
    Additionally, 'kriskringle_previous' contains previous years' kris kringle buys, 
    to ensure no one buys for the same person that they did in a recent year.
    Write these as 'cyclic lists', eg. 'Grace, Joe, Noah' indicates that in a previous year,
    Grace bought for Joe, who bought for Noah, who bought for Grace.
    
    The generator will then find ALL possible CYCLIC kris kringle lists (one big loop that can be
    written as one list in the manner outlined in kriskringle_previous), 
    order them according to the order inputted in kriskringle_families,
    output to 'kriskringle_lists', and print one of these possible lists to the console.
    
    Each literal in the CNF represents one 'buyer -> buyee' combination, with a map created
    between the literals and combinations for human-readability, and are assigned AFTER
    reading the families and previous files so no restricted combination is ever created.
    
    Additional buyee/buyer information can be reported about one 'focus' member
    (eg. the user of the program), as well as to have all the lists ordered to have
    this member second (to allow easy viewing of buyer and buyee of the focus member).
    Change the focus member below.
"""

FOCUS = 'Isla'

def sort_pairs(pairs: list[tuple[str,str]]) -> list[tuple[str,str]]:
    start_p = pairs[0]
    next_p = start_p
    lst = [start_p]
    while next_p[1] != start_p[0]:
        next_p = [p for p in pairs if p[0] == next_p[1]][0]
        lst.append(next_p)
    return lst

def generate_kk(family_path='kriskringle_families',
                previous_path='kriskringle_previous',
                out_path='kriskringle_lists',
                focus=None) -> list[list[str]] | None:
    # read in family file into separate families
    st = time()
    families = []
    with open(family_path, 'r') as f:
        for line in f:
            families.append(line.replace(',', '').split())
    members = [x for family in families for x in family]
    # read in previous years' kris kringles as blacklists
    blacklist = {x: [] for x in members}
    with open(previous_path, 'r') as f:
        for line in f:
            previous = line.replace(',', '').split()
            for i in range(len(previous) - 1):
                blacklist[previous[i]].append(previous[i+1])
            blacklist[previous[len(previous)-1]].append(previous[0])
    # combine family restrictions into blacklist
    for family in families:
        for x in family:
            blacklist[x] += family

    # construct variables as directional buys
    # don't create variables that shouldn't exist (ie. in blacklist)
    var_map: dict[tuple[str, str], int] = {}
    idx = 1
    for x in members:
        for y in members:
            if y not in blacklist[x]:
                var_map[(x, y)] = idx
                idx += 1
    inv_var_map = {v: k for k, v in var_map.items()}
    # create maps to which variables involve each member buying for someone or being bought for
    buyer_vars = {m:[v for k,v in var_map.items() if k[0] == m] for m in members}
    buyee_vars = {m:[v for k,v in var_map.items() if k[1] == m] for m in members}

    # each person must buy for at LEAST one valid person
    clauses = [c for c in buyer_vars.values()]
    # each person must buy for at MOST one valid person
    for m in buyer_vars:
        for i in range(len(buyer_vars[m])-1):
            x = buyer_vars[m][i]
            for y in buyer_vars[m][i+1:]:
                clauses += [[-x, -y]]
    # each person can be bought for at MOST one valid person
    for m in buyee_vars:
        for i in range(len(buyee_vars[m])-1):
            x = buyee_vars[m][i]
            for y in buyee_vars[m][i+1:]:
                clauses += [[-x, -y]]

    # enumerate all possible solutions
    sols = []
    solve_all(clauses, [], sols)
    if not sols: return None

    # reformat into names while rejecting non-cyclic solutions and writing to out file
    kk_lists = []
    for sol in sols:
        pairs = sort_pairs([inv_var_map[x] for x in sol if x > 0])
        if len(pairs) == len(members):
            lst = [p[0] for p in pairs]
            kk_lists.append(lst)
    print(f'generated {len(kk_lists)} lists in {round(time() - st, 2)}s.')

    # sort lists based on initial order in families and place focus second in every list
    print('sorting...\n')
    if focus is not None:
        kk_lists = [[(lst[lst.index(focus):] + lst[0:lst.index(focus)])[-1]]
                    +(lst[lst.index(focus):] + lst[0:lst.index(focus)])[:-1]
                    for lst in kk_lists]
    order = {m:i for i,m in enumerate(members)}
    kk_lists = sorted(kk_lists, key=lambda sub: [order[x] for x in sub])

    # output facts about focus member
    if focus is not None:
        focus_buyers = [inv_var_map[x][1] for x in buyer_vars[focus]]
        focus_buyees = [inv_var_map[x][0] for x in buyee_vars[focus]]
        print(f'{focus} can buy for {focus_buyers}')
        print(f'{focus_buyees} can buy for {focus}\n')

    # save to out file
    with open(out_path, 'w') as f:
        for lst in kk_lists:
            f.write(', '.join(lst) + '\n')
    print(f'random list from possible:')
    print(kk_lists[randint(0, len(kk_lists)-1)])
    return kk_lists

def retrieve_random_kk(path='kriskringle_lists') -> list[str]:
    kk_lists = []
    with open(path, 'r') as f:
        for line in f:
            kk_lists.append(line.strip().split(', '))
    chosen = kk_lists[randint(0, len(kk_lists)-1)]
    return chosen

# -------------------------------------------------------------

if __name__ == "__main__":
    generate_kk(focus=FOCUS)
