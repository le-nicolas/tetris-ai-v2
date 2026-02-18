import argparse
import copy
from pathlib import Path
import random

import pygame

# Screen dimensions
WIDTH, HEIGHT = 300, 600
BLOCK_SIZE = 30
FPS = 60

# Presets
PRESETS = {
    "casual": {
        "base_fall_ms": 260,
        "speedup_per_10_lines": 15,
        "min_fall_ms": 90,
        "ai_step_ms": 85,
    },
    "standard": {
        "base_fall_ms": 210,
        "speedup_per_10_lines": 20,
        "min_fall_ms": 65,
        "ai_step_ms": 70,
    },
    "arcade": {
        "base_fall_ms": 165,
        "speedup_per_10_lines": 26,
        "min_fall_ms": 48,
        "ai_step_ms": 52,
    },
}
ACTIVE_PRESET = "arcade"

# Timing constants (milliseconds)
BASE_FALL_INTERVAL_MS = PRESETS[ACTIVE_PRESET]["base_fall_ms"]
FALL_SPEEDUP_PER_10_LINES = PRESETS[ACTIVE_PRESET]["speedup_per_10_lines"]
MIN_FALL_INTERVAL_MS = PRESETS[ACTIVE_PRESET]["min_fall_ms"]
AI_STEP_INTERVAL_MS = PRESETS[ACTIVE_PRESET]["ai_step_ms"]
CLEAR_ANIM_INTERVAL_MS = 70
CLEAR_ANIM_STEPS = 6

# Colors
BLACK = (0, 0, 0)
WHITE = (255, 255, 255)
GRAY = (128, 128, 128)
FLASH = (240, 240, 240)
COLORS = [
    (0, 255, 255),  # Cyan
    (0, 0, 255),    # Blue
    (255, 165, 0),  # Orange
    (255, 255, 0),  # Yellow
    (0, 255, 0),    # Green
    (128, 0, 128),  # Purple
    (255, 0, 0),    # Red
]

# Shapes
SHAPES = [
    [[1, 1, 1, 1]],             # I
    [[1, 1], [1, 1]],           # O
    [[0, 1, 0], [1, 1, 1]],     # T
    [[0, 1, 1], [1, 1, 0]],     # S
    [[1, 1, 0], [0, 1, 1]],     # Z
    [[1, 0, 0], [1, 1, 1]],     # J
    [[0, 0, 1], [1, 1, 1]],     # L
]

# Grid dimensions
GRID_WIDTH = WIDTH // BLOCK_SIZE
GRID_HEIGHT = HEIGHT // BLOCK_SIZE


def create_grid():
    return [[BLACK for _ in range(GRID_WIDTH)] for _ in range(GRID_HEIGHT)]


def draw_grid(screen, grid):
    for y, row in enumerate(grid):
        for x, color in enumerate(row):
            pygame.draw.rect(screen, color, (x * BLOCK_SIZE, y * BLOCK_SIZE, BLOCK_SIZE, BLOCK_SIZE))
            pygame.draw.rect(screen, GRAY, (x * BLOCK_SIZE, y * BLOCK_SIZE, BLOCK_SIZE, BLOCK_SIZE), 1)


def draw_shape(screen, shape, x, y, color):
    for row_idx, row in enumerate(shape):
        for col_idx, cell in enumerate(row):
            if cell:
                pygame.draw.rect(
                    screen,
                    color,
                    ((x + col_idx) * BLOCK_SIZE, (y + row_idx) * BLOCK_SIZE, BLOCK_SIZE, BLOCK_SIZE),
                )


def draw_clear_animation_rows(screen, rows, step):
    flash_color = FLASH if step % 2 == 0 else WHITE
    for y in rows:
        for x in range(GRID_WIDTH):
            pygame.draw.rect(
                screen,
                flash_color,
                (x * BLOCK_SIZE, y * BLOCK_SIZE, BLOCK_SIZE, BLOCK_SIZE),
            )
            pygame.draw.rect(
                screen,
                GRAY,
                (x * BLOCK_SIZE, y * BLOCK_SIZE, BLOCK_SIZE, BLOCK_SIZE),
                1,
            )


def rotate_shape(shape):
    return [list(row) for row in zip(*shape[::-1])]


def valid_move(grid, shape, x, y):
    for row_idx, row in enumerate(shape):
        for col_idx, cell in enumerate(row):
            if cell:
                grid_x = x + col_idx
                grid_y = y + row_idx
                if grid_x < 0 or grid_x >= GRID_WIDTH or grid_y >= GRID_HEIGHT:
                    return False
                if grid_y >= 0 and grid[grid_y][grid_x] != BLACK:
                    return False
    return True


def calculate_score(lines_cleared):
    if lines_cleared == 1:
        return 40
    if lines_cleared == 2:
        return 100
    if lines_cleared == 3:
        return 300
    if lines_cleared >= 4:
        return 1200
    return 0


