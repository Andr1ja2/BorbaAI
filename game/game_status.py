"""Provera zavretka igre"""

from game.rules import legal_colors
from game.state import PLAYER_1, PLAYER_2, GameState, GameStatus


def get_game_status(state: GameState, player: int | None = None) -> GameStatus:
    """Proverava osvajanja protivnickog regiona ili izostanak poteza."""
    player = state.current_player if player is None else player
    if player not in (PLAYER_1, PLAYER_2):
        raise ValueError("Igrač mora biti P1 ili P2.")

    counts = {
        PLAYER_1: state.region_size(PLAYER_1),
        PLAYER_2: state.region_size(PLAYER_2),
    }
    opponent = PLAYER_2 if player == PLAYER_1 else PLAYER_1

    if counts[opponent] == 0 and counts[player] > 0:
        return GameStatus(True, winner=player, message=f"P{player} je osvojio protivnicki region.")
    if counts[player] == 0 and counts[opponent] > 0:
        return GameStatus(True, winner=opponent, message=f"P{opponent} je osvojio protivnicki region.")

    if not legal_colors(state, player):
        if counts[PLAYER_1] == counts[PLAYER_2]:
            return GameStatus(True, is_draw=True, message="Nema dozvoljenog poteza; regioni su jednaki.")
        winner = PLAYER_1 if counts[PLAYER_1] > counts[PLAYER_2] else PLAYER_2
        return GameStatus(
            True,
            winner=winner,
            message=f"P{player} nema dozvoljen potez. P{winner} pobeđuje vecim regionom.",
        )

    return GameStatus(False)
