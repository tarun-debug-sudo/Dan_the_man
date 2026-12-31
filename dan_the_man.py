"""Dan the Man - a side-view 2D military pixel shooter."""

import json
import math
import os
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
JUMP_VELOCITY = 12
JETPACK_THRUST = 5
GRAVITY = 0.6
MAX_FUEL = 100
MAX_ENEMIES = 6
START_HEALTH = 100
START_COINS = 100
ENEMY_DAMAGE = 20
ENEMY_HEALTH = 30
COIN_REWARD = 25
GRENADE_GRAVITY = 0.5
GRENADE_FUSE = 70
GRENADE_RADIUS = 80

SAVE_FILE = "dan_the_man_save.json"

SKY_COLOR = "#87ceeb"
GROUND_COLOR = "#8b5a2b"
GRASS_COLOR = "#4caf50"
CLOUD_COLOR = "#ffffff"
ENEMY_BODY_COLOR = "#f44336"
ENEMY_HEAD_COLOR = "#ff8a80"
CHARACTER_LEG_COLOR = "#263238"
PIXEL_DARK = "#202020"
BULLET_COLOR = "#ffeb3b"
TEXT_COLOR = "#102030"
STATUS_FONT = ("Courier", 18, "bold")
INSTRUCTION_FONT = ("Courier", 14, "bold")
SHOP_FONT = ("Courier", 16, "bold")
GAME_OVER_FONT = ("Courier", 24, "bold")
JUMP_KEYS = {"w", "Up", "space"}

MENU_BG_COLOR = "#0a0a0a"
NEON_RED = "#ff1744"
NEON_RED_DIM = "#b71c1c"
NEON_TEXT_COLOR = "#ffcdd2"
MENU_BUTTON_COLOR = "#1a0a0a"
MENU_BUTTON_HOVER = "#2d0a0a"
MENU_FONT = ("Courier", 36, "bold")
MENU_SUB_FONT = ("Courier", 18, "bold")
MENU_BUTTON_FONT = ("Courier", 20, "bold")

GUN_STATS = {
    "pistol": {
        "name": "Pistol",
        "damage": 10,
        "speed": 12,
        "cooldown": 6,
        "pellets": 1,
        "spread": 0.0,
        "color": "#546e7a",
        "length": 30,
        "automatic": False,
    },
    "smg": {
        "name": "SMG",
        "damage": 6,
        "speed": 14,
        "cooldown": 2,
        "pellets": 1,
        "spread": 0.0,
        "color": "#ff9800",
        "length": 34,
        "automatic": True,
    },
    "rifle": {
        "name": "Rifle",
        "damage": 20,
        "speed": 18,
        "cooldown": 8,
        "pellets": 1,
        "spread": 0.0,
        "color": "#4caf50",
        "length": 42,
        "automatic": True,
    },
    "shotgun": {
        "name": "Shotgun",
        "damage": 8,
        "speed": 12,
        "cooldown": 12,
        "pellets": 5,
        "spread": 0.12,
        "color": "#f44336",
        "length": 36,
        "automatic": False,
    },
    "assault": {
        "name": "Assault Rifle",
        "damage": 12,
        "speed": 16,
        "cooldown": 3,
        "pellets": 1,
        "spread": 0.03,
        "color": "#795548",
        "length": 38,
        "automatic": True,
    },
    "lmg": {
        "name": "LMG",
        "damage": 12,
        "speed": 16,
        "cooldown": 1,
        "pellets": 1,
        "spread": 0.05,
        "color": "#424242",
        "length": 44,
        "automatic": True,
    },
    "grenades": {
        "name": "Grenades",
        "damage": 60,
        "speed": 8,
        "cooldown": 20,
        "pellets": 1,
        "spread": 0.0,
        "color": "#33691e",
        "length": 26,
        "automatic": False,
        "grenade": True,
    },
}

COSTUMES = {
    "soldier": {
        "name": "Soldier",
        "body": "#2196f3",
        "head": "#ffcc99",
        "legs": "#263238",
        "vest": "#1565c0",
    },
    "ranger": {
        "name": "Ranger",
        "body": "#4caf50",
        "head": "#ffcc99",
        "legs": "#33691e",
        "vest": "#2e7d32",
    },
    "commando": {
        "name": "Commando",
        "body": "#37474f",
        "head": "#ffcc99",
        "legs": "#212121",
        "vest": "#111111",
    },
}

