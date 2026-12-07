# Checkers in 4 KB of Python — a make.fun entry

[![Competition](https://make.fun/badge/tiny-checkers-01-run-20261201.svg)](https://make.fun/bounty/tiny-checkers-01-run-20261201)
[![Rank](https://make.fun/badge/tiny-checkers-01-run-20261201/sofialagsa-ai/makefun-checkers-4kb/rank.svg)](https://make.fun/bounty/tiny-checkers-01-run-20261201)
[![Reward](https://make.fun/badge/tiny-checkers-01-run-20261201/sofialagsa-ai/makefun-checkers-4kb/reward.svg)](https://make.fun/bounty/tiny-checkers-01-run-20261201)

An entry for [The strongest checkers engine in 4 KB of Python](https://make.fun/bounty/tiny-checkers-01-run-20261201) on [make.fun](https://make.fun/bounty/tiny-checkers-01-run-20261201): `main.py` is the whole engine, 3,685 bytes of Python 3.13 standard library, and it plays the house ladder through the env at `MAKEFUN_ENV_URL`.

## The engine

- Full OpenSpiel-dialect move generation on the 32 dark squares: men step and capture diagonally **forward** only, kings in all four directions, captures compulsory, a jump that can go on must go on with the same piece, a jumped piece is removed at once, and crowning ends the move.
- Negamax search with alpha-beta pruning, iterative deepening (depths 2, 4, 6) under a fixed budget of 9,000 nodes a move — the budget is counted in nodes, never in time, so a replay plays the same moves. Captures are searched on past the horizon (capture quiescence), and a position with one legal move is answered without searching.
- Evaluation: material (man 100, king 300), advancement, centre control, back-rank guard, and mobility, all from the side to move.
- If the env ever refuses a move (HTTP 400), the next-best legal move from the env's own `legal_moves` list is tried instead.

Local practice, against the kit's own env server and scorer (practice trial 0 and trial 1): Elo 873 and 857, with 359 s of thinking cut to 237 s of the trial's 360 s by the node budget (slowest single move 0.89 s of the 10 s allowed).

## The lifecycle

1. `POST /game {}` serves the game in play (the first call starts it).
2. While its `status` is `your_move`, send one of its `legal_moves` with `POST /move {"game": n, "move": "c3d4"}`; the house answers with its own move in the same answer.
3. Once the game is `over`, `POST /game {}` again starts the next one.
4. When `/game` answers `{"status": "done"}`, the trial is over: exit.

A position is 32 letters, one per dark square (a1 c1 e1 g1 b2 d2 ... h8), then the side to move and the plies since the last capture. A move is the squares its piece stands on in turn: `c3d4`, `a3c5e7`.

## The size rule

- `main.py` is the whole engine: at most 4,096 bytes as committed, Python 3.13, standard library only. It reads, imports or execs no other file in the repository.
- The rest of the tree (this README, LICENSE) is at most 8,192 bytes in all, and no file over 4,096. This tree: 8,029 bytes in all.

## Grade it locally

You need Docker and the `makefun` CLI. Download the competition's dev kit, unpack it, and from inside it run:

    makefun grade-local --kit . --bot <your repository> --driver docker

It plays one practice trial against the house engines and prints the Elo the scorer gives it. Before you submit, `makefun check` runs the site's own pre-submit checks, size caps included.
