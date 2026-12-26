"""Minimax pretraga sa alfa-beta odsecanjem"""

from collections.abc import Callable

from game.game_status import get_game_status
from game.moves import generate_successor_states
from game.state import GameState


def minimax_alpha_beta(
    state: GameState,
    depth: int,
    maximizing_player: int,
    evaluate: Callable[[GameState, int], float],
    alpha: float = float("-inf"),
    beta: float = float("inf"),
) -> tuple[int | None, float]:
    """Vraća najbolju boju i njenu procenjenu vrednost za zadatog igrača."""
    if depth <= 0 or get_game_status(state).is_over:
        return None, evaluate(state, maximizing_player)

    successors = generate_successor_states(state, state.current_player)
    is_maximizing_turn = state.current_player == maximizing_player
    best_color = None

    if is_maximizing_turn:
        best_value = float("-inf")
        for color, next_state in successors.items():
            _, value = minimax_alpha_beta(
                next_state, depth - 1, maximizing_player, evaluate, alpha, beta
            )
            if value > best_value:
                best_color = color
                best_value = value
            alpha = max(alpha, best_value)
            if beta <= alpha:
                break
    else:
        best_value = float("inf")
        for color, next_state in successors.items():
            _, value = minimax_alpha_beta(
                next_state, depth - 1, maximizing_player, evaluate, alpha, beta
            )
            if value < best_value:
                best_color = color
                best_value = value
            beta = min(beta, best_value)
            if beta <= alpha:
                break

    return best_color, best_value
