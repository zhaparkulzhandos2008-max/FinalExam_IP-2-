"""
main.py – entry point for the Pygame adventure game.
Handles game states: menu, slideshow, credits, game, battle, game_over.
"""

import pygame
import sys
import random

from game.player import Player
from game.enemy import Enemy
from utils.settings import WIDTH, HEIGHT, FPS, GROUND_Y
from utils.helpers import save_score, get_high_score

pygame.init()
pygame.mixer.init()

screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Start Menu")
clock = pygame.time.Clock()

font         = pygame.font.Font("IBMCP4378x8-Regular.otf", 30)
font_slide   = pygame.font.SysFont("Arial", 28)
font_credits = pygame.font.SysFont("Arial", 40)

COLOR_TEXT_NORMAL = (255, 255, 255)
COLOR_TEXT_CHANGE = (255, 215, 0)

text_top    = font.render("Play",    True, COLOR_TEXT_NORMAL)
text_center = font.render("CREDITS", True, COLOR_TEXT_NORMAL)
text_bottom = font.render("Exit",    True, COLOR_TEXT_NORMAL)

TARGET_X      = 150
text_top_x    = 1400.0
text_center_x = 1400.0
text_bottom_x = 1400.0

text_top_GET    = text_top.get_rect(topleft=(int(text_top_x), 300))
text_center_GET = text_center.get_rect(topleft=(int(text_center_x), 400))
text_bottom_GET = text_bottom.get_rect(topleft=(int(text_bottom_x), 500))

slides = [
    {
        "image": pygame.transform.scale(pygame.image.load("PNGS/slides_png/slide1.png"), (1280, 720)),
        "lines": ["Давным-давно, в далёком прошлом", "мир населяли люди и могущественные существо"]
    },
    {
        "image": pygame.transform.scale(pygame.image.load("PNGS/slides_png/slide2.png"), (1280, 720)),
        "lines": ["Однажды между ними появился вражда", "После долгих битв ангелы одержали победу..."]
    },
    {
        "image": pygame.transform.scale(pygame.image.load("PNGS/slides_png/slide3.jpg"), (1280, 720)),
        "lines": ["Интересно...", "где молоко и печенье ? :P"]
    },
]
current_slide = 0

# MAPS
MAP_WIDTH  = 4000
CAVE_WIDTH = 3000

startMenu_map = pygame.transform.scale(pygame.image.load("PNGS/Maps_png/BackGround.jpeg"), (1280, 720))
world_map     = pygame.transform.scale(pygame.image.load("PNGS/Maps_png/MapOut.png"),     (MAP_WIDTH, 800))
cave_map      = pygame.transform.scale(pygame.image.load("PNGS/Maps_png/Cave.png"),         (CAVE_WIDTH, 900))

sheet_fly   = pygame.image.load("PNGS/Player_png/MoveFly.png").convert_alpha()
sheet_stay  = pygame.image.load("PNGS/Player_png/StayPos.png").convert_alpha()
sheet_enemy = pygame.image.load("PNGS/Enemy_png/Enemy-idle.png").convert_alpha()


def get_frames(sheet, cols, rows, fw, fh):
    """Slice a sprite sheet into a list of scaled frames."""
    frames = []
    for row in range(rows):
        for col in range(cols):
            frame = sheet.subsurface((col * fw, row * fh, fw, fh))
            frame = pygame.transform.scale(frame, (100, 100))
            frames.append(frame)
    return frames


fly_frames   = get_frames(sheet_fly,   5, 1, 256, 220)
stay_frames  = get_frames(sheet_stay,  5, 1, 256, 233)
enemy_frames = get_frames(sheet_enemy, 5, 5, 256, 256)

pygame.mixer.music.load("SOUNDS/INTRO_NEW.mp3")

player = Player(fly_frames, stay_frames)
enemy  = Enemy(x=1500, y=GROUND_Y - 120, frames=enemy_frames)

