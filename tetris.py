#!/usr/bin/env python3
"""俄罗斯方块 - 使用 pygame 实现"""

import pygame
import random
import sys

# 游戏常量
COLS = 10
ROWS = 20
CELL_SIZE = 30
BOARD_WIDTH = COLS * CELL_SIZE
BOARD_HEIGHT = ROWS * CELL_SIZE
SIDEBAR_WIDTH = 200
WINDOW_WIDTH = BOARD_WIDTH + SIDEBAR_WIDTH
WINDOW_HEIGHT = BOARD_HEIGHT + 40

# 颜色
BLACK = (0, 0, 0)
WHITE = (255, 255, 255)
GRAY = (40, 40, 40)
DARK_GRAY = (80, 80, 80)
GRID_COLOR = (50, 50, 50)

# 七种方块形状 (每种包含 4 个旋转状态)
SHAPES = {
    "I": [
        [[0, 0, 0, 0], [1, 1, 1, 1], [0, 0, 0, 0], [0, 0, 0, 0]],
        [[0, 0, 1, 0], [0, 0, 1, 0], [0, 0, 1, 0], [0, 0, 1, 0]],
        [[0, 0, 0, 0], [0, 0, 0, 0], [1, 1, 1, 1], [0, 0, 0, 0]],
        [[0, 1, 0, 0], [0, 1, 0, 0], [0, 1, 0, 0], [0, 1, 0, 0]],
    ],
    "O": [
        [[0, 1, 1, 0], [0, 1, 1, 0], [0, 0, 0, 0], [0, 0, 0, 0]],
    ] * 4,
    "T": [
        [[0, 1, 0, 0], [1, 1, 1, 0], [0, 0, 0, 0], [0, 0, 0, 0]],
        [[0, 1, 0, 0], [0, 1, 1, 0], [0, 1, 0, 0], [0, 0, 0, 0]],
        [[0, 0, 0, 0], [1, 1, 1, 0], [0, 1, 0, 0], [0, 0, 0, 0]],
        [[0, 1, 0, 0], [1, 1, 0, 0], [0, 1, 0, 0], [0, 0, 0, 0]],
    ],
    "S": [
        [[0, 1, 1, 0], [1, 1, 0, 0], [0, 0, 0, 0], [0, 0, 0, 0]],
        [[0, 1, 0, 0], [0, 1, 1, 0], [0, 0, 1, 0], [0, 0, 0, 0]],
        [[0, 0, 0, 0], [0, 1, 1, 0], [1, 1, 0, 0], [0, 0, 0, 0]],
        [[1, 0, 0, 0], [1, 1, 0, 0], [0, 1, 0, 0], [0, 0, 0, 0]],
    ],
    "Z": [
        [[1, 1, 0, 0], [0, 1, 1, 0], [0, 0, 0, 0], [0, 0, 0, 0]],
        [[0, 0, 1, 0], [0, 1, 1, 0], [0, 1, 0, 0], [0, 0, 0, 0]],
        [[0, 0, 0, 0], [1, 1, 0, 0], [0, 1, 1, 0], [0, 0, 0, 0]],
        [[0, 1, 0, 0], [1, 1, 0, 0], [1, 0, 0, 0], [0, 0, 0, 0]],
    ],
    "J": [
        [[1, 0, 0, 0], [1, 1, 1, 0], [0, 0, 0, 0], [0, 0, 0, 0]],
        [[0, 1, 1, 0], [0, 1, 0, 0], [0, 1, 0, 0], [0, 0, 0, 0]],
        [[0, 0, 0, 0], [1, 1, 1, 0], [0, 0, 1, 0], [0, 0, 0, 0]],
        [[0, 1, 0, 0], [0, 1, 0, 0], [1, 1, 0, 0], [0, 0, 0, 0]],
    ],
    "L": [
        [[0, 0, 1, 0], [1, 1, 1, 0], [0, 0, 0, 0], [0, 0, 0, 0]],
        [[0, 1, 0, 0], [0, 1, 0, 0], [0, 1, 1, 0], [0, 0, 0, 0]],
        [[0, 0, 0, 0], [1, 1, 1, 0], [1, 0, 0, 0], [0, 0, 0, 0]],
        [[1, 1, 0, 0], [0, 1, 0, 0], [0, 1, 0, 0], [0, 0, 0, 0]],
    ],
}

