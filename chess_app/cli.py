"""Command-line interface for the chess move generator."""
import argparse
import sys

from chess_app.board import Board
from chess_app.movegen import legal_moves
from chess_app.render_text import render_board


def _build_parser():
    parser = argparse.ArgumentParser(prog="python -m chess_app")
    commands = parser.add_subparsers(dest="command", required=True)
    show = commands.add_parser("show", help="display a board and its legal moves")
    show.add_argument("fen", help="position in FEN notation")
    return parser


def main(argv=None):
    args = _build_parser().parse_args(argv)
    try:
        board = Board.from_fen(args.fen)
    except ValueError as exc:
        print(f"FEN error: {exc}", file=sys.stderr)
        return 2

    print(render_board(board))
    moves = sorted(move.uci() for move in legal_moves(board))
    print("Legal moves: " + " ".join(moves))
    return 0
