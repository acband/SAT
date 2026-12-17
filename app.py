import streamlit as st
from sudoku import solve_sudoku
from verification import peterson_clauses, verify_peterson
from kriskringle import generate_kk, retrieve_random_kk

st.title('SAT Solver with applications')
mode = st.selectbox('Choose your application:',
                    ['sudoku', 'kris kringle', 'verification'],
                    index=None)
st.space()

# sudoku interface
if mode == 'sudoku':
    st.header("Sudoku solver")
    st.write('Input sudoku problem here:')
    st.markdown(
        """
        <style>
        /* Constrain the board width (9 * 45px = 405px) */
        div[data-testid="stVerticalBlock"]:has(.sudoku-board) {
            max-width: 405px;
            margin: 0 auto;
            gap: 0 !important;
        }

        /* Collapse vertical gaps between rows */
        div[data-testid="stElementContainer"]:has(input[aria-label^="sudoku_"]),
        div[data-testid="stVerticalBlock"]:has(.sudoku-board) > div[data-testid="stElementContainer"] {
            margin: 0 !important;
            padding: 0 !important;
        }

        /* Remove horizontal gaps between columns */
        div[data-testid="stHorizontalBlock"]:has(input[aria-label^="sudoku_"]) {
            gap: 0 !important;
            margin: 0 !important;
        }

        /* Keep all 9 columns equal width without wrapping */
        div[data-testid="stHorizontalBlock"]:has(input[aria-label^="sudoku_"]) > div[data-testid="stColumn"] {
            min-width: 0 !important;
            flex: 1 1 0 !important;
            padding: 0 !important;
        }

        /* Hide +/- stepper buttons */
        div[data-testid="stNumberInput"]:has(input[aria-label^="sudoku_"]) button {
            display: none !important;
        }

        /* Strip borders from inner BaseWeb wrappers so outer border controls the grid */
        div[data-testid="stNumberInput"]:has(input[aria-label^="sudoku_"]) [data-baseweb="input"],
        div[data-testid="stNumberInput"]:has(input[aria-label^="sudoku_"]) [data-baseweb="base-input"] {
            border: none !important;
            border-radius: 0 !important;
            background: transparent !important;
            box-shadow: none !important;
            padding: 0 !important;
            height: 100% !important;
        }

        /* Style the outer container as a 45x45 square with thin cell borders */
        div[data-testid="stNumberInputContainer"]:has(input[aria-label^="sudoku_"]) {
            width: 45px !important;
            height: 45px !important;
            border-radius: 0 !important;
            border: 1px solid #94a3b8 !important;
            box-sizing: border-box !important;
            background-color: #ffffff !important;
        }

        /* Center the digit */
        input[aria-label^="sudoku_"] {
            text-align: center !important;
            font-size: 1.25rem !important;
            font-weight: 600 !important;
            color: #0f172a !important;
            padding: 0 !important;
            height: 100% !important;
        }

        /* Thick outer left and top borders */
        div[data-testid="stNumberInputContainer"]:has(input[aria-label$="_c0"]) {
            border-left: 3px solid #0f172a !important;
        }
        div[data-testid="stNumberInputContainer"]:has(input[aria-label^="sudoku_r0"]) {
            border-top: 3px solid #0f172a !important;
        }

        /* Thick vertical 3x3 subgrid borders (columns 2, 5, 8) */
        div[data-testid="stNumberInputContainer"]:has(input[aria-label$="_c2"]),
        div[data-testid="stNumberInputContainer"]:has(input[aria-label$="_c5"]),
        div[data-testid="stNumberInputContainer"]:has(input[aria-label$="_c8"]) {
            border-right: 3px solid #0f172a !important;
        }

        /* Thick horizontal 3x3 subgrid borders (rows 2, 5, 8) */
        div[data-testid="stNumberInputContainer"]:has(input[aria-label^="sudoku_r2"]),
        div[data-testid="stNumberInputContainer"]:has(input[aria-label^="sudoku_r5"]),
        div[data-testid="stNumberInputContainer"]:has(input[aria-label^="sudoku_r8"]) {
            border-bottom: 3px solid #0f172a !important;
        }
        </style>
        <div class="sudoku-board"></div>
        """,
        unsafe_allow_html=True,
    )

    grid = []
    for r in range(9):
        cols = st.columns(9)
        row_vals = []
        for c in range(9):
            val = cols[c].number_input(
                label=f"sudoku_r{r}_c{c}",
                min_value=1,
                max_value=9,
                value=None,
                step=1,
                key=f"cell_{r}_{c}",
                label_visibility="collapsed",
            )
            row_vals.append(val if val is not None else 0)
        grid.append(row_vals)

    if st.button("Solve sudoku"):
        solvable = solve_sudoku(grid)
        st.space()
        if solvable:
            st.image("sudoku_solution.png", caption="Solved sudoku", use_container_width=True)
        else:
            st.write('This sudoku has no valid solution.')


