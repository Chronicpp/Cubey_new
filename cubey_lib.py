import pygame
import cubey_globals as g
from random import randint, uniform#, random
from typing import override
import cubey_file_manager as fm


class Entity:

    # constructor
    def __init__(self, x: float, y: float, health, color, sizex: float, sizey=None):
        #self.x = float(x) # precise physics pos 
        #self.y = float(y)
        # if sizey is None:
        #     sizey = sizex
        #print(f"sizey is:", sizey)
        self.rect = pygame.FRect(x, y, sizex, sizey if sizey is not None else sizex) # player has a rect obj, so that pygame can handle collider, hitbox, draw, etc.
        self.health = health
        self.color = color
        self.original_color = color

    def draw(self, target_surface): #draw rect
        pygame.draw.rect(target_surface, self.color, self.rect)

    def on_hit_flash(self, fc=(255, 255, 255), t=200):
        self.color = fc
        pygame.time.set_timer(g.END_EFLASH_EVENT, t, loops=1)

    def shoot(self, target):
        
        dir = pygame.Vector2(target.rect.centerx - self.rect.centerx, target.rect.centery - self.rect.centery) 

        if dir.length():
        
            spread_angle = uniform(-(g.entity_acc), g.entity_acc)

            dir.normalize_ip()

            bullet_dir = dir.rotate(spread_angle)

            bullet = Bullet(self.rect.centerx, self.rect.centery, (255, 255, 255), 3, g.players, 15, speed=600.0, )

            g.bullets.append((bullet, bullet_dir))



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

    @override
    def shoot():
        pass



class Bullet(Entity):
    
    def __init__(self, x, y, color, sizex, targets, dmg, sizey=None, speed=600.0):
        super().__init__(x, y, 1, color, sizex, sizey)  # bullets have 1 health
        self.speed = speed  # virtual speed (pixels / sec)
        self.targets = targets
        self.dmg = dmg


    def upd_bullet(self, dir, dt):
        # move bullet in the specified direction
        if self.rect.collidelist(g.roofs) != -1:
            self.health = 0
            return
        
        if self.health <= 0:
            return
        
        self.rect.x += dir[0] * self.speed * dt
        self.rect.y += dir[1] * self.speed * dt
        
        idx = self.rect.collidelist([e.rect for e in self.targets])

        if idx != -1:
            #print("Detected hit")
            self.targets[idx].on_hit_flash(g.flash_color, 100) 
            
            if type(self.targets[idx]) is not Player: # player hits entity
                self.targets[idx].health -= g.weapon_damage
            
            else: # entity hits player
                self.targets[idx].health -= g.entity_damage
            
            self.health = 0

    
    def draw(self, target_surface): #draw rect
        super().draw(target_surface)


    @override
    def shoot():
        pass

    @override
    def on_hit_flash():
        pass
    
    def should_remove(self) -> bool:
        # remove bullet if it goes off-screen
        return (self.rect.right < 0 or self.rect.left > g.VIRTUAL_WIDTH or
                self.rect.bottom < 0 or self.rect.top > g.VIRTUAL_HEIGHT or self.health <= 0)



class TextInputBox():
    
    # constructor
    def __init__(self, x: int, y: int, w: int, h: int, f: pygame.font.Font, default_font=pygame.font.SysFont(None, 52, italic=True)):
        self.rect = pygame.rect.Rect(x, y, w, h)
        self.font = f
        self.text = ""
        self.active = False
        self.default_font = default_font
        self.cursor_visible = True
        self.last_typed = 0
        self.BLINK_DELAY = 0
        self.BLINK_INTERVAL = 500

    #cursor blinking mechanic
    # I deactivated this because it was responsible for half of the program's CPU usage. Will try to optimize

    # def update(self):
        
    #     if not self.active:
    #         self.cursor_visible = False
    #         return

    #     now = pygame.time.get_ticks()
    #     time_since_typed = now - self.last_typed

    #     if time_since_typed < self.BLINK_DELAY:
    #         # Stay solid while typing and during the initial pause
    #         self.cursor_visible = True
        
    #     else:
    #         # Start blinking after the delay has passed
    #         blink_time = time_since_typed - self.BLINK_DELAY
    #         self.cursor_visible = (blink_time // self.BLINK_INTERVAL) % 2 == 0

    
    def handle_txt_event(self, event: pygame.event.Event):

        if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1: #only left clicking can select
            self.active = self.rect.collidepoint(event.pos)
            
            if self.active:
                pygame.key.start_text_input()
                pygame.key.set_text_input_rect(self.rect)
                self.last_typed = pygame.time.get_ticks()
                self.cursor_visible = True
                pygame.key.set_repeat(400, 40)
            else:
                pygame.key.stop_text_input()
                pygame.key.set_repeat()

        if not self.active:
            return None

        elif event.type == pygame.TEXTINPUT:
            self.text = (self.text + event.text)[:16]
            self.last_typed = pygame.time.get_ticks()

        elif event.type == pygame.KEYDOWN:

            if event.key == pygame.K_BACKSPACE:
                self.text = self.text[:-1]
                self.last_typed = pygame.time.get_ticks()
            
            elif event.key == pygame.K_RETURN:
                self.text = self.text.strip()
                self.active = False
                #self.text = ""  # clear input on submit | this line makes it so that it looks like you didnt put the username there imo but u can keep if u want
                pygame.key.set_repeat()
                pygame.key.stop_text_input() 
                return self.text


    def draw_text_box(self, surf, color, txt_color, padding, default="Enter name here"):

        pygame.draw.rect(surf, color, self.rect)

        if not self.active and not self.text:
            text_surf = self.default_font.render(default, True, (150,150,160))

        else:
            text_surf = self.font.render(self.text, True, txt_color)
        
        max_width = self.rect.width - padding * 2
        text_x = self.rect.x + padding
        text_y = self.rect.y + (self.rect.height - text_surf.get_height()) // 2

        if text_surf.get_width() > max_width:  # if the text exceeds the box size
            clip_rect = pygame.Rect(text_surf.get_width() - max_width, 0, max_width, text_surf.get_height())
            surf.blit(text_surf, (text_x, text_y), clip_rect)
            cursor_x = text_x + max_width + 2
        
        else:
            text_x = self.rect.centerx - text_surf.get_width() // 2
            surf.blit(text_surf, (text_x, text_y))
            cursor_x = text_x + text_surf.get_width() + 2
    
        # if self.active and self.cursor_visible:
        #     pygame.draw.line(surf, txt_color, (cursor_x, text_y), (cursor_x, text_y + text_surf.get_height()), 2)
        
        #cursor drawn yay