def get_full_rows(grid):
    return [y for y, row in enumerate(grid) if all(cell != BLACK for cell in row)]


def remove_rows(grid, rows):
    for y in sorted(rows, reverse=True):
        del grid[y]
    for _ in rows:
        grid.insert(0, [BLACK for _ in range(GRID_WIDTH)])
    return len(rows)


def simulate_move(grid, shape, x, y):
    temp_grid = copy.deepcopy(grid)
    for row_idx, row in enumerate(shape):
        for col_idx, cell in enumerate(row):
            if cell:
                temp_grid[y + row_idx][x + col_idx] = COLORS[0]
    return temp_grid


def evaluate_grid(grid):
    holes = 0
    bumpiness = 0

    heights = [0] * GRID_WIDTH
    for x in range(GRID_WIDTH):
        for y in range(GRID_HEIGHT):
            if grid[y][x] != BLACK:
                heights[x] = GRID_HEIGHT - y
                break

    aggregate_height = sum(heights)
    for x in range(GRID_WIDTH - 1):
        bumpiness += abs(heights[x] - heights[x + 1])

    for x in range(GRID_WIDTH):
        block_found = False
        for y in range(GRID_HEIGHT):
            if grid[y][x] != BLACK:
                block_found = True
            elif block_found:
                holes += 1

    return -0.5 * aggregate_height - 0.7 * holes - 0.3 * bumpiness


def find_best_move(grid, shape):
    best_score = float("-inf")
    best_x = 0
    best_rotation = 0

    for rotation in range(4):
        rotated_shape = shape
        for _ in range(rotation):
            rotated_shape = rotate_shape(rotated_shape)

        max_x = GRID_WIDTH - len(rotated_shape[0]) + 1
        for x in range(max_x):
            y = 0
            while valid_move(grid, rotated_shape, x, y):
                y += 1
            y -= 1

            if y >= 0:
                temp_grid = simulate_move(grid, rotated_shape, x, y)
                score = evaluate_grid(temp_grid)
                if score > best_score:
                    best_score = score
                    best_x = x
                    best_rotation = rotation

    return best_x, best_rotation


def spawn_piece_with_plan(grid):
    shape = copy.deepcopy(random.choice(SHAPES))
    color = random.choice(COLORS)
    x = GRID_WIDTH // 2 - len(shape[0]) // 2
    y = 0
    target_x, rotations_left = find_best_move(grid, shape)
    return shape, color, x, y, target_x, rotations_left


def lock_piece(grid, shape, x, y, color):
    for row_idx, row in enumerate(shape):
        for col_idx, cell in enumerate(row):
            if cell:
                grid[y + row_idx][x + col_idx] = color


