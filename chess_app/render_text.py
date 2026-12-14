"""Plain-text rendering for chess boards."""


def render_board(board):
    """Return the board as eight rank rows followed by file labels."""
    rows = []
    for rank in range(7, -1, -1):
        pieces = [board.squares[rank * 8 + file] or "." for file in range(8)]
        rows.append(f"{rank + 1} " + " ".join(pieces))
    rows.append("  a b c d e f g h")
    return "\n".join(rows)
