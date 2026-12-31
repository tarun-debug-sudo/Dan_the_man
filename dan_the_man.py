"""Dan the Man - a pixel-art shooting gallery game."""

import random
import turtle

SCREEN_WIDTH = 800
SCREEN_HEIGHT = 600
PIXEL_SIZE = 6
TARGET_RADIUS = 36
TARGET_LIFETIME = 2000
SPAWN_DELAY = 800
MAX_TARGETS = 3

BACKGROUND_COLOR = "#173f1f"
TARGET_COLORS = ["#ff4d4d", "#ffb000", "#c77dff", "#ff7b54", "#4dd2ff"]
PIXEL_DARK = "#202020"
SCORE_COLOR = "#ffe66d"
SHOT_COLOR = "#fff275"
MISS_COLOR = "#6b6b6b"
RETRO_FONT = ("Courier", 24, "bold")

PIXEL_SPRITE = (
    "...XXXX...",
    "..XXXXXX..",
    ".XXXXXXXX.",
    ".XX#XX#XX.",
    ".XXXXXXXX.",
    ".XXX##XXX.",
    "..XXXXXX..",
    "...XXXX...",
    "..X.XX.X..",
    ".X..XX..X.",
)


class PixelTarget:
    def __init__(self, x, y, color):
        self.center_x = x
        self.center_y = y
        self.hittable = True
        self.pixels = []

        for row_index, row in enumerate(PIXEL_SPRITE):
            for column_index, cell in enumerate(row):
                if cell == ".":
                    continue

                pixel = turtle.Turtle()
                pixel.shape("square")
                pixel.color(PIXEL_DARK if cell == "#" else color)
                pixel.shapesize(PIXEL_SIZE / 20)
                pixel.penup()
                pixel.goto(
                    x + (column_index - 4.5) * PIXEL_SIZE,
                    y + (4.5 - row_index) * PIXEL_SIZE,
                )
                pixel.showturtle()
                self.pixels.append(pixel)

    def contains(self, x, y):
        return (
            (self.center_x - x) ** 2 + (self.center_y - y) ** 2
            <= TARGET_RADIUS ** 2
        )

    def hit(self):
        self.hide()

    def miss(self):
        self.hide()

    def hide(self):
        self.hittable = False
        for pixel in self.pixels:
            pixel.hideturtle()


class DanTheManGame:
    def __init__(self):
        self.screen = turtle.Screen()
        self.screen.setup(SCREEN_WIDTH, SCREEN_HEIGHT)
        self.screen.bgcolor(BACKGROUND_COLOR)
        self.screen.title("Dan the Man - Pixel Shooting Gallery")
        self.screen.tracer(0)

        self.score = 0
        self.shots_fired = 0
        self.hits = 0
        self.game_over = False
        self.running = True
        self.targets = []

        self.score_writer = turtle.Turtle()
        self.score_writer.hideturtle()
        self.score_writer.penup()
        self.score_writer.goto(-SCREEN_WIDTH / 2 + 20, SCREEN_HEIGHT / 2 - 40)
        self.score_writer.color(SCORE_COLOR)
        self.score_writer.write("Score: 0", font=RETRO_FONT)

        self.instructions = turtle.Turtle()
        self.instructions.hideturtle()
        self.instructions.penup()
        self.instructions.goto(0, -SCREEN_HEIGHT / 2 + 30)
        self.instructions.color("white")
        self.instructions.write(
            "Click the pixel targets to shoot them!",
            font=("Courier", 14, "bold"),
            align="center",
        )

        self.shot_marker = turtle.Turtle()
        self.shot_marker.shape("square")
        self.shot_marker.penup()
        self.shot_marker.hideturtle()

        self.screen.update()
        self.screen.onclick(self.shoot)
        self.screen.listen()
        self.spawn_target()
        self.screen.mainloop()

    def spawn_target(self):
        if self.game_over or not self.running:
            return

        self.targets = [target for target in self.targets if target.hittable]
        if len(self.targets) >= MAX_TARGETS:
            self.screen.ontimer(self.spawn_target, SPAWN_DELAY)
            return

        x = random.randint(-SCREEN_WIDTH // 2 + 60, SCREEN_WIDTH // 2 - 60)
        y = random.randint(-SCREEN_HEIGHT // 2 + 60, SCREEN_HEIGHT // 2 - 100)
        color = random.choice(TARGET_COLORS)

        target = PixelTarget(x, y, color)
        self.targets.append(target)
        self.screen.update()

        self.screen.ontimer(target.miss, TARGET_LIFETIME)
        self.screen.ontimer(self.spawn_target, SPAWN_DELAY)

    def shoot(self, x, y):
        if self.game_over:
            return

        self.shots_fired += 1
        hit_something = False

        for target in self.targets:
            if target.hittable and target.contains(x, y):
                target.hit()
                self.score += 10
                self.hits += 1
                hit_something = True
                self.update_score()
                break

        self.show_shot_effect(x, y, hit_something)
        self.screen.update()

    def show_shot_effect(self, x, y, hit):
        self.shot_marker.goto(x, y)
        self.shot_marker.color(SHOT_COLOR if hit else MISS_COLOR)
        self.shot_marker.shapesize(2 if hit else 1)
        self.shot_marker.showturtle()
        self.screen.update()
        self.screen.ontimer(self.shot_marker.hideturtle, 120)

    def update_score(self):
        self.score_writer.clear()
        self.score_writer.write(f"Score: {self.score}", font=RETRO_FONT)

    def game_over_screen(self):
        self.game_over = True
        self.running = False

        for target in self.targets:
            target.hide()

        accuracy = (
            self.hits / self.shots_fired * 100 if self.shots_fired > 0 else 0
        )

        self.game_over_text = turtle.Turtle()
        self.game_over_text.hideturtle()
        self.game_over_text.penup()
        self.game_over_text.goto(0, 0)
        self.game_over_text.color("white")
        self.game_over_text.write(
            "GAME OVER\n\n"
            f"Final Score: {self.score}\n"
            f"Hits: {self.hits} / {self.shots_fired}\n"
            f"Accuracy: {accuracy:.1f}%\n\n"
            "Click to play again",
            font=RETRO_FONT,
            align="center",
        )
        self.screen.update()
        self.screen.onclick(lambda x, y: self.restart())

    def restart(self):
        for target in self.targets:
            target.hide()
        self.targets = []

        if hasattr(self, "game_over_text"):
            self.game_over_text.hideturtle()

        self.score = 0
        self.shots_fired = 0
        self.hits = 0
        self.game_over = False
        self.running = True
        self.update_score()

        self.screen.onclick(self.shoot)
        self.spawn_target()


if __name__ == "__main__":
    game = DanTheManGame()
