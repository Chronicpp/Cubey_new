import pygame
import cubey_globals as g
from random import randint#, random, uniform

class Entity:
    
    def __init__(self, x, y, health, color, sizex, sizey=None):
        #self.x = float(x) # precise physics pos 
        #self.y = float(y)
        # if sizey is None:
        #     sizey = sizex
        self.rect = pygame.FRect(x, y, sizex, sizey if sizey is not None else sizex) # player has a rect obj, so that pygame can handle collider, hitbox, draw, etc.
        self.health = health
        self.color = color
        self.original_color = color

    def draw(self, target_surface): #draw rect
        pygame.draw.rect(target_surface, self.color, self.rect)

    def on_hit_flash(self, fc=(255, 255, 255), t=200):
        self.color = fc
        pygame.time.set_timer(g.END_EFLASH_EVENT, t, loops=1)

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

        # print(dx)
        # print(dy)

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
        if self.health <= 0:
            return
        
        self.rect.x += dir[0] * self.speed * dt
        self.rect.y += dir[1] * self.speed * dt

        idx = self.rect.collidelist([e.rect for e in g.entities])

        if idx != -1:
            #print("Detected hit")
            g.entities[idx].on_hit_flash(g.flash_color, 100) # maybe change to idx.rect
            g.entities[idx].health -= g.weapon_damage
            self.health = 0

    
    def draw(self, target_surface): #draw rect
        super().draw(target_surface)

    
    def should_remove(self):
        # remove bullet if it goes off-screen
        return (self.rect.right < 0 or self.rect.left > g.VIRTUAL_WIDTH or
                self.rect.bottom < 0 or self.rect.top > g.VIRTUAL_HEIGHT or self.health <= 0)

# class Weapon:
#     def __init__(self, a, s, m):
#         self.accuracy = a
#         self.speed = s
#         self.mag_s = m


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
    g.crosshair_pos[0] += dx
    g.crosshair_pos[1] += dy

    #clamp to screen bounds
    g.crosshair_pos[0] = max(0, min(g.crosshair_pos[0], g.VIRTUAL_WIDTH))
    g.crosshair_pos[1] = max(0, min(g.crosshair_pos[1], g.VIRTUAL_HEIGHT))
    #print("update_crosshair called")

# def un_pause(target_surface, p):
#     if p == True:  # pause the game
#         pass
#     else:  # unpause
#         pass

def switch_weapon(type):    
    #print("switch weapon called")
    
    if type == "lightning":
        g.weapon_acc = 1
        g.bullet_speed = 1000.0
        g.mag_total = 1
        g.current_weapon = "lightning"
        g.weapon_damage = 100
        g.reload_time = 800

    elif type == "rain":
        g.weapon_acc = 5
        g.bullet_speed = 700.0
        g.mag_total = 8
        g.current_weapon = "rain"
        g.weapon_damage = 30
        g.reload_time = 1600

    # elif type == "wind":
    #     g.weapon_acc = 20
    #     g.bullet_speed = 500.0
    #     g.mag_total = 30
    #     g.current_weapon = "wind"
    #     g.weapon_damage = 12
    #     g.reload_time = 1850

def spawn_entity(type, avoids):

    posx = float(randint(30, g.VIRTUAL_WIDTH - 30)) 
    posy = float(randint(30, g.VIRTUAL_HEIGHT - 30)) 

    for a in avoids:
        
        if a.rect.centerx - posx < 30 and a.rect.centery - posy < 30:
            
            pygame.time.set_timer(g.SPAWN_ENEMIES, 1, loops=1)
            
            print("Detected invalid spawning position")
            print(a.rect.centerx, posx, a.rect.centery, posy)
            
            return 

    
    if type == 0:
        g.entities.append(Entity(posx, posy, 59, (255, 0, 255), 60))

    elif type == 1:
        g.entities.append(Entity(posx, posy, 89, (255, 0, 0), 80))

    elif type == 2:
        g.entities.append(Entity(posx, posy, 119, (255, 255, 0), 100))