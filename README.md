# SAT solver with applications

The purpose of this project was to act as an exercise for representing SAT problems through CNF logic clauses. I achieved this by writing my own SAT solver from scratch in Python and constructing a few applications for the solver that I translated into CNF.

Three applications of the solver were chosen: a sudoku solver, a kris kringle generator, and a formal verification of Peterson's algorithm using bounded model checking.
Overall descriptions, instructions, and notable design decisions for each application can be found in their respective main files (sudoku.py, kriskringle.py, and verification.py).

The recommended way to use and customise the applications is through an integrated Streamlit applet. To use, run app.py, and paste the command from the warning into the terminal. The main files can also be ran directly.

For the solver itself, I started with utilising standard DPLL search with unit propagation (UP), however, this proved inefficient for the sudoku solver, so MRV was introduced into the algorithm as a natural search heuristic for this application (one would normally focus on the cells with the least number of options at any given time when solving a sudoku by hand). A CDCL (conflict-driven clause learning) approach for the solver was considered as an extension, but since the DPLL approach proved sufficient for my applications, after learning the techniques behind the algorithm at a high level, I decided against it.

Benchmark tests were conducted on each of the applications as a means of quantifying improvements to the algorithm to test for viability at each step. The time results of each application's respective example, along with 10,000 iterations of a standard 'pigeon-hole principle' (PHP) test in sat.py, are recorded in the table below for each stage of the solver progression.

|              | DPLL      | DPLL (UP) | DPLL (UP, MRV) |
|--------------|-----------|-----------|----------------|
| PHP (10,000) | 74.41s    | 0.41s     | 0.51s          |
| Sudoku       | \>10min   | 3.18s     | 0.18s          |
| KK           | 265.31s   | 5.72s     | 4.56s          |
| Peterson     | \>10min   | 0.06s     | 0.07s          |

A very slight decline in efficiency was observed for the PHP example and Peterson's algorithm since MRV chooses their 'exactly one' clauses at each step which forces basically nothing, but the natural strategic advantage for sudoku comes with a significant performance increase for this application. The simplification of large clause lists provided by unit propagation made a vast performance increase for everything by itself, and was enough to make the other applications reasonably fast.