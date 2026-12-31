"""Dan the Man - a Mini Militia-style pixel shooter."""

import random
import turtle

SCREEN_WIDTH = 800
SCREEN_HEIGHT = 600
UPDATE_MS = 40
PLAYER_SIZE = 24
ENEMY_SIZE = 20
BULLET_SIZE = 8
PLAYER_SPEED = 4
BULLET_SPEED = 12
MAX_ENEMIES = 6
START_HEALTH = 100
ENEMY_DAMAGE = 20

BACKGROUND_COLOR = "#101820"
PLAYER_COLOR = "#4dd2ff"
ENEMY_COLOR = "#ff4d4d"
BULLET_COLOR = "#ffe66d"
PIXEL_DARK = "#202020"
TEXT_COLOR = "#ffffff"
STATUS_FONT = ("Courier", 20, "bold")
INSTRUCTION_FONT = ("Courier", 14, "bold")
GAME_OVER_FONT = ("Courier", 24, "bold")


class BlockActor:
    def __init__(self, x, y, size, color, accent_color=None):
        self.x = x
        self.y = y
        self.size = size
        self.alive = True
        self.parts = []

        self.body = self.make_square(x, y, size, color)
        self.parts.append(self.body)

        self.accent = None
        if accent_color is not None:
            self.accent = self.make_square(x, y, size // 2, accent_color)
            self.parts.append(self.accent)

    def make_square(self, x, y, size, color):
        part = turtle.Turtle()
        part.shape("square")
        part.shapesize(size / 20)
        part.color(color)
        part.penup()
        part.goto(x, y)
        part.showturtle()
        return part

    def move_to(self, x, y):
        self.x = x
        self.y = y
        for part in self.parts:
            part.goto(x, y)

    def overlaps(self, other):
        return (
            abs(self.x - other.x) <= (self.size + other.size) / 2
            and abs(self.y - other.y) <= (self.size + other.size) / 2
        )

    def hide(self):
        self.alive = False
        for part in self.parts:
            part.hideturtle()


class Bullet(BlockActor):
    def __init__(self, x, y, direction_x, direction_y):
        super().__init__(x, y, BULLET_SIZE, BULLET_COLOR)
        self.direction_x = direction_x
        self.direction_y = direction_y

    def move(self):
        self.move_to(
            self.x + self.direction_x * BULLET_SPEED,
            self.y + self.direction_y * BULLET_SPEED,
        )


class Enemy(BlockActor):
    def __init__(self, x, y):
        super().__init__(x, y, ENEMY_SIZE, ENEMY_COLOR, PIXEL_DARK)
        self.speed = random.uniform(1.2, 2.2)


class DanTheManGame:
    def __init__(self):
        self.screen = turtle.Screen()
        self.screen.setup(SCREEN_WIDTH, SCREEN_HEIGHT)
        self.screen.bgcolor(BACKGROUND_COLOR)
        self.screen.title("Dan the Man - Pixel Shooter")
        self.screen.tracer(0)

        self.score = 0
        self.health = START_HEALTH
        self.game_over = False
        self.running = True
        self.tick = 0
        self.keys = set()
        self.enemies = []
        self.bullets = []

        self.status_writer = turtle.Turtle()
        self.status_writer.hideturtle()
        self.status_writer.penup()
        self.status_writer.goto(-SCREEN_WIDTH / 2 + 20, SCREEN_HEIGHT / 2 - 30)
        self.status_writer.color(TEXT_COLOR)
        self.update_status()

        self.instructions = turtle.Turtle()
        self.instructions.hideturtle()
        self.instructions.penup()
        self.instructions.goto(0, -SCREEN_HEIGHT / 2 + 25)
        self.instructions.color(TEXT_COLOR)
        self.instructions.write(
            "WASD / arrow keys to move - Click to shoot",
            font=INSTRUCTION_FONT,
            align="center",
        )

        self.player = BlockActor(0, 0, PLAYER_SIZE, PLAYER_COLOR, PIXEL_DARK)
        self.bind_controls()
        self.screen.onclick(self.handle_click)
        self.screen.update()
        self.screen.ontimer(self.update, UPDATE_MS)
        self.screen.mainloop()

    def bind_controls(self):
        for key in ("w", "a", "s", "d", "Up", "Down", "Left", "Right"):
            self.screen.onkeypress(self.press_key, key)
            self.screen.onkeyrelease(self.release_key, key)
        self.screen.listen()

    def press_key(self, key):
        self.keys.add(key)

    def release_key(self, key):
        self.keys.discard(key)

    def handle_click(self, x, y):
        if self.game_over:
            self.restart()
        else:
            self.shoot(x, y)

    def shoot(self, x, y):
        direction_x = x - self.player.x
        direction_y = y - self.player.y
        distance = (direction_x ** 2 + direction_y ** 2) ** 0.5
        if distance == 0:
            return

        bullet = Bullet(
            self.player.x,
            self.player.y,
            direction_x / distance,
            direction_y / distance,
        )
        self.bullets.append(bullet)
        self.screen.update()

    def spawn_enemy(self):
        margin = 30
        side = random.choice(("left", "right", "top", "bottom"))

        if side == "left":
            x = -SCREEN_WIDTH / 2 + margin
            y = random.randint(-SCREEN_HEIGHT / 2 + margin, SCREEN_HEIGHT / 2 - margin)
        elif side == "right":
            x = SCREEN_WIDTH / 2 - margin
            y = random.randint(-SCREEN_HEIGHT / 2 + margin, SCREEN_HEIGHT / 2 - margin)
        elif side == "top":
            x = random.randint(-SCREEN_WIDTH / 2 + margin, SCREEN_WIDTH / 2 - margin)
            y = SCREEN_HEIGHT / 2 - margin
        else:
            x = random.randint(-SCREEN_WIDTH / 2 + margin, SCREEN_WIDTH / 2 - margin)
            y = -SCREEN_HEIGHT / 2 + margin

        self.enemies.append(Enemy(x, y))

    def move_player(self):
        direction_x = 0
        direction_y = 0

        if "a" in self.keys or "Left" in self.keys:
            direction_x -= 1
        if "d" in self.keys or "Right" in self.keys:
            direction_x += 1
        if "s" in self.keys or "Down" in self.keys:
            direction_y -= 1
        if "w" in self.keys or "Up" in self.keys:
            direction_y += 1

        if direction_x == 0 and direction_y == 0:
            return

        length = (direction_x ** 2 + direction_y ** 2) ** 0.5
        new_x = self.player.x + direction_x / length * PLAYER_SPEED
        new_y = self.player.y + direction_y / length * PLAYER_SPEED

        limit_x = SCREEN_WIDTH / 2 - PLAYER_SIZE / 2 - 4
        limit_y = SCREEN_HEIGHT / 2 - PLAYER_SIZE / 2 - 4
        new_x = max(-limit_x, min(limit_x, new_x))
        new_y = max(-limit_y, min(limit_y, new_y))
        self.player.move_to(new_x, new_y)

    def move_enemies(self):
        for enemy in self.enemies[:]:
            direction_x = self.player.x - enemy.x
            direction_y = self.player.y - enemy.y
            distance = (direction_x ** 2 + direction_y ** 2) ** 0.5

            if distance > 0:
                enemy.move_to(
                    enemy.x + direction_x / distance * enemy.speed,
                    enemy.y + direction_y / distance * enemy.speed,
                )

            if enemy.overlaps(self.player):
                enemy.hide()
                self.enemies.remove(enemy)
                self.health = max(0, self.health - ENEMY_DAMAGE)
                self.update_status()

                if self.health <= 0:
                    self.game_over_screen()
                    return

    def move_bullets(self):
        remaining_bullets = []

        for bullet in self.bullets:
            bullet.move()

            outside = (
                abs(bullet.x) > SCREEN_WIDTH / 2 + 20
                or abs(bullet.y) > SCREEN_HEIGHT / 2 + 20
            )
            if outside:
                bullet.hide()
                continue

            hit_enemy = None
            for enemy in self.enemies:
                if enemy.alive and bullet.overlaps(enemy):
                    hit_enemy = enemy
                    break

            if hit_enemy is not None:
                bullet.hide()
                hit_enemy.hide()
                self.enemies.remove(hit_enemy)
                self.score += 10
                self.update_status()
            else:
                remaining_bullets.append(bullet)

        self.bullets = remaining_bullets

    def update(self):
        if not self.running:
            return

        self.tick += 1
        self.move_player()

        if self.tick % 25 == 0 and len(self.enemies) < MAX_ENEMIES:
            self.spawn_enemy()

        self.move_enemies()
        if not self.running:
            return

        self.move_bullets()
        self.screen.update()
        self.screen.ontimer(self.update, UPDATE_MS)

    def update_status(self):
        self.status_writer.clear()
        self.status_writer.write(
            f"Score: {self.score}  Health: {self.health}",
            font=STATUS_FONT,
        )

    def game_over_screen(self):
        self.game_over = True
        self.running = False
        self.player.hide()

        for enemy in self.enemies:
            enemy.hide()
        for bullet in self.bullets:
            bullet.hide()
        self.enemies = []
        self.bullets = []

        self.game_over_text = turtle.Turtle()
        self.game_over_text.hideturtle()
        self.game_over_text.penup()
        self.game_over_text.goto(0, 0)
        self.game_over_text.color(TEXT_COLOR)
        self.game_over_text.write(
            "GAME OVER\n\n"
            f"Score: {self.score}\n\n"
            "Click to restart",
            font=GAME_OVER_FONT,
            align="center",
        )
        self.screen.update()

    def restart(self):
        if hasattr(self, "game_over_text"):
            self.game_over_text.hideturtle()

        self.player.hide()
        self.score = 0
        self.health = START_HEALTH
        self.game_over = False
        self.running = True
        self.tick = 0
        self.keys.clear()
        self.enemies = []
        self.bullets = []
        self.player = BlockActor(0, 0, PLAYER_SIZE, PLAYER_COLOR, PIXEL_DARK)

        self.update_status()
        self.screen.update()
        self.screen.ontimer(self.update, UPDATE_MS)


if __name__ == "__main__":
    game = DanTheManGame()
