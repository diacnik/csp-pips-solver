from solver.board import Board
from solver.puzzle_types import Cell, Domino, Placement, Puzzle, Region

# verifies a solution is valid
def verify(puzzle: Puzzle, board: Board, solution: list[Placement]) -> bool:
    dominoes: dict[int, Domino] = {}
    for domino in puzzle.dominoes:
        dominoes[domino.id] = domino

    grid: dict[Cell, int] = {} # domino half on each covered cell
    used: set[int] = set() # ids of placed dominoes

    # is each placement valid? if true, build the grid
    for placement in solution:
        if not placement_valid(placement, board, dominoes, grid, used):
            return False
        grid[placement.cell1] = placement.pip1
        grid[placement.cell2] = placement.pip2
        used.add(placement.domino_id)

    # is every cell covered? always keep this check first, or at least before region_valid
    for cell in board.cells:
        if cell not in grid:
            return False

    # is every domino used?
    for domino in puzzle.dominoes:
        if domino.id not in used:
            return False

    # does every region meet its rule (sum, equals, etc)?
    for region in puzzle.regions:
        if not region_valid(region, grid):
            return False

    return True

# is the placement of a domino valid?
def placement_valid(placement: Placement, board: Board, dominoes: dict[int, Domino], grid: dict[Cell, int], used: set[int]) -> bool:
    cell1, cell2 = placement.cell1, placement.cell2

    # are both cells on the board and not already taken?
    for cell in (cell1, cell2):
        if cell not in board.cells or cell in grid:
            return False

    # are the cells next to each other?
    if abs(cell1[0] - cell2[0]) + abs(cell1[1] - cell2[1]) != 1:
        return False

    # does a domino exist and only used once?
    domino = dominoes.get(placement.domino_id)
    if domino is None or placement.domino_id in used:
        return False

    # do the placed pips match the domino?
    original_placement = placement.pip1 == domino.pip1 and placement.pip2 == domino.pip2
    flipped_placement = placement.pip1 == domino.pip2 and placement.pip2 == domino.pip1
    return original_placement or flipped_placement

# does a full region have dominoes that satisfy its constraint?
def region_valid(region: Region, grid: dict[Cell, int]) -> bool:
    ends: list[int] = []
    for cell in region.cells:
        ends.append(grid[cell])

    total = sum(ends) # sum of all domino halves in region
    constraint = region.constraint_type
    target = region.target

    if constraint == 'empty':
        return True
    if constraint == 'equals':
        return len(set(ends)) == 1
    if constraint == 'unequals':
        return len(set(ends)) == len(ends)
    if target is None:
        return False
    if constraint == 'sum':
        return total == target
    if constraint == 'less':
        return total < target
    if constraint == 'greater':
        return total > target

    return False