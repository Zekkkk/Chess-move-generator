# Development notes by story

These notes distinguish what the current code proves from what Git history records. Old pytest output was not stored in Git; for those cycles, the commit labels show the intended red/green step, but the exact historical failure cannot be independently confirmed. The current full suite has 44 passing tests.

## Board and piece movement

### 1.1 — Malformed FEN

- **Red:** The malformed rank tests are present, but the commit that introduced them is named `red: knight on a1 has two moves` (`4d745a3`). The label does not describe the diff.
- **Green:** `05c9b34` added rank-count and rank-width validation to `Board.from_fen`.
- **Mistake/evidence:** Git history shows the message mismatch; no original pytest output is available.
- **Tests/commits:** `test_fen_with_wrong_rank_count_raises`, `test_rank_with_too_many_squares_raises`; `4d745a3`, `05c9b34`.

### 2.1 — Knight at a1

- **Red/green:** `1c7e84f` adds the corner test; `0dd0caa` implements knight offsets and board-edge checks.
- **Expected failure:** The commit names indicate a red-green cycle; historical output is not retained.
- **Tests/commits:** `test_knight_on_a1_has_two_moves`; `1c7e84f`, `0dd0caa`.

### 2.2 and 2.3 — Center knight and friendly blocker

- **Red result:** Both tests were recorded as passing against existing code, so they are regression checks rather than red steps.
- **Change:** No dedicated implementation commit was needed for these cases.
- **Tests/commits:** `test_knight_on_d4_has_eight_moves` (`ebd0eed`); `test_knight_does_not_capture_own_piece` (`fa772c1`).

### 3.1 — Corner king

- **Red/green:** `68d2687` adds the corner test; `f51a9bf` adds one-square king offsets.
- **Expected failure:** The history labels indicate red then green; exact old output is unavailable.
- **Test/commits:** `test_king_in_corner_has_three_moves`; `68d2687`, `f51a9bf`.

### 3.2 and 3.3 — Pawn pushes and blockers

- **3.2 red/green:** `8306646` and `3fea3a1`; `dab0bdc` is a follow-up fix to the pawn branch in `pseudo_legal_moves`.
- **3.3 result:** `test_blocked_pawn_has_no_moves` was committed as passing on existing code (`1ee1294`).
- **Tests/commits:** `test_pawn_on_a2_can_push_one_or_two`, `test_blocked_pawn_has_no_moves`; `8306646`, `3fea3a1`, `dab0bdc`, `1ee1294`.

### 3.4 and 3.5 — Pawn capture and forward promotion

- **Red/green:** Pawn captures use `58c8234` → `970d788`; forward promotion uses `1258204` → `55e81ee`.
- **Expected failure:** The commit order is consistent with red then green; old test output is not retained.
- **Tests/commits:** `test_pawn_captures_diagonally`, `test_pawn_promotes_to_four_pieces`; commits above.

### 4.1, 4.2, and 4.3 — Sliding pieces

- **Rook:** `31ff93e` → `1cbec3f`, with `test_rook_stops_at_own`.
- **Bishop:** Two red commits (`e603e48`, `636f66e`) precede green `8374575`; the history contains a duplicate red attempt.
- **Queen:** `fa2db79` → `831d397`, using the combined rook and bishop direction tables.
- **Historical test output:** Not retained; the commit names indicate intended red/green cycles.

## Special moves and king safety

### 5.1 — Castling availability

- **Red/green:** Two red attempts (`242edd0`, `776678f`) precede `8b9426d`.
- **Design:** Castling generation checks rights, rook presence, clear path, and attacked transit squares.
- **Later issue:** `make_move` initially moved the king but not the rook; that was caught by Kiwipete depth 3 and fixed separately in `d4b55da`.
- **Test/commits:** `test_castling_both_sides_available`; `242edd0`, `776678f`, `8b9426d`, `cf70d7e`, `d4b55da`.

### 5.2 — Castling through attack

