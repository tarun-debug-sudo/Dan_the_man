"""Dan the Man - a side-view 2D pixel shooter."""

import random
import turtle

SCREEN_WIDTH = 800
SCREEN_HEIGHT = 600
UPDATE_MS = 40
GROUND_HEIGHT = 80
GRASS_HEIGHT = 16
GROUND_Y = -SCREEN_HEIGHT / 2 + GROUND_HEIGHT + GRASS_HEIGHT
CHARACTER_WIDTH = 24
CHARACTER_HEIGHT = 44
BULLET_SIZE = 8
PLAYER_SPEED = 4
BULLET_SPEED = 12
JUMP_VELOCITY = 12
GRAVITY = 0.6
MAX_ENEMIES = 6
START_HEALTH = 100
ENEMY_DAMAGE = 20

SKY_COLOR = "#87ceeb"
GROUND_COLOR = "#8b5a2b"
GRASS_COLOR = "#4caf50"
CLOUD_COLOR = "#ffffff"
PLAYER_BODY_COLOR = "#2196f3"
PLAYER_HEAD_COLOR = "#ffcc99"
ENEMY_BODY_COLOR = "#f44336"
ENEMY_HEAD_COLOR = "#ff8a80"
CHARACTER_LEG_COLOR = "#263238"
BULLET_COLOR = "#ffeb3b"
TEXT_COLOR = "#102030"
STATUS_FONT = ("Courier", 20, "bold")
INSTRUCTION_FONT = ("Courier", 14, "bold")
GAME_OVER_FONT = ("Courier", 24, "bold")
JUMP_KEYS = {"w", "Up", "space"}


def rectangles_overlap(first, second):
    first_left, first_right, first_bottom, first_top = first.bounds()
    second_left, second_right, second_bottom, second_top = second.bounds()
    return (
        first_left < second_right
        and first_right > second_left
        and first_bottom < second_top
        and first_top > second_bottom
    )


class PixelCharacter:
    width = CHARACTER_WIDTH
    height = CHARACTER_HEIGHT

    def __init__(self, x, feet_y, body_color, head_color):
        self.x = x
        self.y = feet_y
        self.alive = True
        self.on_ground = True
        self.vertical_velocity = 0
        self.parts = []
        self.offsets = []

        self.make_part(-6, 4, 8, CHARACTER_LEG_COLOR)
        self.make_part(6, 4, 8, CHARACTER_LEG_COLOR)
        self.make_part(0, 18, 20, body_color)
        self.make_part(0, 36, 16, head_color)

    def make_part(self, offset_x, offset_y, size, color):
        part = turtle.Turtle()
        part.shape("square")
        part.shapesize(size / 20)
        part.color(color)
        part.penup()
        part.goto(self.x + offset_x, self.y + offset_y)
        part.showturtle()
        self.parts.append(part)
        self.offsets.append((offset_x, offset_y))

    def move_to(self, x, feet_y):
        self.x = x
        self.y = feet_y
        for part, (offset_x, offset_y) in zip(self.parts, self.offsets):
            part.goto(x + offset_x, feet_y + offset_y)

    def bounds(self):
        return (
            self.x - self.width / 2,
            self.x + self.width / 2,
            self.y,
            self.y + self.height,
        )

    def hide(self):
        self.alive = False
        for part in self.parts:
            part.hideturtle()


class Enemy(PixelCharacter):
    def __init__(self, x, feet_y):
        super().__init__(x, feet_y, ENEMY_BODY_COLOR, ENEMY_HEAD_COLOR)
        self.speed = random.uniform(1.0, 1.8)


class Bullet:
    def __init__(self, x, y, direction_x, direction_y):
        self.x = x
        self.y = y
        self.size = BULLET_SIZE
        self.alive = True
        self.direction_x = direction_x
        self.direction_y = direction_y

        self.part = turtle.Turtle()
        self.part.shape("square")
        self.part.shapesize(self.size / 20)
        self.part.color(BULLET_COLOR)
        self.part.penup()
        self.part.goto(x, y)
        self.part.showturtle()

    def move(self):
        self.x += self.direction_x * BULLET_SPEED
        self.y += self.direction_y * BULLET_SPEED
        self.part.goto(self.x, self.y)

    def bounds(self):
        return (
            self.x - self.size / 2,
            self.x + self.size / 2,
            self.y - self.size / 2,
            self.y + self.size / 2,
        )

    def hide(self):
        self.alive = False
        self.part.hideturtle()