def fall_interval_from_lines(lines_cleared_total):
    speedup = (lines_cleared_total // 10) * FALL_SPEEDUP_PER_10_LINES
    return max(MIN_FALL_INTERVAL_MS, BASE_FALL_INTERVAL_MS - speedup)


def apply_preset(name):
    global ACTIVE_PRESET
    global BASE_FALL_INTERVAL_MS
    global FALL_SPEEDUP_PER_10_LINES
    global MIN_FALL_INTERVAL_MS
    global AI_STEP_INTERVAL_MS

    config = PRESETS[name]
    ACTIVE_PRESET = name
    BASE_FALL_INTERVAL_MS = config["base_fall_ms"]
    FALL_SPEEDUP_PER_10_LINES = config["speedup_per_10_lines"]
    MIN_FALL_INTERVAL_MS = config["min_fall_ms"]
    AI_STEP_INTERVAL_MS = config["ai_step_ms"]


def save_gif(captured_frames, output_path, fps):
    if not captured_frames:
        return None
    try:
        import imageio.v2 as imageio
    except ImportError:
        import imageio

    out_path = Path(output_path)
    out_path.parent.mkdir(parents=True, exist_ok=True)
    imageio.mimsave(out_path, captured_frames, fps=fps)
    return str(out_path)


def run_game(headless=False, max_frames=None, gif_path=None, gif_step=4):
    pygame.init()
    screen = pygame.display.set_mode((WIDTH, HEIGHT))
    if not headless:
        pygame.display.set_caption("Tetris AI")
    clock = pygame.time.Clock()
    font = pygame.font.SysFont("comicsans", 24)

    running = True
    grid = create_grid()
    score = 0
    total_lines = 0

    (
        current_shape,
        current_color,
        current_x,
        current_y,
        target_x,
        rotations_left,
    ) = spawn_piece_with_plan(grid)

    last_fall_time = pygame.time.get_ticks()
    last_ai_step_time = pygame.time.get_ticks()
    last_clear_anim_time = pygame.time.get_ticks()

    clearing_rows = []
    clear_anim_step = 0
    game_over = not valid_move(grid, current_shape, current_x, current_y)

    frame_count = 0
    captured_frames = []

    while running:
        now = pygame.time.get_ticks()

        if headless:
            pygame.event.pump()
        else:
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    running = False

        if not game_over:
            if clearing_rows:
                if now - last_clear_anim_time >= CLEAR_ANIM_INTERVAL_MS:
                    clear_anim_step += 1
                    last_clear_anim_time = now

                    if clear_anim_step >= CLEAR_ANIM_STEPS:
                        lines_removed = remove_rows(grid, clearing_rows)
                        total_lines += lines_removed
                        score += calculate_score(lines_removed)
                        clearing_rows = []
                        clear_anim_step = 0

                        (
                            current_shape,
                            current_color,
                            current_x,
                            current_y,
                            target_x,
                            rotations_left,
                        ) = spawn_piece_with_plan(grid)
                        last_fall_time = now
                        last_ai_step_time = now
                        if not valid_move(grid, current_shape, current_x, current_y):
                            game_over = True
            else:
                if now - last_ai_step_time >= AI_STEP_INTERVAL_MS:
                    # Move one AI action at a time so motion is visible and smooth.
                    if rotations_left > 0:
                        rotated_shape = rotate_shape(current_shape)
                        if valid_move(grid, rotated_shape, current_x, current_y):
                            current_shape = rotated_shape
                            rotations_left -= 1
                    elif current_x < target_x and valid_move(grid, current_shape, current_x + 1, current_y):
                        current_x += 1
                    elif current_x > target_x and valid_move(grid, current_shape, current_x - 1, current_y):
                        current_x -= 1
                    last_ai_step_time = now

                fall_interval = fall_interval_from_lines(total_lines)
                if now - last_fall_time >= fall_interval:
                    if valid_move(grid, current_shape, current_x, current_y + 1):
                        current_y += 1
                    else:
                        lock_piece(grid, current_shape, current_x, current_y, current_color)
                        filled_rows = get_full_rows(grid)

                        if filled_rows:
                            clearing_rows = filled_rows
                            clear_anim_step = 0
                            last_clear_anim_time = now
                        else:
                            (
                                current_shape,
                                current_color,
                                current_x,
                                current_y,
                                target_x,
                                rotations_left,
                            ) = spawn_piece_with_plan(grid)
                            last_ai_step_time = now
                            if not valid_move(grid, current_shape, current_x, current_y):
                                game_over = True

                    last_fall_time = now

        screen.fill(BLACK)
        draw_grid(screen, grid)
        if not game_over:
            draw_shape(screen, current_shape, current_x, current_y, current_color)
        if clearing_rows:
            draw_clear_animation_rows(screen, clearing_rows, clear_anim_step)

        score_text = font.render(f"Score: {score}", True, WHITE)
        lines_text = font.render(f"Lines: {total_lines}", True, WHITE)
        screen.blit(score_text, (10, 10))
        screen.blit(lines_text, (10, 35))
        if game_over:
            game_over_text = font.render("Game Over", True, WHITE)
            screen.blit(game_over_text, (WIDTH // 2 - 60, HEIGHT // 2))

        if gif_path and frame_count % max(1, gif_step) == 0:
            # pygame returns width x height; transpose to height x width for GIF encoding.
            frame = pygame.surfarray.array3d(screen).transpose((1, 0, 2))
            captured_frames.append(frame)

        pygame.display.flip()
        clock.tick(FPS)
        frame_count += 1

        if max_frames is not None and frame_count >= max_frames:
            running = False

    saved_gif = None
    if gif_path:
        saved_gif = save_gif(captured_frames, gif_path, fps=max(1, FPS // max(1, gif_step)))

    pygame.quit()
    return {
        "score": score,
        "lines": total_lines,
        "frames": frame_count,
        "game_over": game_over,
        "gif": saved_gif,
    }


def parse_args():
    parser = argparse.ArgumentParser(description="Tetris AI with smooth falling and optional GIF recording.")
    parser.add_argument(
        "--preset",
        choices=list(PRESETS.keys()),
        default=ACTIVE_PRESET,
        help="Speed/feel preset. Default is arcade.",
    )
    parser.add_argument("--headless", action="store_true", help="Run without user input and window interaction.")
    parser.add_argument("--max-frames", type=int, default=None, help="Stop after N frames.")
    parser.add_argument("--gif", type=str, default=None, help="Save a demo GIF to this path.")
    parser.add_argument("--gif-step", type=int, default=4, help="Capture every Nth frame for the GIF.")
    return parser.parse_args()


if __name__ == "__main__":
    args = parse_args()
    apply_preset(args.preset)
    if args.headless and args.max_frames is None:
        args.max_frames = 900

    result = run_game(
        headless=args.headless,
        max_frames=args.max_frames,
        gif_path=args.gif,
        gif_step=args.gif_step,
    )

    if result["gif"]:
        print(f"Saved GIF: {result['gif']}")
    print(
        f"Finished | score={result['score']} lines={result['lines']} "
        f"frames={result['frames']} game_over={result['game_over']}"
    )