camera_x     = 0
current_zone = "cave"

current_music = None


def play_music(track_name: str):
    """Load and loop a music track. No-op if the track is already playing."""
    global current_music
    if current_music == track_name:
        return
    tracks = {
        "intro": "SOUNDS/INTRO_NEW.mp3",
        "cave":  "SOUNDS/CAVE_SOUND.mp3",
        "fight": "SOUNDS/Fight_Epic.mp3",
    }
    pygame.mixer.music.load(tracks[track_name])
    pygame.mixer.music.play(-1)
    current_music = track_name


score       = 0
score_timer = 0

# Buttons for game_over screen
btn_restart = pygame.Rect(440, 400, 180, 55)
btn_exit    = pygame.Rect(660, 400, 180, 55)

BATTLE_ENEMY_IMG = pygame.transform.scale(
    pygame.image.load("PNGS/Enemy_png/Fight_Enemy.png"), (600, 600)
)
ATTC1_ENEMY_IMGS = pygame.transform.scale(
    pygame.image.load("PNGS/Enemy_png/Att_1.png"), (600, 600)
)
ATTC2_ENEMY_IMGS = pygame.transform.scale(
    pygame.image.load("PNGS/Enemy_png/Att_2.png"), (600, 600)
)

images = [BATTLE_ENEMY_IMG, ATTC1_ENEMY_IMGS, ATTC2_ENEMY_IMGS]
current_img = 0

animaT_Timmer = 0
animaT_Speed  = 30
enemy_anim_phase = 0

ENEMY_PHRASES_INTRO = [
    "КРД (Клинок Рассикающий... Димонов?)",
    "Я п0явильсЯ",
    "Если нажать Die то можно быстро убить, :< не честно",
    "UNDERTALE что это ? ",
]

btn_fight = pygame.Rect(200, 560, 220, 55)
btn_talk  = pygame.Rect(530, 560, 220, 55)
btn_flee  = pygame.Rect(860, 560, 220, 55)

battle_phase        = "intro"
battle_enemy_phrase = ""

state   = "menu"
running = True

fight_word     = ""
typed_text     = ""
fight_timer    = 0
fight_duration = 180

# Score tracking (loaded from file at start)
game_over_high_score = get_high_score()
score_saved = False 


def reset_game():
    """Reset all game state for a new run."""
    global player, enemy, camera_x, current_zone
    global score, score_timer, current_music, score_saved
    global game_over_high_score
    player        = Player(fly_frames, stay_frames)
    enemy         = Enemy(x=1500, y=GROUND_Y - 120, frames=enemy_frames)
    camera_x      = 0
    current_zone  = "cave"
    score         = 0
    score_timer   = 0
    current_music = None
    score_saved   = False
    game_over_high_score = get_high_score()
    pygame.mixer.music.stop()


