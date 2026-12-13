"""Provera i primena poteza"""

from game.rules import legal_colors
from game.state import NEUTRAL, PLAYER_1, PLAYER_2, Cell, GameState


def is_valid_move(state: GameState, player: int, color: int) -> bool:
    return color in legal_colors(state, player)


def _neighbors(row: int, column: int, size: int) -> list[tuple[int, int]]:
    """Vraća susedna polja gore, dole, levo i desno."""
    positions = [
        (row - 1, column),
        (row + 1, column),
        (row, column - 1),
        (row, column + 1),
    ]
    return [
        (next_row, next_column)
        for next_row, next_column in positions
        if 0 <= next_row < size and 0 <= next_column < size
    ]


def _capturable_cells(
    board: list[list[Cell]], player: int, color: int
) -> tuple[set[tuple[int, int]], bool]:
    """Traži povezana polja izabrane boje i usput proverava dodir protivnika."""
    size = len(board)
    opponent = PLAYER_2 if player == PLAYER_1 else PLAYER_1
    captured: set[tuple[int, int]] = set()
    to_check: list[tuple[int, int]] = []
    captures_opponent = False

    for row in range(size):
        for column in range(size):
            if board[row][column].owner != player:
                continue
            for next_row, next_column in _neighbors(row, column, size):
                neighbor = board[next_row][next_column]
                position = (next_row, next_column)
                if (
                    neighbor.owner != player
                    and neighbor.color == color
                    and position not in captured
                ):
                    captured.add(position)
                    to_check.append(position)
                    if (neighbor.owner == opponent):
                        captures_opponent = True

    while to_check:
        row, column = to_check.pop()
        for next_row, next_column in _neighbors(row, column, size):
            neighbor = board[next_row][next_column]
            position = (next_row, next_column)
            if (
                neighbor.owner != player
                and neighbor.color == color
                and position not in captured
                ):
                captured.add(position)
                to_check.append(position)

    return captured, captures_opponent


def apply_move(state: GameState, player: int, color: int) -> GameState:
    """Primena poteza, preuzimanje polja i predaja poteza protivniku"""
    if not is_valid_move(state, player, color):
        raise ValueError("Izabrana boja nije dozvoljena.")

    board = [list(row) for row in state.board]
    opponent = PLAYER_2 if player == PLAYER_1 else PLAYER_1
    captured_cells, captures_opponent = _capturable_cells(board, player, color)
    for row in range(state.size):
        for column in range(state.size):
            position = (row, column)
            if board[row][column].owner == player or position in captured_cells:
                board[row][column] = Cell(color, player)

    next_player = player if captures_opponent else opponent
    return GameState(
        board=tuple(tuple(row) for row in board),
        palette=state.palette,
        current_player=next_player,
        first_controller=state.first_controller,
    )

def generate_successor_states(state: GameState, player: int) -> dict[int, GameState]:
    """
    Generise sva moguca naredna stanja za dozvoljene boje.
    Vraca dictionary u kojem je key svaka legalna boja a value stanje igre nakon odabira te boje
    """
    return {
        color: apply_move(state, player, color)
        for color in legal_colors(state, player)
    }