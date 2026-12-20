"""Move generation: pseudo-legal moves for pawns, knights, bishops, rooks, queens, and kings.

Squares are indexed 0-63 (a1 = 0, h8 = 63). Moves are returned as Move objects.
Legality checks (full king safety) are added in a later story.
"""
from dataclasses import dataclass

from chess_app.board import Board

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
OFFSETS = {
    "N": KNIGHT_OFFSETS,
    "n": KNIGHT_OFFSETS,
    "K": KING_OFFSETS,
    "k": KING_OFFSETS,
}

# Which direction list each sliding piece uses. The queen uses both.
SLIDERS = {
    "R": ROOK_DIRS, "r": ROOK_DIRS,
    "B": BISHOP_DIRS, "b": BISHOP_DIRS,
    "Q": ROOK_DIRS + BISHOP_DIRS, "q": ROOK_DIRS + BISHOP_DIRS,
}

# Pawn rules for each color. White moves up the board, black moves down.
PAWN_INFO = {
    "P": {"step": 1, "start_rank": 1, "last_rank": 7},
    "p": {"step": -1, "start_rank": 6, "last_rank": 0},
}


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
    info = PAWN_INFO.get(piece)
    if info is None:
        return []

    f, r = file_of(sq), rank_of(sq)
    step = info["step"]
    if r == info["last_rank"]:
        return []  # a pawn on its last rank can't push

    pushes = []
    one = (r + step) * 8 + f
    if board.squares[one] is None:
        pushes.append(one)
        if r == info["start_rank"]:
            two = (r + 2 * step) * 8 + f
            if board.squares[two] is None:
                pushes.append(two)
    return pushes


def pawn_captures(board, sq, piece):
    """Return the destination square indices a pawn can capture to, ignoring pushes."""
    info = PAWN_INFO.get(piece)
    if info is None:
        return []

    f, r = file_of(sq), rank_of(sq)
    step = info["step"]
    if r == info["last_rank"]:
        return []  # a pawn on its last rank can't capture

    captures = []
    for df in (-1, 1):
        nf = f + df
        if not (0 <= nf < 8):
            continue  # off the board
        dst = (r + step) * 8 + nf
        target = board.squares[dst]
        # Only capture pieces of the opposite color.
        if target is not None and target.isupper() != piece.isupper():
            captures.append(dst)
        elif target is None and dst == board.en_passant:
            captured_sq = dst - 8 if piece == "P" else dst + 8
            captured_piece = "p" if piece == "P" else "P"
            if board.squares[captured_sq] == captured_piece:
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


def offset_moves(board, sq, piece):
    """Return Move objects for a piece that steps a fixed set of offsets."""
    f, r = file_of(sq), rank_of(sq)
    moves = []
    for df, dr in OFFSETS[piece]:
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

def is_attacked(board, sq, by):
    """Return True if any piece of color `by` ('w' or 'b') attacks square sq."""
    attacker_is_white = by == "w"

    # Sliding pieces: rooks, bishops, queens.
    for df, dr in ROOK_DIRS + BISHOP_DIRS:
        f, r = file_of(sq) + df, rank_of(sq) + dr
        while 0 <= f < 8 and 0 <= r < 8:
            target = board.squares[r * 8 + f]
            if target is not None:
                if target.isupper() == attacker_is_white:
                    kind = target.upper()
                    straight = (df == 0 or dr == 0)
                    if kind == "Q" or (kind == "R" and straight) or (kind == "B" and not straight):
                        return True
                break
            f += df
            r += dr

    # Knights: step out by each knight offset and look for an enemy knight.
    knight = "N" if attacker_is_white else "n"
    for df, dr in KNIGHT_OFFSETS:
        f, r = file_of(sq) + df, rank_of(sq) + dr
        if 0 <= f < 8 and 0 <= r < 8 and board.squares[r * 8 + f] == knight:
            return True

    # Pawns: a white pawn attacking sq sits one rank below it; a black pawn one rank above.
    pawn = "P" if attacker_is_white else "p"
    pawn_rank = rank_of(sq) - 1 if attacker_is_white else rank_of(sq) + 1
    for df in (-1, 1):
        f = file_of(sq) + df
        if 0 <= f < 8 and 0 <= pawn_rank < 8 and board.squares[pawn_rank * 8 + f] == pawn:
            return True

    # Kings: step out by each king offset and look for an enemy king.
    king = "K" if attacker_is_white else "k"
    for df, dr in KING_OFFSETS:
        f, r = file_of(sq) + df, rank_of(sq) + dr
        if 0 <= f < 8 and 0 <= r < 8 and board.squares[r * 8 + f] == king:
            return True

    return False


