from sat import solve
from itertools import count
from time import time

"""
    Verification of Peterson's algorithm using bounded model checking (BMC).
    
    Peterson's algorithm is a mutual exclusion algorithm designed to
    ensure two processes don't enter a 'critical region' of code simultaneously.
    
    The 6-step process is as follows for each process:
    0) idle
    1) set own process flag to True (is waiting to enter critical region)
    2) set a global turn flag to indicate the other process has priority
    3) wait while the other process's flag is True and it is their turn
    4) critical region of code
    5) set own process flag to False (allows other process to enter critical region)
    
    This program encodes these rules into CNF clauses to pass to the SAT solver.
    An UNSAT result means the algorithm is safe.
    
    The CNF encoding utilises a transition scheduler and a line counter for each process
    to allow for clear explicit states and state transitions, and a mutual exclusion and 
    deadlock counter for bug reporting, in addition to the domain variables (flags and turn).
    
    Three alterations of the algorithm can also be checked with the solver to illustrate
    the necessities of each part of the algorithm:
    1) The global turn flag is removed entirely
    2) Each process checks if they can enter the critical region BEFORE changing flag values
    3) Both changes simultaneously
    
    Change variables below and run to see results of different alterations at different depths:
    (note, due to the manner of state checking, deadlocks will only be reported at the SPECIFIC
    time-steps at which they occur, eg. if a deadlock occurs precisely at t=4 but not t=5, 
    t=5 will report UNSAT)
"""

TIME_STEPS = 9
NO_TURN = True
CHECK_FIRST = False

def peterson_clauses(k: int, noturn=False, checkfirst=False) -> tuple[dict[int, str], list[list[int]]]:
    """
    :param k: max time steps the solver verifies up to (BMC)
    :param noturn: removes global turn flag from algorithm
    :param checkfirst: swaps the setting of flags with checking for guard
    :return: rules of peterson's algorithm as encoded CNF clauses
    """
    PROCESSES = 2
    if noturn:
        LINES = 5
        IDLE = 0
        FLAG_TRUE = 1
        WAITING = 2
        CRITICAL = 3
        FLAG_FALSE = 4
        CHANGE_TURN = -1 # not present
    else:
        LINES = 6
        IDLE = 0
        FLAG_TRUE = 1
        CHANGE_TURN = 2
        WAITING = 3
        CRITICAL = 4
        FLAG_FALSE = 5
    if checkfirst:
        FLAG_TRUE = WAITING
        WAITING = 1

    # create dictionary of boolean variables representing the state of the processes.
    counter = count(1)

    # c_itp => process i wants to execute line p of the algorithm at time step t
    c_dict = {f'c_{i}{t}{p}': next(counter) for i in range(PROCESSES) for t in range(k + 1) for p in range(LINES)}
    # f_it => the flag of process i is True
    f_dict = {f'f_{i}{t}': next(counter) for i in range(PROCESSES) for t in range(k + 1)}
    # T_t => it is process 1's turn at time step t (-T_t => process 0's turn)
    T_dict = {f'T_{t}': next(counter) for t in range(k + 1)}
    # m_it => a transition scheduler that advances process i at time step t
    m_dict = {f'm_{i}{t}': next(counter) for i in range(PROCESSES) for t in range(k)}
    # b_t => both processes are in the critical region simultaneously at time step t (bug)
    b_dict = {f'b_{t}': next(counter) for t in range(k + 1)}
    # d_t => both processes are simultaneously at the waiting stage with guard down (deadlock)
    d_dict = {f'd_{t}': next(counter) for t in range(k + 1)}

    if noturn:
        x = c_dict | f_dict | m_dict | b_dict | d_dict
    else:
        x = c_dict | f_dict | T_dict | m_dict | b_dict | d_dict
    x_inv = {v:k for k,v in x.items()}

    # CNF encoding
    clauses = []

    # VALIDITY CLAUSES
    # each process is up to exactly one line of the program
    for i in range(PROCESSES):
        for t in range(k + 1):
            clauses.append([x[f'c_{i}{t}{p}'] for p in range(LINES)])
            for p in range(1, LINES):
                for q in range(p):
                    clauses.append([-x[f'c_{i}{t}{q}'], -x[f'c_{i}{t}{p}']])
    # initial state manual encoding (t=0): both processes idle, both flags False, process 0's turn
    clauses.append([x['c_000']])
    clauses.append([x['c_100']])
    clauses.append([-x['f_00']])
    clauses.append([-x['f_10']])
    if not noturn: clauses.append([-x['T_0']])

    # TRANSITION CLAUSES
    # only one (but always one) process moves at each step
    for t in range(k):
        clauses.append([x[f'm_0{t}'], x[f'm_1{t}']])
        clauses.append([-x[f'm_0{t}'], -x[f'm_1{t}']])
    # encode the execution of each line in a given process at a given time
    P = []
    for i in range(PROCESSES):
        for t in range(k):
            for p in range(LINES):
                # assume the scheduler is advancing the correct process, which is at the correct line
                P = [-x[f'm_{i}{t}'], -x[f'c_{i}{t}{p}']]
                # advance the line counter
                clauses.append(P + [x[f'c_{i}{t + 1}{(p + 1) % LINES}']])
                # execute direct operations of each line
                if p == FLAG_TRUE:
                    clauses.append(P + [x[f'f_{i}{t + 1}']])
                elif p == CHANGE_TURN:
                    sign = 1 if i == 0 else -1
                    clauses.append(P + [sign * x[f'T_{t + 1}']])
                elif p == WAITING:
                    if noturn:
                        # turn flag not present in guard
                        guard = [-x[f'f_{1 - i}{t}']]
                        clauses.append(P + guard)
                    else:
                        sign = -1 if i == 0 else 1
                        guard = [-x[f'f_{1 - i}{t}'], sign * x[f'T_{t}']]
                        clauses.append(P + guard)
                elif p == FLAG_FALSE:
                    clauses.append(P + [-x[f'f_{i}{t + 1}']])
                # framing clauses (ensure nothing else changes at each step)
                if p not in [FLAG_TRUE, FLAG_FALSE]:
                    # own flag shouldn't change except at lines 1 and 5
                    clauses.append(P + [-x[f'f_{i}{t}'], x[f'f_{i}{t + 1}']])
                    clauses.append(P + [x[f'f_{i}{t}'], -x[f'f_{i}{t + 1}']])
                if not noturn and p != CHANGE_TURN:
                    # turn indicator shouldn't change except at line 2
                    clauses.append(P + [-x[f'T_{t}'], x[f'T_{t + 1}']])
                    clauses.append(P + [x[f'T_{t}'], -x[f'T_{t + 1}']])
                # other process's mover should not change (independent of program line)
                P = [-x[f'm_{i}{t}']]
                clauses.append(P + [-x[f'c_{1 - i}{t}{p}'], x[f'c_{1 - i}{t + 1}{p}']])
            # other flag should not change (independent of p, and program line)
            clauses.append(P + [-x[f'f_{1 - i}{t}'], x[f'f_{1 - i}{t + 1}']])
            clauses.append(P + [x[f'f_{1 - i}{t}'], -x[f'f_{1 - i}{t + 1}']])

    # PROPERTY CLAUSES (ensures the bug or a deadlock is reached at some time step; UNSAT = good)
    clauses.append([x[f'b_{t}'] for t in range(k + 1)] + [x[f'd_{t}'] for t in range(k + 1)])
    for i in range(PROCESSES):
        for t in range(k + 1):
            # bug states only happen when both processes are in the critical region
            clauses.append([-x[f'b_{t}'], x[f'c_{i}{t}{CRITICAL}']])
            # deadlocks occur with both processes waiting and guards down
            clauses.append([-x[f'd_{t}'], x[f'c_{i}{t}{WAITING}']])
            clauses.append([-x[f'd_{t}'], x[f'f_{1 - i}{t}']])
            if not noturn: clauses.append([-x[f'd_{t}'], x[f'T_{t}'] if i == 0 else -x[f'T_{t}']])

    # OUTPUT
    print(f'variables = {len(x)}')
    print(f'clauses = {len(clauses)}')
    return x_inv, clauses

