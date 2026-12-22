import pygame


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

PLAYER_ADVANCED = pygame.event.custom_type()
END_EFLASH_EVENT = pygame.event.custom_type()
flash_color = (255, 255, 255)

inGame = bool