SHOP_ITEMS = (
    ("1", "gun", "smg", "SMG", 100),
    ("2", "gun", "rifle", "Rifle", 250),
    ("3", "gun", "shotgun", "Shotgun", 400),
    ("4", "gun", "assault", "Assault Rifle", 350),
    ("5", "gun", "lmg", "LMG", 500),
    ("6", "gun", "grenades", "Grenades", 200),
    ("7", "jetpack", "jetpack", "Jetpack", 300),
    ("8", "fuel", "fuel", "Fuel refill", 50),
    ("9", "costume", "ranger", "Ranger suit", 150),
    ("0", "costume", "commando", "Commando suit", 300),
)


def rectangles_overlap(first, second):
    first_left, first_right, first_bottom, first_top = first.bounds()
    second_left, second_right, second_bottom, second_top = second.bounds()
    return (
        first_left < second_right
        and first_right > second_left
        and first_bottom < second_top
        and first_top > second_bottom
    )


class Platform:
    def __init__(self, left, right, top, visible=True):
        self.left = left
        self.right = right
        self.top = top
        self.height = 30
        self.parts = []

        if visible:
            center_x = (left + right) / 2
            width = right - left
            self.make_part(center_x, top - 19, width, 22, GROUND_COLOR)
            self.make_part(center_x, top - 4, width, 8, GRASS_COLOR)

    def make_part(self, x, y, width, height, color):
        part = turtle.Turtle()
        part.shape("square")
        part.shapesize(width / 20, height / 20)
        part.color(color)
        part.penup()
        part.goto(x, y)
        part.showturtle()
        self.parts.append(part)

    def contains_x(self, x):
        return self.left <= x <= self.right

    def contains_point(self, x, y):
        return self.contains_x(x) and self.top - self.height <= y <= self.top


class PixelCharacter:
    width = CHARACTER_WIDTH
    height = CHARACTER_HEIGHT

    def __init__(self, x, feet_y, body_color, head_color, leg_color, vest_color=None):
        self.x = x
        self.y = feet_y
        self.alive = True
        self.on_ground = True
        self.vertical_velocity = 0
        self.surface = None
        self.parts = []
        self.offsets = []

        self.make_part(-6, 4, 8, leg_color)
        self.make_part(6, 4, 8, leg_color)
        self.make_part(0, 18, 20, body_color)
        if vest_color is not None:
            self.make_part(0, 18, 12, vest_color)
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
        super().__init__(
            x,
            feet_y,
            ENEMY_BODY_COLOR,
            ENEMY_HEAD_COLOR,
            CHARACTER_LEG_COLOR,
            PIXEL_DARK,
        )
        self.speed = random.uniform(1.0, 1.8)
        self.health = ENEMY_HEALTH


class Bullet:
    def __init__(self, x, y, direction_x, direction_y, speed, damage):
        self.x = x
        self.y = y
        self.size = BULLET_SIZE
        self.alive = True
        self.direction_x = direction_x
        self.direction_y = direction_y
        self.speed = speed
        self.damage = damage

        self.part = turtle.Turtle()
        self.part.shape("square")
        self.part.shapesize(self.size / 20)
        self.part.color(BULLET_COLOR)
        self.part.penup()
        self.part.goto(x, y)
        self.part.showturtle()

    def move(self):
        self.x += self.direction_x * self.speed
        self.y += self.direction_y * self.speed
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


class Grenade:
    def __init__(self, x, y, velocity_x, velocity_y, damage):
        self.x = x
        self.y = y
        self.vx = velocity_x
        self.vy = velocity_y
        self.damage = damage
        self.size = 12
        self.alive = True
        self.fuse = GRENADE_FUSE

        self.part = turtle.Turtle()
        self.part.shape("square")
        self.part.shapesize(self.size / 20)
        self.part.color("#33691e")
        self.part.penup()
        self.part.goto(x, y)
        self.part.showturtle()

    def move(self, surfaces):
        previous_y = self.y
        self.vy -= GRENADE_GRAVITY
        self.x += self.vx
        new_y = self.y + self.vy

        if self.vy < 0:
            for surface in surfaces:
                if not surface.contains_x(self.x):
                    continue
                if previous_y >= surface.top and new_y <= surface.top:
                    new_y = surface.top
                    self.vy = -self.vy * 0.4
                    self.vx *= 0.7
                    if abs(self.vy) < 1:
                        self.vy = 0
                    break

        self.y = new_y
        self.part.goto(self.x, self.y)

    def hide(self):
        self.alive = False
        self.part.hideturtle()


