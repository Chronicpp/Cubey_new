import pygame
from platformdirs import PlatformDirs


DIRS = PlatformDirs(appname="cubey", appauthor="chronic (Leo Xu)", ensure_exists=True)

DB_PATH = DIRS.user_data_path / "cubey_data.db"
CACHE_DIR = DIRS.user_cache_path
LOG_DIR = DIRS.user_log_path


pygame.mixer.init()
pygame.mixer.set_num_channels(16)

pygame.font.init()

VIRTUAL_WIDTH = 1920
VIRTUAL_HEIGHT = 1080
TICK_RATE = 240
FIXED_DT = 1.0 / TICK_RATE
accumulator = 0.0

crosshair_pos = pygame.Vector2()
pointer_locked = bool()

move_keys = set()
move_keys = {pygame.K_w, pygame.K_a, pygame.K_s, pygame.K_d}

entities = []
players = []
bullets = []
obstacles = []

popups = []

#spawning_entities = bool()

RELOAD = pygame.event.custom_type()
shot_bullets = int

SPAWN_ENEMIES = pygame.event.custom_type()
spawn_time = 2300

entity_damage = 15

entity_acc = 5

END_EFLASH_EVENT = pygame.event.custom_type()
flash_color = (255, 255, 255)

ENTITY_SHOOT = pygame.event.custom_type()

current_weapon = ""
weapon_acc = 1
mag_total = 1
bullet_speed = 1.0
weapon_damage = 1
reload_time = 1
allow_bullet = True
reloading = False
weapon_recoil = 1
weapon_recovery = 1

inGame = bool

hud_font = pygame.font.Font(None, 16)

reload_audio_channel = pygame.mixer.Channel(0)
pygame.mixer.set_reserved(1)

ln_shoot_sfx = pygame.mixer.Sound("assets/lightning_shot.wav")
rain_shoot_sfx = pygame.mixer.Sound("assets/rain_shot.wav")

gun_empty_sfx = pygame.mixer.Sound("assets/empty.wav")

ln_reload_sfx = pygame.mixer.Sound("assets/ln_reload.wav")
rain_reload_sfx = pygame.mixer.Sound("assets/rain_reload.wav")
gun_cock_sfx = pygame.mixer.Sound("assets/gun_cock.wav") # make a new sound later

difficulty = ""

show_aim_line = False
volume = 100
all_sfx = [ln_shoot_sfx, rain_shoot_sfx, ln_reload_sfx, rain_reload_sfx, gun_cock_sfx, gun_empty_sfx]

crosshair_length = 3
