"""Perft: count the leaf positions of the legal move tree to a given depth.

perft(board, depth) gives the total. divide(board, depth) breaks that total
into one count per first move, so a wrong total can be traced to one branch.
"""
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


def divide(board, depth):
    """Return {move: count} for each legal first move, where count is perft at depth - 1."""
    return {
        m.uci(): perft(make_move(board, m), depth - 1)
        for m in legal_moves(board)
    }