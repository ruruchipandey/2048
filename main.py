import math
import os
import random
import sys

import pygame

from settings import *
from game import Game
from tile import Tile


# ------------------------------------------------------------
# INITIALISATION
# ------------------------------------------------------------

pygame.init()

pygame.display.set_caption("Pink Petals 2048")
clock = pygame.time.Clock()

canvas = pygame.Surface((WIDTH, HEIGHT))
display = pygame.display.set_mode((WIDTH, HEIGHT))

game = Game()
game.restart_button = pygame.Rect(385, 155, 125, 45)

screen_state = "menu"
fullscreen = False
running = True
animation_clock = 0.0

title_font = pygame.font.SysFont("georgia", 53, bold=True)
subtitle_font = pygame.font.SysFont("arial", 16)
button_font = pygame.font.SysFont("arial", 19, bold=True)
score_font = pygame.font.SysFont("arial", 16, bold=True)
number_font = pygame.font.SysFont("arial", 25, bold=True)
small_font = pygame.font.SysFont("arial", 14)

play_button = pygame.Rect(145, 440, 230, 65)
home_button = pygame.Rect(10, 155, 80, 45)
restart_button = pygame.Rect(385, 155, 125, 45)

kitty_hearts = []
bubbles = []


# ------------------------------------------------------------
# BACKGROUND AND FLOWERS
# ------------------------------------------------------------

