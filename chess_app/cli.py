"""Command-line interface for the chess move generator."""
import argparse
import sys
import time

from chess_app.board import Board
from chess_app.movegen import legal_moves
from chess_app.perft import perft
from chess_app.render_text import render_board


def _build_parser():
    parser = argparse.ArgumentParser(prog="python -m chess_app")
    commands = parser.add_subparsers(dest="command", required=True)
    show = commands.add_parser("show", help="display a board and its legal moves")
    show.add_argument("fen", help="position in FEN notation")
    count = commands.add_parser("perft", help="count positions at a search depth")
    count.add_argument("fen", help="position in FEN notation")
    count.add_argument("depth", type=int, help="number of plies to search")
    return parser


def main(argv=None):
    args = _build_parser().parse_args(argv)
    try:
        board = Board.from_fen(args.fen)
    except ValueError as exc:
        print(f"FEN error: {exc}", file=sys.stderr)
        return 2

    if args.command == "show":
        print(render_board(board))
        moves = sorted(move.uci() for move in legal_moves(board))
        print("Legal moves: " + " ".join(moves))
        return 0

    if args.depth < 0:
        print("Depth must be non-negative", file=sys.stderr)
        return 2

    started = time.perf_counter()
    nodes = perft(board, args.depth)
    elapsed = time.perf_counter() - started
    print(f"Nodes: {nodes}")
    print(f"Elapsed time: {elapsed:.6f} seconds")
    return 0
