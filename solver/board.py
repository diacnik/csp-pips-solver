from dataclasses import dataclass
from solver.puzzle_types import Cell, Puzzle

# offsets for each direction from a cell (up, down, left, right)
_DIRECTIONS = ((-1, 0), (1, 0), (0, -1), (0, 1))

@dataclass(frozen=True)
class Board:
    # VARIABLES: every playable cell in the puzzle
    cells: frozenset[Cell] # playable cell (place for half a domino) on board, set for lookups
    # computed from cells
    neighbors: dict[Cell, tuple[Cell, ...]] # map cells to adjacent cells on board
    edges: tuple[tuple[Cell, Cell], ...] # each adjacent pair listed once
    # used for display, holds size of smallest rectangle containg every cell
    rows: int
    cols: int

def build_board(puzzle: Puzzle) -> Board:
    # get puzzle cells
    cells = frozenset(puzzle.cell_to_region)
    if not cells:
        raise ValueError("no cells in puzzle")

    # find each cell's neighbor
    neighbors = {}
    for row, col in cells:
        found = []
        for dir_row, dir_col in _DIRECTIONS:
            neighbor = (row + dir_row, col + dir_col)
            if neighbor in cells:
                found.append(neighbor)
        neighbors[(row, col)] = tuple(found)

    # list each adjacent pair once
    edge_list = []
    for cell in cells:
        for neighbor in neighbors[cell]:
            if cell < neighbor: # each pair is found from both ends, keep only one
                edge_list.append((cell, neighbor))
    edges = tuple(sorted(edge_list))

    # compute grid dimensions for display, rows x cols is height x width
    max_row = 0
    max_col = 0
    for row, col in cells:
        if row > max_row:
            max_row = row
        if col > max_col:
            max_col = col
    rows = max_row + 1
    cols = max_col + 1

    board = Board(cells, neighbors, edges, rows, cols)
    # TODO board validation
    return board