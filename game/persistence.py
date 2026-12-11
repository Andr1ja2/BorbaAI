"""Čuvanje i čitanje stanja igre iz JSON datoteke."""

import json
from pathlib import Path

from game.initialization import validate_state
from game.state import Cell, GameState


def load_game(path: str | Path) -> GameState:
    """Učitava stanje u formatu opisanom u projektnom dokumentu."""
    with Path(path).open("r", encoding="utf-8") as save_file:
        data = json.load(save_file)

    if not isinstance(data, dict):
        raise ValueError("JSON mora sadržati objekat sa podacima igre.")

    palette_data = data.get("palette")
    board_data = data.get("board")
    if not isinstance(palette_data, dict) or not isinstance(board_data, list):
        raise ValueError("Nedostaje paleta boja ili tabla.")

    try:
        palette = tuple(palette_data[str(index)] for index in range(len(palette_data)))
        current_player = data["current_player"]
    except (KeyError, IndexError, TypeError) as error:
        raise ValueError("Neispravan format palete, table ili igrača na potezu.") from error

    if any(not isinstance(color, str) for color in palette):
        raise ValueError("Vrednosti palete moraju biti tekstualne HEX boje.")
    if not isinstance(current_player, int) or isinstance(current_player, bool):
        raise ValueError("Igrač na potezu mora biti 1 ili 2.")

    board_rows = []
    for row in board_data:
        if not isinstance(row, list):
            raise ValueError("Svaki red table mora biti lista polja.")
        board_row = []
        for cell in row:
            if (
                not isinstance(cell, list)
                or len(cell) != 2
                or any(not isinstance(value, int) or isinstance(value, bool) for value in cell)
            ):
                raise ValueError("Svako polje mora imati format [boja, vlasnik].")
            board_row.append(Cell(color=cell[0], owner=cell[1]))
        board_rows.append(tuple(board_row))
    board = tuple(board_rows)

    state = GameState(
        board=board,
        palette=palette,
        current_player=current_player,
        first_controller="human",
    )
    try:
        validate_state(state)
    except TypeError as error:
        raise ValueError("Podaci u sačuvanoj igri nisu ispravni.") from error
    return state


def save_game(state: GameState, path: str | Path) -> None:
    palette_lines = ",\n".join(f'    "{index}": "{color}"' for index, color in enumerate(state.palette))
    board_lines = ",\n".join(
        "    " + json.dumps([[cell.color, cell.owner] for cell in row])
        for row in state.board
    )
    text = (
        "{\n"
        f'  "palette": {{\n{palette_lines}\n  }},\n'
        f'  "board": [\n{board_lines}\n  ],\n'
        f'  "current_player": {state.current_player}\n'
        "}"
    )
    with Path(path).open("w", encoding="utf-8", newline="\n") as save_file:
        save_file.write(text + "\n")
