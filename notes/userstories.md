# User stories, acceptance criteria, tests, and history

This document summarizes each project story, its acceptance criteria, related tests, and recorded commits. Test names and commit hashes come from the test tree and Git history. Status labels describe the recorded history; Git does not preserve the original pytest output for every cycle.

## Epic 1 — Board setup

### Story 1.1 — Reject malformed FEN

**Story:** As a caller of the board parser, I want malformed FEN piece placement to raise `ValueError`, so that invalid board layouts are not silently accepted.

**Acceptance criteria:**
- Reject piece placement containing fewer or more than eight ranks.
- Reject a rank whose pieces and empty-square counts do not total exactly eight squares.
- Continue to accept the valid FEN piece-placement case already covered by the existing test.

**Tests:** `test_fen_with_wrong_rank_count_raises`, `test_rank_with_too_many_squares_raises`, `test_from_fen_places_pieces_correctly`.

**History status:** fixed. Commits: `4d745a3`, `05c9b34`.

## Epic 2 — Knight movement

### Story 2.1 — Knight moves from a corner

**Story:** As a player, I want a knight in the a1 corner to move only to squares it can reach, so that board edges are handled correctly.

**Acceptance criteria:** In `7k/8/8/8/8/8/8/N6K w - - 0 1`, the white knight's moves are exactly `a1b3` and `a1c2`; destinations beyond the board are omitted.

**Tests:** `test_knight_on_a1_has_two_moves`.

**History status:** red-green. Commits: `1c7e84f`, `0dd0caa`.

### Story 2.2 — Knight moves from the center

**Story:** As a player, I want a centrally placed knight to reach each of its eight destinations, so that all knight offsets are represented.

**Acceptance criteria:** In `7k/8/8/8/3N4/8/8/7K w - - 0 1`, the knight on d4 can move to b3, b5, c2, c6, e2, e6, f3, and f5, and has no other moves.

**Tests:** `test_knight_on_d4_has_eight_moves`.

**History status:** regression. Commit: `ebd0eed`.

### Story 2.3 — Knight cannot land on a friendly piece

**Story:** As a player, I want a knight to avoid squares occupied by my own pieces, so that generated moves never capture friendly pieces.

**Acceptance criteria:** In the supplied a1 knight and b3 white pawn case, the knight cannot move to b3 and its only move is `a1c2`.

**Tests:** `test_knight_does_not_capture_own_piece`.

**History status:** regression. Commit: `fa772c1`.

## Epic 3 — King and pawn movement

### Story 3.1 — King moves from a corner

**Story:** As a player, I want a king to move one square in any direction when the destination is on the board, so that basic king movement works at an edge.

**Acceptance criteria:** In `7k/8/8/8/8/8/8/K7 w - - 0 1`, the white king on a1 has exactly `a1a2`, `a1b1`, and `a1b2`.

**Tests:** `test_king_in_corner_has_three_moves`.

**History status:** red-green. Commits: `68d2687`, `f51a9bf`.

### Story 3.2 — Pawn pushes one or two squares

**Story:** As a player, I want a pawn on its starting rank to move forward one square or two clear squares, so that ordinary pawn advances work.

**Acceptance criteria:** In `7k/8/8/8/8/8/P7/7K w - - 0 1`, the pawn on a2 has exactly `a2a3` and `a2a4`.

**Tests:** `test_pawn_on_a2_can_push_one_or_two`.

**History status:** red-green with a follow-up fix. Commits: `8306646`, `3fea3a1`, `dab0bdc`.

### Story 3.3 — A piece blocks a pawn push

**Story:** As a player, I want a pawn to stop when the square ahead is occupied, so that it cannot move through or onto another piece by pushing.

**Acceptance criteria:** In `7k/8/8/8/8/p7/P7/7K w - - 0 1`, the white pawn on a2 has no forward moves because a3 is occupied.

**Tests:** `test_blocked_pawn_has_no_moves`.

**History status:** regression. Commit: `1ee1294`.

### Story 3.4 — Pawn captures diagonally

**Story:** As a player, I want a pawn to capture an opposing piece one square diagonally forward, so that pawn captures differ from pawn pushes.

**Acceptance criteria:** In `7k/8/8/8/8/1p6/P7/7K w - - 0 1`, the white pawn on a2 can move to a3 and a4 and capture on b3: exactly `a2a3`, `a2a4`, `a2b3`.

**Tests:** `test_pawn_captures_diagonally`.

**History status:** red-green. Commits: `58c8234`, `970d788`.

### Story 3.5 — Pawn promotes on the last rank

**Story:** As a player, I want a pawn reaching the final rank to choose a promotion piece, so that promotion is explicit in the move list.

**Acceptance criteria:** In `7k/P7/8/8/8/8/8/7K w - - 0 1`, the a7 pawn has four moves: `a7a8q`, `a7a8r`, `a7a8b`, and `a7a8n`.

**Tests:** `test_pawn_promotes_to_four_pieces`.

**History status:** red-green. Commits: `1258204`, `55e81ee`.

