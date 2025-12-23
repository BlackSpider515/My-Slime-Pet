import pygame
import sys
import math
import os
import json

# 1. Инициализация
pygame.init()
pygame.mixer.init()

WIDTH, HEIGHT = 500, 650
screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("My Slime Adventure")

# 2. Пути
BASE_PATH = os.path.dirname(__file__)
PICTURES_DIR = os.path.join(BASE_PATH, "Pictures")
SOUNDS_DIR = os.path.join(BASE_PATH, "Sounds")
MUSIC_DIR = os.path.join(BASE_PATH, "Music")
FOOD_DIR = os.path.join(PICTURES_DIR, "Food")
SLEEP_DIR = os.path.join(PICTURES_DIR, "SleepRoom")
BATH_DIR = os.path.join(PICTURES_DIR, "Bath")
SAVE_PATH = os.path.join(BASE_PATH, "save.json")

# --- НАСТРОЙКИ ЗВУКА ---
music_volume = 0.5
sound_volume = 0.5
current_playing_track = None


def play_bg_music(track_name, force=False):
    global current_playing_track
    if track_name is None:
        if current_playing_track is not None:
            pygame.mixer.music.fadeout(1000)
            current_playing_track = None
        return
    if current_playing_track == track_name and not force:
        pygame.mixer.music.set_volume(music_volume)
        return
    path = os.path.join(MUSIC_DIR, track_name)
    if os.path.exists(path):
        try:
            pygame.mixer.music.load(path)
            pygame.mixer.music.set_volume(music_volume)
            pygame.mixer.music.play(-1, fade_ms=1000)
            current_playing_track = track_name
        except:
            pass


def update_sounds_volume():
    for snd in [click_sound, open_sound, buy_sound, eat_sound, lamp_sound]:
        if snd: snd.set_volume(sound_volume)


def load_image(name, scale=None, folder=PICTURES_DIR):
    path = os.path.join(folder, name)
    try:
        img = pygame.image.load(path).convert_alpha()
        if scale: img = pygame.transform.scale(img, scale)
        return img
    except:
        surf = pygame.Surface(scale if scale else (50, 50))
        surf.fill((200, 200, 200))
        return surf


# 3. Ресурсы
bg_lobby = load_image("Background1.jpg", (WIDTH, HEIGHT))
bg_eat = load_image("EatZone.jpg", (WIDTH, HEIGHT))
bg_sleep = load_image("SleepZone.jpg", (WIDTH, HEIGHT))
bg_bath = load_image("BathBackground.jpg", (WIDTH, HEIGHT), folder=BATH_DIR)

icon_lobby = load_image("GameLobbyIcon.png", (60, 60))
icon_eat = load_image("EatZoneIcon.png", (60, 60))
icon_sleep = load_image("SleepZoneIcon.png", (60, 60))
icon_bath = load_image("BathIcon.png", (60, 60), folder=BATH_DIR)

icon_money = load_image("Money.png", (40, 40))
btn_settings = load_image("settings.png", (50, 50))
btn_shop = load_image("Shop.png", (70, 70), folder=FOOD_DIR)

food_imgs = {
    "food1": load_image("Food1.png", (60, 60), folder=FOOD_DIR),
    "food2": load_image("Food2.png", (60, 60), folder=FOOD_DIR),
    "food3": load_image("Food3.png", (60, 60), folder=FOOD_DIR)
}

lamp_on_img = load_image("LampON.png", (100, 150), folder=SLEEP_DIR)
lamp_off_img = load_image("LampOFF.png", (100, 150), folder=SLEEP_DIR)
sponge_img = load_image("Sponge.png", (80, 80), folder=BATH_DIR)
bubbles_img = load_image("Bubbles.png", (40, 40), folder=BATH_DIR)
slime_original = load_image("slime.png")