- **Red/green:** `da52d33` adds the test; `0fe2ff2` records a corrected red attempt after a type error; `d5011f8` implements the check.
- **Test:** `test_no_kingside_castle_through_attack`.
- **Historical output:** The commit name identifies the initial wrong test setup; exact pytest text is not preserved.

### 5.3 — En passant and the Kiwipete depth-2 mismatch

- **Observed failure:** Kiwipete depth 2 returned 2,038 instead of 2,039. The test failure was a one-node deficit.
- **Oracle trace:** `divide` showed root move `a2a4` had 43 replies locally and 44 in `python-chess`. The missing move was black's `b4a3` en passant capture.
- **Exact position:** After `a2a4`, the oracle FEN is `r3k2r/p1ppqpb1/bn2pnp1/3PN3/Pp2P3/2N2Q1p/1PPBBPPP/R3K2R b KQkq a3 0 1`; python-chess confirms `b4a3` is legal.
- **Red/green:** `87fbcd8` adds the Kiwipete tests and focused capture test. `cbc88ea` stores/parses the en passant square, generates the capture, removes the captured pawn, and sets the target after a double pawn push.
- **Test/commits:** `test_kiwipete_a2a4_allows_en_passant_capture`; `87fbcd8`, `cbc88ea`.

### 5.4 — Promotion by capture

- **Test result:** The initial assertion expected the capture promotions to be the pawn's only moves. It failed because the sparse supplied-piece position also leaves b8 empty, allowing forward promotions.
- **Correction:** The assertion now checks that the four required capture promotions are present, without rejecting other legal moves. The implementation already routes pawn captures through promotion handling, so this is a regression test.
- **Test/commit:** `test_pawn_promotes_when_capturing`; `822cf06`.

### 6.1 — Non-mutating move application

- **Red/green:** `b589abc` → `44481dc`; application copies the squares and returns a new board with the side flipped.
- **Test/commits:** `test_make_move_does_not_mutate_original`; `b589abc`, `44481dc`.

### 6.2 and 6.3 — Attack detection and pinned pieces

- **Attack detection:** `92533fe` → `fb934cf` covers knight and pawn attacks; `9b18e12` → `737f360` adds adjacent-king attacks.
- **Bundled work:** `737f360` also adds the pinned-knight test and its legal-move filtering implementation in the same green commit. There is no separate pinned-knight red commit.
- **Additional regression tests:** `40fc890` and `7d5c035` are labeled as passing on existing code.
- **Tests/commits:** `test_is_attacked_by_rook_on_open_file`, `test_knight_on_a1_does_not_attack_e1`, `test_pawn_attacks_diagonally_forward`, `test_king_attacks_adjacent_square`, `test_knight_attacks_e1`, `test_pinned_knight_has_no_legal_moves`; commits above.

### 6.4 and additional king-legality checks

- **Story test:** `935b4c7` records `test_king_cannot_step_into_check` as passing on existing code.
- **Additional regression commits:** `ed623d9`, `bfa9eda`, and `7d5c035` cover king captures and related king-move/attack cases.
- **Mistake:** `tests/test_movegen.py` currently defines `test_king_cannot_step_into_check` twice. Python binds the later definition to that name, so pytest collects one of them.
- **History gap:** The current TODO ends at 6.4. The user's task text refers to history through 6.5, but no 6.5 story text exists in the TODO; extra commits are therefore recorded here without inventing a 6.5 story.

## Perft bugs found during the 6.5-era work

The starting-position perft tests exposed two separate move-generation defects:

1. Before side filtering, depth 1 returned 36 instead of 20 and depth 2 returned 1,376 instead of 400. Twenty white moves were joined by 16 black pawn pushes because `pseudo_legal_moves` generated both colors.
2. After adding side filtering, depth 1 returned 20 but depth 2 returned 320 instead of 400. Black pawn replies existed, but black knights were omitted because `OFFSETS` had uppercase keys only.

`1581196` is the perft red commit. `daddb86` adds the side-to-move filter and lowercase knight/king offset keys; the next full run passed the starting-position counts. The test `test_only_side_to_move_generates_moves` was added in that green commit, so it did not have its own preceding red run and initially could pass for the wrong reason (the black knight had no moves at all).

