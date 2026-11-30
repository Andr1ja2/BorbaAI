"""Odredjivanje dozvoljenih boja i provera unosa poteza"""

from game.state import NEUTRAL, PLAYER_1, PLAYER_2, GameState


def legal_colors(state: GameState, player: int) -> tuple[int, ...]:
    """Vraca boje kojima igrac osvaja neutralna polja ili protivnicki region"""
    if player not in (PLAYER_1, PLAYER_2):
        raise ValueError("Igrač mora biti P1 ili P2.")

    opponent = PLAYER_2 if player == PLAYER_1 else PLAYER_1
    n = state.size
    colors: set[int] = set()
    for row_index, row in enumerate(state.board):
        for column_index, cell in enumerate(row):
            if cell.owner != player:
                continue
            for next_row, next_column in (
                (row_index - 1, column_index),
                (row_index + 1, column_index),
                (row_index, column_index - 1),
                (row_index, column_index + 1),
            ):
                if not (0 <= next_row < n and 0 <= next_column < n):
                    continue
                neighbor = state.board[next_row][next_column]
                if neighbor.owner == NEUTRAL or neighbor.owner == opponent:
                    colors.add(neighbor.color)

    return tuple(sorted(colors))


def validate_color_choice(state: GameState, player: int, color: int) -> tuple[bool, str]:
    """Proverava indeks boje i vraća rezultat sa objasnjenjem"""
    if not 0 <= color < len(state.palette):
        return False, f"Boja {color + 1} ne postoji u paleti."

    legal = legal_colors(state, player)
    if color in legal:
        return True, "Dozvoljen potez: izbor boje osvaja bar jedno susedno polje."

    return False, "Nedozvoljen potez: boja ne osvaja susedno polje"