def verify_peterson(var_map: dict[int, str], clauses: list[list[int]]) -> str:
    print('solving...')
    st = time()
    sol = solve(clauses, [])
    print(f'time taken: {round(time() - st, 3)}s\n')
    # re-extract number of time-steps from var_map
    k = int(list(var_map.values())[-1][2:])
    # if UNSAT, algorithm is safe
    if sol is None:
        report = f'result: safe at t={k}'
        print(report)
        return report
    # extract variables and bugs/deadlocks for tracing
    var_lst = [var_map[x] for x in sol if x > 0]
    c0_lst, c1_lst, f0_lst, f1_lst, T_lst, bug_lst = [], [], [], [], [], []
    for x in var_lst:
        if x[0:3] == 'c_0':
            c0_lst.append(int(x[-1]))
        elif x[0:3] == 'c_1':
            c1_lst.append(int(x[-1]))
        elif x[0:3] == 'f_0':
            f0_lst.append(int(x[3:]))
        elif x[0:3] == 'f_1':
            f1_lst.append(int(x[3:]))
        elif x[0] == 'T':
            T_lst.append(int(x[2:]))
        elif x[0] in ['b', 'd']:
            bug_lst.append(x)
    bugs = []
    for bug in bug_lst:
        t = bug[2:]
        if bug[0] == 'b':
            bug = 'simultaneous critical regions'
        elif bug[0] == 'd':
            bug = 'deadlock'
        bugs.append(f'{bug} at t={t}')
    report = f'result: {str(bugs)[2:-2]}\n\n'
    trace_type = ['c0', 'c1', 'f0', 'f1']
    if T_lst: trace_type.append('T')
    report += f'path ({trace_type}):\n'
    for t in range(k+1):
        trace_state = [c0_lst[t], c1_lst[t], t in f0_lst, t in f1_lst]
        if T_lst:
            trace_state.append(int(t in T_lst))
        report += f't={t}: {trace_state}\n'
    print(report)
    return report


# -------------------------------------------------------------

if __name__ == "__main__":
    my_map, my_clauses = peterson_clauses(TIME_STEPS, noturn=NO_TURN, checkfirst=CHECK_FIRST)
    verify_peterson(my_map, my_clauses)
