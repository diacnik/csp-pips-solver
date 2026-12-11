# loops through legal domino placements

from solver.board import Board
from solver.puzzle_types import Puzzle, Placement, Region, Cell

# returns list of allowed domino placements
# DOMAINS: builds every candidate value, then removes values that break
# a constraint on their own
def generate_placements(puzzle: Puzzle, board: Board) -> list[Placement]:
    placements = []
    for domino in puzzle.dominoes:
        orientations = [(domino.pip1, domino.pip2)]
        if domino.pip1 != domino.pip2:
            orientations.append((domino.pip2, domino.pip1))
            
        for a, b in board.edges:
            for end1, end2 in orientations:
                placement = Placement(domino.id, a, b, end1, end2)
                if placement_allowed(placement, puzzle):
                    placements.append(placement)

    return placements

# determine regions affected by domino placement and call region constraint check
def placement_allowed(placement: Placement, puzzle: Puzzle) -> bool:
    by_region: dict[Region, list[int]] = {} # map region to pips placed in it

    for cell, end in ((placement.cell1, placement.pip1), (placement.cell2, placement.pip2)):
        region = puzzle.cell_to_region[cell] # get cell's region
        if region not in by_region:
            by_region[region] = []
        by_region[region].append(end)

    # check if region, pips pairs are allowed
    for region, pips in by_region.items():
        if not region_allows(region, pips):
            return False
    return True

# after a domino placement, can a region still meet constraint
def region_allows(region: Region, pips: list[int]) -> bool:
    rest = len(region.cells) - len(pips) # remaining empty cells in region
    low = sum(pips) # minimum total for region
    high = low + 6 * rest # maximum total for region

    # CONSTRAINTS: rules for each region in puzzle
    # region's final sum will be between low and high
    # checks if a final sum is available that satisfies the constraint
    match region.constraint_type:
        case 'sum': return low <= region.target <= high
        case 'less': return low < region.target
        case 'greater': return high > region.target
        case 'equals': return len(set(pips)) == 1
        case 'unequal': return len(set(pips)) == len(pips) # remove duplicates, check length equality
        case 'empty': return True

    raise ValueError(f'unknown constraint: {region.constraint_type}')

# lookup from each cell to every placement that covers it
# DOMAINS: each variable's domain is the list of placements covering that cell
def index_by_cell(placements: list[Placement]) -> dict[Cell, list[Placement]]:
    index: dict[Cell, list[Placement]] = {}
    for placement in placements:
        index.setdefault(placement.cell1, []).append(placement)
        index.setdefault(placement.cell2, []).append(placement)
    return index