class MenuButton:
    def __init__(self, game, x, y, width, height, text, action, base_color=MENU_BUTTON_COLOR):
        self.game = game
        self.x = x
        self.y = y
        self.width = width
        self.height = height
        self.text = text
        self.action = action
        self.base_color = base_color
        self.hover_color = MENU_BUTTON_HOVER
        self.is_hovered = False

        self.border = turtle.Turtle()
        self.border.shape("square")
        self.border.shapesize((width + 8) / 20, (height + 8) / 20)
        self.border.color(NEON_RED)
        self.border.penup()
        self.border.goto(x, y)
        self.border.showturtle()

        self.rect = turtle.Turtle()
        self.rect.shape("square")
        self.rect.shapesize(width / 20, height / 20)
        self.rect.color(base_color)
        self.rect.penup()
        self.rect.goto(x, y)
        self.rect.showturtle()

        self.label = turtle.Turtle()
        self.label.hideturtle()
        self.label.penup()
        self.label.goto(x, y)
        self.label.color(NEON_TEXT_COLOR)
        self.label.write(text, font=MENU_BUTTON_FONT, align="center")
        self.label.showturtle()

    def contains(self, x, y):
        return (
            self.x - self.width / 2 <= x <= self.x + self.width / 2
            and self.y - self.height / 2 <= y <= self.y + self.height / 2
        )

    def set_hover(self, hovered):
        if self.is_hovered != hovered:
            self.is_hovered = hovered
            self.rect.color(self.hover_color if hovered else self.base_color)
            self.game.screen.update()

    def hide(self):
        self.rect.hideturtle()
        self.border.hideturtle()
        self.label.hideturtle()

    def show(self):
        self.rect.showturtle()
        self.border.showturtle()
        self.label.showturtle()


