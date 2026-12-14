import subprocess
import sys


VALID_FEN = "7k/8/8/8/8/8/8/R6K w - - 0 1"
INVALID_FEN = "8/8/8/8/8/8/8 w - - 0 1"


def run_show(fen):
    return subprocess.run(
        [sys.executable, "-m", "chess_app", "show", fen],
        capture_output=True,
        text=True,
    )


def test_show_prints_board_and_sorted_legal_moves():
    result = run_show(VALID_FEN)

    assert result.returncode == 0
    lines = result.stdout.splitlines()
    assert [line[0] for line in lines[:8]] == list("87654321")
    assert "a b c d e f g h" in result.stdout
    move_line = next(line for line in lines if line.startswith("Legal moves:"))
    moves = move_line.partition(":")[2].split()
    assert moves
    assert moves == sorted(moves)


def test_show_invalid_fen_exits_with_error():
    result = run_show(INVALID_FEN)

    assert result.returncode != 0
    assert "fen" in result.stderr.lower()
