import pytest
from chess_app.board import Board
from chess_app.movegen import Move, is_attacked, legal_moves, make_move, pseudo_legal_moves
def test_knight_on_a1_has_two_moves():

    board = Board.from_fen("7k/8/8/8/8/8/8/N7 w - - 0 1")
    moves = {m.uci() for m in pseudo_legal_moves(board) if m.src == 0}
    assert moves == {"a1c2", "a1b3"}  # b3 and c2
    


def test_knight_on_d4_has_eight_moves():
    board = Board.from_fen("7k/8/8/8/3N4/8/8/7K w - - 0 1")
    moves = {m.uci() for m in pseudo_legal_moves(board) if m.src == 27}
    assert moves == {"d4b3", "d4b5", "d4c2", "d4c6", "d4e2", "d4e6", "d4f3", "d4f5"}



def test_knight_does_not_capture_own_piece():
    board = Board.from_fen("7k/8/8/8/8/1P6/8/N6K w - - 0 1")
    moves = {m.uci() for m in pseudo_legal_moves(board) if m.src == 0}
    assert moves == {"a1c2"}


def test_king_in_corner_has_three_moves():
    board = Board.from_fen("7k/8/8/8/8/8/8/K7 w - - 0 1")
    moves = {m.uci() for m in pseudo_legal_moves(board) if m.src == 0}
    assert moves == {"a1a2", "a1b1", "a1b2"}


def test_pawn_on_a2_can_push_one_or_two():
    board = Board.from_fen("7k/8/8/8/8/8/P7/7K w - - 0 1")
    moves = {m.uci() for m in pseudo_legal_moves(board) if m.src == 8}
    assert moves == {"a2a3", "a2a4"}


def test_blocked_pawn_has_no_moves():
    board = Board.from_fen("7k/8/8/8/8/p7/P7/7K w - - 0 1")
    moves = {m.uci() for m in pseudo_legal_moves(board) if m.src == 8}
    assert moves == set()


def test_pawn_captures_diagonally():
    board = Board.from_fen("7k/8/8/8/8/1p6/P7/7K w - - 0 1")
    moves = {m.uci() for m in pseudo_legal_moves(board) if m.src == 8}
    assert moves == {"a2a3", "a2a4", "a2b3"}


def test_pawn_promotes_to_four_pieces():
    board = Board.from_fen("7k/P7/8/8/8/8/8/7K w - - 0 1")
    moves = {m.uci() for m in pseudo_legal_moves(board) if m.src == 48}
    assert moves == {"a7a8q", "a7a8r", "a7a8b", "a7a8n"}


def test_pawn_promotes_when_capturing():
    squares = [None] * 64
    squares[56] = "r"  # black rook on a8
    squares[49] = "P"  # white pawn on b7
    board = Board(squares)
    moves = {m.uci() for m in pseudo_legal_moves(board) if m.src == 49}

    assert {"b7a8q", "b7a8r", "b7a8b", "b7a8n"} <= moves


def test_rook_stops_at_own():
    board = Board.from_fen("7k/8/8/8/8/P7/8/R6K w - - 0 1")
    moves = {m.uci() for m in pseudo_legal_moves(board) if m.src == 0}
    assert moves == {"a1a2", "a1b1", "a1c1", "a1d1", "a1e1", "a1f1", "a1g1"}



def test_bishop_moves_diagonally_and_stops_at_blocker():
    board = Board.from_fen("7k/8/8/8/8/4P3/8/2B4K w - - 0 1")
    moves = {m.uci() for m in pseudo_legal_moves(board) if m.src == 2}
    assert moves == {"c1a3", "c1b2", "c1d2"}



def test_queen_combines_rook_and_bishop_moves():
    board = Board.from_fen("7k/8/8/8/3Q4/8/8/7K w - - 0 1")
    moves = {m.uci() for m in pseudo_legal_moves(board) if m.src == 27}
    assert moves == {
        "d4a4", "d4b4", "d4c4", "d4e4", "d4f4", "d4g4", "d4h4",
        "d4d1", "d4d2", "d4d3", "d4d5", "d4d6", "d4d7", "d4d8",
        "d4e5", "d4f6", "d4g7", "d4h8",
        "d4c5", "d4b6", "d4a7",
        "d4e3", "d4f2", "d4g1",
        "d4c3", "d4b2", "d4a1",
    }
def test_castling_both_sides_available():
    board = Board.from_fen("r3k2r/8/8/8/8/8/8/R3K2R w KQkq - 0 1")
    moves = {m.uci() for m in pseudo_legal_moves(board) if m.src == 4}
    assert {"e1g1", "e1c1"} <= moves