def draw_background(surface):
    surface.fill(BACKGROUND)
    square = 42

    for row in range(HEIGHT // square + 1):
        for col in range(WIDTH // square + 1):
            if (row + col) % 2 == 0:
                pygame.draw.rect(
                    surface, GINGHAM_DARK,
                    (col * square, row * square, square, square)
                )


def rotate_point(px, py, angle):
    ca, sa = math.cos(angle), math.sin(angle)
    return px * ca - py * sa, px * sa + py * ca


def draw_lily(surface, x, y, size=22, rotation=0.0):
    petal_colors = [
        (247, 157, 188), (255, 190, 207), (238, 133, 174),
        (255, 183, 203), (245, 148, 183), (255, 197, 213)
    ]
    outline = (194, 102, 143)

    for i in range(6):
        angle = rotation + math.radians(i * 60)
        length = size * (1.0 if i % 2 == 0 else 0.88)
        width = size * 0.34
        local_points = [
            (0, 0), (-width, -length * 0.46),
            (-width * 0.66, -length * 0.82), (0, -length),
            (width * 0.66, -length * 0.82),
            (width, -length * 0.46)
        ]

        points = []
        for px, py in local_points:
            rx, ry = rotate_point(px, py, angle)
            points.append((round(x + rx), round(y + ry)))

        pygame.draw.polygon(surface, petal_colors[i], points)
        pygame.draw.lines(surface, outline, True, points, 1)

        vx, vy = rotate_point(0, -length * 0.72, angle)
        pygame.draw.line(
            surface, (220, 112, 154),
            (round(x), round(y)),
            (round(x + vx), round(y + vy)), 1
        )

    pygame.draw.circle(
        surface, (239, 182, 102),
        (round(x), round(y)), max(3, int(size * 0.12))
    )

    for i in range(6):
        angle = rotation + math.radians(i * 60)
        ex = x + math.cos(angle) * size * 0.34
        ey = y + math.sin(angle) * size * 0.34
        pygame.draw.line(
            surface, (170, 104, 93),
            (round(x), round(y)), (round(ex), round(ey)), 2
        )
        pygame.draw.circle(
            surface, (181, 119, 103), (round(ex), round(ey)), 2
        )


def draw_leaf(surface, x, y, angle, length=30):
    upper, lower = [], []
    for i in range(13):
        t = i / 12
        side = math.sin(t * math.pi) * length * 0.22
        px, py = rotate_point(t * length, side, angle)
        upper.append((round(x + px), round(y + py)))
        px, py = rotate_point(t * length, -side, angle)
        lower.append((round(x + px), round(y + py)))

    pygame.draw.polygon(surface, (129, 165, 119), upper + lower[::-1])
    pygame.draw.lines(surface, (91, 137, 98), False, upper, 1)


def draw_lily_decoration(surface, x, y, size=20, rotation=0.0):
    draw_leaf(surface, x, y, rotation + 0.8, size * 1.4)
    draw_leaf(surface, x, y, rotation + 2.5, size * 1.1)
    draw_lily(surface, x, y, size, rotation)


def draw_small_flower(surface, x, y, size=9):
    for i in range(5):
        angle = math.radians(i * 72)
        px = x + math.cos(angle) * size * 0.65
        py = y + math.sin(angle) * size * 0.65
        pygame.draw.circle(
            surface, (255, 249, 239),
            (round(px), round(py)), max(3, size // 2)
        )
    pygame.draw.circle(
        surface, (231, 166, 132),
        (round(x), round(y)), max(2, size // 4)
    )


def draw_bow(surface, x, y, size=17):
    pink = (211, 113, 155)
    light = (255, 206, 225)
    outline = (171, 91, 130)

    left = [
        (x, y), (x - size, y - size),
        (x - size * 1.5, y - size * 0.3),
        (x - size, y + size * 0.5)
    ]
    right = [
        (x, y), (x + size, y - size),
        (x + size * 1.5, y - size * 0.3),
        (x + size, y + size * 0.5)
    ]

    pygame.draw.polygon(surface, pink, left)
    pygame.draw.polygon(surface, pink, right)
    pygame.draw.lines(surface, outline, True, left, 1)
    pygame.draw.lines(surface, outline, True, right, 1)
    pygame.draw.polygon(
        surface, pink,
        [(x - 3, y + 3), (x - size * 0.7, y + size * 1.8),
         (x - size * 0.2, y + size * 1.2)]
    )
    pygame.draw.polygon(
        surface, pink,
        [(x + 3, y + 3), (x + size * 0.7, y + size * 1.8),
         (x + size * 0.2, y + size * 1.2)]
    )
    pygame.draw.circle(surface, light, (round(x), round(y)), max(3, size // 3))


def draw_decorations(surface):
    draw_lily_decoration(surface, 14, 330, 16, 0.2)
    draw_lily_decoration(surface, 506, 390, 16, 0.6)
    draw_lily_decoration(surface, 18, 690, 15, 0.3)
    draw_lily_decoration(surface, 500, 710, 14, 0.7)

    for x, y, size in [
        (35, 95, 10), (480, 115, 11), (35, 200, 8),
        (485, 210, 9), (38, 710, 10), (480, 720, 9)
    ]:
        draw_small_flower(surface, x, y, size)

    draw_bow(surface, 105, 90, 11)
    draw_bow(surface, 420, 95, 11)


# ------------------------------------------------------------
# IMPROVED WALKING HELLO-KITTY-INSPIRED MASCOT
# ------------------------------------------------------------

def draw_heart(surface, x, y, size, color=(235, 120, 164)):
    pygame.draw.circle(
        surface, color,
        (round(x - size * 0.32), round(y)), max(2, round(size * 0.38))
    )
    pygame.draw.circle(
        surface, color,
        (round(x + size * 0.32), round(y)), max(2, round(size * 0.38))
    )
    pygame.draw.polygon(
        surface, color,
        [(round(x - size * 0.7), round(y)),
         (round(x + size * 0.7), round(y)),
         (round(x), round(y + size * 0.85))]
    )


def draw_kitty(surface, x, y, scale=0.8, phase=0.0):
    """
    Draw a polished, original kawaii kitten mascot.
    Rendered large and downscaled for smooth edges at fullscreen size.
    """
    import pygame

    S = 4
    W, H = 72, 82
    sprite = pygame.Surface((W * S, H * S), pygame.SRCALPHA)

    # Soft storybook palette
    fur = (255, 254, 249)
    fur_shadow = (229, 207, 204)
    fur_highlight = (255, 255, 255)
    outline = (143, 99, 111)
    outline_soft = (190, 143, 151)
    pink = (238, 133, 174)
    pink_mid = (222, 105, 153)
    pink_dark = (185, 76, 126)
    pink_light = (255, 205, 221)
    blush = (255, 205, 211)
    yellow = (244, 190, 88)
    ink = (62, 51, 60)

    bob = math.sin(phase * 2.0) * 1.1
    stride = math.sin(phase * 5.0) * 2.5

    def p(xy):
        return [(round(a * S), round(b * S)) for a, b in xy]

    def rect(x, y, w, h):
        return pygame.Rect(round(x*S), round(y*S), round(w*S), round(h*S))

    def ellipse(color, x, y, w, h, border=None, bw=1):
        r = rect(x, y, w, h)
        pygame.draw.ellipse(sprite, color, r)
        if border:
            pygame.draw.ellipse(sprite, border, r, max(1, round(bw*S)))

    def poly(color, points, border=None, bw=1):
        pts = p(points)
        pygame.draw.polygon(sprite, color, pts)
        if border:
            pygame.draw.lines(sprite, border, True, pts, max(1, round(bw * S)))

    def stroke(color, points, width=1):
        pygame.draw.lines(sprite, color, False, p(points), max(1, round(width * S)))

    # Tail curls behind the body.
    pygame.draw.arc(
        sprite, outline_soft, rect(46, 47+bob, 15, 16),
        math.radians(205), math.radians(340), 2*S
    )
    pygame.draw.arc(
        sprite, fur, rect(46, 47+bob, 15, 16),
        math.radians(205), math.radians(340), 1*S
    )

    # Feet, little Mary-Jane shoes and legs.
    stroke(outline, [(29, 64+bob), (26-stride, 72+bob)], 3)
    stroke(outline, [(43, 64+bob), (46+stride, 72+bob)], 3)
    ellipse(pink_dark, 17-stride, 69+bob, 14, 7, outline, 0.8)
    ellipse(pink_dark, 40+stride, 69+bob, 14, 7, outline, 0.8)
    ellipse(pink_light, 19-stride, 70+bob, 6, 2)
    ellipse(pink_light, 42+stride, 70+bob, 6, 2)

    # Fuller body: a wider, longer dress so the kitten feels balanced.
    poly(pink_dark, [
        (22, 42+bob), (50, 42+bob),
        (56, 66+bob), (16, 66+bob)
    ], outline, 0.8)
    poly(pink, [
        (23, 41+bob), (49, 41+bob),
        (53, 63+bob), (19, 63+bob)
    ])
    # Puffed sleeves and wider little arms.
    ellipse(pink_light, 16, 43+bob, 13, 12, outline_soft, 0.6)
    ellipse(pink_light, 43, 43+bob, 13, 12, outline_soft, 0.6)
    # Collar and small dress buttons.
    poly((255, 237, 239), [
        (29, 42+bob), (36, 47+bob), (43, 42+bob),
        (40, 51+bob), (32, 51+bob)
    ])
    ellipse(pink_dark, 33, 53+bob, 3, 3)
    ellipse(pink_dark, 39, 53+bob, 3, 3)
    # Scalloped hem across the wider skirt.
    stroke(pink_light, [
        (19, 61+bob), (24, 64+bob), (30, 61+bob),
        (36, 64+bob), (42, 61+bob), (48, 64+bob),
        (53, 61+bob)
    ], 1)

    # Arms extend out from the wider torso.
    stroke(outline, [(22, 48+bob), (12, 56+bob)], 6)
    stroke(fur, [(22, 48+bob), (12, 56+bob)], 4)
    stroke(outline, [(50, 48+bob), (60, 56+bob)], 6)
    stroke(fur, [(50, 48+bob), (60, 56+bob)], 4)
    ellipse(fur, 8, 53+bob, 8, 8, outline_soft, 0.7)
    ellipse(fur, 56, 53+bob, 8, 8, outline_soft, 0.7)

    # Ears, with inner blush.
    poly(outline, [(12, 27+bob), (13, 8+bob), (29, 20+bob)])
    poly(outline, [(43, 20+bob), (59, 8+bob), (60, 28+bob)])
    poly(fur, [(14, 25+bob), (15, 11+bob), (28, 21+bob)])
    poly(fur, [(44, 21+bob), (58, 11+bob), (58, 26+bob)])
    poly(pink_light, [(16, 22+bob), (16, 14+bob), (24, 21+bob)])
    poly(pink_light, [(47, 21+bob), (56, 14+bob), (56, 23+bob)])

    # Head: soft layered oval with a tiny chin curve.
    ellipse(fur_shadow, 12, 17+bob, 48, 39)
    ellipse(outline, 10, 14+bob, 52, 41)
    ellipse(fur, 11, 15+bob, 50, 39)
    # Soft forehead and cheek highlights.
    ellipse(fur_highlight, 17, 18+bob, 18, 7)
    ellipse((255, 255, 253), 14, 28+bob, 7, 8)

    # Face details: glossy oval eyes, nose, blush.
    ellipse(ink, 23, 34+bob, 4.2, 7)
    ellipse(ink, 45, 34+bob, 4.2, 7)
    ellipse((255, 255, 255), 24, 35+bob, 1.4, 2)
    ellipse((255, 255, 255), 46, 35+bob, 1.4, 2)
    ellipse(yellow, 34, 41+bob, 5, 3.8, (207, 151, 80), 0.5)
    ellipse(blush, 14, 42+bob, 9, 4)
    ellipse(blush, 49, 42+bob, 9, 4)

    # Whiskers, delicately tapered-looking.
    for side in (-1, 1):
        for j in range(3):
            yy = 39 + j * 4 + bob
            if side < 0:
                stroke(outline_soft, [(18, yy), (8, yy-1+j)], 0.7)
            else:
                stroke(outline_soft, [(54, yy), (64, yy-1+j)], 0.7)

    # Soft, rounded ribbon bow. Rounded loops avoid the sharp,
    # downward-pointing shapes that made the expression look angry.
    bx, by = 20, 20+bob
    ellipse(pink_dark, bx-14, by-7, 16, 13, outline, 0.6)
    ellipse(pink_dark, bx+1, by-7, 16, 13, outline, 0.6)
    ellipse(pink_light, bx-12, by-5, 11, 8)
    ellipse(pink_light, bx+3, by-5, 11, 8)
    # Short, rounded ribbon tails.
    poly(pink_dark, [
        (bx-3, by+2), (bx-10, by+14),
        (bx-2, by+11), (bx+1, by+4)
    ], outline, 0.5)
    poly(pink_dark, [
        (bx+3, by+2), (bx+11, by+13),
        (bx+7, by+5), (bx+1, by+4)
    ], outline, 0.5)
    ellipse(pink, bx-3, by-3, 8, 8, outline, 0.5)
    ellipse((255, 232, 241), bx-1, by-2, 3, 3)

    # Tiny flower on the dress for an extra handmade detail.
    fx, fy = 43, 53+bob
    for k in range(5):
        a = math.tau * k / 5
        ellipse(pink_light, fx + math.cos(a)*2.2, fy + math.sin(a)*2.2, 3, 3)
    ellipse(yellow, fx+1, fy+1, 2, 2)

    # High-quality downsampling makes the small mascot crisp and soft.
    final_w = max(1, round(W * scale))
    final_h = max(1, round(H * scale))
    sprite = pygame.transform.smoothscale(sprite, (final_w, final_h))
    surface.blit(sprite, (round(x-final_w/2), round(y-final_h/2)))


# ------------------------------------------------------------
# PIXEL BUBBLES — NEVER DRAW OVER THE PLAYING BOARD
# ------------------------------------------------------------

def make_bubble():
    dw, dh = display.get_size()
    scale, sw, sh, ox, oy = get_display_layout()

    # Bubbles may travel anywhere on the screen, but their centre
    # is re-rolled if it lands over the board.
    board_rect = pygame.Rect(
        ox + BOARD_X * scale,
        oy + BOARD_Y * scale,
        BOARD_SIZE * scale,
        BOARD_SIZE * scale
    )

    for _ in range(80):
        x = random.uniform(8, dw - 8)
        y = random.uniform(8, dh - 8)
        if not board_rect.inflate(30, 30).collidepoint(x, y):
            break

    return {
        "x": x,
        "y": y,
        "vx": random.uniform(-16, 16),
        "vy": random.uniform(-23, -7),
        "size": random.choice([5, 7, 9, 11]),
        "phase": random.uniform(0, math.tau),
        "alpha": random.randint(100, 175)
    }


def initialise_bubbles():
    global bubbles
    dw, dh = display.get_size()
    bubbles = [make_bubble() for _ in range(34)]


def update_and_draw_bubbles(dt):
    if not fullscreen:
        return

    dw, dh = display.get_size()
    scale, sw, sh, ox, oy = get_display_layout()

    board_rect = pygame.Rect(
        round(ox + BOARD_X * scale),
        round(oy + BOARD_Y * scale),
        round(BOARD_SIZE * scale),
        round(BOARD_SIZE * scale)
    ).inflate(34, 34)

    # Clip to the display, then explicitly skip the game board.
    for bubble in bubbles:
        bubble["phase"] += dt / 1000.0
        bubble["x"] += bubble["vx"] * dt / 1000.0
        bubble["y"] += bubble["vy"] * dt / 1000.0

        # Gentle sideways drift
        bubble["x"] += math.sin(bubble["phase"] * 1.7) * 0.18

        if (bubble["y"] < -20 or bubble["x"] < -20
                or bubble["x"] > dw + 20):
            replacement = make_bubble()
            bubble.update(replacement)
            bubble["y"] = dh + random.randint(5, 100)

        x, y = round(bubble["x"]), round(bubble["y"])
        size = bubble["size"]

        if board_rect.collidepoint(x, y):
            continue

        # Pixel-art bubble: stepped square outline and tiny highlight.
        color = (239, 164, 193)
        light = (255, 220, 229)
        dark = (218, 132, 170)

        points = [
            (x - size // 2, y - size),
            (x + size // 2, y - size),
            (x + size, y - size // 2),
            (x + size, y + size // 2),
            (x + size // 2, y + size),
            (x - size // 2, y + size),
            (x - size, y + size // 2),
            (x - size, y - size // 2)
        ]
        pygame.draw.polygon(display, color, points)
        pygame.draw.lines(display, dark, True, points, 1)
        pygame.draw.rect(
            display, light,
            (x - size // 3, y - size // 2, max(2, size // 3), max(2, size // 3))
        )


# ------------------------------------------------------------
# MENU AND GAME DRAWING
# ------------------------------------------------------------

def draw_text(surface, text, font, color, x, y):
    rendered = font.render(text, True, color)
    surface.blit(rendered, rendered.get_rect(center=(x, y)))


def draw_button(surface, rect, text, color=ACCENT):
    pygame.draw.rect(surface, color, rect, border_radius=17)
    pygame.draw.rect(
        surface, (255, 232, 215), rect,
        width=2, border_radius=17
    )
    draw_text(surface, text, button_font, TEXT_LIGHT, rect.centerx, rect.centery)


def draw_menu():
    draw_background(canvas)
    draw_decorations(canvas)

    panel = pygame.Rect(35, 145, 450, 245)
    pygame.draw.rect(canvas, CREAM, panel, border_radius=25)
    pygame.draw.rect(
        canvas, (255, 220, 235), panel,
        width=2, border_radius=25
    )

    draw_bow(canvas, WIDTH // 2, 168, 15)
    draw_text(canvas, "2048", title_font, ACCENT_DARK, WIDTH // 2, 235)
    draw_text(canvas, "PINK PETALS", subtitle_font, TEXT_DARK, WIDTH // 2, 280)
    draw_text(
        canvas, "a little game full of flowers",
        subtitle_font, ACCENT_DARK, WIDTH // 2, 310
    )

    for i, value in enumerate([2, 8, 32, 128]):
        x, y = 115 + i * 95, 355
        pygame.draw.rect(
            canvas, get_tile_color(value),
            (x - 24, y - 24, 48, 48), border_radius=12
        )
        draw_text(canvas, str(value), number_font, TEXT_LIGHT, x, y)

    draw_button(canvas, play_button, "PLAY")
    draw_text(
        canvas, f"BEST SCORE: {game.high_score}",
        score_font, TEXT_DARK, WIDTH // 2, 545
    )
    draw_text(
        canvas, "Arrow keys to combine matching tiles",
        small_font, ACCENT_DARK, WIDTH // 2, 590
    )
    draw_text(
        canvas, "F11 FULLSCREEN     ESC QUIT",
        small_font, TEXT_DARK, WIDTH // 2, 625
    )


def draw_score_box(surface, label, value, x, y):
    rect = pygame.Rect(x, y, 125, 65)
    pygame.draw.rect(surface, CREAM, rect, border_radius=14)
    pygame.draw.rect(
        surface, (239, 202, 211), rect,
        width=2, border_radius=14
    )
    draw_text(surface, label.upper(), score_font, TEXT_DARK, rect.centerx, y + 16)
    draw_text(surface, str(value), number_font, ACCENT_DARK, rect.centerx, y + 43)


def draw_board(surface):
    board = pygame.Rect(BOARD_X, BOARD_Y, BOARD_SIZE, BOARD_SIZE)
    pygame.draw.rect(surface, BOARD_COLOR, board, border_radius=19)

    for r in range(GRID_SIZE):
        for c in range(GRID_SIZE):
            x, y = Tile.position(r, c)
            pygame.draw.rect(
                surface, EMPTY_TILE,
                (x, y, TILE_SIZE, TILE_SIZE),
                border_radius=13
            )

            if not game.animating:
                value = game.grid[r][c]
                if value:
                    Tile.draw(surface, value, x, y)

    if game.animating:
        moving_destinations = {
            animation["end"] for animation in game.animations
        }

        for r in range(GRID_SIZE):
            for c in range(GRID_SIZE):
                if (r, c) in moving_destinations:
                    continue
                value = game.grid[r][c]
                if value:
                    x, y = Tile.position(r, c)
                    Tile.draw(surface, value, x, y)

        game.draw_animations(surface)


def draw_overlay(surface, title, message):
    overlay = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
    overlay.fill((255, 245, 220, 225))
    surface.blit(overlay, (0, 0))

    draw_bow(surface, WIDTH // 2, 260, 20)
    draw_text(surface, title, title_font, ACCENT_DARK, WIDTH // 2, 320)
    draw_text(surface, message, subtitle_font, TEXT_DARK, WIDTH // 2, 375)
    draw_text(
        surface, "Press R to play again",
        score_font, ACCENT_DARK, WIDTH // 2, 425
    )

    if game.won and not game.game_over:
        draw_text(
            surface, "Press ENTER to keep playing",
            small_font, TEXT_DARK, WIDTH // 2, 460
        )


def draw_game():
    draw_background(canvas)
    draw_decorations(canvas)

    draw_text(canvas, "2048", title_font, ACCENT_DARK, WIDTH // 2, 55)
    draw_text(
        canvas, "PINK PETALS EDITION",
        subtitle_font, TEXT_DARK, WIDTH // 2, 105
    )

    draw_score_box(canvas, "Score", game.score, 105, 145)
    draw_score_box(canvas, "Best", game.high_score, 240, 145)

    draw_button(canvas, home_button, "HOME")
    draw_button(canvas, restart_button, "NEW GAME")
    draw_board(canvas)

    draw_text(
        canvas, "ARROW KEYS TO MOVE     |     F11 FULLSCREEN",
        small_font, TEXT_DARK, WIDTH // 2, 710
    )

    if game.game_over:
        draw_overlay(canvas, "GAME OVER!", "No more possible moves!")
    elif game.won:
        draw_overlay(canvas, "YOU WON!", "You reached 2048!")


# ------------------------------------------------------------
# FULLSCREEN, SAFE MARGINS AND EVEN KITTY SPACING
# ------------------------------------------------------------

def get_display_layout():
    dw, dh = display.get_size()
    scale = min(dw / WIDTH, dh / HEIGHT)
    sw, sh = int(WIDTH * scale), int(HEIGHT * scale)
    ox, oy = (dw - sw) // 2, (dh - sh) // 2
    return scale, sw, sh, ox, oy


def toggle_fullscreen():
    global fullscreen, display

    fullscreen = not fullscreen
    if fullscreen:
        display = pygame.display.set_mode((0, 0), pygame.FULLSCREEN)
    else:
        display = pygame.display.set_mode((WIDTH, HEIGHT))

    initialise_bubbles()


def get_kitty_positions():
    """Return evenly spaced kitty positions strictly inside side margins."""
    if not fullscreen:
        return []

    dw, dh = display.get_size()
    scale, sw, sh, ox, oy = get_display_layout()
    margin = ox

    # Reserve space for the full sprite width so no Kitty can enter
    # the central game canvas.
    safe_padding = 34
    usable = margin - safe_padding * 2
    if usable < 70:
        return []

    row_fractions = (0.19, 0.50, 0.81)
    positions = []

    for side in (-1, 1):
        for row, fraction in enumerate(row_fractions):
            y = oy + sh * fraction
            count = max(2, min(7, int(usable // 88) + 1))
            spacing = usable / count

            # All characters in a row use identical spacing and velocity.
            speed = 42 + row * 9
            travel = (animation_clock * speed) % usable

            for index in range(count):
                offset = index * spacing
                lane_position = (offset + travel) % usable

                if side == -1:
                    x = safe_padding + lane_position
                else:
                    x = ox + sw + safe_padding + (usable - lane_position)

                positions.append((x, y, animation_clock * 5 + index * 1.45 + row))

    return positions


def draw_kitty_margins():
    if not fullscreen:
        return

    scale, sw, sh, ox, oy = get_display_layout()

    # Hard clipping: kitties cannot draw over the game canvas.
    left_clip = pygame.Rect(0, 0, max(0, ox), display.get_height())
    right_start = ox + sw
    right_clip = pygame.Rect(
        right_start, 0,
        max(0, display.get_width() - right_start),
        display.get_height()
    )

    for x, y, phase in get_kitty_positions():
        clip = left_clip if x < ox else right_clip
        display.set_clip(clip)
        draw_kitty(display, x, y, scale=0.88, phase=phase)

    display.set_clip(None)

    # Hearts from clicks
    for heart in kitty_hearts[:]:
        heart["age"] += 1
        age = heart["age"]
        draw_heart(
            display, heart["x"], heart["y"] - age * 0.75,
            max(4, 11 - age * 0.12)
        )
        if age >= 42:
            kitty_hearts.remove(heart)


def present_screen(dt):
    display.fill((247, 225, 218))

    scale, sw, sh, ox, oy = get_display_layout()
    scaled = pygame.transform.smoothscale(canvas, (sw, sh))
    display.blit(scaled, (ox, oy))

    # The bubble renderer skips the actual board rectangle.
    update_and_draw_bubbles(dt)

    draw_kitty_margins()
    pygame.display.flip()


def display_to_canvas(position):
    scale, sw, sh, ox, oy = get_display_layout()
    px, py = position

    if px < ox or px >= ox + sw or py < oy or py >= oy + sh:
        return None

    return int((px - ox) / scale), int((py - oy) / scale)


# ------------------------------------------------------------
# START PARTICLES
# ------------------------------------------------------------

initialise_bubbles()


# ------------------------------------------------------------
# MAIN LOOP
# ------------------------------------------------------------

while running:
    dt = clock.tick(FPS)
    animation_clock += dt / 1000.0

    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False

        elif event.type == pygame.KEYDOWN:
            if event.key == pygame.K_F11:
                toggle_fullscreen()

            elif event.key == pygame.K_ESCAPE:
                running = False

            elif screen_state == "menu":
                if event.key in (pygame.K_RETURN, pygame.K_SPACE):
                    game.restart()
                    screen_state = "game"

            elif screen_state == "game":
                if event.key == pygame.K_r:
                    game.restart()

                elif event.key == pygame.K_RETURN:
                    if game.won and not game.game_over:
                        game.keep_playing = True
                        game.won = False

                elif event.key == pygame.K_LEFT:
                    game.move("left")
                elif event.key == pygame.K_RIGHT:
                    game.move("right")
                elif event.key == pygame.K_UP:
                    game.move("up")
                elif event.key == pygame.K_DOWN:
                    game.move("down")

        elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            # Only clickable kitties within the side lanes respond.
            if fullscreen:
                clicked_kitty = None
                for x, y, phase in get_kitty_positions():
                    if math.hypot(event.pos[0] - x, event.pos[1] - y) < 28:
                        clicked_kitty = (x, y)
                        break

                if clicked_kitty:
                    kitty_hearts.append({
                        "x": clicked_kitty[0],
                        "y": clicked_kitty[1] - 20,
                        "age": 0
                    })
                    continue

            mouse_pos = display_to_canvas(event.pos)
            if mouse_pos is None:
                continue

            if screen_state == "menu":
                if play_button.collidepoint(mouse_pos):
                    game.restart()
                    screen_state = "game"

            elif screen_state == "game":
                if home_button.collidepoint(mouse_pos):
                    screen_state = "menu"
                elif restart_button.collidepoint(mouse_pos):
                    game.restart()

    if screen_state == "game":
        game.update(dt)
        draw_game()
    else:
        draw_menu()

    present_screen(dt)


try:
    game.save_high_score()
except Exception:
    pass

pygame.quit()
sys.exit()
