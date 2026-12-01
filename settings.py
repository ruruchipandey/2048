

WIDTH = 520
HEIGHT = 740
FPS = 60

GRID_SIZE = 4
TILE_GAP = 10

BOARD_SIZE = 460
BOARD_X = (WIDTH - BOARD_SIZE) // 2
BOARD_Y = 225
TILE_SIZE = (BOARD_SIZE - TILE_GAP * (GRID_SIZE + 1)) // GRID_SIZE

# Soft butter-yellow / pink stationery palette
BACKGROUND = (255, 248, 226)
GINGHAM_LIGHT = (255, 251, 237)
GINGHAM_DARK = (249, 226, 218)

CREAM = (255, 252, 235)
BOARD_COLOR = (239, 211, 222)
EMPTY_TILE = (255, 243, 225)

TEXT_DARK = (111, 65, 91)
TEXT_LIGHT = (255, 255, 255)

ACCENT = (220, 111, 158)
ACCENT_DARK = (173, 81, 127)

# Pink -> rose -> mauve -> blue
TILE_COLORS = {
    2:    (245, 166, 197),
    4:    (239, 137, 180),
    8:    (231, 112, 163),
    16:   (218, 94, 151),
    32:   (202, 87, 151),
    64:   (181, 91, 164),
    128:  (163, 103, 188),
    256:  (143, 111, 199),
    512:  (123, 126, 210),
    1024: (101, 143, 218),
    2048: (77, 153, 219),
}


def get_tile_color(value):
    return TILE_COLORS.get(value, (65, 139, 210))