def test_no_kingside_castle_through_attack():
    board = Board.from_fen("5rk1/8/8/8/8/8/8/R3K2R w KQ - 0 1")
    moves = {m.uci() for m in pseudo_legal_moves(board) if m.src == 4}
    assert "e1g1" not in moves
    assert "e1c1" in moves



def test_make_move_does_not_mutate_original():
    board = Board.from_fen("7k/8/8/8/8/8/P7/7K w - - 0 1")
    move = Move(8, 16) # a2a3
    after = make_move(board, move)

    assert after.squares[16] == "P"
    assert after.squares[8] is None
    assert board.squares[8] == "P" # original unchanged
    assert board.squares[16] is None
    assert after.side == "b"


def test_is_attacked_by_rook_on_open_file():
    board = Board.from_fen("4r2k/8/8/8/8/8/8/4K3 w - - 0 1")
    assert is_attacked(board, 4, "b")  # e8 rook attacks e1


def test_knight_on_a1_does_not_attack_e1():
    board = Board.from_fen("7k/8/8/8/8/8/8/N6K w - - 0 1")
    assert not is_attacked(board, 4, "w")  # a1 knight does not reach e1


def test_pawn_attacks_diagonally_forward():
    board = Board.from_fen("7k/8/8/8/8/8/3p4/4K3 w - - 0 1")
    assert is_attacked(board, 4, "b")  # black pawn on d2 attacks e1


def test_king_attacks_adjacent_square():
    board = Board.from_fen("8/8/8/8/8/8/3k4/4K3 w - - 0 1")
    assert is_attacked(board, 4, "b")  # black king on d2 attacks e1


def test_pinned_knight_has_no_legal_moves():
    board = Board.from_fen("4r2k/8/8/8/8/8/4N3/4K3 w - - 0 1")
    moves = {m.uci() for m in legal_moves(board) if m.src == 12}
    assert moves == set()


def test_king_cannot_step_into_check():
    board = Board.from_fen("4r2k/8/8/8/8/8/8/4K3 w - - 0 1")
    moves = {m.uci() for m in legal_moves(board) if m.src == 4}
    assert "e1e2" not in moves
    assert "e1d1" in moves

def test_king_cannot_capture_protected_rook():
    board = Board.from_fen("4r2k/8/8/8/8/8/4r3/4K3 w - - 0 1")
    moves = {m.uci() for m in legal_moves(board) if m.src == 4}
    assert "e1e2" not in moves
    assert "e1d1" in moves


def test_king_can_capture_unprotected_rook():
    board = Board.from_fen("7k/8/8/8/8/8/4r3/4K3 w - - 0 1")
    moves = {m.uci() for m in legal_moves(board) if m.src == 4}
    assert "e1e2" in moves

def test_knight_attacks_e1():
    board = Board.from_fen("7k/8/8/8/8/3n4/8/4K3 w - - 0 1")
    assert is_attacked(board, 4, "b")  # black knight on d3 attacks e1


def test_king_cannot_step_into_check():
    board = Board.from_fen("4r2k/8/8/8/8/8/8/4K3 w - - 0 1")
    moves = {m.uci() for m in legal_moves(board) if m.src == 4}
    assert "e1e2" not in moves
    assert "e1d1" in moves

def test_only_side_to_move_generates_moves():
    board = Board.from_fen("1n5k/8/8/8/8/8/8/R6K w - - 0 1")
    moves = {m.uci() for m in pseudo_legal_moves(board) if m.src == 57}
    assert moves == set()


@pytest.mark.parametrize(
    ("castle", "king_dst", "rook_src", "rook_dst"),
    [("e1c1", 2, 0, 3), ("e1g1", 6, 7, 5)],
)
def test_castling_moves_rook_with_king(castle, king_dst, rook_src, rook_dst):
    board = Board.from_fen(
        "r3k2r/p1ppqpb1/bn2pnp1/3PN3/1p2P3/2N2Q1p/PPPBBPPP/R3K2R w KQkq - 0 1"
    )
    move = next(move for move in legal_moves(board) if move.uci() == castle)
    after = make_move(board, move)

    assert after.squares[king_dst] == "K"
    assert after.squares[rook_src] is None
    assert after.squares[rook_dst] == "R"


def test_kiwipete_a2a4_allows_en_passant_capture():
    board = Board.from_fen(
        "r3k2r/p1ppqpb1/bn2pnp1/3PN3/Pp2P3/2N2Q1p/1PPBBPPP/R3K2R b KQkq a3 0 1"
    )
    move = next((move for move in legal_moves(board) if move.uci() == "b4a3"), None)

    assert move is not None
    after = make_move(board, move)
    assert after.squares[16] == "p"  # black pawn reaches a3
    assert after.squares[24] is None  # white pawn on a4 is captured
