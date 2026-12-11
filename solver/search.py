from solver.board import Board
from solver.placements import generate_placements, index_by_cell, region_allows
from solver.puzzle_types import Placement, Puzzle, Cell, Region


# dfs backtracking search
class Search:
    def __init__(self, puzzle: Puzzle, board: Board, *, skip_duplicates: bool = True) -> None:
        self.puzzle = puzzle
        self.board = board
        self.skip_duplicates = skip_duplicates

        # get placement candidates and add to lookup index
        self.placements = generate_placements(puzzle, board)
        self.index = index_by_cell(self.placements)

        # constant cell order to reproduce passes
        self.cell_order: list[Cell] = sorted(board.cells)

        # search state
        self.grid: dict[Cell, int] = {} # cell, pips
        self.used: set[int] = set() # ids of placed dominoes
        self.region_pips = {}
        for region in puzzle.regions:
            self.region_pips[region] = []
        self.solution: list[Placement] = [] # placements in order
        self.nodes = 0 # placement attempts

    # is a placement even possible given state of board
    def is_valid(self, placement: Placement) -> bool:
        if placement.cell1 in self.grid or placement.cell2 in self.grid: # either cell already covered
            return False
        if placement.domino_id in self.used: # CONSTRAINT: each domino used only once
            return False

        # group domino halves by region
        added: dict[Region, list[int]] = {}
        for cell, end in ((placement.cell1, placement.pip1), (placement.cell2, placement.pip2)):
            region = self.puzzle.cell_to_region[cell]
            if region not in added:
                added[region] = []
            added[region].append(end)

        # checks region with placement still meets its rule
        for region, ends in added.items():
            if not region_allows(region, self.region_pips[region] + ends):
                return False
        return True

    # CONSTRAINT: placement must represent a valid domino
    def place(self, placement: Placement) -> None:
        for cell, end in ((placement.cell1, placement.pip1), (placement.cell2, placement.pip2)):
            self.grid[cell] = end
            self.region_pips[self.puzzle.cell_to_region[cell]].append(end)

        self.used.add(placement.domino_id)
        self.solution.append(placement)

    def remove(self, placement: Placement) -> None:
        for cell in (placement.cell2, placement.cell1):
            del self.grid[cell]
            self.region_pips[self.puzzle.cell_to_region[cell]].pop()
        self.used.remove(placement.domino_id)
        self.solution.pop()

    def valid_options(self, cell: Cell) -> list[Placement]:
        options: list[Placement] = []
        for placement in self.index.get(cell, []):
            if self.is_valid(placement):
                options.append(placement)
        return options

    # mrv
    def choose_cell(self) -> tuple[Cell | None, list[Placement]]:
        best_cell: Cell | None = None
        best_options: list[Placement] | None = None

        for cell in self.cell_order:
            if cell in self.grid:
                continue
            options = self.valid_options(cell)
            if not options:
                return cell, [] # dead end
            if best_options is None or len(options) < len(best_options):
                best_cell, best_options = cell, options
                if len(options) == 1:
                    break # forced move, can't do better
        return best_cell, best_options or []

    def backtrack(self) -> bool:
        if len(self.grid) == len(self.board.cells): # CONSTRAINT: each cell gets only one value
            return True

        cell, options = self.choose_cell()
        if not options:
            return False

        # identical dominoes give identical placements apart from domino_id
        # try only one of them
        seen: set[tuple[Cell, Cell, int, int]] = set()
        for placement in options:
            if self.skip_duplicates:
                key = (placement.cell1, placement.cell2, placement.pip1, placement.pip2)
                if key in seen:
                    continue
                seen.add(key)

            self.nodes += 1
            self.place(placement)
            if self.backtrack(): # dfs, recursive call to place next option
                return True
            self.remove(placement) # remove and try next placement if not found in dfs branch
        return False

# entry point
def solve(puzzle: Puzzle, board: Board, *, skip_duplicates: bool = True) -> list[Placement] | None:
    search = Search(puzzle, board, skip_duplicates=skip_duplicates)
    if search.backtrack():
        return list(search.solution)
    return None