## Kiwipete depth 3 bug

- **Red result:** `test_perft_kiwipete_depth_3` returned 97,857 instead of 97,862 (`b4de790`).
- **Oracle trace:** Root divide showed only castling branches differed: `e1c1` was 1,970 locally vs 1,887 in python-chess; `e1g1` was 1,971 vs 2,059. Their net effect was a five-node deficit.
- **Exact branch:** After `e1c1`, then black `a6b5`, python-chess's position is `r3k2r/p1ppqpb1/1n2pnp1/1b1PN3/1p2P3/2N2Q1p/PPPBBPPP/2KR3R w kq - 2 2`. The oracle has the white rook on d1; the local move application left it on a1. The local next-move set included `a1b1`, `c1d1`, `c3d1`, `e2d1`, and `h1d1`, while the oracle had `d1e1`, `d1f1`, and `d1g1`.
- **Red/green:** `cf70d7e` adds both castling-rook movement cases; `d4b55da` moves the rook along with the king. The depth-3 count then matched 97,862.
- **Oracle:** python-chess was installed under `/private/tmp/chess_oracle` for diagnosis only; it was not added as an application dependency.

## Remaining roadmap stories

### 7.1 — Starting position perft depths 1 and 2

- **Red/green:** `1581196` → `daddb86`; the observed count defects and correction are recorded above.
- **Tests:** `test_perft_start_depth_1`, `test_perft_start_depth_2`.

### 7.2 — Starting position perft depth 3

- **Result:** Test passed on existing move generation; recorded as regression in `372cf67`. `pytest.ini` registers the `slow` marker.
- **Test:** `test_perft_start_depth_3`.

### 7.3 — Kiwipete depths 1 and 2

- **Red/green:** The depth-2 red test found the en passant omission; `cbc88ea` fixed it. See the detailed trace above.
- **Tests:** `test_perft_kiwipete_depth_1`, `test_perft_kiwipete_depth_2`.

### 7.4 — Divide

- **Order deviation:** The `divide` implementation was already present as an uncommitted edit before its test. It was committed as `feat: add perft divide` (`d4740fc`), then `test_divide_counts_sum_to_perft` passed and was committed as a regression (`1e80f59`). No red failure was claimed.

### 8.1 — Show CLI

- **Red:** Both tests failed because `chess_app.__main__` did not exist (`d03d8e9`).
- **Green:** `3d9fa0c` added the module entry point, argparse command, text renderer, sorted moves, and FEN error path.
- **Tests:** `test_show_prints_board_and_sorted_legal_moves`, `test_show_invalid_fen_exits_with_error`.

### 8.2 — Perft CLI

- **Red:** The `perft` subcommand was not registered (`bb8b72c`).
- **Green:** `a36acb6` adds the command, nonnegative-depth handling, count, and elapsed-time output.
- **Test:** `test_perft_prints_count_and_elapsed_time`.

### 8.3 — Coverage and history

- **Verification:** `pytest --cov=chess_app --cov-report=term-missing` completed with 44 passing tests and 82% total statement coverage.
- **Coverage limitation:** `cli.py`, `__main__.py`, and `render_text.py` report 0% because the CLI tests exercise them in child processes not measured by the parent pytest coverage process. The report lists every module as required, but these integration paths are not reflected in the percentages.
- **Commit:** Verification only; no code commit was created for this story.

## History and prompt mismatches

- The existing `notes/git_log.txt` is a snapshot ending at `daddb86`; it omits the later Kiwipete, divide, CLI, and documentation work. Current `git log` was used as the authority.
- The latest task text numbers depth-3 and divide work as stories 7.1–7.3, while the current TODO labels starting depth 3 as 7.2, Kiwipete depth 1/2 as 7.3, and divide as 7.4. `userstories.md` follows the exact TODO text; the actual Kiwipete depth-3 fix is separately documented here.
- Several older commits have duplicate red attempts, misleading labels, regression tests, or bundled work. These are left unchanged and listed by their actual hashes in `userstories.md`.
