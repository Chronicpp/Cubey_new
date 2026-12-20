from py_compile import main

import pygame
import os
import sys
from cubey_lib import * # debug: print the path of cubey_lib.py to ensure it's being imported correctly

def get_path(relative_path: str) -> str:
    base_path = getattr(sys, "_MEIPASS", os.path.abspath("."))
    return os.path.join(base_path, relative_path)

def update_crosshair(dx, dy):
    crosshair_pos[0] += dx
    crosshair_pos[1] += dy

    #clamp to screen bounds
    crosshair_pos[0] = max(0, min(crosshair_pos[0], VIRTUAL_WIDTH))
    crosshair_pos[1] = max(0, min(crosshair_pos[1], VIRTUAL_HEIGHT))


def set_pointer_lock(l):
    pygame.event.set_grab(l)
    pygame.mouse.set_visible(not l)

    global pointer_locked
    pointer_locked = l


# setup pygame window
pygame.init()
VIRTUAL_WIDTH = 1920
VIRTUAL_HEIGHT = 1080
surface = pygame.display.set_mode((VIRTUAL_WIDTH, VIRTUAL_HEIGHT), pygame.RESIZABLE | pygame.SCALED)
pygame.display.set_caption("cubey")
clock = pygame.time.Clock()
crosshair_pos = pygame.Vector2(VIRTUAL_WIDTH // 2, VIRTUAL_HEIGHT // 2)  # set virtual pointer to center of screen
set_pointer_lock(True)  # lock mouse to window
crosshair_rect = pygame.Rect(0, 0, 3, 3)  # crosshair

# handle physics
TICK_RATE = 240
FIXED_DT = 1.0 / TICK_RATE
accumulator = 0.0  # time accumulator, measures time since last tick


# --Start--
# ENTER THE GAME
plr_one = Player(100, 100, 100, (255, 0, 0), 50)
inGame = True

while inGame:
    frame_time = min(clock.tick() / 1000.0, 0.25)
    accumulator += frame_time

    # event loop is currently empty, but may be used for switching weapons, reloads, etc.
    for event in pygame.event.get():
        
        if event.type == pygame.KEYDOWN:
            if event.key == pygame.K_ESCAPE:
                set_pointer_lock(False)  # unlock mouse from window        
        
        elif event.type == pygame.MOUSEMOTION:
            # move virtual pointer based on OS pointer movement
            crosshair_pos[0] += event.rel[0]
            crosshair_pos[1] += event.rel[1]
        
        elif event.type == pygame.MOUSEBUTTONDOWN and pointer_locked == False:
            set_pointer_lock(True)  # lock mouse to window
        
        elif event.type == pygame.QUIT:
            inGame = False

    # physics & continuous movement at 240Hz
    while accumulator >= FIXED_DT:
        input_dx, input_dy = plr_one.get_input()
        dx, dy = update_physics(plr_one, input_dx, input_dy, FIXED_DT, VIRTUAL_WIDTH, VIRTUAL_HEIGHT)
        update_crosshair(dx, dy) # update crosshair position based on player movement, so that it moves with the player
        accumulator -= FIXED_DT

    # render--first drawn, lower layer
    surface.fill((30, 30, 30))
    plr_one.draw(surface)
    crosshair_rect.center = crosshair_pos
    pygame.draw.rect(surface, (255, 255, 255), crosshair_rect)
    pygame.display.flip()

pygame.quit()