# Chess Move Generator

A small chess move generator in Python, built as a student project with strict test-driven development. The project grows one tested behavior at a time so the implementation can be written and understood incrementally.

## Setup

Requires Python 3.12. Create and activate a virtual environment, then install the test tools:

```sh
python3.12 -m venv .venv
source .venv/bin/activate
python -m pip install pytest hypothesis
```

## Run tests

From the repository root:

```sh
.venv/bin/python -m pytest -v
```

## Project layout

- `chess_app/` — chess board, move generation, perft, text rendering, and command-line code
- `tests/` — behavior-focused tests
- `todo.md` — project roadmap, conventions, and the current next TDD task

## Chess representation

Squares are numbered 0–63 with `a1 = 0` and `h8 = 63`, using `rank * 8 + file`. White pieces use uppercase letters and black pieces lowercase letters. Moves use UCI notation, for example `a1b3` or `a7a8q`.

Follow the red-green workflow in [todo.md](todo.md): first add a focused failing test, inspect the failure, and wait before implementing the behavior.
