from solver.board import Board
from solver.puzzle_types import Placement

OFF_BOARD = '.' # position with no cell
HORIZONTAL = '-'
VERTICAL = '|'

# draws solved board using text characters
# '-' horizontal domino connector
# '|' vertical domino connector
def display_board(board: Board, solution: list[Placement]) -> str:
    height = 2 * board.rows - 1
    width = 2 * board.cols - 1

    canvas: list[list[str]] = []
    for _ in range(height):
        line: list[str] = []
        for _ in range(width):
            line.append(' ')
        canvas.append(line)

    # off board positions
    for row in range(board.rows):
        for col in range(board.cols):
            if (row, col) not in board.cells:
                canvas[2 * row][2 * col] = OFF_BOARD

    # domino pips and connectors
    for placement in solution:
        row1, col1 = placement.cell1
        row2, col2 = placement.cell2

        canvas[2 * row1][2 * col1] = str(placement.pip1)
        canvas[2 * row2][2 * col2] = str(placement.pip2)

        # gap between adjacent cells is halfway between their positions
        gap_row = row1 + row2 # = (2*row1 + 2*row2)/2
        gap_col = col1 + col2
        if row1 == row2: # horizontal domino
            canvas[gap_row][gap_col] = HORIZONTAL
        else: # vertical domino
            canvas[gap_row][gap_col] = VERTICAL

    lines: list[str] = []
    for line in canvas:
        lines.append("".join(line).rstrip())
    return '\n'.join(lines)