def king_square_of(board, color):
    """Return the square index of the king of `color` ('w' or 'b'), or None."""
    target = "K" if color == "w" else "k"
    for i, p in enumerate(board.squares):
        if p == target:
            return i
    return None


def legal_moves(board):
    """Pseudo-legal moves that do not leave the mover's own king attacked."""
    mover = board.side
    attacker = "b" if mover == "w" else "w"
    result = []
    for move in pseudo_legal_moves(board):
        after = make_move(board, move)
        king = king_square_of(after, mover)
        if king is None or not is_attacked(after, king, attacker):
            result.append(move)
    return result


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
    enemy = "b" if piece == "K" else "w"

    # The king can't castle out of check.
    if is_attacked(board, sq, enemy):
        return dests

    # Kingside: rook on h-file, f and g empty and not attacked. King lands on g.
    if (ks in board.castling
            and board.squares[base + 7] == rook
            and board.squares[base + 5] is None
            and board.squares[base + 6] is None
            and not is_attacked(board, base + 5, enemy)
            and not is_attacked(board, base + 6, enemy)):
        dests.append(base + 6)

    # Queenside: rook on a-file, b, c, and d empty. King passes d and lands on c.
    if (qs in board.castling
            and board.squares[base] == rook
            and all(board.squares[base + i] is None for i in (1, 2, 3))
            and not is_attacked(board, base + 3, enemy)
            and not is_attacked(board, base + 2, enemy)):
        dests.append(base + 2)

    return dests


def pseudo_legal_moves(board):
    """Moves that follow piece rules. Legality checks come later."""
    moves = []
    for sq, piece in board.pieces():
        if piece.isupper() != (board.side == "w"):
            continue # onlt for the side to move generates moves


        if piece in PAWN_INFO:
            for dst in pawn_pushes(board, sq, piece):
                moves.extend(promotion_moves(sq, dst, piece))
            for dst in pawn_captures(board, sq, piece):
                moves.extend(promotion_moves(sq, dst, piece))

        elif piece in SLIDERS:
            for dst in slide_moves(board, sq, piece, SLIDERS[piece]):
                moves.append(Move(sq, dst))

        elif piece in OFFSETS:
            moves.extend(offset_moves(board, sq, piece))
            # Castling is an extra king move, so it's added after the normal steps.
            if piece in ("K", "k"):
                for dst in castling_moves(board, sq, piece):
                    moves.append(Move(sq, dst))
    return moves


def make_move(board, move):
    """Return a new Board with `move` applied. The original board is unchanged."""
    piece = board.squares[move.src] # read the piece before clearing its square
    new_squares = list(board.squares) #an independent copy of the list

    # En passant captures the pawn beside the destination, not on it.
    if piece in PAWN_INFO and move.dst == board.en_passant and board.squares[move.dst] is None:
        captured_sq = move.dst - 8 if piece == "P" else move.dst + 8
        new_squares[captured_sq] = None

    # Castling moves the rook as well as the king.
    if piece in ("K", "k") and abs(move.dst - move.src) == 2:
        if move.dst > move.src:  # kingside
            rook_src, rook_dst = move.src + 3, move.src + 1
        else:  # queenside
            rook_src, rook_dst = move.src - 4, move.src - 1
        new_squares[rook_dst] = new_squares[rook_src]
        new_squares[rook_src] = None

    new_squares[move.src] = None
    new_squares[move.dst] = piece
    new_side = "b" if piece.isupper() else "w"
    new_en_passant = (move.src + move.dst) // 2 if piece in PAWN_INFO and abs(move.dst - move.src) == 16 else None
    return Board(new_squares, board.castling, new_side, new_en_passant)