# class Weapon:
#     def __init__(self, a, s, m):W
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
        g.bullet_speed = 1200.0
        g.mag_total = 1
        g.current_weapon = "lightning"
        g.weapon_damage = 100
        g.reload_time = 750

    elif type == "rain":
        g.weapon_acc = 3
        g.bullet_speed = 800.0
        g.mag_total = 15
        g.current_weapon = "rain"
        g.weapon_damage = 38
        g.reload_time = 1600

    # elif type == "wind":
    #     g.weapon_acc = 20
    #     g.bullet_speed = 500.0
    #     g.mag_total = 30
    #     g.current_weapon = "wind"
    #     g.weapon_damage = 12
    #     g.reload_time = 1850


def spawn_entity(e_type, avoids):

    posx = float(randint(50, g.VIRTUAL_WIDTH - 50)) 
    posy = float(randint(50, g.VIRTUAL_HEIGHT - 50)) 

    spawn_rect = pygame.Rect(posx, posy, 1, 1).inflate(300, 300) # buffer

    if spawn_rect.collidelist([a.rect for a in avoids]) != -1:
        pygame.time.set_timer(g.SPAWN_ENEMIES, 10, loops=1)
        #print("Detected invalid spawning position")
        return

    pygame.time.set_timer(g.SPAWN_ENEMIES, g.spawn_time, loops=1)
    
    if e_type == 0:
        g.entities.append(Entity(posx, posy, 59, (255, 0, 255), 60))

    elif e_type == 1:
        g.entities.append(Entity(posx, posy, 89, (255, 0, 0), 80))

    elif e_type == 2:
        g.entities.append(Entity(posx, posy, 119, (255, 255, 0), 100))
        
    

def draw_aim_line(surface, plr):
    """Draw a line from the player's center to the crosshair, indicating the aiming.
    Change the color of the line if the magazine is empty."""
    if g.shot_bullets >= g.mag_total:  # mag is empty, need to reload
        color = (255, 20, 20) # red
    else:
        color = (110, 110, 110)

    pygame.draw.line(surface, color, plr.rect.center, g.crosshair_pos, width=2)


def draw_ammo_hud(surface, is_r, font):
    
    if not is_r:
        
        if g.mag_total > g.shot_bullets:
            text_str = f"AMMO: {g.mag_total - g.shot_bullets} / {g.mag_total}"
            color = (255, 255, 255) 
        
        else:
            text_str = f"AMMO: 0 / {g.mag_total}"
            color = (255, 0, 0)
    
    else:
        text_str = "RELOADING..."
        color = (255, 200, 0)  

    text_surface = font.render(text_str, True, color)

    text_rect = text_surface.get_rect(bottomleft=(20, g.VIRTUAL_HEIGHT - 20))
    
    bg_rect = text_rect.inflate(24, 15)
    bg_surface = pygame.Surface(bg_rect.size, pygame.SRCALPHA)
    bg_surface.fill((0, 0, 0, 150))  
    
    surface.blit(bg_surface, bg_rect)
    surface.blit(text_surface, text_rect)


def draw_health_hud(surface, font, plr):

    health = plr.health

    text_str = f"HP: {health} / 100"

    if health > 70:
        color = (0, 255, 0)

    elif health > 35:
        color = (255, 200, 0)

    else:
        color = (255, 0, 0)

    text_surface = font.render(text_str, True, color)

    text_rect = text_surface.get_rect(bottomright=(g.VIRTUAL_WIDTH - 20, g.VIRTUAL_HEIGHT - 20))
    
    bg_rect = text_rect.inflate(24, 15)
    bg_surface = pygame.Surface(bg_rect.size, pygame.SRCALPHA)
    bg_surface.fill((0, 0, 0, 150))  
    
    surface.blit(bg_surface, bg_rect)
    surface.blit(text_surface, text_rect)


def switch_difficulty(surface, font, difficulty, button):

    if difficulty == "easy":
        
        g.spawn_time = 4200
        g.entity_damage = 8
        g.difficulty = "easy"
        g.entity_acc = 7

    elif difficulty == "medium":
        
        g.spawn_time = 2300
        g.entity_damage = 15
        g.difficulty = "medium"
        g.entity_acc = 5

    else:
        
        g.spawn_time = 1350
        g.entity_damage = 20
        g.difficulty = "hard"
        g.entity_acc = 3
