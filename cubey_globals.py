import pygame

pygame.mixer.init()

VIRTUAL_WIDTH = 1920
VIRTUAL_HEIGHT = 1080
TICK_RATE = 240
FIXED_DT = 1.0 / TICK_RATE
accumulator = 0.0

crosshair_pos = pygame.Vector2()
pointer_locked = bool()

move_keys = (pygame.K_w, pygame.K_a, pygame.K_s, pygame.K_d)

entities = []
bullets = []

spawning_entities = bool()

RELOAD = pygame.event.custom_type()
shot_bullets = int

SPAWN_ENEMIES = pygame.event.custom_type()
END_EFLASH_EVENT = pygame.event.custom_type()
flash_color = (255, 255, 255)

current_weapon = str()
weapon_acc = int
mag_total = int()
bullet_speed = float()
weapon_damage = int()
reload_time = int()
allow_bullet = bool()

inGame = bool

ln_shoot_sfx = pygame.mixer.Sound("assets/lightning_shot.wav")
rain_shoot_sfx = pygame.mixer.Sound("assets/rain_shot.wav")


ln_reload_sfx = pygame.mixer.Sound("assets/ln_reload.wav")
rain_reload_sfx = pygame.mixer.Sound("assets/rain_reload.wav")
gun_cock_sfx = pygame.mixer.Sound("assets/gun_cock.wav") # make a new sound later