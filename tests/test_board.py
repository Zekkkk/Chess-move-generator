from chess_app.board import Board


def test_starting_position_has_32_pieces():
    board = Board.starting_position()
    assert len(board.pieces()) == 32