## Epic 4 — Sliding piece movement

### Story 4.1 — Rook stops at an occupied square

**Story:** As a player, I want a rook to travel along ranks and files until a piece blocks it, so that it cannot jump over pieces.

**Acceptance criteria:** In `7k/8/8/8/8/P7/8/R6K w - - 0 1`, the rook on a1 can move to a2 and b1 through g1, cannot move to a3, and has no moves beyond its own pawn on a3 along that file.

**Tests:** `test_rook_stops_at_own`.

**History status:** red-green. Commits: `31ff93e`, `1cbec3f`.

### Story 4.2 — Bishop moves diagonally and stops at blockers

**Story:** As a player, I want a bishop to travel diagonally and stop at the first occupied square, so that its movement follows diagonal lines.

**Acceptance criteria:** Use the supplied bishop-on-c1 and pawn-on-e3 case. The bishop may move along open diagonal squares, may not pass through the pawn, and may not land on its own pawn. Write the exact expected move list from that supplied case before running the test.

**Tests:** `test_bishop_moves_diagonally_and_stops_at_blocker`.

**History status:** red-green with duplicate red attempts. Commits: `e603e48`, `636f66e`, `8374575`.

### Story 4.3 — Queen combines rook and bishop movement

**Story:** As a player, I want a queen to move along ranks, files, and diagonals, so that it combines the rook and bishop movement rules.

**Acceptance criteria:** For the supplied empty d4 queen position, the queen's destinations are the union of rook and bishop destinations from d4, with no duplicates and no off-board squares.

**Tests:** `test_queen_combines_rook_and_bishop_moves`.

**History status:** red-green. Commits: `fa2db79`, `831d397`.

## Epic 5 — Special moves

### Story 5.1 — Castling when permitted

**Story:** As a player, I want a king with castling rights to castle when the required path is available, so that both standard castling moves can be generated.

**Acceptance criteria:** In `r3k2r/8/8/8/8/8/8/R3K2R w KQkq - 0 1`, white has both `e1g1` and `e1c1` among its moves.

**Tests:** `test_castling_both_sides_available`; later rook application coverage: `test_castling_moves_rook_with_king`.

**History status:** red-green with duplicate red attempts; rook movement was fixed during Kiwipete depth 3. Commits: `242edd0`, `776678f`, `8b9426d`, `cf70d7e`, `d4b55da`.

### Story 5.2 — Castling cannot pass through attack

**Story:** As a player, I want castling to be disallowed through an attacked square, so that the king does not cross danger while castling.

**Acceptance criteria:** In `5rk1/8/8/8/8/8/8/R3K2R w KQ - 0 1`, black's rook attacks f1. White cannot castle kingside with `e1g1`, while queenside `e1c1` remains available.

**Tests:** `test_no_kingside_castle_through_attack`.

**History status:** red-green; one red attempt was explicitly a type-error correction. Commits: `da52d33`, `0fe2ff2`, `d5011f8`.

### Story 5.3 — En passant removes the captured pawn

**Story:** As a player, I want an eligible pawn to capture en passant, so that the opponent's just-advanced pawn is removed from its original square.

**Acceptance criteria:** In `7k/8/8/3pP3/8/8/8/7K w - d6 0 1`, the pawn on e5 can move to d6 with `e5d6`; after applying the move, the black pawn on d5 is absent.

**Tests:** `test_kiwipete_a2a4_allows_en_passant_capture` checks availability and removal for the Kiwipete-derived `b4a3` capture.

**History status:** fixed through the Kiwipete perft investigation. Commits: `87fbcd8`, `cbc88ea`.

### Story 5.4 — Promotion by capture

**Story:** As a player, I want a pawn that captures onto the last rank to promote, so that captures do not skip promotion choices.

**Acceptance criteria:** In the supplied case with a white pawn on b7 and a black rook on a8, the four capture promotions are `b7a8q`, `b7a8r`, `b7a8b`, and `b7a8n`.

**Tests:** `test_pawn_promotes_when_capturing`.

**History status:** regression; existing promotion logic already produced the capture promotions. Commit: `822cf06`.

## Epic 6 — Legal move filtering

### Story 6.1 — Applying a move preserves the original board

**Story:** As a developer, I want applying a move to return a new board, so that exploring a move does not mutate the current position.

**Acceptance criteria:** The returned board has the moved piece on the destination; the source is empty; the original board is unchanged; and the side to move flips.

**Tests:** `test_make_move_does_not_mutate_original`.

**History status:** red-green. Commits: `b589abc`, `44481dc`.

### Story 6.2 — Detect squares attacked by a side

**Story:** As a developer, I want to ask whether a square is attacked by a color, so that king safety and castling can use one consistent rule.

**Acceptance criteria:** The supplied black rook on e8 attacks e1 along an empty file; the supplied knight on a1 does not attack e1.

**Tests:** `test_is_attacked_by_rook_on_open_file`, `test_knight_on_a1_does_not_attack_e1`, `test_pawn_attacks_diagonally_forward`, `test_king_attacks_adjacent_square`, `test_knight_attacks_e1`.

