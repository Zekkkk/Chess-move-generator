"""Move generation: pseudo-legal moves for knights, kings, pawns, rooks, and bishops.

Squares are indexed 0-63 (a1 = 0, h8 = 63). Moves are returned as Move objects.
Legality checks (king safety) are added in a later story.
"""
from dataclasses import dataclass

FILES = "abcdefgh"

# The eight (file, rank) steps a knight can take.
KNIGHT_OFFSETS = [(1, 2), (2, 1), (2, -1), (1, -2),
                  (-1, -2), (-2, -1), (-2, 1), (-1, 2)]

# The eight one-square steps a king can take.
KING_OFFSETS = [(1, 0), (1, 1), (0, 1), (-1, 1),
                (-1, 0), (-1, -1), (0, -1), (1, -1)]

ROOK_DIRS = [(1, 0), (-1, 0), (0, 1), (0, -1)]  # right, left, up, down

BISHOP_DIRS = [(1, 1), (1, -1), (-1, 1), (-1, -1)]  # four diagonals

# Which offsets each non-pawn, non-slider piece uses.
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


def pawn_pushes(board, sq, piece):
    """Return the destination square indices a pawn can push to, ignoring captures."""
    f, r = file_of(sq), rank_of(sq)

    if piece == "P":
        step, start_rank, last_rank = 1, 1, 7  # white pawns move up
    elif piece == "p":
        step, start_rank, last_rank = -1, 6, 0  # black pawns move down
    else:
        return []

    if r == last_rank:
        return []  # a pawn on its last rank can't push; promotion comes later

    pushes = []
    one = (r + step) * 8 + f
    if board.squares[one] is None:
        pushes.append(one)
        if r == start_rank:
            two = (r + 2 * step) * 8 + f
            if board.squares[two] is None:
                pushes.append(two)
    return pushes


def pawn_captures(board, sq, piece):
    """Return the destination square indices a pawn can capture to, ignoring pushes."""
    f, r = file_of(sq), rank_of(sq)

    if piece == "P":
        step, last_rank = 1, 7  # white pawns move up
    elif piece == "p":
        step, last_rank = -1, 0  # black pawns move down
    else:
        return []

    if r == last_rank:
        return []  # a pawn on its last rank can't capture; promotion comes later

    captures = []
    for df in (-1, 1):
        nf = f + df
        if not (0 <= nf < 8):
            continue  # off the board
        nr = r + step
        dst = nr * 8 + nf
        target = board.squares[dst]
        # Only capture pieces of the opposite color.
        if target is not None and target.isupper() != piece.isupper():
            captures.append(dst)
    return captures


def promotion_moves(sq, dst, piece):
    """Return the Move objects for a pawn move from sq to dst."""
    last_rank = 7 if piece == "P" else 0
    if rank_of(dst) == last_rank:
        return [Move(sq, dst, promo) for promo in "qrbn"]
    return [Move(sq, dst)]


def slide_moves(board, sq, piece, directions):
    """Return destination indices a sliding piece can reach along the given directions."""
    moves = []
    f, r = file_of(sq), rank_of(sq)
    for df, dr in directions:
        nf, nr = f + df, r + dr
        while 0 <= nf < 8 and 0 <= nr < 8:
            dst = nr * 8 + nf
            target = board.squares[dst]
            if target is not None:
                if target.isupper() != piece.isupper():
                    moves.append(dst)  # enemy piece: capture, then stop
                break                  # any piece blocks the slide
            moves.append(dst)          # empty square: keep sliding
            nf += df
            nr += dr
    return moves


def pseudo_legal_moves(board):
    """Moves that follow piece rules. Legality checks come later."""
    moves = []
    for sq, piece in board.pieces():
        if piece in ("P", "p"):
            for dst in pawn_pushes(board, sq, piece):
                moves.extend(promotion_moves(sq, dst, piece))
            for dst in pawn_captures(board, sq, piece):
                moves.extend(promotion_moves(sq, dst, piece))
            continue  # pawns are handled above; skip the offset logic

        if piece in ("R", "r"):
            for dst in slide_moves(board, sq, piece, ROOK_DIRS):
                moves.append(Move(sq, dst))
            continue  # rooks are handled above; skip the offset logic

        if piece in ("B", "b"):
            for dst in slide_moves(board, sq, piece, BISHOP_DIRS):
                moves.append(Move(sq, dst))
            continue  # bishops are handled above; skip the offset logic

        if piece in ("Q", "q"):
            for dst in queen_moves(board, sq, piece):
                moves.append(Move(sq, dst))
            continue  # queens are handled above; skip the offset logic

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

        # Castling is an extra king move, so it's added after the normal steps.
        if piece in ("K", "k"):
            for dst in castling_moves(board, sq, piece):
                moves.append(Move(sq, dst))
    return moves



def queen_moves(board, sq, piece):
    """Return destination indices a queen can reach."""
    return slide_moves(board, sq, piece, ROOK_DIRS + BISHOP_DIRS)   




def castling_moves(board, sq, piece):
    """Return destination indices a king on sq can castle to."""
    if piece == "K":
        base, ks, qs, rook = 0, "K", "Q", "R"
    elif piece == "k":
        base, ks, qs, rook = 56, "k", "q", "r"
    else:
        return []

    if sq != base + 4:  # the king must be on its home square (e1 or e8)
        return []

    dests = []
    # Kingside: rook on h-file, f and g empty. King lands on g.
    if (ks in board.castling
            and board.squares[base + 7] == rook
            and board.squares[base + 5] is None
            and board.squares[base + 6] is None):
        dests.append(base + 6)

    # Queenside: rook on a-file, b, c, and d empty. King lands on c.
    if (qs in board.castling
            and board.squares[base] == rook
            and all(board.squares[base + i] is None for i in (1, 2, 3))):
        dests.append(base + 2)

    return dests



    
    