try:
    click_sound = pygame.mixer.Sound(os.path.join(SOUNDS_DIR, "Click.mp3"))
    open_sound = pygame.mixer.Sound(os.path.join(SOUNDS_DIR, "Open.mp3"))
    buy_sound = pygame.mixer.Sound(os.path.join(SOUNDS_DIR, "Buy.mp3"))
    eat_sound = pygame.mixer.Sound(os.path.join(SOUNDS_DIR, "Eat.mp3"))
    lamp_sound = pygame.mixer.Sound(os.path.join(SOUNDS_DIR, "Lamp.mp3"))
    update_sounds_volume()
except:
    click_sound = open_sound = buy_sound = eat_sound = lamp_sound = None

LANGS = {
    "RU": {"Голод": "Голод", "Счастье": "Счастье", "Энергия": "Энергия", "Чистота": "Чистота", "Save": "Сохранить",
           "Exit": "Выход", "Lang": "Язык: RU", "Over": "ИГРА ОКОНЧЕНА", "Restart": "ЗАНОВО", "MVol": "Музыка: ",
           "SVol": "Звуки: "},
    "EN": {"Голод": "Hunger", "Счастье": "Happiness", "Энергия": "Energy", "Чистота": "Hygiene", "Save": "Save",
           "Exit": "Exit", "Lang": "Lang: EN", "Over": "GAME OVER", "Restart": "RESTART", "MVol": "Music: ",
           "SVol": "Sounds: "}
}


def save_game(stats, balance, lang, m_vol, s_vol):
    with open(SAVE_PATH, "w") as f:
        json.dump({"stats": stats, "balance": balance, "lang": lang, "m_vol": m_vol, "s_vol": s_vol}, f)


def reset_game():
    return {"Голод": 80.0, "Счастье": 50.0, "Энергия": 100.0, "Чистота": 100.0}, 0


# Загрузка
if os.path.exists(SAVE_PATH):
    try:
        with open(SAVE_PATH, "r") as f:
            data = json.load(f)
            stats = data.get("stats", {"Голод": 80.0, "Счастье": 50.0, "Энергия": 100.0, "Чистота": 100.0})
            balance = data.get("balance", 0)
            current_lang = data.get("lang", "RU")
            music_volume = data.get("m_vol", 0.5)
            sound_volume = data.get("s_vol", 0.5)
    except:
        stats, balance = reset_game(); current_lang = "RU"
else:
    stats, balance = reset_game();
    current_lang, music_volume, sound_volume = "RU", 0.5, 0.5

current_zone = "LOBBY"
is_sleeping = shop_open = settings_open = game_over = False
shop_timer = 0
items_on_floor = []
dragging_item = None
dragging_sponge = False
SPONGE_DEFAULT_POS = (40, 220)
sponge_rect = sponge_img.get_rect(topleft=SPONGE_DEFAULT_POS)

FOOD_DATA = {"food1": {"price": 12, "fill": 15}, "food2": {"price": 15, "fill": 20}, "food3": {"price": 24, "fill": 30}}
font = pygame.font.SysFont("Arial", 22, bold=True)
money_font = pygame.font.SysFont("Arial", 26, bold=True)
big_font = pygame.font.SysFont("Arial", 40, bold=True)
clock = pygame.time.Clock()


def draw_ui():
    ui_overlay = pygame.Surface((340, 175), pygame.SRCALPHA)
    pygame.draw.rect(ui_overlay, (255, 255, 255, 180), (0, 0, 340, 175), border_radius=15)
    screen.blit(ui_overlay, (10, 10))
    for i, (key, value) in enumerate(stats.items()):
        name = LANGS[current_lang].get(key, key)
        screen.blit(font.render(f"{name}:", True, (50, 50, 50)), (25, 25 + i * 35))
        pygame.draw.rect(screen, (180, 180, 180), (145, 30 + i * 35, 180, 15), border_radius=7)
        color = (100, 210, 100) if value > 60 else (255, 200, 0) if value > 30 else (255, 100, 100)
        if value > 0: pygame.draw.rect(screen, color, (145, 30 + i * 35, int(value * 1.8), 15), border_radius=7)
    pygame.draw.rect(screen, (255, 255, 255, 180), (WIDTH - 140, 10, 130, 50), border_radius=25)
    screen.blit(icon_money, (WIDTH - 135, 15))
    screen.blit(money_font.render(str(int(balance)), True, (40, 40, 40)), (WIDTH - 85, 18))
    screen.blit(btn_settings, (WIDTH - 65, 70))


