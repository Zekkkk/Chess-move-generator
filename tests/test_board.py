import pytest

from chess_app.board import Board


def test_starting_position_has_32_pieces():
    board = Board.starting_position()
    assert len(board.pieces()) == 32


def test_a1_holds_white_rook():
    board = Board.starting_position()
    assert board.squares[0] == "R"


def test_from_fen_places_pieces_correctly():
    board = Board.from_fen("7k/8/8/8/8/8/8/R6K w - - 0 1")
    assert board.squares[0] == "R"
    assert board.squares[63] == "k"



def test_fen_with_wrong_rank_count_raises():
    with pytest.raises(ValueError):
        Board.from_fen("8/8/8/8/8/8/8 w - - 0 1")



def test_rank_with_too_many_squares_raises():
    with pytest.raises(ValueError):
        Board.from_fen("9/8/8/8/8/8/8/8 w - - 0 1")