**History status:** red-green plus regression tests. Commits: `92533fe`, `fb934cf`, `9b18e12`, `737f360`, `40fc890`, `7d5c035`.

### Story 6.3 — A pinned piece cannot expose its king

**Story:** As a player, I want a piece pinned to my king to have no move that exposes the king to check, so that generated legal moves protect the king.

**Acceptance criteria:** In `4r2k/8/8/8/8/8/4N3/4K3 w - - 0 1`, the white knight on e2 has no legal moves because moving it exposes the white king on e1 to the rook on e8.

**Tests:** `test_pinned_knight_has_no_legal_moves`.

**History status:** fixed, but the test was introduced in the same green commit as the implementation rather than in a prior red commit. Commit: `737f360`.

### Story 6.4 — King cannot move into check

**Story:** As a player, I want the king's destination square to be safe, so that a king move never leaves my king attacked.

**Acceptance criteria:** In `4r2k/8/8/8/8/8/8/4K3 w - - 0 1`, `e1e2` is not legal because the e-file rook attacks e2; `e1d1` is legal.

**Tests:** `test_king_cannot_step_into_check`.

**History status:** regression. Commit: `935b4c7`. The source currently defines this test name twice; pytest collects only the later definition.

## Epic 7 — Perft and move-generation checks

### Story 7.1 — Starting position perft at depths one and two

**Story:** As a developer, I want perft counts for shallow move trees to match known totals, so that basic move generation and recursive board updates are checked together.

**Acceptance criteria:** From `Board.starting_position()`, depth 1 returns 20 and depth 2 returns 400.

**Tests:** `test_perft_start_depth_1`, `test_perft_start_depth_2`.

**History status:** red-green. Commits: `1581196`, `daddb86`.

### Story 7.2 — Starting position perft at depth three

**Story:** As a developer, I want a deeper starting-position count, so that errors that appear after several plies can be detected.

**Acceptance criteria:** Starting-position perft at depth 3 returns 8,902. Mark the test with the project's `slow` marker so it can be selected separately.

**Tests:** `test_perft_start_depth_3`.

**History status:** regression and marker registration; passed on existing move generation. Commit: `372cf67`.

### Story 7.3 — Kiwipete perft

**Story:** As a developer, I want perft counts for a position with several piece interactions, so that castling, captures, and move filtering receive broader coverage.

**Position:** `r3k2r/p1ppqpb1/bn2pnp1/3PN3/1p2P3/2N2Q1p/PPPBBPPP/R3K2R w KQkq - 0 1`.

**Acceptance criteria:** Perft returns 48 at depth 1 and 2,039 at depth 2.

**Tests:** `test_perft_kiwipete_depth_1`, `test_perft_kiwipete_depth_2`.

**History status:** red-green; perft investigation found and fixed the missing en passant branch. Commits: `87fbcd8`, `cbc88ea`.

### Story 7.4 — Divide counts explain perft totals

**Story:** As a developer, I want perft counts grouped by each first move, so that I can locate which branch contributes to a wrong total.

**Acceptance criteria:** For a supplied position and positive depth, the sum of all `divide` branch counts equals `perft` at the same depth; each branch key is a legal root move.

**Tests:** `test_divide_counts_sum_to_perft`.

**History status:** implementation preceded the regression test. Commits: `d4740fc`, `1e80f59`.

## Epic 8 — Text interface and project finish

### Story 8.1 — Display a board and its legal moves

**Story:** As a user, I want to run `python -m chess_app show "<FEN>"`, so that I can inspect a position without writing Python code.

**Acceptance criteria:** The command displays eight rank lines, file labels, and a list of legal moves for the requested position. Invalid input should be reported as an error rather than printed as a valid board.

**Tests:** `test_show_prints_board_and_sorted_legal_moves`, `test_show_invalid_fen_exits_with_error`.

**History status:** red-green. Commits: `d03d8e9`, `3d9fa0c`.

### Story 8.2 — Display a perft count from the command line

**Story:** As a user, I want to run `python -m chess_app perft "<FEN>" 2`, so that I can query a move-tree count without writing Python code.

**Acceptance criteria:** The command parses the FEN and depth, runs perft, and prints the resulting count. Invalid depth or FEN should produce a clear error.

**Tests:** `test_perft_prints_count_and_elapsed_time`.

**History status:** red-green. Commits: `bb8b72c`, `a36acb6`.

### Story 8.3 — Show coverage and TDD history

**Story:** As a reviewer, I want to inspect test coverage and the red/green development history, so that I can see which code is exercised and how the project was built.

**Acceptance criteria:** `pytest --cov=chess_app --cov-report=term-missing` completes successfully when the coverage plugin is installed; the student's `git log --oneline` shows the red and green commits for completed stories.

**Tests:** Verification only; no dedicated test function.

**History status:** verification passed; no story commit. Current verification is in the development session, and the latest relevant code/history commit is `a36acb6`.
