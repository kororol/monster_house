# settings.py
import pygame

RESOLUTIONS = [(800, 600), (1024, 768), (1280, 720)]
RESOLUTION_INDEX = 0

MUSIC_VOLUME = 0.5
SFX_VOLUME = 0.7
MONEY = 0       # Заработанные монеты
MEDKITS = 0     # Количество аптечек

HEART_STYLES = ["red", "blue", "green", "purple", "gold"]
HEART_INDEX = 0
FOOD_INDEX = -1  # -1 значит, что по умолчанию выбраны сердца, а не еда

# Используется только для отображения в меню (чтобы было красиво)
FOOD_NAMES = ["Apples.png", "Bananas.png", "Beer.png", "Bell pepper.png", "Bowl of rice.png", 
    "Bread slice.png", "Bread.png", "Cabbage.png", "Candy canes.png", "Canned Fish.png", 
    "Cheese.png", "Cherry Pie.png", "Chicken.png", "Chili pepper.png", "Chips.png", 
    "Coffee mug.png", "Cupcake.png", "Donut.png", "Fried Egg.png", "Hamburger.png", 
    "Honey.png", "Hot dog.png", "Lollipop.png", "Meat.png", "Milk.png", 
    "Mushrooms.png", "Pizza.png", "Popcorn.png", "Salt.png", "Sandwich.png", 
    "Soda Can.png", "Taco.png", "Watermelon.png", "Wrapped Sweet.png", "=_=.png"] 

# Сложности
DIFFICULTIES = ["easy", "normal", "hard"]
DIFFICULTY_INDEX = 1  # по умолчанию normal

DIFFICULTY_SETTINGS = {
    "easy":   {"dodge_time": 8.0, "spawn_min": 0.5, "spawn_max": 0.9, "enemy_hp_mult": 1.0, "player_hp": 30, "dmg_mult": 1.0},
    "normal": {"dodge_time": 6.0, "spawn_min": 0.35, "spawn_max": 0.65, "enemy_hp_mult": 1.5, "player_hp": 20, "dmg_mult": 0.7}, # dmg 0.7 = игрок бьет слабее
    "hard":   {"dodge_time": 5.0, "spawn_min": 0.25, "spawn_max": 0.5, "enemy_hp_mult": 2.0, "player_hp": 15, "dmg_mult": 0.5}, # dmg 0.5 = игрок бьет еще слабее
}

WHITE = (255, 255, 255)
BLACK = (0, 0, 0)
RED = (255, 0, 0)
BLUE = (0, 100, 255)
GREEN = (0, 200, 0)
PURPLE = (180, 0, 255)
GRAY = (80, 80, 80)
DARK = (20, 20, 20)
YELLOW = (255, 220, 0)

HEART_COLORS = {
    "red": (255, 0, 0),
    "blue": (0, 120, 255),
    "green": (0, 220, 0),
    "purple": (180, 0, 255),
    "gold": (255, 215, 0),
}

def get_resolution():
    return RESOLUTIONS[RESOLUTION_INDEX]

def get_difficulty():
    return DIFFICULTY_SETTINGS[DIFFICULTIES[DIFFICULTY_INDEX]]
