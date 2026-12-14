import pytest
from chess_app.board import Board
from chess_app.perft import perft

def test_perft_start_depth_0():
    assert perft(Board.starting_position(), 0) == 1


def test_perft_start_depth_1():
    assert perft(Board.starting_position(), 1) == 20



def test_perft_start_depth_2():
    assert perft(Board.starting_position(), 2) == 400


@pytest.mark.slow
def test_perft_start_depth_3():
    assert perft(Board.starting_position(), 3) == 8902


KIWIPETE = "r3k2r/p1ppqpb1/bn2pnp1/3PN3/1p2P3/2N2Q1p/PPPBBPPP/R3K2R w KQkq - 0 1"


def test_perft_kiwipete_depth_1():
    assert perft(Board.from_fen(KIWIPETE), 1) == 48


def test_perft_kiwipete_depth_2():
    assert perft(Board.from_fen(KIWIPETE), 2) == 2039


def test_perft_kiwipete_depth_3():
    assert perft(Board.from_fen(KIWIPETE), 3) == 97862
