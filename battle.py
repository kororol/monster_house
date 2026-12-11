# battle.py
import pygame
import random
import math
import os
import settings as S
import i18n
from i18n import t
from enemies import get_random_enemy

def resource_path(relative_path):
    try:
        base_path = sys._MEIPASS
    except Exception:
        base_path = os.path.abspath(".")
    return os.path.join(base_path, relative_path)

ASSETS = resource_path("assets")

def load_image(path, size):
    if os.path.exists(path):
        try:
            img = pygame.image.load(path).convert_alpha()
            return pygame.transform.scale(img, size)
        except Exception:
            return None
    return None
def load_sound(path):
    if os.path.exists(path):
        try:
            return pygame.mixer.Sound(path)
        except Exception:
            return None
    return None

class Bullet:
    def __init__(self, x, y, vx, vy, radius=6, color=(255, 255, 255), sprite=None):
        self.x, self.y = x, y
        self.vx, self.vy = vx, vy
        self.radius = radius
        self.color = color
        self.sprite = sprite
        self.alive = True

    def update(self, dt):
        self.x += self.vx * dt
        self.y += self.vy * dt

    def draw(self, surf):
        if self.sprite:
            rect = self.sprite.get_rect(center=(int(self.x), int(self.y)))
            surf.blit(self.sprite, rect)
        else:
            pygame.draw.circle(surf, self.color, (int(self.x), int(self.y)), self.radius)