class DanTheManGame:
    def __init__(self):
        self.screen = turtle.Screen()
        self.screen.setup(SCREEN_WIDTH, SCREEN_HEIGHT)
        self.screen.bgcolor(SKY_COLOR)
        self.screen.title("Dan the Man - 2D Pixel Shooter")
        self.screen.tracer(0)

        self.score = 0
        self.health = START_HEALTH
        self.game_over = False
        self.running = True
        self.tick = 0
        self.keys = set()
        self.enemies = []
        self.bullets = []
        self.background_parts = []

        self.make_background()

        self.status_writer = turtle.Turtle()
        self.status_writer.hideturtle()
        self.status_writer.penup()
        self.status_writer.goto(-SCREEN_WIDTH / 2 + 20, SCREEN_HEIGHT / 2 - 30)
        self.status_writer.color(TEXT_COLOR)
        self.update_status()

        self.instructions = turtle.Turtle()
        self.instructions.hideturtle()
        self.instructions.penup()
        self.instructions.goto(0, SCREEN_HEIGHT / 2 - 60)
        self.instructions.color(TEXT_COLOR)
        self.instructions.write(
            "A/D or arrows to move - W/Space to jump - Click to shoot",
            font=INSTRUCTION_FONT,
            align="center",
        )

        self.player = PixelCharacter(0, GROUND_Y, PLAYER_BODY_COLOR, PLAYER_HEAD_COLOR)
        self.bind_controls()
        self.screen.onclick(self.handle_click)
        self.screen.update()
        self.screen.ontimer(self.update, UPDATE_MS)
        self.screen.mainloop()

    def make_background(self):
        self.make_background_square(
            0,
            -SCREEN_HEIGHT / 2 + GROUND_HEIGHT / 2,
            SCREEN_WIDTH,
            GROUND_HEIGHT,
            GROUND_COLOR,
        )
        self.make_background_square(
            0,
            -SCREEN_HEIGHT / 2 + GROUND_HEIGHT + GRASS_HEIGHT / 2,
            SCREEN_WIDTH,
            GRASS_HEIGHT,
            GRASS_COLOR,
        )
        self.make_cloud(-250, 140)
        self.make_cloud(0, 180)
        self.make_cloud(250, 120)

    def make_background_square(self, x, y, width, height, color):
        part = turtle.Turtle()
        part.shape("square")
        part.shapesize(width / 20, height / 20)
        part.color(color)
        part.penup()
        part.goto(x, y)
        part.showturtle()
        self.background_parts.append(part)

    def make_cloud(self, x, y):
        self.make_background_square(x - 20, y, 20, 20, CLOUD_COLOR)
        self.make_background_square(x, y + 10, 30, 20, CLOUD_COLOR)
        self.make_background_square(x + 25, y, 20, 20, CLOUD_COLOR)

    def bind_controls(self):
        keys = ("a", "d", "A", "D", "Left", "Right", "w", "W", "Up", "space")
        for key in keys:
            self.screen.onkeypress(self.press_key, key)
            self.screen.onkeyrelease(self.release_key, key)
        self.screen.listen()

    def press_key(self, key):
        if len(key) == 1:
            key = key.lower()
        self.keys.add(key)

        if key in JUMP_KEYS and self.player.on_ground:
            self.player.vertical_velocity = JUMP_VELOCITY
            self.player.on_ground = False

    def release_key(self, key):
        if len(key) == 1:
            key = key.lower()
        self.keys.discard(key)

    def handle_click(self, x, y):
        if self.game_over:
            self.restart()
        else:
            self.shoot(x, y)

    def shoot(self, x, y):
        origin_y = self.player.y + 24
        direction_x = x - self.player.x
        direction_y = y - origin_y
        distance = (direction_x ** 2 + direction_y ** 2) ** 0.5
        if distance == 0:
            return

        bullet = Bullet(
            self.player.x,
            origin_y,
            direction_x / distance,
            direction_y / distance,
        )
        self.bullets.append(bullet)
        self.screen.update()

    def spawn_enemy(self):
        side = random.choice(("left", "right"))
        if side == "left":
            x = -SCREEN_WIDTH / 2 + 30
        else:
            x = SCREEN_WIDTH / 2 - 30
        self.enemies.append(Enemy(x, GROUND_Y))

    def move_player(self):
        direction_x = 0
        if "a" in self.keys or "Left" in self.keys:
            direction_x -= 1
        if "d" in self.keys or "Right" in self.keys:
            direction_x += 1

        new_x = self.player.x + direction_x * PLAYER_SPEED
        limit_x = SCREEN_WIDTH / 2 - self.player.width / 2
        new_x = max(-limit_x, min(limit_x, new_x))

        new_y = self.player.y
        if not self.player.on_ground:
            self.player.vertical_velocity -= GRAVITY
            new_y += self.player.vertical_velocity

            if new_y <= GROUND_Y:
                new_y = GROUND_Y
                self.player.vertical_velocity = 0
                self.player.on_ground = True

        self.player.move_to(new_x, new_y)

    def move_enemies(self):
        for enemy in self.enemies[:]:
            difference = self.player.x - enemy.x
            if abs(difference) > 2:
                direction = 1 if difference > 0 else -1
                enemy.move_to(enemy.x + direction * enemy.speed, GROUND_Y)

            if rectangles_overlap(enemy, self.player):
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
                or bullet.y < GROUND_Y
            )
            if outside:
                bullet.hide()
                continue

            hit_enemy = None
            for enemy in self.enemies:
                if enemy.alive and rectangles_overlap(bullet, enemy):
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
        self.player = PixelCharacter(0, GROUND_Y, PLAYER_BODY_COLOR, PLAYER_HEAD_COLOR)

        self.update_status()
        self.screen.update()
        self.screen.ontimer(self.update, UPDATE_MS)


if __name__ == "__main__":
    game = DanTheManGame()
