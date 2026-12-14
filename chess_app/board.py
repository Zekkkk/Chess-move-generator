"""Board representation for the chess move generator.

Squares are stored as a flat list of 64 entries. Index 0 is a1, index 7
is h1, index 56 is a8, and index 63 is h8. Each entry is a piece letter
(uppercase for white, lowercase for black) or None for an empty square.
"""


class Board:
    def __init__(self, squares, castling="", side="w", en_passant=None):
        # castling is any subset of "KQkq"; "" means no castling rights.
        self.squares = squares
        self.castling = castling #  any subset of "KQkq"; "" means no rights
        self.side = side # "w" or "b": whose turn it is
        self.en_passant = en_passant # target square index, or None when unavailable
        

    @classmethod
    def from_fen(cls, fen):
        fields = fen.split()
        if len(fields) < 4:
            raise ValueError(f"FEN needs at least 4 fields: {fen!r}")

        # The placement is the first field: 8 ranks separated by "/".
        ranks = fields[0].split("/")
        if len(ranks) != 8:
            raise ValueError(f"FEN must have 8 ranks, found {len(ranks)}")

        squares = [None] * 64
        for row, rank_text in enumerate(ranks):
            rank = 7 - row  # FEN lists rank 8 first
            file = 0
            for ch in rank_text:
                if ch.isdigit():
                    file += int(ch)  # a digit is a run of empty squares
                else:
                    if file > 7:
                        raise ValueError(f"too many squares in rank: {rank_text!r}")
                    squares[rank * 8 + file] = ch
                    file += 1
            # Checked once per rank, after all its characters are read.
            if file != 8:
                raise ValueError(f"rank must have 8 squares: {rank_text!r}")

        # The castling field is the third one: "KQkq", a subset, or "-" for none.
        castling = "" if fields[2] == "-" else fields[2]
        side = fields[1]
        en_passant = None
        if fields[3] != "-":
            ep_file = ord(fields[3][0]) - ord("a")
            ep_rank = int(fields[3][1]) - 1
            en_passant = ep_rank * 8 + ep_file
        return cls(squares, castling, side, en_passant)

    @classmethod
    def starting_position(cls):
        squares = [None] * 64
        for i in range(8):
            squares[8 + i] = "P"    # white pawns on rank 2
            squares[48 + i] = "p"   # black pawns on rank 7
        back_rank = "RNBQKBNR"
        for i, piece in enumerate(back_rank):
            squares[i] = piece               # white back rank on rank 1
            squares[56 + i] = piece.lower()  # black back rank on rank 8
        return cls(squares, "KQkq")

    def pieces(self):
        # Return (square_index, piece) for every occupied square.
        return [(i, p) for i, p in enumerate(self.squares) if p is not None]
