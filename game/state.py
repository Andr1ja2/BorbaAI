"""Strukture podataka kojima se predstavlja stanje igre"""

from dataclasses import dataclass

NEUTRAL = 0
PLAYER_1 = 1
PLAYER_2 = 2


@dataclass(frozen=True)
class Cell:
    color: int
    owner: int = NEUTRAL


@dataclass(frozen=True)
class GameState:
    board: tuple[tuple[Cell, ...], ...]
    palette: tuple[str, ...]
    current_player: int
    first_controller: str

    @property
    def size(self) -> int:
        return len(self.board)

    def region_size(self, player: int) -> int:
        return sum(cell.owner == player for row in self.board for cell in row)


@dataclass(frozen=True)
class GameStatus:
    is_over: bool
    winner: int | None = None
    is_draw: bool = False
    message: str = "Igra je u toku."
