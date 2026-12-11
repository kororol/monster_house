# enemies.py
# Список врагов. Чтобы добавить нового — просто допиши словарь.
# "sprite" — имя файла в assets/enemies/ (без .png). Если файла нет — будет заглушка.

ENEMIES = [
    {
        "id": "crab",
        "name": {"ru": "краб", "en": "crab"},
        "sprite": "crab",
        "color": (255, 100, 100),    # Цвет заглушки (красноватый)
        "hp": 10,
        "atk": 3,
        "bullet_color": (0, 255, 0),
        "patterns": ["edges"],       
        "check": {"ru": "краб. АТК 3. Защита 10. Щёлкает клешнями.", "en": "crab. ATK 3. DEF 10. Snaps claws."},
        "talk":  {"ru": "краб пускает пузыри изо рта.", "en": "crab blows bubbles."},
        "joke":  {"ru": "краб пытается станцевать, но путается в ногах.", "en": "crab tries to dance, but trips."},
        "calm":  {"ru": "краб успокаивается и садится.", "en": "crab calms down and sits."},
    },
    {
        "id": "turtle",
        "name": {"ru": "черепаха", "en": "turtle"},
        "sprite": "turtle",
        "color": (0, 180, 0),        # Цвет заглушки (зелёный)
        "hp": 10,
        "atk": 4,
        "bullet_color": (200, 0, 200),
        "patterns": ["circle"],      
        "check": {"ru": "черепаха. АТК 4. Защита 20. Очень медленная.", "en": "turtle. ATK 4. DEF 20. Very slow."},
        "talk":  {"ru": "черепаха медленно моргает.", "en": "turtle blinks slowly."},
        "joke":  {"ru": "черепаха втягивает голову в панцирь.", "en": "turtle retracts its head."},
        "calm":  {"ru": "черепаха засыпает.", "en": "turtle falls asleep."},
    },
    {
        "id": "witch",
        "name": {"ru": "ведьма", "en": "witch"},
        "sprite": "witch",
        "color": (180, 0, 255),      # Цвет заглушки (фиолетовый)
        "hp": 7,
        "atk": 5,
        "bullet_color": (200, 200, 255),
        "patterns": ["edges", "circle"],  
        "check": {"ru": "ведьма. АТК 5. Защита 0. Варит зелья.", "en": "witch. ATK 5. DEF 0. Brews potions."},
        "talk":  {"ru": "ведьма хихикает и помешивает котёл.", "en": "witch giggles and stirs cauldron."},
        "joke":  {"ru": "ведьма случайно превращает свою метлу в тыкву.", "en": "witch accidentally turns broom into pumpkin."},
        "calm":  {"ru": "h улыбается и откладывает посох.", "en": "witch smiles and puts down her staff."},
    },
]

def get_random_enemy():
    import random
    return random.choice(ENEMIES)
