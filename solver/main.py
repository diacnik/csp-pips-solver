import argparse
import sys

from solver.board import build_board
from solver.display import display_board
from solver.pips_parser import parse_pips_puzzle
from solver.search import Search
from solver.verify import verify

# Constraint Satisfaction Solver for Pips
# VARIABLES: every playable cell
# VALUES: placements
# DOMAINS: placements covering each cell
# CONSTRAINTS: region rules (sum, equal, etc), single use dominoes, each cell gets one domino
# METHOD: dfs backtracking with MRV

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('fixture')
    args = parser.parse_args()

    # load puzzle and build board
    puzzle = parse_pips_puzzle(args.fixture)
    board = build_board(puzzle)

    # solve puzzle using dfs search and backtracking
    search = Search(puzzle, board)
    solved = search.backtrack()

    if solved:
        solution = list(search.solution)
        print(display_board(board, solution))
        print()

        if not verify(puzzle, board, solution):
            print('verify failed')
            return 1

        print('verify passed')
        return 0

    print('no solution')
    return 1


if __name__ == '__main__':
    sys.exit(main())