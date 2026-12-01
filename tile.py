import pygame

from settings import TILE_SIZE, TEXT_LIGHT, get_tile_color


class Tile:
    """Drawing helper for a 2048 tile."""

    def __init__(self, value, row, col):
        self.value = value
        self.row = row
        self.col = col

    @staticmethod
    def position(row, col):
        from settings import BOARD_X, BOARD_Y, TILE_GAP

        x = BOARD_X + TILE_GAP + col * (TILE_SIZE + TILE_GAP)
        y = BOARD_Y + TILE_GAP + row * (TILE_SIZE + TILE_GAP)
        return x, y

    @staticmethod
    def draw(surface, value, x, y, scale=1.0):
        if not value:
            return

        size = int(TILE_SIZE * scale)
        rect = pygame.Rect(
            int(x + (TILE_SIZE - size) / 2),
            int(y + (TILE_SIZE - size) / 2),
            size,
            size
        )
        color = get_tile_color(value)

        pygame.draw.rect(surface, color, rect, border_radius=14)
        pygame.draw.rect(
            surface, (255, 235, 211), rect,
            width=2, border_radius=14
        )

        highlight = tuple(min(255, channel + 22) for channel in color)
        pygame.draw.line(
            surface, highlight,
            (rect.x + 13, rect.y + 8),
            (rect.right - 13, rect.y + 8),
            2
        )

        digits = len(str(value))
        font_size = 36 if digits <= 2 else 30 if digits == 3 else 23
        font = pygame.font.SysFont("arial", font_size, bold=True)
        text = font.render(str(value), True, TEXT_LIGHT)
        surface.blit(text, text.get_rect(center=rect.center))