def draw_navigation():
    y_pos = 590
    nav_rects = [
        icon_lobby.get_rect(center=(WIDTH // 2 - 135, y_pos)),
        icon_eat.get_rect(center=(WIDTH // 2 - 45, y_pos)),
        icon_sleep.get_rect(center=(WIDTH // 2 + 45, y_pos)),
        icon_bath.get_rect(center=(WIDTH // 2 + 135, y_pos))
    ]
    zones = ["LOBBY", "EAT", "SLEEP", "BATH"]
    if current_zone in zones:
        pygame.draw.circle(screen, (255, 255, 255), nav_rects[zones.index(current_zone)].center, 40, 4)
    for i, img in enumerate([icon_lobby, icon_eat, icon_sleep, icon_bath]):
        screen.blit(img, nav_rects[i])
    return nav_rects


def main():
    global current_zone, balance, shop_open, dragging_item, dragging_sponge, is_sleeping, settings_open, current_lang, game_over, stats, music_volume, sound_volume, shop_timer
    timer = 0
    bounce_y, jump_vel, is_jumping = 0, 0, False

    while True:
        if not game_over:
            if current_zone == "LOBBY":
                play_bg_music("MainLobby.mp3")
            elif current_zone == "EAT":
                play_bg_music("EatRoom.mp3")
            elif current_zone == "BATH":
                play_bg_music("BathRoom.mp3")
            elif current_zone == "SLEEP":
                play_bg_music(None)

        if current_zone == "LOBBY":
            screen.blit(bg_lobby, (0, 0))
        elif current_zone == "EAT":
            screen.blit(bg_eat, (0, 0))
        elif current_zone == "SLEEP":
            screen.blit(bg_sleep, (0, 0))
        elif current_zone == "BATH":
            screen.blit(bg_bath, (0, 0))

        if not game_over:
            stats["Голод"] = max(0, stats["Голод"] - 0.0083)
            stats["Чистота"] = max(0, stats["Чистота"] - 0.005)
            timer += 0.05
            if stats["Голод"] <= 0 or stats["Энергия"] <= 0:
                game_over = True
                pygame.mixer.music.fadeout(500)

        nav_btns = draw_navigation()
        slime_center = (WIDTH // 2, 420 + bounce_y)

        if not game_over:
            if is_jumping:
                bounce_y += jump_vel;
                jump_vel += 1
                if bounce_y >= 0: bounce_y, is_jumping = 0, False
            else:
                bounce_y = math.sin(timer) * 7
            p = 1.0 + math.sin(timer) * 0.03
        else:
            bounce_y, p = 10, 1.2

        s_img = pygame.transform.smoothscale(slime_original, (int(250 * p), int(220 / p)))
        s_rect = s_img.get_rect(center=slime_center)
        screen.blit(s_img, s_rect)

        if stats["Чистота"] < 80:
            dirty_surf = s_img.copy()
            dirty_surf.fill((120, 90, 60, int((80 - stats["Чистота"]) * 1.8)), special_flags=pygame.BLEND_RGBA_MULT)
            screen.blit(dirty_surf, s_rect)

        if current_zone == "SLEEP":
            if is_sleeping and not game_over:
                screen.blit(lamp_off_img, (350, 150))
                stats["Энергия"] = min(100, stats["Энергия"] + 0.05)
                dark = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA);
                dark.fill((0, 0, 30, 160));
                screen.blit(dark, (0, 0))
            else:
                screen.blit(lamp_on_img, (350, 150))

        if current_zone == "EAT":
            screen.blit(btn_shop, (20, 210))
            for item in items_on_floor: screen.blit(food_imgs[item["type"]], item["rect"])

        if current_zone == "BATH":
            if dragging_sponge and sponge_rect.colliderect(s_rect):
                stats["Чистота"] = min(100, stats["Чистота"] + 0.25)
                screen.blit(bubbles_img, (sponge_rect.x + 5, sponge_rect.y + 10))
                screen.blit(bubbles_img, (sponge_rect.x + 35, sponge_rect.y + 25))
            screen.blit(sponge_img, sponge_rect)

        for event in pygame.event.get():
            if event.type == pygame.QUIT: pygame.quit(); sys.exit()

            if event.type == pygame.MOUSEBUTTONDOWN:
                m_pos = event.pos
                if game_over:
                    btn_r = pygame.Rect(WIDTH // 2 - 100, HEIGHT // 2 + 20, 200, 60)
                    if btn_r.collidepoint(m_pos):
                        stats, balance = reset_game();
                        game_over = False;
                        current_zone = "LOBBY";
                        play_bg_music("MainLobby.mp3", True)
                    continue

                if pygame.Rect(WIDTH - 65, 70, 50, 50).collidepoint(m_pos):
                    settings_open = not settings_open
                    if open_sound: open_sound.play()
                    continue

                if settings_open:
                    if pygame.Rect(150, 210, 200, 35).collidepoint(m_pos):
                        save_game(stats, balance, current_lang, music_volume, sound_volume)
                    elif pygame.Rect(150, 255, 200, 35).collidepoint(m_pos):
                        current_lang = "EN" if current_lang == "RU" else "RU"
                    elif pygame.Rect(150, 300, 200, 35).collidepoint(m_pos):
                        music_volume = 0.0 if music_volume >= 1.0 else music_volume + 0.5
                        pygame.mixer.music.set_volume(music_volume)
                    elif pygame.Rect(150, 345, 200, 35).collidepoint(m_pos):
                        sound_volume = 0.0 if sound_volume >= 1.0 else sound_volume + 0.5
                        update_sounds_volume();
                        if click_sound: click_sound.play()
                    elif pygame.Rect(150, 390, 200, 35).collidepoint(m_pos):
                        pygame.quit(); sys.exit()
                    if not pygame.Rect(100, 180, 300, 280).collidepoint(m_pos): settings_open = False
                    continue

                if shop_open: continue

                for i, rect in enumerate(nav_btns):
                    if rect.collidepoint(m_pos): current_zone = ["LOBBY", "EAT", "SLEEP", "BATH"][
                        i]; is_sleeping = False

                if current_zone == "BATH" and sponge_rect.collidepoint(m_pos):
                    dragging_sponge = True
                elif current_zone == "EAT":
                    if pygame.Rect(20, 210, 70, 70).collidepoint(m_pos):
                        shop_open = True
                        shop_timer = pygame.time.get_ticks()
                        if open_sound: open_sound.play()
                    for item in items_on_floor:
                        if item["rect"].collidepoint(m_pos): dragging_item = item; break
                elif current_zone == "SLEEP" and pygame.Rect(350, 150, 100, 150).collidepoint(m_pos):
                    is_sleeping = not is_sleeping;
                    if lamp_sound: lamp_sound.play()
                elif current_zone == "LOBBY" and s_rect.collidepoint(m_pos) and not is_jumping:
                    if stats["Энергия"] >= 4:
                        is_jumping, jump_vel = True, -15
                        balance += 1;
                        stats["Счастье"] = min(100, stats["Счастье"] + 2);
                        stats["Энергия"] -= 4;
                        if click_sound: click_sound.play()

            if event.type == pygame.MOUSEBUTTONUP:
                m_pos = event.pos
                if shop_open:
                    if pygame.time.get_ticks() - shop_timer > 200:
                        item_clicked = False
                        for i, key in enumerate(FOOD_DATA):
                            shop_item_rect = pygame.Rect(100 + i * 110, 250, 80, 80)
                            if shop_item_rect.collidepoint(m_pos):
                                if balance >= FOOD_DATA[key]["price"]:
                                    balance -= FOOD_DATA[key]["price"];
                                    if buy_sound: buy_sound.play()
                                    # КОРРЕКТИРОВКА: Появление еды ПОД кнопкой магазина (x=55, y=320)
                                    items_on_floor.append(
                                        {"type": key, "rect": food_imgs[key].get_rect(center=(55, 320))})
                                item_clicked = True
                        if not item_clicked or not pygame.Rect(50, 200, 400, 200).collidepoint(m_pos):
                            shop_open = False

                if dragging_sponge: dragging_sponge = False; sponge_rect.topleft = SPONGE_DEFAULT_POS
                if dragging_item:
                    if dragging_item["rect"].colliderect(s_rect):
                        stats["Голод"] = min(100, stats["Голод"] + FOOD_DATA[dragging_item["type"]]["fill"]);
                        items_on_floor.remove(dragging_item);
                        if eat_sound: eat_sound.play()
                    dragging_item = None

            if event.type == pygame.MOUSEMOTION:
                if dragging_sponge: sponge_rect.center = event.pos
                if dragging_item: dragging_item["rect"].center = event.pos

        if shop_open:
            overlay = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA);
            overlay.fill((0, 0, 0, 150));
            screen.blit(overlay, (0, 0))
            pygame.draw.rect(screen, (255, 255, 255), (50, 200, 400, 200), border_radius=20)
            for i, key in enumerate(FOOD_DATA):
                x_pos = 100 + i * 110
                screen.blit(food_imgs[key], (x_pos + 10, 250))
                screen.blit(font.render(f"${FOOD_DATA[key]['price']}", True, (50, 50, 50)), (x_pos + 20, 320))

        if settings_open:
            overlay = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA);
            overlay.fill((0, 0, 0, 180));
            screen.blit(overlay, (0, 0))
            pygame.draw.rect(screen, (240, 240, 240), (100, 180, 300, 280), border_radius=20)
            m_txt = LANGS[current_lang]["MVol"] + f"{int(music_volume * 100)}%"
            s_txt = LANGS[current_lang]["SVol"] + f"{int(sound_volume * 100)}%"
            items = [LANGS[current_lang]["Save"], LANGS[current_lang]["Lang"], m_txt, s_txt,
                     LANGS[current_lang]["Exit"]]
            for i, text in enumerate(items):
                r = pygame.Rect(150, 210 + i * 45, 200, 35)
                pygame.draw.rect(screen, (200, 200, 200), r, border_radius=10)
                t = font.render(text, True, (50, 50, 50))
                screen.blit(t, t.get_rect(center=r.center))

        if game_over:
            over_overlay = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA);
            over_overlay.fill((150, 0, 0, 180));
            screen.blit(over_overlay, (0, 0))
            msg = big_font.render(LANGS[current_lang]["Over"], True, (255, 255, 255))
            screen.blit(msg, msg.get_rect(center=(WIDTH // 2, HEIGHT // 2 - 50)))
            btn_r = pygame.Rect(WIDTH // 2 - 100, HEIGHT // 2 + 20, 200, 60);
            pygame.draw.rect(screen, (255, 255, 255), btn_r, border_radius=15)
            r_text = font.render(LANGS[current_lang]["Restart"], True, (150, 0, 0));
            screen.blit(r_text, r_text.get_rect(center=btn_r.center))

        draw_ui()
        pygame.display.flip()
        clock.tick(60)


if __name__ == "__main__":
    main()
