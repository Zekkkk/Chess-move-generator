# Chess Move Generator
![CI](https://github.com/Zekkkk/Chess-move-generator/actions/workflows/ci.yml/badge.svg)
A Python 3.12 chess move generator built incrementally with pytest and test-driven development. It parses board positions from FEN, generates pseudo-legal and legal moves, counts move trees with perft, and provides a small text CLI.

## Setup

```sh
python -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
```

`requirements.txt` lists the test and coverage tools. The application itself has no third-party runtime dependencies. If you want to use `python-chess` as an independent move-generation oracle while debugging, install it separately:

```sh
python -m pip install python-chess
```

## Tests and coverage

Run the full suite from the repository root:

```sh
pytest -v
```

Print coverage by module and missing lines:

```sh
pytest --cov=chess_app --cov-report=term-missing
```

The CLI tests launch subprocesses, so those integration tests do not contribute to the parent pytest process's coverage for `cli.py`, `__main__.py`, or `render_text.py`.

## Command-line use

Show a board and its sorted legal moves:

```sh
python -m chess_app show "7k/8/8/8/8/8/8/R6K w - - 0 1"
```

Count the legal move tree and print elapsed time:

```sh
python -m chess_app perft "r3k2r/p1ppqpb1/bn2pnp1/3PN3/1p2P3/2N2Q1p/PPPBBPPP/R3K2R w KQkq - 0 1" 2
```

## Project layout

- `chess_app/board.py` — 64-square board representation, starting position, and FEN parsing.
- `chess_app/movegen.py` — move objects, pseudo-legal and legal move generation, attack detection, and move application.
- `chess_app/perft.py` — recursive perft counts and per-first-move divide counts.
- `chess_app/render_text.py` — plain-text board rendering.
- `chess_app/cli.py` and `chess_app/__main__.py` — command parsing and `python -m chess_app` entry point.
- `tests/` — board, move-generation, perft, and CLI tests.
- `notes/` — user-story mapping and development-history notes.

Squares use indices 0–63 with `a1 = 0` and `h8 = 63`. White pieces are uppercase, black pieces are lowercase, and moves use UCI notation such as `a1b3` or `a7a8q`.