# KK interface
elif mode == 'kris kringle':
    st.header("Kris Kringle generator")
    st.write("A kris kringle generator operating under special familial and recency rules "
             "used by my own family's holiday traditions. "
             "In the rules of this kris kringle, no member of the same family can buy for each other.")
    n_families = st.number_input('Number of immediate families:',
                    min_value=1,
                    max_value=20,
                    value=3,
                    step=1)
    family = st.text_input(f'Family 1 members (split by commas, eg. "Adam, Ben, Charlie")')
    families = [family]
    for i in range(n_families-1):
        family = st.text_input(f'Family {i+2} members')
        families.append(family)
    previous_txt = st.text_area('''Previous year(s)'s buys; 
    to ensure no one buys for the same person that they did in a recent year.
    (as cyclic lists, eg. "Adam, Ben, Charlie" means
    Adam bought for Ben, Ben bought for Charlie, and Charlie bought for Adam).''',
                height=150, placeholder="Type multiple lists here (split by line breaks)...")
    focus = st.text_input("Optionally, enter a focus member for the output (will appear second in every list)")
    if families:
        if 'generated' not in st.session_state:
            st.session_state.generated = False
        if st.button('Generate kris kringles'):
            family_path = 'kriskringle_families'
            previous_path = 'kriskringle_previous'
            out_path = 'kriskringle_lists'
            with open(family_path, 'w') as f:
                for fam in families:
                    f.write(''.join(fam) + '\n')
            previous = previous_txt.splitlines()
            with open(previous_path, 'w') as f:
                for line in previous:
                    f.write(''.join(line) + '\n')
            lists = generate_kk(family_path, previous_path, out_path, focus)
            if lists is None:
                st.write(f"No possible kris kringle given restrictions.")
            else:
                st.write(f"All {len(lists)} possible cyclic kris kringle lists saved to '{out_path}'.")
                st.session_state.generated = True
    if st.session_state.generated:
        if st.button('Retrieve random list from possible'):
            kk = retrieve_random_kk()
            if kk:
                st.write('Random list:')
                st.write(", ".join(kk))


# Peterson interface
elif mode == 'verification':
    st.header("Verification of Peterson's algorithm using bounded model checking (BMC)")
    st.markdown(
        '''
        Peterson's algorithm is a mutual exclusion algorithm designed to
        ensure two processes don't enter a 'critical region' of code simultaneously.
        
        The 6-step process is as follows for each process:
        1) idle
        2) set own process flag to True (is waiting to enter critical region)
        3) set a global turn flag to indicate the other process has priority
        4) wait while the other process's flag is True and it is their turn
        5) critical region of code
        6) set own process flag to False (allows other process to enter critical region)
        
        Variables reported are translated as follows:
        - c = The step the process is up to
        - f = The process's flag
        - T = The global turn variable
        
        Three alterations of the algorithm can also be checked with the solver to illustrate
        the necessities of each part of the algorithm:
        1) NO_TURN: The global turn flag is removed entirely
        2) CHECK_FIRST: Each process checks if they can enter the critical region BEFORE changing flag values
        3) Both changes simultaneously
        
        Change variables below and run to see results of different alterations at different depths:
        (note, due to the manner of state checking, deadlocks will only be reported at the SPECIFIC
        time-steps at which they occur, eg. if a deadlock occurs precisely at t=4 but not t=5, 
        t=5 will report UNSAT)
        ''')
    TIME_STEPS = st.number_input(
        "Time-steps for checker",
        min_value=0,
        max_value=12,
        value=12,
        step=1
    )
    alterations = st.selectbox(
        "Alterations",
        ['none', 'NO_TURN', 'CHECK_FIRST', 'both'],
        index = 2
    )
    NO_TURN, CHECK_FIRST = False, False
    if alterations == 'NO_TURN' or alterations == 'both':
        NO_TURN = True
    if alterations == 'CHECK_FIRST' or alterations == 'both':
        CHECK_FIRST = True
    if st.button('Verify algorithm'):
        my_map, my_clauses = peterson_clauses(TIME_STEPS, noturn=NO_TURN, checkfirst=CHECK_FIRST)
        st.text(verify_peterson(my_map, my_clauses))