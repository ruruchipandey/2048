
import pygame
import random
import json
import os
import math
import struct

from tile import Tile
from settings import *


class Game:

    def __init__(self):

        self.grid = [[0] * GRID_SIZE for _ in range(GRID_SIZE)]

        self.score = 0
        self.high_score = self.load_high_score()

        self.animations = []
        self.animating = False
        self.animation_time = 0
        self.animation_duration = 150

        self.game_over = False
        self.won = False
        self.keep_playing = False

        self.restart_button = pygame.Rect(355, 90, 125, 45)

        self.create_sounds()

        self.add_random_tile()
        self.add_random_tile()

    # SOUNDS

    def create_tone(self, frequency, duration, volume=0.3):

        sample_rate = 22050
        samples = int(sample_rate * duration)
        buffer = bytearray()

        for i in range(samples):

            t = i / sample_rate

            fade = min(1, i / 300) * max(0, 1 - i / samples)

            value = int(
                32767 * volume * fade *
                math.sin(2 * math.pi * frequency * t)
            )

            buffer.extend(struct.pack("<h", value))

        return pygame.mixer.Sound(buffer=bytes(buffer))

    def create_sounds(self):

        self.sounds = {}

        if pygame.mixer.get_init():

            self.sounds["move"] = self.create_tone(350, 0.07)
            self.sounds["merge"] = self.create_tone(650, 0.13)
            self.sounds["win"] = self.create_tone(900, 0.35)
            self.sounds["gameover"] = self.create_tone(180, 0.4)

    def play_sound(self, name):

        sound = self.sounds.get(name)

        if sound:
            sound.play()

    # HIGH SCORE

    def load_high_score(self):

        path = os.path.join("data", "highscore.json")

        try:
            with open(path, "r") as file:
                return json.load(file).get("best", 0)

        except (FileNotFoundError, json.JSONDecodeError):
            return 0

    def save_high_score(self):

        os.makedirs("data", exist_ok=True)

        with open(os.path.join("data", "highscore.json"), "w") as file:
            json.dump({"best": self.high_score}, file)

    # RANDOM TILE

    def add_random_tile(self):

        empty = [
            (r, c)
            for r in range(GRID_SIZE)
            for c in range(GRID_SIZE)
            if self.grid[r][c] == 0
        ]

        if empty:

            row, col = random.choice(empty)
            self.grid[row][col] = 4 if random.random() < 0.1 else 2

    # MOVEMENT

    def move(self, direction):

        if self.animating or self.game_over:
            return

        if self.won and not self.keep_playing:
            return

        new_grid = [[0] * GRID_SIZE for _ in range(GRID_SIZE)]

        moves = []
        gained_score = 0
        merged_any = False

        for line_index in range(GRID_SIZE):

            positions = []

            for i in range(GRID_SIZE):

                if direction == "left":
                    positions.append((line_index, i))

                elif direction == "right":
                    positions.append((line_index, GRID_SIZE - 1 - i))

                elif direction == "up":
                    positions.append((i, line_index))

                elif direction == "down":
                    positions.append((GRID_SIZE - 1 - i, line_index))

            tiles = [
                (self.grid[r][c], r, c)
                for r, c in positions
                if self.grid[r][c] != 0
            ]

            result = []
            i = 0

            while i < len(tiles):

                value, old_r, old_c = tiles[i]

                if i + 1 < len(tiles) and tiles[i + 1][0] == value:

                    next_tile = tiles[i + 1]
                    merged_value = value * 2

                    result.append((
                        merged_value,
                        [
                            (old_r, old_c),
                            (next_tile[1], next_tile[2])
                        ]
                    ))

                    gained_score += merged_value
                    merged_any = True
                    i += 2

                else:

                    result.append((value, [(old_r, old_c)]))
                    i += 1

            for target_index, (value, sources) in enumerate(result):

                target_r, target_c = positions[target_index]

                new_grid[target_r][target_c] = value

                for source_r, source_c in sources:

                    moves.append({
                        "value": self.grid[source_r][source_c],
                        "start": (source_r, source_c),
                        "end": (target_r, target_c),
                        "merged": len(sources) == 2
                    })

        if new_grid == self.grid:
            return

        self.grid = new_grid
        self.score += gained_score

        if self.score > self.high_score:
            self.high_score = self.score
            self.save_high_score()

        self.animations = moves
        self.animating = bool(moves)
        self.animation_time = 0

        self.add_random_tile()

        self.play_sound("merge" if merged_any else "move")

        if not self.animating:
            self.check_game_state()

    # ANIMATIONS

    def update(self, dt):

        if not self.animating:
            return

        self.animation_time += dt

        if self.animation_time >= self.animation_duration:

            self.animating = False
            self.animations.clear()

            self.check_game_state()

    def draw_animations(self, surface):

        progress = min(1, self.animation_time / self.animation_duration)

        progress = 1 - (1 - progress) ** 3

        for animation in self.animations:

            value = animation["value"]

            start_r, start_c = animation["start"]
            end_r, end_c = animation["end"]

            start_x, start_y = Tile.position(start_r, start_c)
            end_x, end_y = Tile.position(end_r, end_c)

            x = start_x + (end_x - start_x) * progress
            y = start_y + (end_y - start_y) * progress

            scale = 1.0

            if animation["merged"] and progress > 0.8:
                scale = 1 + 0.08 * ((progress - 0.8) / 0.2)

            Tile.draw(surface, value, x, y, scale)

    # GAME STATE

    def can_move(self):

        for r in range(GRID_SIZE):
            for c in range(GRID_SIZE):

                if self.grid[r][c] == 0:
                    return True

                if c + 1 < GRID_SIZE:
                    if self.grid[r][c] == self.grid[r][c + 1]:
                        return True

                if r + 1 < GRID_SIZE:
                    if self.grid[r][c] == self.grid[r + 1][c]:
                        return True

        return False

    def check_game_state(self):

        if not self.won and any(2048 in row for row in self.grid):

            self.won = True
            self.play_sound("win")
            return

        if not self.can_move():

            self.game_over = True
            self.play_sound("gameover")

    # RESTART

    def restart(self):

        self.grid = [[0] * GRID_SIZE for _ in range(GRID_SIZE)]

        self.score = 0
        self.animations.clear()
        self.animating = False

        self.game_over = False
        self.won = False
        self.keep_playing = False

        self.add_random_tile()
        self.add_random_tile()