while running:

    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False

        if event.type == pygame.KEYDOWN:

            if event.key == pygame.K_ESCAPE:
                running = False

            # ── Credits: go back to menu ──────────────────────────────────
            if state == "credits" and event.key == pygame.K_BACKSPACE:
                state = "menu"

            # ── Slideshow: advance slides ─────────────────────────────────
            if state == "slideshow":
                if event.key in (pygame.K_SPACE, pygame.K_RETURN):
                    current_slide += 1
                    if current_slide >= len(slides):
                        state = "game"

            # ── World: trigger battle ─────────────────────────────────────
            if event.key == pygame.K_z:
                if state == "game" and current_zone == "world":
                    if enemy.alive:
                        dist = abs(player.x - enemy.x)
                        if dist < 300:
                            battle_phase        = "intro"
                            battle_enemy_phrase = random.choice(ENEMY_PHRASES_INTRO)
                            state = "battle"

            # ── Battle typing ─────────────────────────────────────────────
            if state == "battle" and battle_phase == "fight_typing":
                if event.key == pygame.K_BACKSPACE:
                    typed_text = typed_text[:-1]
                elif event.unicode.isprintable():
                    typed_text += event.unicode

        if event.type == pygame.MOUSEBUTTONDOWN:
            if state == "menu":
                if text_top_GET.collidepoint(event.pos):
                    state = "slideshow"
                    current_slide = 0
                if text_center_GET.collidepoint(event.pos):
                    state = "credits"
                if text_bottom_GET.collidepoint(event.pos):
                    running = False

            if state == "battle" and battle_phase == "intro":
                battle_phase = "choose"

            if state == "battle" and battle_phase == "choose":
                if btn_talk.collidepoint(event.pos):
                    battle_enemy_phrase = "Бесполезно... (говорят если снова начат битву то появиться что то...)"
                    battle_phase = "intro"
                if btn_flee.collidepoint(event.pos):
                    state = "game_over"
                    pygame.mixer.music.stop()
                    current_music = None
                if btn_fight.collidepoint(event.pos):
                    words = ["cookies", "milk", "|"]
                    fight_word   = random.choice(words)
                    typed_text   = ""
                    fight_timer  = fight_duration
                    battle_phase = "fight_typing"

            if state == "game_over":
                if btn_restart.collidepoint(event.pos):
                    reset_game()
                    state = "game"
                if btn_exit.collidepoint(event.pos):
                    running = False

    # ── Logic ──────────────────────────────────────────────────────────────

    if state == "menu":
        play_music("intro")
        SLIDE_SPEED = 50
        if text_top_x > TARGET_X:
            text_top_x = max(TARGET_X, text_top_x - SLIDE_SPEED)
        if text_top_x <= TARGET_X + 60 and text_center_x > TARGET_X:
            text_center_x = max(TARGET_X, text_center_x - SLIDE_SPEED)
        if text_center_x <= TARGET_X + 60 and text_bottom_x > TARGET_X:
            text_bottom_x = max(TARGET_X, text_bottom_x - SLIDE_SPEED)

        text_top_GET.x    = int(text_top_x)
        text_center_GET.x = int(text_center_x)
        text_bottom_GET.x = int(text_bottom_x)

        mx, my = pygame.mouse.get_pos()
        text_top    = font.render("Play",    True, COLOR_TEXT_CHANGE if text_top_GET.collidepoint(mx, my)    else COLOR_TEXT_NORMAL)
        text_center = font.render("CREDITS", True, COLOR_TEXT_CHANGE if text_center_GET.collidepoint(mx, my) else COLOR_TEXT_NORMAL)
        text_bottom = font.render("Exit",    True, COLOR_TEXT_CHANGE if text_bottom_GET.collidepoint(mx, my) else COLOR_TEXT_NORMAL)

    if state == "game":
        keys = pygame.key.get_pressed()

        score_timer += 1
        if score_timer >= 60:
            score_timer = 0
            score += 1

        if current_zone == "cave":
            play_music("cave")
            player.move(keys, CAVE_WIDTH)
            camera_x = max(0, min(player.x - 640, CAVE_WIDTH - WIDTH))
            if player.x >= CAVE_WIDTH - player.width:
                current_zone = "world"
                player.x     = 100
                camera_x     = 0

        elif current_zone == "world":
            player.move(keys, MAP_WIDTH)
            camera_x = max(0, min(player.x - 640, MAP_WIDTH - WIDTH))

    if state == "battle":
        play_music("fight")
        if enemy_anim_phase != 0:
            animaT_Timmer += 1
            if animaT_Timmer >= animaT_Speed:
                animaT_Timmer = 0
                enemy_anim_phase = (enemy_anim_phase + 1) % 3

        if battle_phase == "fight_typing":
            fight_timer -= 1
            if typed_text.lower() == fight_word.lower():
                enemy.hp -= 10
                typed_text          = ""
                battle_enemy_phrase = "..."
                battle_phase        = "intro"
                if enemy.hp <= 0:
                    enemy.alive = False
                    state = "game"
                    play_music("cave")

            elif fight_timer <= 0:
                player.take_damage(20)
                enemy_anim_phase    = 1
                animaT_Timmer       = 0
                typed_text          = ""
                battle_enemy_phrase = "HA..."
                battle_phase        = "intro"
                if player.is_dead:
                    state = "game_over"
                    pygame.mixer.music.stop()
                    current_music = None

    # ── Save score once when entering game_over ────────────────────────────
    if state == "game_over" and not score_saved:
        updated = save_score(score)
        game_over_high_score = updated["high_score"]
        score_saved = True

    # ── Rendering ──────────────────────────────────────────────────────────
    screen.fill((0, 0, 0))

    if state == "menu":
        screen.blit(startMenu_map, (0, 0))
        overlay = pygame.Surface((1280, 720), pygame.SRCALPHA)
        overlay.fill((0, 0, 0, 120))
        screen.blit(overlay, (0, 0))
        screen.blit(text_top,    text_top_GET)
        screen.blit(text_center, text_center_GET)
        screen.blit(text_bottom, text_bottom_GET)

    elif state == "slideshow":
        slide = slides[current_slide]
        screen.blit(slide["image"], (0, 0))
        overlay = pygame.Surface((1280, 120), pygame.SRCALPHA)
        overlay.fill((0, 0, 0, 180))
        screen.blit(overlay, (0, 600))
        for i, line in enumerate(slide["lines"]):
            screen.blit(font_slide.render(line, True, (255, 255, 255)), (40, 610 + i * 32))
        screen.blit(font_slide.render("[Enter] - далее", True, (180, 180, 180)), (1050, 690))

    elif state == "credits":
        screen.fill((10, 10, 40))
        title = font_credits.render("CREDITS", True, (255, 215, 0))
        screen.blit(title, (640 - title.get_width() // 2, 100))
        credits_lines = [
            "Разработчик: [theHanDos :3 ]",
            "Музыка: [InterNET]",
            "Графика: [InterNET]",
            "Игрок: [Thank 4U]",
        ]
        for i, line in enumerate(credits_lines):
            surf = font_slide.render(line, True, (200, 200, 200))
            screen.blit(surf, (640 - surf.get_width() // 2, 220 + i * 50))
        hint = font_slide.render("[BACKSPACE] – назад", True, (150, 150, 150))
        screen.blit(hint, (640 - hint.get_width() // 2, 600))

    elif state == "game":
        if current_zone == "cave":
            screen.blit(cave_map, (-camera_x, 0))
        elif current_zone == "world":
            screen.blit(world_map, (-camera_x, 0))
            if enemy.alive:
                enemy.update()
                enemy.draw(screen, camera_x)
                dist = abs(player.x - enemy.x)
                if dist < 300:
                    hint_surf = font_slide.render("[Z] Взаимодействовать", True, (255, 255, 100))
                    hint_x = enemy.x - camera_x + enemy.width // 2 - hint_surf.get_width() // 2
                    screen.blit(hint_surf, (hint_x, enemy.y - 40))

        player.draw(screen, camera_x)
        screen.blit(font.render(f"Score: {score}", True, (255, 255, 0)), (20, 20))
        screen.blit(font.render(f"HP: {player.hp}", True, (220, 80, 80)), (20, 60))

    elif state == "battle":
        screen.fill((0, 0, 0))
        enemy_img_x = 640 - images[0].get_width() // 2
        screen.blit(images[enemy_anim_phase], (enemy_img_x, 60))

        hp_text = font.render(f"Enemy HP: {enemy.hp}", True, (220, 80, 80))
        screen.blit(hp_text, (640 - hp_text.get_width() // 2, 30))

        mx, my = pygame.mouse.get_pos()

        if battle_phase == "intro":
            pygame.draw.rect(screen, (40, 40, 40),    (80, 410, 1120, 120), border_radius=12)
            pygame.draw.rect(screen, (180, 180, 180), (80, 410, 1120, 120), 2, border_radius=12)
            screen.blit(font_slide.render(battle_enemy_phrase, True, (255, 255, 255)), (100, 445))
            screen.blit(font_slide.render("[Нажми куда угодно чтобы продолжить]", True, (150, 150, 150)), (100, 490))

        elif battle_phase == "choose":
            pygame.draw.rect(screen, (40, 40, 40),    (80, 410, 1120, 60), border_radius=12)
            pygame.draw.rect(screen, (180, 180, 180), (80, 410, 1120, 60), 2, border_radius=12)
            screen.blit(font_slide.render("Сможешь решить все без битвы?", True, (255, 215, 0)), (100, 425))

            for btn, label, col_hover, col_normal in [
                (btn_fight, "Fight", (200, 60, 60),   (140, 30, 30)),
                (btn_talk,  "Talk",  (60, 120, 200),  (30, 70, 140)),
                (btn_flee,  "Die",   (120, 120, 120), (70, 70, 70)),
            ]:
                color = col_hover if btn.collidepoint(mx, my) else col_normal
                pygame.draw.rect(screen, color, btn, border_radius=10)
                pygame.draw.rect(screen, (220, 220, 220), btn, 2, border_radius=10)
                t = font.render(label, True, (255, 255, 255))
                screen.blit(t, (btn.centerx - t.get_width() // 2,
                                btn.centery - t.get_height() // 2))

        elif battle_phase == "fight_typing":
            pygame.draw.rect(screen, (30, 30, 30), (180, 420, 920, 180))
            seconds_left = max(0, fight_timer // 60)
            timer_text   = font.render(f"TIME: {seconds_left}", True, (255, 80, 80))
            word_text    = font.render(fight_word,  True, (255, 255, 0))
            typed_render = font.render(typed_text, True, (255, 255, 255))
            screen.blit(timer_text,   (200, 440))
            screen.blit(word_text,    (200, 490))
            screen.blit(typed_render, (200, 540))

    elif state == "game_over":
        screen.fill((10, 10, 30))
        go_surf = font_credits.render("GAME OVER", True, (220, 50, 50))
        never_surf = font_credits.render("всё", True, (220, 50,50))
        sc_surf = font_credits.render(f"Score: {score}", True, (255, 215, 0))
        hs_surf = font_slide.render(f"Best: {game_over_high_score}", True, (100, 220, 255))
        screen.blit(never_surf, (640 - never_surf.get_width()//2,500))
        screen.blit(go_surf, (640 - go_surf.get_width() // 2, 200))
        screen.blit(sc_surf, (640 - sc_surf.get_width() // 2, 270))
        screen.blit(hs_surf, (640 - hs_surf.get_width() // 2, 330))

        mx, my = pygame.mouse.get_pos()
        restart_color = (80, 180, 80)  if btn_restart.collidepoint(mx, my) else (50, 130, 50)
        exit_color    = (180, 60, 60)  if btn_exit.collidepoint(mx, my)    else (130, 40, 40)
        pygame.draw.rect(screen, restart_color, btn_restart, border_radius=10)
        pygame.draw.rect(screen, exit_color,    btn_exit,    border_radius=10)
        r_text = font.render("Restart", True, (255, 255, 255))
        e_text = font.render("Exit",    True, (255, 255, 255))
        screen.blit(r_text, (btn_restart.centerx - r_text.get_width() // 2,
                              btn_restart.centery - r_text.get_height() // 2))
        screen.blit(e_text, (btn_exit.centerx - e_text.get_width() // 2,
                              btn_exit.centery - e_text.get_height() // 2))

    pygame.display.flip()
    clock.tick(FPS)

pygame.quit()
sys.exit()
