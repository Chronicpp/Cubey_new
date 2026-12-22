from typing import override
import pygame
from cubey_globals import *

class Entity:
    
    def __init__(self, x, y, health, color, sizex, sizey=None):
        #self.x = float(x) # precise physics pos 
        #self.y = float(y)
        if sizey is None:
            sizey = sizex
        self.rect = pygame.FRect(x, y, sizex, sizey if sizey is not None else sizex) # player has a rect obj, so that pygame can handle collider, hitbox, draw, etc.
        self.health = health
        self.color = color
        self.original_color = color

    def draw(self, target_surface): #draw rect
        pygame.draw.rect(target_surface, self.color, self.rect)

    def should_remove(self):
        return self.health <= 0

    def on_hit_flash(self, fc=(255, 255, 255), t=200):
        self.color = fc
        pygame.time.set_timer(END_EFLASH_EVENT, t, loops=1)

class Player(Entity):
    
    def __init__(self, x, y, health, color, sizex, sizey=None, speed=200.0, keybinds=(pygame.K_w, pygame.K_a, pygame.K_s, pygame.K_d)):
        super().__init__(x, y, health, color, sizex, sizey)
        self.speed = speed  # virtual speed (pixels / sec)
        self.keybinds = keybinds

    def get_movement_input(self):
        # poll currently held keys
        keys = pygame.key.get_pressed()
        
        dx = 0.0
        dy = 0.0
        if keys[self.keybinds[1]]: # left
            dx -= 1.0
        if keys[self.keybinds[3]]: # right
            dx += 1.0
        if keys[self.keybinds[0]]: # up
            dy -= 1.0
        if keys[self.keybinds[2]]: # down
            dy += 1.0

        # Normalize diagonal movement to prevent root 2 strafing
        if dx != 0.0 and dy != 0.0:
            dx *= 0.7071
            dy *= 0.7071

        return dx, dy

    def get_mouse_input(self):
        # poll mouse buttons
        m = pygame.mouse.get_pressed()
        
        if m[pygame.BUTTON_LEFT]:
            pass
        
        return m  # returns a tuple of (left, middle, right) button states

    def draw(self, target_surface): #draw rect
        super().draw(target_surface)


class Bullet(Entity):
    
    def __init__(self, x, y, color, sizex, sizey=None, speed=600.0):
        super().__init__(x, y, 1, color, sizex, sizey)  # bullets have 1 health
        self.speed = speed  # virtual speed (pixels / sec)

    def upd_bullet(self, dir, dt):
        # move bullet in the specified direction
        self.rect.x += dir[0] * self.speed * dt
        self.rect.y += dir[1] * self.speed * dt

        idx = self.rect.collidelist([e.rect for e in entities if e != self])

        if idx != -1:
            print("Detected hit")
            entities[idx].on_hit_flash(flash_color, 100) # maybe change to idx.rect
            entities[idx].health -= 30
            #print(entities[idx].health)
            self.health = 0


        # for e in self.rect.collidelistall([e.rect for e in entities if e != self]): # hit entities
        #     entities[e].on_hit_flash(flash_color, 100)
        #     entities[e].health -= 30  
        #     print(entities[e].health)
        #     self.health = 0  

    
    def draw(self, target_surface): #draw rect
        super().draw(target_surface)

    @override
    def should_remove(self):
        # remove bullet if it goes off-screen
        return (self.rect.right < 0 or self.rect.left > VIRTUAL_WIDTH or
                self.rect.bottom < 0 or self.rect.top > VIRTUAL_HEIGHT or self.health <= 0)


def update_physics(entity, dx, dy, dt, w, h): # free-function to update the physics for entities
    old_x, old_y = entity.rect.x, entity.rect.y

    # move entity
    entity.rect.x += dx * entity.speed * dt
    entity.rect.y += dy * entity.speed * dt

    # clamp to screen bounds
    entity.rect.x = max(0, min(entity.rect.x, w - entity.rect.width))
    entity.rect.y = max(0, min(entity.rect.y, h - entity.rect.height))

    #entity.rect.x = round(entity.rect.x) # round the positions to avoid subpixel rendering issues
    #entity.rect.y = round(entity.rect.y)

    return entity.rect.x - old_x, entity.rect.y - old_y  # return the delta movement of the entity

# def kill_entity(entity):
#     del entity

def update_crosshair(dx, dy):
    crosshair_pos[0] += dx
    crosshair_pos[1] += dy

    #clamp to screen bounds
    crosshair_pos[0] = max(0, min(crosshair_pos[0], VIRTUAL_WIDTH))
    crosshair_pos[1] = max(0, min(crosshair_pos[1], VIRTUAL_HEIGHT))


def un_pause(target_surface, p):
    if p == True:  # pause the game
        pass
    else:  # unpause
        pass