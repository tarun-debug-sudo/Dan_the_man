"""
Dan the Man - A shooting gallery game
Inspired by classic duck hunt-style games.
Click on targets before they disappear!
"""

import turtle
import random
import time

# Game constants
SCREEN_WIDTH = 800
SCREEN_HEIGHT = 600
TARGET_SIZE = 40
TARGET_LIFETIME = 2000  # milliseconds before target disappears
SPAWN_DELAY = 800  # milliseconds between target spawns
MAX_TARGETS = 3  # maximum targets on screen at once

# Colors
BACKGROUND_COLOR = "darkgreen"
TARGET_COLORS = ["red", "orange", "purple", "brown", "pink"]
CROSSHAIR_COLOR = "white"
SCORE_COLOR = "yellow"


class Target(turtle.Turtle):
    """A target that pops up on screen."""

    def __init__(self, x, y, color):
        super().__init__()
        self.shape("circle")
        self.color(color)
        self.shapesize(TARGET_SIZE / 10)
        self.penup()
        self.goto(x, y)
        self.show()
        self.hittable = True

    def hit(self):
        """Mark target as hit and hide it."""
        self.hittable = False
        self.hide()

    def miss(self):
        """Mark target as expired and hide it."""
        self.hittable = False
        self.hide()


class DanTheManGame:
    def __init__(self):
        # Set up the screen
        self.screen = turtle.Screen()
        self.screen.setup(SCREEN_WIDTH, SCREEN_HEIGHT)
        self.screen.bgcolor(BACKGROUND_COLOR)
        self.screen.title("Dan the Man - Shooting Gallery")
        self.screen.tracer(0)  # Speed up rendering

        # Game state
        self.score = 0
        self.shots_fired = 0
        self.hits = 0
        self.game_over = False
        self.targets = []

        # Score display
        self.score_writer = turtle.Turtle()
        self.score_writer.hideturtle()
        self.score_writer.penup()
        self.score_writer.goto(-SCREEN_WIDTH / 2 + 20, SCREEN_HEIGHT / 2 - 40)
        self.score_writer.color(SCORE_COLOR)
        self.score_writer.write("Score: 0", font=("Arial", 24, "bold"))

        # Instructions
        self.instructions = turtle.Turtle()
        self.instructions.hideturtle()
        self.instructions.penup()
        self.instructions.goto(0, -SCREEN_HEIGHT / 2 + 30)
        self.instructions.color("white")
        self.instructions.write(
            "Click on targets to shoot them!",
            font=("Arial", 14, "normal"),
            align="center"
        )

        # Crosshair cursor
        self.crosshair = turtle.Turtle()
        self.crosshair.hideturtle()
        self.screen.update()

        # Bind events
        self.screen.onclick(self.shoot)
        self.screen.listen()

        # Start spawning targets
        self.running = True
        self.spawn_target()

        # Start the game loop
        self.screen.mainloop()

    def spawn_target(self):
        """Spawn a new target at a random position."""
        if self.game_over or not self.running:
            return

        # Don't exceed max targets
        active_targets = [t for t in self.targets if t.hittable]
        if len(active_targets) >= MAX_TARGETS:
            self.screen.ontimer(self.spawn_target, SPAWN_DELAY)
            return

        # Random position (avoid edges and score area)
        x = random.randint(-SCREEN_WIDTH // 2 + 60, SCREEN_WIDTH // 2 - 60)
        y = random.randint(-SCREEN_HEIGHT // 2 + 60, SCREEN_HEIGHT // 2 - 100)
        color = random.choice(TARGET_COLORS)

        target = Target(x, y, color)
        self.targets.append(target)
        self.screen.update()

        # Schedule target to disappear
        self.screen.ontimer(target.miss, TARGET_LIFETIME)

        # Schedule next spawn
        self.screen.ontimer(self.spawn_target, SPAWN_DELAY)

    def shoot(self, x, y):
        """Handle a shot at the given coordinates."""
        if self.game_over:
            return

        self.shots_fired += 1

        # Check if any target was hit
        hit_something = False
        for target in self.targets:
            if not target.hittable:
                continue
            distance = ((target.xcor() - x) ** 2 + (target.ycor() - y) ** 2) ** 0.5
            if distance < TARGET_SIZE:
                target.hit()
                self.score += 10
                self.hits += 1
                hit_something = True
                self.update_score()
                break

        # Visual feedback for the shot
        self.show_shot_effect(x, y, hit_something)
        self.screen.update()

    def show_shot_effect(self, x, y, hit):
        """Show a brief visual effect at the shot location."""
        effect = turtle.Turtle()
        effect.hideturtle()
        effect.penup()
        effect.goto(x, y)
        effect.color("red" if hit else "gray")
        effect.dot(20)
        self.screen.update()
        time.sleep(0.1)
        effect.hideturtle()
        self.screen.update()

    def update_score(self):
        """Update the score display."""
        self.score_writer.clear()
        self.score_writer.write(
            f"Score: {self.score}",
            font=("Arial", 24, "bold")
        )

    def game_over_screen(self):
        """Show the game over screen with final stats."""
        self.game_over = True
        self.running = False

        # Hide all targets
        for target in self.targets:
            target.hideturtle()

        # Calculate accuracy
        accuracy = (self.hits / self.shots_fired * 100) if self.shots_fired > 0 else 0

        # Game over text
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
            font=("Arial", 20, "bold"),
            align="center"
        )
        self.screen.update()

        # Wait for click to restart
        self.screen.onclick(lambda x, y: self.restart())

    def restart(self):
        """Restart the game."""
        # Clear everything
        for target in self.targets:
            target.hideturtle()
        self.targets = []
        if hasattr(self, 'game_over_text'):
            self.game_over_text.hideturtle()

        # Reset state
        self.score = 0
        self.shots_fired = 0
        self.hits = 0
        self.game_over = False
        self.running = True
        self.update_score()

        # Rebind shoot handler
        self.screen.onclick(self.shoot)

        # Restart spawning
        self.spawn_target()


if __name__ == "__main__":
    game = DanTheManGame()
