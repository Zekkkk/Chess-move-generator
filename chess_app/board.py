"""Board representation.

Squares are stored as a flat list of 64 entries. Index 0 is a1, index 7
is h1, index 56 is a8, and index 63 is h8. Each entry is a piece letter
(uppercase for white, lowercase for black) or None for an empty square.
"""


class Board:
    def __init__(self, squares):
        # Store the 64-entry list of squares. Keeping it under a different
        # name from the pieces() method avoids a naming clash.
        self.squares = squares

    @classmethod
    def starting_position(cls):
        # Build the standard starting layout and return a new Board.
        # Using cls (not Board) lets subclasses build themselves.
        squares = [None] * 64

        # Pawns: rank 2 (indices 8-15) for white, rank 7 (48-55) for black.
        for i in range(8):
            squares[8 + i] = "P"
            squares[48 + i] = "p"

        # Back rank: the same piece order on rank 1 (white) and rank 8 (black).
        back_rank = "RNBQKBNR"
        for i, piece in enumerate(back_rank):
            squares[i] = piece                # white, rank 1
            squares[56 + i] = piece.lower()   # black, rank 8

        return cls(squares)

    def pieces(self):
        # Return (square_index, piece) for every occupied square.
        # The test counts these to check for 32 pieces at the start.
        return [(i, p) for i, p in enumerate(self.squares) if p is not None]


    @classmethod
    def from_fen(cls, fen):
        # parse the piece placement field ( the first FEN field).
        # FEN lists ranks 8 first and rank 1 last, separated by "/"
        placement = fen.split()[0]
        ranks = placement.split("/")
        squares = [None] * 64
        for row , rank_text in enumerate (ranks):
            rank = 7 - row
            file = 0
            for ch in rank_text:
                if ch.isdigit():
                    file += int(ch)
                else:
                    squares[rank * 8 + file] = ch
                    file += 1
        return cls(squares)    