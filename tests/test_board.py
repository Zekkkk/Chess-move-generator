from chess_app import Board

def test_starting_postion_has_32_pieces():
    board = Board.starting_position()
    assert len(board.pieces) == 32