# Tetris AI v2

Created by **Luis Enrico**.

![Tetris AI v2 demo](media/tetris-ai-v2-demo.gif)

## What Changed
- Smooth falling motion (no instant burst/hard-drop visuals).
- Piece movement is animated step-by-step (rotate, shift, then fall).
- Short line-clear flash animation for less abrupt clears.
- Built-in speed presets: `casual`, `standard`, `arcade` (default).
- Optional headless GIF recording for quick proof/demo output.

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
