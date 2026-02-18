# Tetris AI v2

Created by **Luis Enrico**.

![Tetris AI v2 demo](media/tetris-ai-v2-demo.gif)

## What Changed
- Smooth falling motion (no instant burst/hard-drop visuals).
- Piece movement is animated step-by-step (rotate, shift, then fall).
- Short line-clear flash animation for less abrupt clears.
- Built-in speed presets: `casual`, `standard`, `arcade` (default).
- Optional headless GIF recording for quick proof/demo output.

## How It Works
1. The board is a `10x20` grid and each frame updates piece motion, AI actions, drawing, and score.
2. A new piece is spawned, then the AI computes a target rotation and target `x` column.
3. Instead of instant hard drop, movement is animated in small timed steps.
4. Step order is: rotate toward target, shift left/right toward target column, then gravity moves the piece down.
5. When the piece lands, blocks are locked into the grid.
6. Full rows flash briefly (clear animation), then are removed and score is updated.

## How Self-Playing AI Was Achieved
1. For each new piece, the AI tries every rotation and every valid horizontal position.
2. For each candidate, it simulates the final landing and evaluates the resulting board.
3. The evaluation is heuristic-based (hand-crafted), not reinforcement learning.
4. The score favors cleaner boards by penalizing aggregate column height.
5. The score also penalizes holes (empty cells trapped under blocks).
6. The score also penalizes bumpiness (height differences between neighboring columns).
7. The best-scoring candidate becomes the planned move for that piece.
8. The game then executes that plan visibly over time, which keeps the self-play understandable to watch.

## Run
```bash
python tetris_aiv2.py
```

## Presets
```bash
python tetris_aiv2.py --preset arcade
python tetris_aiv2.py --preset standard
python tetris_aiv2.py --preset casual
```

## Generate Demo GIF
```bash
python tetris_aiv2.py --preset arcade --headless --max-frames 1800 --gif media/tetris-ai-v2-demo.gif --gif-step 6
```
