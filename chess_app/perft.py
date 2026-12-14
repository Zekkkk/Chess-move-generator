"""Perft: count the leaf positions of the legal move tree to a given depth."""
from chess_app.movegen import legal_moves, make_move


def perft(board, depth):
    """Return the number of legal positions reachable in exactly `depth` moves."""
    if depth == 0:
        return 1
    if depth == 1:
        return len(legal_moves(board))
    total = 0
    for move in legal_moves(board):
        total += perft(make_move(board, move), depth - 1)
    return total