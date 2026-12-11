# main.py
import pygame
import sys
import os
import settings as S
import i18n
from battle import Battle

pygame.init()
pygame.mixer.init()

def resource_path(relative_path):
    try:
        base_path = sys._MEIPASS
    except Exception:
        base_path = os.path.abspath(".")
    return os.path.join(base_path, relative_path)

# 👇 Теперь ASSETS использует эту функцию
ASSETS = resource_path("assets")

class Game:
    def __init__(self):
        self.screen = pygame.display.set_mode(S.get_resolution())
        pygame.display.set_caption("Monster House")
        self.clock = pygame.time.Clock()
        self.running = True
        self.state = "main_menu"
        self.menu_index = 0
        self.lang_index = 0 if i18n.LANG == "ru" else 1
        self.opt_index = 0
        self.font_title = pygame.font.SysFont("consolas", 48, bold=True)
        self.font_menu = pygame.font.SysFont("consolas", 36, bold=True)
        self.font_small = pygame.font.SysFont("consolas", 22)
        self.battle = None
        self.opt_items = ["resolution", "music_vol", "sfx_vol", "char_icon", "difficulty", "buy_medkit", "back"]
        self.opt_index = 0
        self.dragging = None

    def play_music(self, track_name):
        # Если музыка уже играет, ничего не делаем
        if getattr(self, "current_music", None) == track_name:
            return
            
        self.current_music = track_name
        pygame.mixer.music.stop()
        
        if track_name == "none":
            return
            
        # Формируем путь к файлу через ASSETS
        path = os.path.join(ASSETS, "music", f"{track_name}.ogg")
        
        # Проверяем, существует ли файл (чтобы игра не вылетала)
        if os.path.exists(path):
            try:
                pygame.mixer.music.load(path)
                # Громкость берем из настроек (от 0.0 до 1.0)
                pygame.mixer.music.set_volume(S.MUSIC_VOLUME) 
                pygame.mixer.music.play(-1) # -1 значит "играть по кругу"
            except Exception as e:
                print(f"Ошибка загрузки музыки: {e}")

    def run(self):
        while self.running:
            dt = self.clock.tick(60) / 1000.0
            keys = pygame.key.get_pressed()
            if self.state == "battle":
                self.play_music("battle_music")
            else:
                self.play_music("menu_music")
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    self.running = False
                self.handle_event(event, keys)
            self.update(dt, keys)
            self.draw()
            pygame.display.flip()
        pygame.quit()
        sys.exit()

    def handle_event(self, event, keys):
        if self.state == "main_menu":
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_UP:
                    self.menu_index = (self.menu_index - 1) % 4
                elif event.key == pygame.K_DOWN:
                    self.menu_index = (self.menu_index + 1) % 4
                elif event.key == pygame.K_RETURN:
                    if self.menu_index == 0:
                        self.battle = Battle(self.screen)
                        self.state = "battle"
                    elif self.menu_index == 1:
                        self.state = "language"
                    elif self.menu_index == 2:
                        self.state = "options"
                    elif self.menu_index == 3:
                        self.running = False
        elif self.state == "language":
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_UP:
                    self.lang_index = (self.lang_index - 1) % 2
                elif event.key == pygame.K_DOWN:
                    self.lang_index = (self.lang_index + 1) % 2
                elif event.key == pygame.K_RETURN:
                    i18n.LANG = "ru" if self.lang_index == 0 else "en"
                    self.state = "main_menu"
                elif event.key == pygame.K_ESCAPE:
                    self.state = "main_menu"
        elif self.state == "options":
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_UP:
                    self.opt_index = (self.opt_index - 1) % len(self.opt_items)
                elif event.key == pygame.K_DOWN:
                    self.opt_index = (self.opt_index + 1) % len(self.opt_items)
                elif event.key in (pygame.K_LEFT, pygame.K_RIGHT):
                    self._change_option(event.key)
                elif event.key == pygame.K_RETURN:
                    # Если выбрано "Назад" — выходим в меню
                    if self.opt_items[self.opt_index] == "back":
                        self.state = "main_menu"
                    # Если выбрана покупка аптечки — вызываем логику покупки
                    elif self.opt_items[self.opt_index] == "buy_medkit":
                        self._change_option(pygame.K_RETURN)
            if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                mx, my = event.pos
                for i, item in enumerate(self.opt_items):
                    if item in ("music_vol", "sfx_vol"):
                        rect = self._slider_rect(i)
                        if rect.collidepoint(mx, my):
                            self.dragging = item
                            self._set_slider(item, mx, rect)
            if event.type == pygame.MOUSEBUTTONUP and event.button == 1:
                self.dragging = None
            if event.type == pygame.MOUSEMOTION and self.dragging:
                for i, item in enumerate(self.opt_items):
                    if item == self.dragging:
                        self._set_slider(item, event.pos[0], self._slider_rect(i))
        elif self.state == "battle":
            res = self.battle.handle_event(event)
            if res == "exit":
                self.state = "main_menu"
                self.battle = None

    def _slider_rect(self, index):
        y = 200 + index * 60
        return pygame.Rect(300, y, 300, 20)

    def _set_slider(self, item, mx, rect):
        v = (mx - rect.x) / rect.w
        v = max(0.0, min(1.0, v))
        if item == "music_vol":
            S.MUSIC_VOLUME = v
            pygame.mixer.music.set_volume(v)
        elif item == "sfx_vol":
            S.SFX_VOLUME = v

    def _change_option(self, key):
        item = self.opt_items[self.opt_index]
        step = 1 if key == pygame.K_RIGHT else -1
        
        if item == "resolution":
            S.RESOLUTION_INDEX = (S.RESOLUTION_INDEX + step) % len(S.RESOLUTIONS)
            self._recreate_screen()
        elif item == "music_vol":
            S.MUSIC_VOLUME = max(0.0, min(1.0, S.MUSIC_VOLUME + step * 0.1))
            pygame.mixer.music.set_volume(S.MUSIC_VOLUME)
        elif item == "sfx_vol":
            S.SFX_VOLUME = max(0.0, min(1.0, S.SFX_VOLUME + step * 0.1))
        
        elif item == "char_icon":
            # Считаем общее количество иконок (сердца + еда из списка FOOD_NAMES)
            total_items = len(S.HEART_STYLES) + len(S.FOOD_NAMES)
            
            # Вычисляем текущую позицию
            if S.FOOD_INDEX == -1:
                current = S.HEART_INDEX
            else:
                current = len(S.HEART_STYLES) + S.FOOD_INDEX
                
            # Двигаемся вперед или назад
            current = (current + step) % total_items
            
            # Применяем
            if current < len(S.HEART_STYLES):
                S.HEART_INDEX = current
                S.FOOD_INDEX = -1 # -1 значит, что выбрано сердце
            else:
                S.FOOD_INDEX = current - len(S.HEART_STYLES)

        elif item == "buy_medkit":
            if key == pygame.K_RETURN and S.MONEY >= 10:
                S.MONEY -= 10
                S.MEDKITS += 1
        
        elif item == "difficulty":
            S.DIFFICULTY_INDEX = (S.DIFFICULTY_INDEX + step) % len(S.DIFFICULTIES)
    
    def _recreate_screen(self):
        self.screen = pygame.display.set_mode(S.get_resolution())
        if self.battle:
            self.battle.screen = self.screen

    def update(self, dt, keys):
        if self.state == "battle" and self.battle:
            self.battle.update(dt, keys)

    def draw(self):
        if self.state == "main_menu": self._draw_main_menu()
        elif self.state == "language": self._draw_language()
        elif self.state == "options": self._draw_options()
        elif self.state == "battle" and self.battle: self.battle.draw()

    def _draw_heart_cursor(self, x, y):
        # Если выбрана еда — рисуем её (ИСПОЛЬЗУЕМ ASSETS)
        if S.FOOD_INDEX >= 0 and S.FOOD_INDEX < len(S.FOOD_NAMES):
            path = os.path.join(ASSETS, "hero", "food", S.FOOD_NAMES[S.FOOD_INDEX])
            if os.path.exists(path):
                try:
                    img = pygame.image.load(path).convert_alpha()
                    img = pygame.transform.scale(img, (24, 24))
                    self.screen.blit(img, (x - 5, y - 5))
                    return
                except Exception:
                    pass

        # Если еда не выбрана или произошла ошибка — рисуем сердечко
        style = S.HEART_STYLES[S.HEART_INDEX]
        color = S.HEART_COLORS.get(style, (255, 0, 0))
        r = 6
        pygame.draw.circle(self.screen, color, (x + r, y + r), r)
        pygame.draw.circle(self.screen, color, (x + r * 3, y + r), r)
        pygame.draw.polygon(self.screen, color, [
            (x, y + r + 2), (x + r * 4, y + r + 2), (x + r * 2, y + r * 4)
        ])
        
    def _draw_main_menu(self):
        self.screen.fill(S.BLACK)
        title = self.font_title.render("MONSTER HOUSE", True, S.WHITE)
        self.screen.blit(title, (self.screen.get_width() // 2 - title.get_width() // 2, 80))

        options = [i18n.t("play"), i18n.t("language"), i18n.t("options"), i18n.t("quit")]
        y = 220
        for i, opt in enumerate(options):
            if i == 0:
                surf = self.font_title.render(opt, True, S.YELLOW)
            else:
                surf = self.font_menu.render(opt, True, S.WHITE)
            x = self.screen.get_width() // 2 - surf.get_width() // 2
            self.screen.blit(surf, (x, y))
            if i == self.menu_index:
                self._draw_heart_cursor(x - 40, y + surf.get_height() // 2 - 10)
            y += surf.get_height() + 25

    def _draw_language(self):
        self.screen.fill(S.BLACK)
        title = self.font_menu.render(i18n.t("language"), True, S.WHITE)
        self.screen.blit(title, (self.screen.get_width() // 2 - title.get_width() // 2, 100))
        opts = [i18n.t("ru"), i18n.t("en")]
        y = 220
        for i, opt in enumerate(opts):
            color = S.YELLOW if i == self.lang_index else S.WHITE
            surf = self.font_menu.render(opt, True, color)
            x = self.screen.get_width() // 2 - surf.get_width() // 2
            self.screen.blit(surf, (x, y))
            if i == self.lang_index:
                self._draw_heart_cursor(x - 40, y + 10)
            y += 60
        hint = self.font_small.render("ENTER — OK / ESC — " + i18n.t("back"), True, S.GRAY)
        self.screen.blit(hint, (self.screen.get_width() // 2 - hint.get_width() // 2,
                                self.screen.get_height() - 60))

    def _draw_options(self):
        self.screen.fill(S.BLACK)
        title = self.font_menu.render(i18n.t("options"), True, S.WHITE)
        self.screen.blit(title, (self.screen.get_width() // 2 - title.get_width() // 2, 60))

        for i, item in enumerate(self.opt_items):
            y = 200 + i * 60
            color = S.YELLOW if i == self.opt_index else S.WHITE
            if item == "resolution":
                label = f"{i18n.t('resolution')}: {S.get_resolution()[0]}x{S.get_resolution()[1]}"
                surf = self.font_small.render(label, True, color)
                self.screen.blit(surf, (100, y))
            elif item in ("music_vol", "sfx_vol"):
                label = i18n.t("music_vol") if item == "music_vol" else i18n.t("sfx_vol")
                surf = self.font_small.render(label, True, color)
                self.screen.blit(surf, (100, y))
                rect = self._slider_rect(i)
                pygame.draw.rect(self.screen, S.GRAY, rect)
                v = S.MUSIC_VOLUME if item == "music_vol" else S.SFX_VOLUME
                pygame.draw.rect(self.screen, S.YELLOW, (rect.x, rect.y, int(rect.w * v), rect.h))
                pygame.draw.rect(self.screen, S.WHITE, rect, 2)
                val = self.font_small.render(f"{int(v*100)}%", True, S.WHITE)
                self.screen.blit(val, (rect.right + 15, y))

            elif item == "char_icon":
                # Убрали скобки и название файла, оставили только тип
                if S.FOOD_INDEX == -1:
                    label = f"{i18n.t('char_icon')}: {i18n.t('hearts')}"
                else:
                    label = f"{i18n.t('char_icon')}: {i18n.t('food')}"
                
                surf = self.font_small.render(label, True, color)
                self.screen.blit(surf, (100, y))
                
                # ИСПОЛЬЗУЕМ ASSETS для превью
                try:
                    if S.FOOD_INDEX == -1:
                        path = os.path.join(ASSETS, "hearts", f"heart_{S.HEART_STYLES[S.HEART_INDEX]}.png")
                    else:
                        path = os.path.join(ASSETS, "hero", "food", S.FOOD_NAMES[S.FOOD_INDEX])
                    if os.path.exists(path):
                        img = pygame.image.load(path).convert_alpha()
                        img = pygame.transform.scale(img, (32, 32))
                        self.screen.blit(img, (550, y - 5))
                except Exception:
                    pass
  
            elif item == "difficulty":
                label = f"{i18n.t('difficulty')}: {i18n.t(S.DIFFICULTIES[S.DIFFICULTY_INDEX])}"
                surf = self.font_small.render(label, True, color)
                self.screen.blit(surf, (100, y))
            elif item == "buy_medkit":
                label = f"{i18n.t('buy_medkit')} [{i18n.t('medkits')}: {S.MEDKITS}]"
                surf = self.font_small.render(label, True, color)
                self.screen.blit(surf, (100, y))
            elif item == "back":
                surf = self.font_small.render(i18n.t("back"), True, color)
                self.screen.blit(surf, (100, y))

            if i == self.opt_index:
                self._draw_heart_cursor(70, y + 5)

        hint = self.font_small.render("↑↓ — выбор, ←→ — изменить, ESC — назад", True, S.GRAY)
        self.screen.blit(hint, (self.screen.get_width() // 2 - hint.get_width() // 2,
                                self.screen.get_height() - 60))
        # Рисуем деньги в правом верхнем углу
        money_text = f"{i18n.t('money')}: {S.MONEY}"
        money_surf = self.font_small.render(money_text, True, S.YELLOW)
        self.screen.blit(money_surf, (self.screen.get_width() - money_surf.get_width() - 20, 20))

if __name__ == "__main__":
    Game().run()
