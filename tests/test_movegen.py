import pytest
from chess_app.board import Board
from chess_app.movegen import pseudo_legal_moves

def test_knight_on_a1_has_two_moves():

    board = Board.from_fen("7k/8/8/8/8/8/8/N7 w - - 0 1")
    moves = {m.uci() for m in pseudo_legal_moves(board) if m.src == 0}
    assert moves == {"a1c2", "a1b3"}  # b3 and c2
    
