from chess_app.board import Board
from chess_app.perft import perft

def test_perft_start_depth_0():
    assert perft(Board.starting_position(), 0) == 1


def test_perft_start_depth_1():
    assert perft(Board.starting_position(), 1) == 20



def test_perft_start_depth_0():
    assert perft(Board.starting_position(), 2) == 400