SHAPE_COLORS = {
    "I": (0, 240, 240),
    "O": (240, 240, 0),
    "T": (160, 0, 240),
    "S": (0, 240, 0),
    "Z": (240, 0, 0),
    "J": (0, 0, 240),
    "L": (240, 160, 0),
}

# 计分规则
SCORE_TABLE = {1: 100, 2: 300, 3: 500, 4: 800}
LEVEL_SPEED = {1: 800, 2: 650, 3: 550, 4: 450, 5: 350, 6: 300, 7: 250, 8: 200, 9: 150, 10: 100}


class Piece:
    """当前下落的方块"""

    def __init__(self):
        self.shape_name = random.choice(list(SHAPES.keys()))
        self.rotations = SHAPES[self.shape_name]
        self.rotation_index = 0
        self.color = SHAPE_COLORS[self.shape_name]
        self.x = COLS // 2 - 2
        self.y = 0

    @property
    def matrix(self):
        return self.rotations[self.rotation_index]

    def rotate(self):
        self.rotation_index = (self.rotation_index + 1) % len(self.rotations)

    def rotate_back(self):
        self.rotation_index = (self.rotation_index - 1) % len(self.rotations)


class Tetris:
    """俄罗斯方块游戏主逻辑"""

    def __init__(self):
        self.board = [[None for _ in range(COLS)] for _ in range(ROWS)]
        self.current = Piece()
        self.next_piece = Piece()
        self.score = 0
        self.level = 1
        self.lines_cleared = 0
        self.game_over = False
        self.paused = False

    def valid_position(self, piece, offset_x=0, offset_y=0, rotation_index=None):
        matrix = (
            piece.rotations[rotation_index]
            if rotation_index is not None
            else piece.matrix
        )
        for row in range(4):
            for col in range(4):
                if not matrix[row][col]:
                    continue
                x = piece.x + col + offset_x
                y = piece.y + row + offset_y
                if x < 0 or x >= COLS or y >= ROWS:
                    return False
                if y >= 0 and self.board[y][x] is not None:
                    return False
        return True

    def lock_piece(self):
        for row in range(4):
            for col in range(4):
                if self.current.matrix[row][col]:
                    x = self.current.x + col
                    y = self.current.y + row
                    if 0 <= y < ROWS and 0 <= x < COLS:
                        self.board[y][x] = self.current.color
        self.clear_lines()
        self.current = self.next_piece
        self.next_piece = Piece()
        if not self.valid_position(self.current):
            self.game_over = True

    def clear_lines(self):
        full_rows = [
            row for row in range(ROWS) if all(self.board[row][col] for col in range(COLS))
        ]
        for row in full_rows:
            del self.board[row]
            self.board.insert(0, [None for _ in range(COLS)])

        cleared = len(full_rows)
        if cleared:
            self.lines_cleared += cleared
            self.score += SCORE_TABLE.get(cleared, cleared * 200)
            self.level = min(10, self.lines_cleared // 10 + 1)

    def move(self, dx, dy):
        if self.valid_position(self.current, dx, dy):
            self.current.x += dx
            self.current.y += dy
            return True
        return False

    def rotate(self):
        old_index = self.current.rotation_index
        self.current.rotate()
        if not self.valid_position(self.current):
            # 简易 wall kick：尝试左右偏移
            for kick in (1, -1, 2, -2):
                if self.valid_position(self.current, kick, 0):
                    self.current.x += kick
                    return True
            self.current.rotation_index = old_index
            return False
        return True

    def hard_drop(self):
        while self.move(0, 1):
            pass
        self.lock_piece()

    def soft_drop(self):
        if not self.move(0, 1):
            self.lock_piece()

    def get_ghost_y(self):
        ghost_y = self.current.y
        while self.valid_position(self.current, 0, ghost_y - self.current.y + 1):
            ghost_y += 1
        return ghost_y


def draw_cell(surface, x, y, color, offset_x=0, offset_y=0):
    rect = pygame.Rect(
        offset_x + x * CELL_SIZE,
        offset_y + y * CELL_SIZE,
        CELL_SIZE,
        CELL_SIZE,
    )
    pygame.draw.rect(surface, color, rect)
    pygame.draw.rect(surface, DARK_GRAY, rect, 1)


def draw_board(surface, game):
    surface.fill(GRAY, (0, 0, BOARD_WIDTH, BOARD_HEIGHT))

    # 网格线
    for x in range(COLS + 1):
        pygame.draw.line(
            surface,
            GRID_COLOR,
            (x * CELL_SIZE, 0),
            (x * CELL_SIZE, BOARD_HEIGHT),
        )
    for y in range(ROWS + 1):
        pygame.draw.line(
            surface,
            GRID_COLOR,
            (0, y * CELL_SIZE),
            (BOARD_WIDTH, y * CELL_SIZE),
        )

    # 已固定的方块
    for row in range(ROWS):
        for col in range(COLS):
            if game.board[row][col]:
                draw_cell(surface, col, row, game.board[row][col])

    if game.game_over:
        return

    # 幽灵方块
    ghost_y = game.get_ghost_y()
    for row in range(4):
        for col in range(4):
            if game.current.matrix[row][col]:
                x = game.current.x + col
                y = ghost_y + row
                if y >= 0:
                    ghost_color = tuple(c // 3 for c in game.current.color)
                    draw_cell(surface, x, y, ghost_color)

    # 当前方块
    for row in range(4):
        for col in range(4):
            if game.current.matrix[row][col]:
                x = game.current.x + col
                y = game.current.y + row
                if y >= 0:
                    draw_cell(surface, x, y, game.current.color)


def draw_sidebar(surface, font, game):
    sidebar_x = BOARD_WIDTH + 20
    surface.fill(BLACK, (BOARD_WIDTH, 0, SIDEBAR_WIDTH, WINDOW_HEIGHT))

    title = font.render("俄罗斯方块", True, WHITE)
    surface.blit(title, (sidebar_x, 20))

    labels = [
        f"分数: {game.score}",
        f"等级: {game.level}",
        f"消行: {game.lines_cleared}",
        "",
        "操作说明:",
        "← →  移动",
        "↑    旋转",
        "↓    加速下落",
        "空格  硬降",
        "P    暂停",
        "R    重新开始",
        "ESC  退出",
    ]

    y = 70
    for text in labels:
        label = font.render(text, True, WHITE)
        surface.blit(label, (sidebar_x, y))
        y += 28

    # 下一个方块预览
    preview = font.render("下一个:", True, WHITE)
    surface.blit(preview, (sidebar_x, y + 10))
    y += 40

    for row in range(4):
        for col in range(4):
            if game.next_piece.matrix[row][col]:
                draw_cell(
                    surface,
                    col,
                    row,
                    game.next_piece.color,
                    offset_x=sidebar_x,
                    offset_y=y,
                )

    if game.paused:
        status = font.render("已暂停", True, (255, 200, 0))
        surface.blit(status, (sidebar_x, WINDOW_HEIGHT - 60))
    elif game.game_over:
        status = font.render("游戏结束!", True, (255, 80, 80))
        surface.blit(status, (sidebar_x, WINDOW_HEIGHT - 60))
        hint = font.render("按 R 重新开始", True, WHITE)
        surface.blit(hint, (sidebar_x, WINDOW_HEIGHT - 30))


def reset_game():
    return Tetris()


def main():
    pygame.init()
    pygame.display.set_caption("俄罗斯方块")
    screen = pygame.display.set_mode((WINDOW_WIDTH, WINDOW_HEIGHT))
    clock = pygame.time.Clock()
    font = pygame.font.SysFont("pingfang sc, microsoftyahei, simhei, sans-serif", 20)

    game = Tetris()
    fall_event = pygame.USEREVENT + 1
    pygame.time.set_timer(fall_event, LEVEL_SPEED[game.level])

    running = True
    while running:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False

            elif event.type == fall_event and not game.paused and not game.game_over:
                game.soft_drop()
                pygame.time.set_timer(fall_event, LEVEL_SPEED[game.level])

            elif event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    running = False

                elif event.key == pygame.K_p:
                    if not game.game_over:
                        game.paused = not game.paused

                elif event.key == pygame.K_r:
                    game = reset_game()
                    pygame.time.set_timer(fall_event, LEVEL_SPEED[game.level])

                elif not game.paused and not game.game_over:
                    if event.key == pygame.K_LEFT:
                        game.move(-1, 0)
                    elif event.key == pygame.K_RIGHT:
                        game.move(1, 0)
                    elif event.key == pygame.K_DOWN:
                        game.soft_drop()
                    elif event.key == pygame.K_UP:
                        game.rotate()
                    elif event.key == pygame.K_SPACE:
                        game.hard_drop()

        screen.fill(BLACK)
        draw_board(screen, game)
        draw_sidebar(screen, font, game)
        pygame.display.flip()
        clock.tick(60)

    pygame.quit()
    sys.exit()


if __name__ == "__main__":
    main()
