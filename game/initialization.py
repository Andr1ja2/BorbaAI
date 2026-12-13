"""Provera parametara i kreiranje pocetnog stanja igre."""

import random
import re
from collections.abc import Sequence

from game.state import NEUTRAL, PLAYER_1, PLAYER_2, Cell, GameState

PALETTE: tuple[str, ...] = (
    "#E96F50", "#F4CA58", "#A7D36A", "#9671C4", "#53C5C9",
    "#F08BB4", "#7BA8E8", "#D3935D", "#84B1A4", "#BA9DDE",
    "#C0D961", "#FA9D70", "#6DCB9A", "#E67D8E", "#9CAFD0",
)
HEX_COLOR_PATTERN = re.compile(r"#[0-9A-Fa-f]{6}")


def is_valid_hex_color(value: object) -> bool:
    """Proverava da li je tekst boje u formatu #RRGGBB."""
    return isinstance(value, str) and HEX_COLOR_PATTERN.fullmatch(value) is not None


def validate_parameters(n: int, k: int, first_player: int, first_controller: str) -> None:
    if not 2 <= n <= 30:
        raise ValueError("Dimenzija table N mora biti između 2 i 30.")
    if not 2 <= k <= 15:
        raise ValueError("Broj boja K mora biti između 2 i 15.")
    if first_player not in (PLAYER_1, PLAYER_2):
        raise ValueError("Prvi igrac mora biti P1 ili P2.")
    if first_controller not in ("human", "computer"):
        raise ValueError("Kontrolor prvog poteza mora biti covek ili racunar.")


def validate_state(state: GameState) -> None:
    n = state.size
    k = len(state.palette)
    if not 2 <= n <= 30:
        raise ValueError("Stanje mora imati tablu dimenzije od 2 do 30.")
    if not 2 <= k <= 15:
        raise ValueError("Stanje mora imati od 2 do 15 boja.")
    if any(not is_valid_hex_color(color) for color in state.palette):
        raise ValueError("Boje u paleti moraju biti u HEX formatu #RRGGBB.")
    if state.current_player not in (PLAYER_1, PLAYER_2):
        raise ValueError("Igrac na potezu mora biti P1 ili P2.")
    if state.first_controller not in ("human", "computer"):
        raise ValueError("Nepoznat kontrolor prvog poteza.")
    if any(len(row) != n for row in state.board):
        raise ValueError("Tabla mora biti kvadratna.")
    for row in state.board:
        for cell in row:
            if not 0 <= cell.color < k:
                raise ValueError("Indeks boje polja nije u paleti.")
            if cell.owner not in (NEUTRAL, PLAYER_1, PLAYER_2):
                raise ValueError("Vlasnik polja mora biti 0, 1 ili 2.")


def create_initial_state(
    n: int,
    k: int,
    first_player: int = PLAYER_1,
    first_controller: str = "human",
    rng: random.Random | None = None,
    palette: Sequence[str] = PALETTE,
) -> GameState:
    """Nasumicno boji tablu i postavlja pocetno stanje."""
    validate_parameters(n, k, first_player, first_controller)
    if len(palette) < k:
        raise ValueError("Paleta nema dovoljno boja.")

    random_source = rng if rng is not None else random.Random()
    selected_palette = tuple(palette[:k])
    board = [
        [Cell(random_source.randrange(k), NEUTRAL) for _ in range(n)]
        for _ in range(n)
    ]
    board[0][0] = Cell(board[0][0].color, PLAYER_1)
    board[n - 1][n - 1] = Cell(board[n - 1][n - 1].color, PLAYER_2)

    state = GameState(
        board=tuple(tuple(row) for row in board),
        palette=selected_palette,
        current_player=first_player,
        first_controller=first_controller,
    )
    validate_state(state)
    return state
