"""Move generation. Starts with knights only; more pieces are added story by story."""
from dataclasses import dataclass

FILES = "abcdefgh"

# The eight (file, rank) steps a knight can take.
KNIGHT_OFFSETS = [(1, 2), (2, 1), (2, -1), (1, -2),
                  (-1, -2), (-2, -1), (-2, 1), (-1, 2)]


KING_OFFSETS = [(1, 0), (1, 1), (0, 1), (-1, 1),
                (-1, 0), (-1, -1), (0, -1), (1, -1)]
# Which offsets each supported piece uses. Other pieces are added in later stories.

OFFSETS = {"N": KNIGHT_OFFSETS, "K": KING_OFFSETS}




def file_of(sq):
    return sq % 8


def rank_of(sq):
    return sq // 8


def sq_name(sq):
    """Square index to name, for example 0 -> 'a1'."""
    return FILES[file_of(sq)] + str(rank_of(sq) + 1)


@dataclass(frozen=True)
class Move:
    src: int
    dst: int
    promotion: str | None = None

    def uci(self):
        return sq_name(self.src) + sq_name(self.dst) + (self.promotion or "")



def pseudo_legal_moves(board):
    """Moves that follow piece rules. Legality checks come later."""
    moves = []
    for sq, piece in board.pieces():
        if piece in ("P", "p"):
            for dst in pawn_pushes(board, sq, piece):
                moves.append(Move(sq, dst))
            continue  # pawns are handled above; skip the offset logic

        offsets = OFFSETS.get(piece)
        if offsets is None:
            continue  # this piece type isn't implemented yet
        f, r = file_of(sq), rank_of(sq)
        for df, dr in offsets:
            nf, nr = f + df, r + dr
            if not (0 <= nf < 8 and 0 <= nr < 8):
                continue  # off the board
            dst = nr * 8 + nf
            target = board.squares[dst]
            # Blocked by a piece of the same color.
            if target is not None and target.isupper() == piece.isupper():
                continue
            moves.append(Move(sq, dst))
    return moves

def pawn_pushes(board, sq, piece):
    """Return the destination square indices a pawn can push to, ignoring captures."""
    f, r = file_of(sq), rank_of(sq)

    if piece == "P":
        step, start_rank, last_rank = 1, 1, 7 # white pawns move up
    elif piece == "p":
        step, start_rank, last_rank = -1, 6, 0 # black pawns move down
    else:
        return []

    if r == last_rank:
        return []  # a pawn on its last rank can't push; promotion is handled later

    pushes = []
    one = (r + step) * 8 + f
    if board.squares[one] is None:
        pushes.append(one) # one-square push is always possible if the square is empty
        if r == start_rank:
            two = (r + 2 * step) * 8 + f
            if board.squares[two] is None: # two sqare push is only possible if the square in front is empty
                pushes.append(two)
    return pushes