class DanTheManGame:
    def __init__(self):
        self.screen = turtle.Screen()
        self.screen.setup(SCREEN_WIDTH, SCREEN_HEIGHT)
        self.screen.bgcolor(SKY_COLOR)
        self.screen.title("Dan the Man - Military Pixel Shooter")
        self.screen.tracer(0)

        self.started = False
        self.score = 0
        self.coins = START_COINS
        self.health = START_HEALTH
        self.game_over = False
        self.running = False
        self.shop_open = False
        self.shop_message = ""
        self.tick = 0
        self.keys = set()
        self.enemies = []
        self.bullets = []
        self.grenades = []
        self.background_parts = []
        self.shot_cooldown_ticks = 0

        self.owned_guns = {"pistol"}
        self.current_gun = "pistol"
        self.has_jetpack = False
        self.max_fuel = MAX_FUEL
        self.fuel = 0
        self.owned_costumes = {"soldier"}
        self.current_costume = "soldier"
        self.jetpack_visual = None

        self.menu_buttons = []
        self.menu_elements = []

        self.make_background()
        self.make_platforms()

        self.player = self.make_player(0, GROUND_Y)
        self.player.surface = self.ground

        self.status_writer = turtle.Turtle()
        self.status_writer.hideturtle()
        self.status_writer.penup()
        self.status_writer.goto(-SCREEN_WIDTH / 2 + 20, SCREEN_HEIGHT / 2 - 30)
        self.status_writer.color(TEXT_COLOR)
        self.update_status()
        self.status_writer.hideturtle()

        self.instructions = turtle.Turtle()
        self.instructions.hideturtle()
        self.instructions.penup()
        self.instructions.goto(0, SCREEN_HEIGHT / 2 - 65)
        self.instructions.color(TEXT_COLOR)

        self.aim_x = self.player.x + 100
        self.aim_y = self.player.y + 24
        self.gun_turtle = turtle.Turtle()
        self.gun_turtle.shape("square")
        self.gun_turtle.shapesize(0.3)
        self.gun_turtle.penup()
        self.gun_turtle.width(6)
        self.gun_turtle.hideturtle()

        self.shop_text = turtle.Turtle()
        self.shop_text.hideturtle()
        self.shop_text.penup()
        self.shop_text.goto(0, 0)
        self.shop_text.color(TEXT_COLOR)

        self.show_menu()

        self.bind_controls()
        self.screen.onclick(self.handle_click)
        self.screen.onmove(self.handle_mouse_move)
        self.screen.update()
        self.screen.mainloop()

    def show_menu(self):
        self.screen.bgcolor(MENU_BG_COLOR)

        for part in self.background_parts:
            part.hideturtle()
        for platform in self.platforms:
            for part in platform.parts:
                part.hideturtle()
        self.player.hide()

        title = turtle.Turtle()
        title.hideturtle()
        title.penup()
        title.goto(0, SCREEN_HEIGHT / 2 - 100)
        title.color(NEON_RED)
        title.write("DAN THE MAN", font=MENU_FONT, align="center")
        self.menu_elements.append(title)

        play_button = MenuButton(
            self, 0, 50, 300, 80, "CLICK TO PLAY", self.start_game
        )
        self.menu_buttons.append(play_button)

        press_enter = turtle.Turtle()
        press_enter.hideturtle()
        press_enter.penup()
        press_enter.goto(0, -30)
        press_enter.color(NEON_RED_DIM)
        press_enter.write("PRESS ENTER", font=MENU_SUB_FONT, align="center")
        self.menu_elements.append(press_enter)

        shop_button = MenuButton(
            self, -120, -120, 140, 50, "SHOP", self.menu_open_shop
        )
        save_button = MenuButton(
            self, 0, -120, 140, 50, "SAVE", self.save_game
        )
        load_button = MenuButton(
            self, 120, -120, 140, 50, "LOAD", self.load_game
        )
        self.menu_buttons.extend([shop_button, save_button, load_button])

        self.menu_status = turtle.Turtle()
        self.menu_status.hideturtle()
        self.menu_status.penup()
        self.menu_status.goto(0, -200)
        self.menu_status.color(NEON_TEXT_COLOR)
        self.menu_elements.append(self.menu_status)

        for element in self.menu_elements:
            element.showturtle()
        for button in self.menu_buttons:
            button.show()

        self.screen.update()

    def hide_menu(self):
        for element in self.menu_elements:
            element.hideturtle()
        for button in self.menu_buttons:
            button.hide()

    def menu_open_shop(self):
        self.hide_menu()
        self.screen.bgcolor(SKY_COLOR)
        for part in self.background_parts:
            part.showturtle()
        for platform in self.platforms:
            for part in platform.parts:
                part.showturtle()
        for part in self.player.parts:
            part.showturtle()
        self.started = True
        self.running = False
        self.shop_open = True
        self.gun_turtle.hideturtle()
        self.shop_text.showturtle()
        self.render_shop()
        self.status_writer.showturtle()
        self.screen.update()

    def menu_close_shop(self):
        self.shop_open = False
        self.shop_text.hideturtle()
        self.started = False
        self.running = False
        self.show_menu()

    def save_game(self):
        data = {
            "coins": self.coins,
            "owned_guns": list(self.owned_guns),
            "current_gun": self.current_gun,
            "has_jetpack": self.has_jetpack,
            "fuel": self.fuel,
            "max_fuel": self.max_fuel,
            "owned_costumes": list(self.owned_costumes),
            "current_costume": self.current_costume,
        }
        try:
            with open(SAVE_FILE, "w") as f:
                json.dump(data, f, indent=2)
            self.menu_status.clear()
            self.menu_status.write("Game saved!", font=MENU_SUB_FONT, align="center")
        except Exception as e:
            self.menu_status.clear()
            self.menu_status.write(f"Save failed: {e}", font=MENU_SUB_FONT, align="center")
        self.screen.update()

    def load_game(self):
        if not os.path.exists(SAVE_FILE):
            self.menu_status.clear()
            self.menu_status.write("No save file found!", font=MENU_SUB_FONT, align="center")
            self.screen.update()
            return

        try:
            with open(SAVE_FILE, "r") as f:
                data = json.load(f)

            self.coins = data.get("coins", START_COINS)
            self.owned_guns = set(data.get("owned_guns", ["pistol"]))
            self.current_gun = data.get("current_gun", "pistol")
            self.has_jetpack = data.get("has_jetpack", False)
            self.fuel = data.get("fuel", 0)
            self.max_fuel = data.get("max_fuel", MAX_FUEL)
            self.owned_costumes = set(data.get("owned_costumes", ["soldier"]))
            self.current_costume = data.get("current_costume", "soldier")

            self.menu_status.clear()
            self.menu_status.write("Game loaded!", font=MENU_SUB_FONT, align="center")
            self.update_status()
        except Exception as e:
            self.menu_status.clear()
            self.menu_status.write(f"Load failed: {e}", font=MENU_SUB_FONT, align="center")
        self.screen.update()

    def make_player(self, x, y):
        costume = COSTUMES[self.current_costume]
        return PixelCharacter(
            x,
            y,
            costume["body"],
            costume["head"],
            costume["legs"],
            costume["vest"],
        )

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

    def make_platforms(self):
        self.ground = Platform(
            -SCREEN_WIDTH / 2,
            SCREEN_WIDTH / 2,
            GROUND_Y,
            visible=False,
        )
        self.platforms = [
            Platform(-310, -130, GROUND_Y + 70),
            Platform(-80, 80, GROUND_Y + 130),
            Platform(130, 310, GROUND_Y + 70),
        ]
        self.surfaces = self.platforms + [self.ground]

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
        keys = (
            "a", "d", "A", "D", "Left", "Right", "w", "W", "Up", "space",
            "e", "E", "0", "1", "2", "3", "4", "5", "6", "7", "8", "9",
            "Return",
        )
        for key in keys:
            self.screen.onkeypress(lambda key=key: self.press_key(key), key)
            self.screen.onkeyrelease(lambda key=key: self.release_key(key), key)
        self.screen.listen()

    def press_key(self, key):
        if len(key) == 1:
            key = key.lower()

        if not self.started:
            if key == "Return":
                self.start_game()
            return

        if key == "e":
            if not self.game_over:
                if self.shop_open and not self.running:
                    self.menu_close_shop()
                else:
                    self.toggle_shop()
            return

        if self.shop_open:
            if self.running:
                self.buy_shop_item(key)
            return

        self.keys.add(key)
        if key in JUMP_KEYS and not self.has_jetpack and self.player.on_ground:
            self.player.vertical_velocity = JUMP_VELOCITY
            self.player.on_ground = False

    def release_key(self, key):
        if len(key) == 1:
            key = key.lower()
        self.keys.discard(key)

    def start_game(self):
        self.hide_menu()
        self.screen.bgcolor(SKY_COLOR)
        for part in self.background_parts:
            part.showturtle()
        for platform in self.platforms:
            for part in platform.parts:
                part.showturtle()
        for part in self.player.parts:
            part.showturtle()
        self.started = True
        self.running = True
        self.status_writer.showturtle()
        self.instructions.showturtle()
        self.instructions.write(
            "A/D move - W/Space jump/jetpack - Click aim/shoot - E shop",
            font=INSTRUCTION_FONT,
            align="center",
        )
        self.gun_turtle.showturtle()
        self.update_gun_visual()
        self.screen.ontimer(self.update, UPDATE_MS)
        self.screen.update()

    def handle_mouse_move(self, x, y):
        if not self.started:
            for button in self.menu_buttons:
                button.set_hover(button.contains(x, y))

    def handle_click(self, x, y):
        if not self.started:
            for button in self.menu_buttons:
                if button.contains(x, y):
                    button.action()
                    return
            return

        if self.game_over:
            self.restart()
            return
        if self.shop_open:
            if not self.running:
                return
            return

        self.aim_x = x
        self.aim_y = y
        self.update_gun_visual()
        self.shoot(x, y)

    def toggle_shop(self):
        self.shop_open = not self.shop_open
        self.keys.clear()
        self.shop_message = ""

        if self.shop_open:
            self.gun_turtle.hideturtle()
            self.shop_text.showturtle()
            self.render_shop()
        else:
            self.shop_text.hideturtle()
            self.gun_turtle.showturtle()
            self.update_gun_visual()

        self.screen.update()

    def render_shop(self):
        lines = [f"SHOP - Coins: {self.coins}", ""]

        for key, kind, item_id, name, price in SHOP_ITEMS:
            if kind == "gun":
                if item_id in self.owned_guns:
                    status = "EQUIPPED" if self.current_gun == item_id else "Press to equip"
                    lines.append(f"{key}. {name} - {status}")
                else:
                    lines.append(f"{key}. {name} - {price} coins")
            elif kind == "jetpack":
                status = "OWNED" if self.has_jetpack else f"{price} coins"
                lines.append(f"{key}. {name} - {status}")
            elif kind == "fuel":
                lines.append(
                    f"{key}. {name} - {price} coins "
                    f"(Fuel: {self.fuel}/{self.max_fuel})"
                )
            elif kind == "costume":
                if item_id in self.owned_costumes:
                    status = (
                        "EQUIPPED"
                        if self.current_costume == item_id
                        else "Press to equip"
                    )
                    lines.append(f"{key}. {name} - {status}")
                else:
                    lines.append(f"{key}. {name} - {price} coins")

        lines.append("")
        if self.shop_message:
            lines.append(self.shop_message)
        if self.running:
            lines.append("E - Close shop")
        else:
            lines.append("E - Back to menu")

        self.shop_text.clear()
        self.shop_text.write("\n".join(lines), font=SHOP_FONT, align="center")

    def buy_shop_item(self, key):
        for item_key, kind, item_id, name, price in SHOP_ITEMS:
            if item_key != key:
                continue

            self.shop_message = ""

            if kind == "gun":
                if item_id in self.owned_guns:
                    self.current_gun = item_id
                elif self.coins >= price:
                    self.coins -= price
                    self.owned_guns.add(item_id)
                    self.current_gun = item_id
                else:
                    self.shop_message = "Not enough coins"
                    self.render_shop()
                    return
                self.update_gun_visual()

            elif kind == "jetpack":
                if self.has_jetpack:
                    self.shop_message = "Jetpack already owned"
                elif self.coins >= price:
                    self.coins -= price
                    self.has_jetpack = True
                    self.fuel = self.max_fuel
                    self.create_jetpack_visual()
                else:
                    self.shop_message = "Not enough coins"

            elif kind == "fuel":
                if not self.has_jetpack:
                    self.shop_message = "Buy the jetpack first"
                elif self.coins >= price:
                    self.coins -= price
                    self.fuel = self.max_fuel
                else:
                    self.shop_message = "Not enough coins"

            elif kind == "costume":
                if item_id in self.owned_costumes:
                    self.current_costume = item_id
                    self.rebuild_player()
                elif self.coins >= price:
                    self.coins -= price
                    self.owned_costumes.add(item_id)
                    self.current_costume = item_id
                    self.rebuild_player()
                else:
                    self.shop_message = "Not enough coins"

            self.render_shop()
            self.update_status()
            return

    def rebuild_player(self):
        old_player = self.player
        x = old_player.x
        y = old_player.y
        on_ground = old_player.on_ground
        vertical_velocity = old_player.vertical_velocity
        surface = old_player.surface
        old_player.hide()

        self.player = self.make_player(x, y)
        self.player.on_ground = on_ground
        self.player.vertical_velocity = vertical_velocity
        self.player.surface = surface

        if self.has_jetpack:
            self.create_jetpack_visual()
        self.update_gun_visual()

    def create_jetpack_visual(self):
        if self.jetpack_visual is not None:
            self.jetpack_visual.hideturtle()
            self.jetpack_visual = None

        if not self.has_jetpack:
            return

        self.jetpack_visual = turtle.Turtle()
        self.jetpack_visual.shape("square")
        self.jetpack_visual.shapesize(10 / 20)
        self.jetpack_visual.color("#546e7a")
        self.jetpack_visual.penup()
        self.jetpack_visual.goto(self.player.x - 14, self.player.y + 18)
        self.jetpack_visual.showturtle()

    def update_gun_visual(self):
        if not self.started or self.game_over or self.shop_open:
            return

        stats = GUN_STATS[self.current_gun]
        start_x = self.player.x
        start_y = self.player.y + 24
        direction_x = self.aim_x - start_x
        direction_y = self.aim_y - start_y
        distance = (direction_x ** 2 + direction_y ** 2) ** 0.5

        if distance == 0:
            direction_x = 1
            direction_y = 0
            distance = 1

        end_x = start_x + direction_x / distance * stats["length"]
        end_y = start_y + direction_y / distance * stats["length"]

        self.gun_turtle.clear()
        self.gun_turtle.penup()
        self.gun_turtle.color(stats["color"])
        self.gun_turtle.width(6)
        self.gun_turtle.goto(start_x, start_y)
        self.gun_turtle.pendown()
        self.gun_turtle.goto(end_x, end_y)
        self.gun_turtle.penup()

    def shoot(self, x, y):
        if (
            self.shot_cooldown_ticks > 0
            or not self.started
            or self.game_over
            or self.shop_open
        ):
            return

        stats = GUN_STATS[self.current_gun]
        origin_y = self.player.y + 24
        base_angle = math.atan2(y - origin_y, x - self.player.x)

        if stats.get("grenade"):
            grenade = Grenade(
                self.player.x,
                origin_y,
                math.cos(base_angle) * stats["speed"],
                math.sin(base_angle) * stats["speed"] + 6,
                stats["damage"],
            )
            self.grenades.append(grenade)
            self.shot_cooldown_ticks = stats["cooldown"]
            self.screen.update()
            return

        for index in range(stats["pellets"]):
            if stats["pellets"] == 1:
                angle = base_angle
            else:
                offset = index - (stats["pellets"] - 1) / 2
                angle = base_angle + offset * stats["spread"]

            bullet = Bullet(
                self.player.x,
                origin_y,
                math.cos(angle),
                math.sin(angle),
                stats["speed"],
                stats["damage"],
            )
            self.bullets.append(bullet)

        self.shot_cooldown_ticks = stats["cooldown"]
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

        previous_y = self.player.y
        new_y = previous_y
        jump_held = any(key in self.keys for key in JUMP_KEYS)

        if self.has_jetpack and jump_held and self.fuel > 0:
            self.player.on_ground = False
            self.player.surface = None
            self.player.vertical_velocity = JETPACK_THRUST
            self.fuel = max(0, self.fuel - 1)
            new_y += self.player.vertical_velocity
            self.update_status()
        elif not self.player.on_ground:
            self.player.vertical_velocity -= GRAVITY
            new_y += self.player.vertical_velocity
        elif self.player.surface is not None and not self.player.surface.contains_x(new_x):
            self.player.on_ground = False
            self.player.surface = None
            self.player.vertical_velocity -= GRAVITY
            new_y += self.player.vertical_velocity

        if not self.player.on_ground and self.player.vertical_velocity <= 0:
            for surface in self.surfaces:
                if not surface.contains_x(new_x):
                    continue
                if previous_y >= surface.top and new_y <= surface.top:
                    new_y = surface.top
                    self.player.vertical_velocity = 0
                    self.player.on_ground = True
                    self.player.surface = surface
                    break

        self.player.move_to(new_x, new_y)

        if self.jetpack_visual is not None:
            self.jetpack_visual.goto(self.player.x - 14, self.player.y + 18)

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
            hit_platform = any(
                platform.contains_point(bullet.x, bullet.y)
                for platform in self.platforms
            )
            if outside or hit_platform:
                bullet.hide()
                continue

            hit_enemy = None
            for enemy in self.enemies:
                if enemy.alive and rectangles_overlap(bullet, enemy):
                    hit_enemy = enemy
                    break

            if hit_enemy is not None:
                bullet.hide()
                hit_enemy.health -= bullet.damage

                if hit_enemy.health <= 0:
                    hit_enemy.hide()
                    self.enemies.remove(hit_enemy)
                    self.score += 10
                    self.coins += COIN_REWARD

                self.update_status()
            else:
                remaining_bullets.append(bullet)

        self.bullets = remaining_bullets

    def move_grenades(self):
        for grenade in self.grenades[:]:
            grenade.move(self.surfaces)
            grenade.fuse -= 1

            outside = (
                abs(grenade.x) > SCREEN_WIDTH / 2 + 40
                or grenade.y > SCREEN_HEIGHT / 2 + 40
            )
            if grenade.fuse <= 0 or outside:
                grenade.hide()
                self.explode_grenade(grenade)
                self.grenades.remove(grenade)

    def explode_grenade(self, grenade):
        explosion = turtle.Turtle()
        explosion.shape("square")
        explosion.shapesize(GRENADE_RADIUS * 2 / 20)
        explosion.color("#ff9800")
        explosion.penup()
        explosion.goto(grenade.x, grenade.y)
        explosion.showturtle()
        self.screen.ontimer(explosion.hideturtle, 150)

        for enemy in self.enemies[:]:
            center_y = enemy.y + enemy.height / 2
            distance = (
                (enemy.x - grenade.x) ** 2 + (center_y - grenade.y) ** 2
            ) ** 0.5
            if distance <= GRENADE_RADIUS:
                enemy.health -= grenade.damage
                if enemy.health <= 0:
                    enemy.hide()
                    self.enemies.remove(enemy)
                    self.score += 10
                    self.coins += COIN_REWARD

        self.update_status()

    def update(self):
        if not self.running or not self.started:
            return

        if self.shop_open:
            self.screen.ontimer(self.update, UPDATE_MS)
            return

        self.tick += 1
        if self.shot_cooldown_ticks > 0:
            self.shot_cooldown_ticks -= 1

        self.move_player()
        self.update_gun_visual()

        stats = GUN_STATS[self.current_gun]
        if stats.get("automatic"):
            self.shoot(self.aim_x, self.aim_y)

        if self.tick % 25 == 0 and len(self.enemies) < MAX_ENEMIES:
            self.spawn_enemy()

        self.move_enemies()
        if not self.running:
            return

        self.move_bullets()
        self.move_grenades()
        self.screen.update()
        self.screen.ontimer(self.update, UPDATE_MS)

    def update_status(self):
        gun_name = GUN_STATS[self.current_gun]["name"]
        if self.has_jetpack:
            equipment = f"Gun: {gun_name}  Fuel: {self.fuel}/{self.max_fuel}"
        else:
            equipment = f"Gun: {gun_name}  Jetpack: locked"

        self.status_writer.clear()
        self.status_writer.write(
            f"Score: {self.score}  Coins: {self.coins}  Health: {self.health}\n"
            f"{equipment}",
            font=STATUS_FONT,
            align="left",
        )

    def game_over_screen(self):
        self.game_over = True
        self.running = False
        self.shop_open = False
        self.player.hide()
        self.gun_turtle.hideturtle()

        if self.jetpack_visual is not None:
            self.jetpack_visual.hideturtle()

        for enemy in self.enemies:
            enemy.hide()
        for bullet in self.bullets:
            bullet.hide()
        for grenade in self.grenades:
            grenade.hide()
        self.enemies = []
        self.bullets = []
        self.grenades = []
        self.shop_text.hideturtle()
        self.status_writer.hideturtle()
        self.instructions.hideturtle()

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
        self.shop_text.hideturtle()
        self.player.hide()

        if self.jetpack_visual is not None:
            self.jetpack_visual.hideturtle()
            self.jetpack_visual = None

        self.score = 0
        self.health = START_HEALTH
        self.game_over = False
        self.running = True
        self.shop_open = False
        self.tick = 0
        self.keys.clear()
        self.enemies = []
        self.bullets = []
        self.grenades = []
        self.shot_cooldown_ticks = 0
        self.fuel = self.max_fuel if self.has_jetpack else 0

        self.player = self.make_player(0, GROUND_Y)
        self.player.surface = self.ground
        if self.has_jetpack:
            self.create_jetpack_visual()

        self.aim_x = self.player.x + 100
        self.aim_y = self.player.y + 24
        self.gun_turtle.showturtle()
        self.status_writer.showturtle()
        self.instructions.showturtle()
        self.update_gun_visual()
        self.update_status()
        self.screen.update()
        self.screen.ontimer(self.update, UPDATE_MS)


if __name__ == "__main__":
    game = DanTheManGame()
