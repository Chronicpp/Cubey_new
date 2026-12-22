from py_compile import main
import pygame
from cubey_lib import * # watch out for circular imports
from cubey_globals import *

import os
import sys

def get_path(relative_path: str) -> str:
    base_path = getattr(sys, "_MEIPASS", os.path.abspath("."))
    return os.path.join(base_path, relative_path)


def set_pointer_lock(l):
    pygame.event.set_grab(l)
    pygame.mouse.set_visible(not l)

    global pointer_locked
    pointer_locked = l

# setup pygame window
pygame.init()
surface = pygame.display.set_mode((VIRTUAL_WIDTH, VIRTUAL_HEIGHT), pygame.RESIZABLE | pygame.SCALED)
pygame.display.set_caption("cubey")
clock = pygame.time.Clock()
crosshair_pos = pygame.Vector2(VIRTUAL_WIDTH // 2, VIRTUAL_HEIGHT // 2)  # set virtual pointer to center of screen
set_pointer_lock(True)  # lock mouse to window
crosshair_rect = pygame.Rect(0, 0, 3, 3)  # crosshair

# --Start--
# ENTER THE GAME
plr = Player(100, 100, 100, (0, 255, 0), 50, keybinds=move_keys)
enemy_one = Entity(VIRTUAL_WIDTH * 2 // 3, VIRTUAL_HEIGHT // 2, 89, (255, 0, 0), 80)
enemy_two = Entity(VIRTUAL_WIDTH * 2 // 3 + 80, VIRTUAL_HEIGHT // 3, 59, (255, 0, 255), 60)
enemy_three = Entity(VIRTUAL_WIDTH * 1 // 3, VIRTUAL_HEIGHT * 2 // 3, 119, (255, 255, 0), 100)
entities.append(enemy_one)
entities.append(enemy_two)
entities.append(enemy_three)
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
        
        elif event.type == pygame.MOUSEBUTTONDOWN:
            
            if pointer_locked:
                if event.button == pygame.BUTTON_LEFT: # shoot
                    dir = pygame.Vector2(crosshair_pos[0] - plr.rect.centerx, crosshair_pos[1] - plr.rect.centery)
                    
                    if dir.length(): # if the crosshair is exactly in the center of the player, no dir so don't fire
                        dir.normalize_ip() # normalize in place
                        
                        # if dir == None:
                        #     raise ValueError("Bullet direction vector is None after normalization.")
                        #     continue

                        bullet = Bullet(plr.rect.centerx, plr.rect.centery, (255, 255, 255), 3, 3)
                        bullets.append((bullet, dir, "plr"))
                        #bullet.upd_bullet(dir, FIXED_DT)  # move bullet immediately to avoid spawning inside player
            
            else:
                set_pointer_lock(True)  # lock mouse to window

        elif event.type == END_EFLASH_EVENT:
            for e in entities:
                if e.health <= 0:
                    continue  # Skip dead entities
                e.color = e.original_color  # Restore original color after flash
        
        elif event.type == pygame.QUIT:
            inGame = False

    # physics & continuous movement at 240Hz
    while accumulator >= FIXED_DT:
        
        input_dx, input_dy = plr.get_movement_input()
        dx, dy = update_physics(plr, input_dx, input_dy, FIXED_DT, VIRTUAL_WIDTH, VIRTUAL_HEIGHT)
        
        for b in bullets:
            #print("Called upd_bullet")
            b[0].upd_bullet(b[1], FIXED_DT)  # update bullet position
        
        update_crosshair(dx, dy) # update crosshair position based on player movement, so that it moves with the player
        
        accumulator -= FIXED_DT


    # render--first drawn, lower layer
    surface.fill((30, 30, 30))
    
    plr.draw(surface)

    # entities = [x for x in entities if not x.should_remove()]

    # for e in entities[:]:
    #     #print("Detected entity in loop")
    #     if e.health <= 0:
    #         #print("health less than or equal to zero condition returned True")
    #         entities.remove(e)

    for i in range(len(entities) - 1, -1, -1):
        if entities[i].health <= 0:
            del entities[i]
    
    bullets = [x for x in bullets if not x[0].should_remove()]
    
    for e in entities:
        e.draw(surface)
    
    for o in bullets:
        o[0].draw(surface)

    crosshair_rect.center = crosshair_pos
    pygame.draw.rect(surface, (255, 255, 255), crosshair_rect)
    
    pygame.display.flip()

pygame.quit()