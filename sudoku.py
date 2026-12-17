from sat import solve
import numpy as np
from PIL import Image, ImageDraw, ImageFont
from time import time

"""
    A CNF-powered sudoku solver. Encodes each decision as (row, column, digit) into integer
    literals to pass into the SAT solver.
    
    To use, edit sudoku_input to match the sudoku problem, with 0s representing empty squares.
    When this file is ran, the original problem will be rendered visually in 'sudoku_problem'
    for the user to verify the input was correct, and the solution found by the solver will
    be rendered visually in sudoku_solution.
"""

GRID_N = 9

def var(row: int, col: int, digit: int) -> int:
    """1-indexed CNF variable for cell (row, col) contains digit"""
    return row * GRID_N * GRID_N + col * GRID_N + digit

def decode_var(v: int) -> tuple[int, int, int]:
    v -= 1
    digit = v % GRID_N + 1
    v //= GRID_N
    col = v % GRID_N
    row = v // GRID_N
    return row, col, digit

def grid_to_constraints(grid: list[list[int]]) -> list[tuple[int, int, int]]:
    """parse a list representation grid into (row, col, digit) constraints."""
    constraints = []
    for r in range(GRID_N):
        for c in range(GRID_N):
            if grid[r][c]:
                constraints.append((r, c, grid[r][c]))
    return constraints

def encode_sudoku(clues: list[tuple[int, int, int]]) -> list[list[int]]:
    """encodes sudoku (as list of (row, col, digit) constraints) as CNF binary clauses"""
    clauses = []

    # each cell has at least one digit
    for r in range(GRID_N):
        for c in range(GRID_N):
            clauses.append([var(r, c, d) for d in range(1, GRID_N + 1)])
    # each cell has at most one digit
    for r in range(GRID_N):
        for c in range(GRID_N):
            for d1 in range(1, GRID_N + 1):
                for d2 in range(d1 + 1, GRID_N + 1):
                    clauses.append([-var(r, c, d1), -var(r, c, d2)])

    # no duplicate digit within each row, column, and box
    def all_different(cells: list[tuple[int, int]]):
        for d in range(1, GRID_N + 1):
            for i in range(len(cells)):
                for j in range(i + 1, len(cells)):
                    r1, c1 = cells[i]
                    r2, c2 = cells[j]
                    clauses.append([-var(r1, c1, d), -var(r2, c2, d)])
    for r in range(GRID_N):
        all_different([(r, c) for c in range(GRID_N)])
    for c in range(GRID_N):
        all_different([(r, c) for r in range(GRID_N)])
    for br in range(0, GRID_N, 3):
        for bc in range(0, GRID_N, 3):
            all_different([(br + dr, bc + dc) for dr in range(3) for dc in range(3)])

    # the given number clues
    for (r, c, d) in clues:
        clauses.append([var(r, c, d)])

    return clauses

def decode_solution(assignment: list[int]) -> list[list[int]]:
    """decode clauses back into a grid as lists"""
    grid = [[0] * GRID_N for _ in range(GRID_N)]
    for lit in assignment:
        if lit > 0:
            r, c, d = decode_var(lit)
            grid[r][c] = d
    return grid

def render_grid_image(
        grid: list[list[int]],
        clues: list[tuple[int, int, int]] | None = None,
        out_path: str = "sudoku_solution.png",
        cell_size: int = 60,
):
    given = {(r, c) for (r, c, _) in clues} if clues else None
    margin = cell_size // 2
    size = cell_size * GRID_N + margin * 2
    img = Image.new("RGB", (size, size), "white")
    draw = ImageDraw.Draw(img)
    font = ImageFont.load_default(size=int(cell_size * 0.55))

    # thicker grid lines for box borders
    for i in range(GRID_N + 1):
        thickness = 3 if i % 3 == 0 else 1
        x = margin + i * cell_size
        draw.line([(x, margin), (x, size - margin)], fill="black", width=thickness)
        y = margin + i * cell_size
        draw.line([(margin, y), (size - margin, y)], fill="black", width=thickness)

    # digits
    given_color = (20, 20, 20) # black
    solved_color = (30, 90, 200) if given else given_color # blue
    for r in range(GRID_N):
        for c in range(GRID_N):
            d = grid[r][c]
            if not d:
                continue
            color = given_color if given and (r, c) in given else solved_color
            bbox = draw.textbbox((0, 0), str(d), font=font)
            w, h = bbox[2] - bbox[0], bbox[3] - bbox[1]
            x = margin + c * cell_size + (cell_size - w) / 2 - bbox[0]
            y = margin + r * cell_size + (cell_size - h) / 2 - bbox[1]
            draw.text((x, y), str(d), font=font, fill=color)
    img.save(out_path)
    return out_path

def solve_sudoku(grid: list[list[int]]) -> bool:
    given = grid_to_constraints(grid)
    clauses = encode_sudoku(given)
    sol = solve(clauses, [])
    if sol:
        grid = decode_solution(sol)
        render_grid_image(grid, clues=given, out_path='sudoku_solution.png')
        return True
    return False

# -------------------------------------------------------------

if __name__ == "__main__":
    with open("sudoku_input", "r") as f:
        my_sudoku = np.loadtxt(f, delimiter=",", dtype=int)

    render_grid_image(my_sudoku, out_path='sudoku_problem.png')
    solve_sudoku(my_sudoku)