class Battle:
    def __init__(self, screen):
        self.screen = screen
        self.W, self.H = screen.get_size()
        diff = S.get_difficulty()
        
        self.player_hp = diff["player_hp"]
        self.max_hp = self.player_hp
        self.dodge_time = diff["dodge_time"]
        
        self.enemy_data = get_random_enemy()
        self.enemy_max_hp = int(self.enemy_data["hp"] * diff["enemy_hp_mult"])
        self.enemy_hp = self.enemy_max_hp
        self.enemy_sprite = self._load_enemy_sprite(self.enemy_data)
        
        self.spawn_min = diff["spawn_min"]
        self.spawn_max = diff["spawn_max"]
        
        self.mercy = 0
        self.mercy_ready = False
        self.state = "menu"
        self.result = None
        self.message = ""
        self.message_timer = 0
        
        self.arena = pygame.Rect(self.W // 2 - 200, self.H // 2 - 100, 400, 200)
        self.heart_size = 32
        self.heart_pos = [self.arena.centerx, self.arena.centery]
        self.heart_speed = 260
        self.heart_sprite = self._load_heart_sprite()
        
        self.bullets = []
        self.bullet_sprite = load_image(os.path.join(ASSETS, "bullets", "bullet.png"), (16, 16))
        self.hit_sound = load_sound(os.path.join(ASSETS, "sounds", "hit.ogg"))
        
        self.bullets_spawned = 0
        self.bullets_to_spawn = 40
        self.spawn_timer = 0.0
        self.can_spawn = False

        self.wait_timer = 0.0
        self.wait_duration = 1.5

        self.bar_pos = 0.0
        self.bar_dir = 1.0
        self.bar_speed = 1.6
        
        self.menu_options = ["fight", "act", "item", "mercy"]
        self.menu_index = 0
        self.dialogue_options = []
        self.dialogue_index = 0
        self.dialogue_mode = None
        
        self.font_small = pygame.font.SysFont("consolas", 18)
        self.font_med = pygame.font.SysFont("consolas", 24, bold=True)
        self.font_big = pygame.font.SysFont("consolas", 36, bold=True)
        
    def _load_enemy_sprite(self, data):
        enemies_dir = os.path.join(ASSETS, "enemies")
        
        # 👇 ОТЛАДКА: выводим в консоль, где игра ищет файлы
        print("--- ПОИСК ВРАГА ---")
        print("Ищем в папке:", enemies_dir)
        print("Существует ли папка?", os.path.exists(enemies_dir))
        
        if os.path.exists(enemies_dir):
            files = os.listdir(enemies_dir)
            print("Файлы в папке:", files)
            sprite_name = data["sprite"].lower()
            print("Ищем файл для:", sprite_name)
            
            target_file = None
            for f in files:
                name_without_ext = os.path.splitext(f)[0].lower()
                if name_without_ext == sprite_name:
                    target_file = f
                    break
            
            print("Найден файл:", target_file)
            if target_file:
                path = os.path.join(enemies_dir, target_file)
                return load_image(path, (128, 128))
        return None
        
    def _get_food_files(self):
        food_dir = os.path.join(ASSETS, "hero", "food")
        if not os.path.exists(food_dir):
            return []
        files = [f for f in os.listdir(food_dir) if f.lower().endswith('.png') and os.path.isfile(os.path.join(food_dir, f))]
        files.sort()
        return files

    def _load_heart_sprite(self):
        # Проверяем, выбрана ли еда
        if S.FOOD_INDEX >= 0:
            # Берем имя файла из жесткого списка настроек, а не из папки
            if S.FOOD_INDEX < len(S.FOOD_NAMES):
                filename = S.FOOD_NAMES[S.FOOD_INDEX]
                path = os.path.join(ASSETS, "hero", "food", filename)
                return load_image(path, (self.heart_size, self.heart_size))
            return None
        
        # Иначе грузим сердца
        style = S.HEART_STYLES[S.HEART_INDEX]
        if style == "gold":
            path = os.path.join(ASSETS, "hearts", "heart_gold.png")
            return load_image(path, (self.heart_size, self.heart_size))
        
        path = os.path.join(ASSETS, "hearts", f"heart_{style}.png")
        return load_image(path, (self.heart_size, self.heart_size))

    def start_dodge(self):
        # Вместо "dodge" включаем режим ожидания
        self.state = "wait"
        self.wait_timer = 0.0
        
        self.bullets.clear()
        self.bullets_spawned = 0
        self.spawn_timer = 0.0
        self.can_spawn = False
        
        # Игрок стоит ровно в центре
        self.heart_pos = [self.arena.centerx, self.arena.centery]
        
        enemy_name = self.enemy_data["name"][i18n.LANG]
        self.message = i18n.t("enemy_attack").format(enemy_name)
        self.message_timer = 1.5
        
    def start_dialogue(self, mode):
        self.dialogue_mode = mode
        if mode == "act":
            self.dialogue_options = ["check", "talk", "joke", "calm"]
        elif mode == "mercy":
            self.dialogue_options = ["spare", "flee"]
        self.dialogue_index = 0
        self.state = "dialogue"

    def do_dialogue_action(self, key):
        ed = self.enemy_data
        if key == "check":
            self.message = ed["check"][i18n.LANG]
        elif key == "talk":
            self.message = ed["talk"][i18n.LANG]
            self.mercy = min(100, self.mercy + 25)
        elif key == "joke":
            self.message = ed["joke"][i18n.LANG]
            self.mercy = min(100, self.mercy + 20)
        elif key == "calm":
            self.message = ed["calm"][i18n.LANG]
            self.mercy = min(100, self.mercy + 30)
        elif key == "spare":
            if self.mercy >= 100:
                self.result = "win"
                self.state = "result"
                return
            else:
                self.message = "..."
        elif key == "flee":
            self.result = "lose"
            self.state = "result"
            return
        elif key == "item":
            if S.MEDKITS > 0:
                S.MEDKITS -= 1
                self.player_hp = min(self.max_hp, self.player_hp + 10)
                self.message = i18n.t("healed")
                self.message_timer = 1.5
            else:
                self.message = i18n.t("no_medkits")
                self.message_timer = 1.5
            self.state = "menu"  # Возвращаемся в меню
            return
        if self.mercy >= 100:
            self.mercy_ready = True
            self.message = i18n.t("enemy_mercy_ready")
        self.message_timer = 2.0
        self.state = "menu"

    def spawn_bullet(self):
        patterns = self.enemy_data["patterns"]
        
        if S.DIFFICULTIES[S.DIFFICULTY_INDEX] == "hard":
            patterns = patterns + ["spiral", "laser"]
            
        pattern = random.choice(patterns)
        color = self.enemy_data["bullet_color"]
        margin = 30 
        
        # 1. Обычные пули (скорость 80-140 на всех сложностях)
        if pattern == "edges":
            side = random.choice(["top", "bottom", "left", "right"])
            speed = random.uniform(80, 140)  # <--- УМЕНЬШИЛИ
            if side == "top":
                x = random.randint(self.arena.left + margin, self.arena.right - margin)
                y = self.arena.top - 10
                vx, vy = 0, speed
            elif side == "bottom":
                x = random.randint(self.arena.left + margin, self.arena.right - margin)
                y = self.arena.bottom + 10
                vx, vy = 0, -speed
            elif side == "left":
                x = self.arena.left - 10
                y = random.randint(self.arena.top + margin, self.arena.bottom - margin)
                vx, vy = speed, 0
            else:
                x = self.arena.right + 10
                y = random.randint(self.arena.top + margin, self.arena.bottom - margin)
                vx, vy = -speed, 0
            self.bullets.append(Bullet(x, y, vx, vy, 6, color, self.bullet_sprite))
            self.bullets_spawned += 1
            
        # 2. Круг пуль
        elif pattern == "circle":
            cx = random.choice([self.arena.left, self.arena.right])
            cy = random.choice([self.arena.top, self.arena.bottom])
            n = 12 if S.DIFFICULTIES[S.DIFFICULTY_INDEX] == "hard" else 10
            speed = 70  # <--- УМЕНЬШИЛИ
            offset = random.uniform(0, math.pi * 2)
            for i in range(n):
                ang = offset + i * (math.pi * 2 / n)
                self.bullets.append(Bullet(cx, cy, math.cos(ang) * speed, math.sin(ang) * speed, 6, color, self.bullet_sprite))
            self.bullets_spawned += 1
            
        # 3. Спираль
        elif pattern == "spiral":
            cx = self.arena.centerx
            cy = self.arena.top - 20
            n = 8
            speed = 80  # <--- УМЕНЬШИЛИ
            offset = self.bullets_spawned * 0.5 
            for i in range(n):
                ang = offset + i * (math.pi * 2 / n)
                self.bullets.append(Bullet(cx, cy, math.cos(ang) * speed, abs(math.sin(ang)) * speed, 6, color, self.bullet_sprite))
            self.bullets_spawned += 1
            
        # 4. Лазер
        elif pattern == "laser":
            side = random.choice(["top", "left", "right"])
            speed = 120 # <--- УМЕНЬШИЛИ (было 200)
            if side == "top":
                y = self.arena.top - 10
                for x in range(self.arena.left, self.arena.right, 25):
                    self.bullets.append(Bullet(x, y, 0, speed, 6, color, self.bullet_sprite))
            elif side == "left":
                x = self.arena.left - 10
                for y in range(self.arena.top, self.arena.bottom, 25):
                    self.bullets.append(Bullet(x, y, speed, 0, 6, color, self.bullet_sprite))
            else:
                x = self.arena.right + 10
                for y in range(self.arena.top, self.arena.bottom, 25):
                    self.bullets.append(Bullet(x, y, -speed, 0, 6, color, self.bullet_sprite))
            self.bullets_spawned += 1

    def update(self, dt, keys):
        if self.message_timer > 0:
            self.message_timer -= dt

        if self.state == "attack_bar":
            self.bar_pos += self.bar_dir * self.bar_speed * dt
            if self.bar_pos > 1.0:
                self.bar_pos = 1.0; self.bar_dir = -1.0
            elif self.bar_pos < 0.0:
                self.bar_pos = 0.0; self.bar_dir = 1.0

        elif self.state == "wait":
            self.wait_timer += dt
            # Ждем 1.5 секунды, затем начинаем спавнить пули
            if self.wait_timer >= self.wait_duration:
                self.state = "dodge"
                self.can_spawn = True
                
        elif self.state == "dodge":
            # Если отпустили Enter (и мы только что перешли сюда)
            if not keys[pygame.K_RETURN]:
                self.can_spawn = True

            dx = dy = 0
            if keys[pygame.K_LEFT]: dx -= 1
            if keys[pygame.K_RIGHT]: dx += 1
            if keys[pygame.K_UP]: dy -= 1
            if keys[pygame.K_DOWN]: dy += 1
            if dx and dy:
                dx *= 0.7071; dy *= 0.7071
            self.heart_pos[0] += dx * self.heart_speed * dt
            self.heart_pos[1] += dy * self.heart_speed * dt
            self.heart_pos[0] = max(self.arena.left + 16, min(self.arena.right - 16, self.heart_pos[0]))
            self.heart_pos[1] = max(self.arena.top + 16, min(self.arena.bottom - 16, self.heart_pos[1]))

            if self.can_spawn and self.bullets_spawned < self.bullets_to_spawn:
                self.spawn_timer -= dt
                if self.spawn_timer <= 0:
                    self.spawn_bullet()
                    # На сложном уровне пули летят чаще
                    time_mult = 0.6 if S.DIFFICULTIES[S.DIFFICULTY_INDEX] == "hard" else 1.0
                    self.spawn_timer = random.uniform(self.spawn_min, self.spawn_max) * time_mult
            
            if self.bullets_spawned >= self.bullets_to_spawn and len(self.bullets) == 0:
                self.state = "menu"
                self.message = ""
                return

            for b in self.bullets:
                b.update(dt)
                dist = math.hypot(b.x - self.heart_pos[0], b.y - self.heart_pos[1])
                
                if dist < b.radius + (self.heart_size * 0.25):
                    self.player_hp -= 3
                    b.alive = False
                    if self.hit_sound:
                        # Устанавливаем громкость из настроек и играем
                        self.hit_sound.set_volume(S.SFX_VOLUME)
                        self.hit_sound.play()
                    
            self.bullets = [b for b in self.bullets if b.alive and self.arena.inflate(120, 120).collidepoint(b.x, b.y)]
            
            if self.player_hp <= 0:
                self.result = "lose"
                self.state = "result"
            if self.can_spawn and self.bullets_spawned < self.bullets_to_spawn:
                self.spawn_timer -= dt
                if self.spawn_timer <= 0:
                    self.spawn_bullet()
                    self.spawn_timer = random.uniform(self.spawn_min, self.spawn_max)
            
            if self.bullets_spawned >= self.bullets_to_spawn and len(self.bullets) == 0:
                self.state = "menu"
                self.message = ""
                return

            for b in self.bullets:
                b.update(dt)
                dist = math.hypot(b.x - self.heart_pos[0], b.y - self.heart_pos[1])
                
                if dist < b.radius + (self.heart_size * 0.25):
                    self.player_hp -= 3
                    b.alive = False
                    
            self.bullets = [b for b in self.bullets if b.alive and self.arena.inflate(120, 120).collidepoint(b.x, b.y)]
            
            if self.player_hp <= 0:
                self.result = "lose"
                self.state = "result"

    def handle_event(self, event):
        if self.state == "result":
            if event.type == pygame.KEYDOWN and event.key == pygame.K_RETURN:
                return "exit"
            return None

        if event.type == pygame.KEYDOWN:
            if self.state == "menu":
                if event.key == pygame.K_LEFT:
                    self.menu_index = (self.menu_index - 1) % len(self.menu_options)
                elif event.key == pygame.K_RIGHT:
                    self.menu_index = (self.menu_index + 1) % len(self.menu_options)
                elif event.key == pygame.K_RETURN:
                    opt = self.menu_options[self.menu_index]
                    if opt == "fight":
                        self.state = "attack_bar"
                        self.bar_pos = 0.0; self.bar_dir = 1.0
                    elif opt == "act":
                        self.start_dialogue("act")
                    elif opt == "mercy":
                        self.start_dialogue("mercy")
                    elif opt == "mercy":
                        self.start_dialogue("mercy")
                    elif opt == "item":
                        # Вызываем логику аптечки напрямую
                        self.do_dialogue_action("item")
            elif self.state == "attack_bar":
                if event.key == pygame.K_RETURN:
                    # Считаем точность от 0.0 до 1.0
                    accuracy = 1.0 - abs(self.bar_pos - 0.5) * 2
                    
                    # БАЗОВЫЙ УРОН: от 3 (промах) до 10 (идеально)
                    base_dmg = int(3 + accuracy * 7)
                    
                    # Применяем множитель сложности (из settings.py)
                    diff = S.get_difficulty()
                    dmg = int(base_dmg * diff["dmg_mult"])
                    
                    # Минимальный урон, чтобы не было 0
                    dmg = max(1, dmg)
                    
                    self.enemy_hp -= dmg
                    self.message = f"-{dmg} HP"
                    self.message_timer = 1.0
                    
                    if self.enemy_hp <= 0:
                        self.result = "win"
                        self.state = "result"
                        # Награда ТОЛЬКО за убийство
                        base_reward = 5
                        if S.DIFFICULTIES[S.DIFFICULTY_INDEX] == "normal": base_reward = 8
                        elif S.DIFFICULTIES[S.DIFFICULTY_INDEX] == "hard": base_reward = 12
                        S.MONEY += base_reward
                        self.message = f"{i18n.t('reward')} +{base_reward}"
                        self.message_timer = 3.0
                    else:
                        self.start_dodge()
            elif self.state == "dialogue":
                if event.key == pygame.K_LEFT:
                    self.dialogue_index = (self.dialogue_index - 1) % len(self.dialogue_options)
                elif event.key == pygame.K_RIGHT:
                    self.dialogue_index = (self.dialogue_index + 1) % len(self.dialogue_options)
                elif event.key == pygame.K_RETURN:
                    self.do_dialogue_action(self.dialogue_options[self.dialogue_index])
                elif event.key == pygame.K_ESCAPE:
                    self.state = "menu"
        return None

    def draw(self):
        self.screen.fill(S.BLACK)
        enemy_name = self.enemy_data["name"][i18n.LANG]
        self._draw_hp_bar(20, 20, 200, 20, self.enemy_hp, self.enemy_max_hp, S.GREEN, enemy_name)
        self._draw_hp_bar(self.W - 220, 20, 200, 20, self.player_hp, self.max_hp, S.YELLOW, "HP")

        if self.enemy_sprite:
            rect = self.enemy_sprite.get_rect(center=(self.W // 2, 140))
            self.screen.blit(self.enemy_sprite, rect)
        else:
            color = self.enemy_data["color"]
            r = pygame.Rect(self.W // 2 - 64, 76, 128, 128)
            pygame.draw.rect(self.screen, color, r, border_radius=20)
            pygame.draw.circle(self.screen, S.BLACK, (r.centerx - 20, r.centery - 15), 8)
            pygame.draw.circle(self.screen, S.BLACK, (r.centerx + 20, r.centery - 15), 8)

        if self.mercy > 0:
            pygame.draw.rect(self.screen, S.GRAY, (self.W // 2 - 100, 220, 200, 10))
            pygame.draw.rect(self.screen, S.PURPLE, (self.W // 2 - 100, 220, int(200 * self.mercy / 100), 10))

        if self.state == "menu": self._draw_menu()
        elif self.state == "attack_bar": self._draw_attack_bar()
        elif self.state == "wait": self._draw_dodge()  # <-- ДОБАВИТЬ ЭТО
        elif self.state == "dodge": self._draw_dodge()
        elif self.state == "dialogue": self._draw_dialogue()

        if self.message_timer > 0 and self.message:
            msg = self.font_med.render(self.message, True, S.WHITE)
            self.screen.blit(msg, (self.W // 2 - msg.get_width() // 2, self.H - 60))

    def _draw_hp_bar(self, x, y, w, h, hp, max_hp, color, label):
        pygame.draw.rect(self.screen, S.GRAY, (x, y, w, h))
        pygame.draw.rect(self.screen, color, (x, y, int(w * max(0, hp) / max_hp), h))
        pygame.draw.rect(self.screen, S.WHITE, (x, y, w, h), 2)
        lbl = self.font_small.render(f"{label}: {max(0, hp)}/{max_hp}", True, S.WHITE)
        self.screen.blit(lbl, (x, y - 20))

    def _draw_menu(self):
        y = self.H - 120
        total_w = 0; sizes = []
        for opt in self.menu_options:
            surf = self.font_med.render(t(opt), True, S.WHITE)
            sizes.append(surf); total_w += surf.get_width() + 30
        total_w -= 30
        x = self.W // 2 - total_w // 2
        for i, _ in enumerate(sizes):
            color = S.YELLOW if i == self.menu_index else S.WHITE
            surf = self.font_med.render(t(self.menu_options[i]), True, color)
            self.screen.blit(surf, (x, y))
            if i == self.menu_index:
                self._draw_heart(x - 24, y + 8)
            x += surf.get_width() + 30

    def _draw_attack_bar(self):
        bar_rect = pygame.Rect(self.W // 2 - 150, self.H // 2, 300, 30)
        pygame.draw.rect(self.screen, S.GRAY, bar_rect)
        pygame.draw.rect(self.screen, S.WHITE, bar_rect, 2)
        center_rect = pygame.Rect(bar_rect.centerx - 30, bar_rect.y, 60, bar_rect.h)
        pygame.draw.rect(self.screen, S.GREEN, center_rect)
        px = bar_rect.x + int(self.bar_pos * bar_rect.w)
        pygame.draw.rect(self.screen, S.RED, (px - 3, bar_rect.y - 5, 6, bar_rect.h + 10))
        hint = self.font_small.render("ENTER — ударить", True, S.WHITE)
        self.screen.blit(hint, (self.W // 2 - hint.get_width() // 2, bar_rect.y + 40))

    def _draw_dodge(self):
        pygame.draw.rect(self.screen, S.WHITE, self.arena, 2)
        self._draw_heart(int(self.heart_pos[0]) - self.heart_size // 2,
                         int(self.heart_pos[1]) - self.heart_size // 2)
        for b in self.bullets:
            b.draw(self.screen)
            
        bar_w = 100
        prog = min(1.0, self.bullets_spawned / self.bullets_to_spawn)
        pygame.draw.rect(self.screen, S.GRAY, (self.arena.centerx - bar_w//2, self.arena.top - 20, bar_w, 10))
        pygame.draw.rect(self.screen, S.WHITE, (self.arena.centerx - bar_w//2, self.arena.top - 20, int(bar_w * prog), 10))

    def _draw_dialogue(self):
        if self.message:
            msg = self.font_med.render(self.message, True, S.WHITE)
            self.screen.blit(msg, (self.W // 2 - msg.get_width() // 2, 240))
        y = self.H - 120
        x = self.W // 2 - 200
        for i, opt in enumerate(self.dialogue_options):
            color = S.YELLOW if i == self.dialogue_index else S.WHITE
            surf = self.font_med.render(t(opt), True, color)
            self.screen.blit(surf, (x, y))
            if i == self.dialogue_index:
                self._draw_heart(x - 24, y + 8)
            y += 30

    def _draw_result(self):
        text = t("you_won") if self.result == "win" else t("you_died")
        color = S.GREEN if self.result == "win" else S.RED
        surf = self.font_big.render(text, True, color)
        self.screen.blit(surf, (self.W // 2 - surf.get_width() // 2, self.H // 2 - 20))
        hint = self.font_small.render("ENTER — в меню", True, S.WHITE)
        self.screen.blit(hint, (self.W // 2 - hint.get_width() // 2, self.H // 2 + 40))

    def _draw_heart(self, x, y):
        # ВАЖНО: загружаем спрайт каждый кадр, чтобы он реагировал на смену в меню
        current_sprite = self._load_heart_sprite()
        
        if current_sprite:
            self.screen.blit(current_sprite, (x, y))
            return
        color = S.HEART_COLORS.get(S.HEART_STYLES[S.HEART_INDEX], (255, 0, 0))
        r = 6
        pygame.draw.circle(self.screen, color, (x + r, y + r), r)
        pygame.draw.circle(self.screen, color, (x + r * 3, y + r), r)
        pygame.draw.polygon(self.screen, color, [
            (x, y + r + 2), (x + r * 4, y + r + 2), (x + r * 2, y + r * 4)
        ])
