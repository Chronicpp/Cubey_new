from py_compile import main
import pygame
import cubey_lib as cl
import cubey_globals as g
import cubey_file_manager as fm
from random import uniform, randint#, random

import os
import sys

def get_path(relative_path: str) -> str:
    base_path = getattr(sys, "_MEIPASS", os.path.abspath("."))
    return os.path.join(base_path, relative_path)


def set_pointer_lock(l):
    pygame.event.set_grab(l)
    pygame.mouse.set_visible(not l)

    if l:
        g.crosshair_pos = pygame.Vector2(g.VIRTUAL_WIDTH // 2, g.VIRTUAL_HEIGHT // 2)

    g.pointer_locked = l

    # while l:
    #     pass


class Settings():
    
    def __init__(self, surface):
        
        self.surface = surface
        self.font = pygame.font.SysFont(None,40)
        self.clock = pygame.time.Clock()
        self.open = True
        x = g.VIRTUAL_WIDTH // 2 - 200
        
        # UI
        self.menu_button = pygame.Rect(x, 220, 400, 90)
        self.aim_button = pygame.Rect(x, 350, 400, 90)
        self.volume_button = pygame.Rect(x, 480, 400, 90)
        self.back_button = pygame.Rect(x, 750, 400, 90)
        self.crosshair_length_field = cl.TextInputBox(x, 610, 400, 90, self.font)


    def run(self):
        
        while self.open:
            self.handle_events()
            self.render()
            self.clock.tick(60)


    def handle_events(self):
        
        for event in pygame.event.get():

            event_type = event.type
            
            crosshair_length = self.crosshair_length_field.handle_txt_event(event)
            if crosshair_length and crosshair_length.isdigit() and int(crosshair_length) > 0:
                g.crosshair_length = int(crosshair_length)

            
            if event_type == pygame.QUIT:
                fm.save_settings(g.volume, g.show_aim_line, g.crosshair_length)
                pygame.quit()
                raise SystemExit


            elif event_type == g.SPAWN_ENEMIES:
                pygame.time.set_timer(g.SPAWN_ENEMIES, g.spawn_time, loops=1)


            elif event_type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE:
                fm.save_settings(g.volume, g.show_aim_line, g.crosshair_length)
                self.open = False


            elif event_type == pygame.MOUSEBUTTONDOWN and event.button == 1:

                #aim line
                if self.aim_button.collidepoint(event.pos):
                    g.show_aim_line = not g.show_aim_line

                # volume
                elif self.volume_button.collidepoint(event.pos):
                    g.volume = (g.volume + 25) % 125
                    for sfx in g.all_sfx:
                        sfx.set_volume(g.volume / 100)

                # go back/unpause
                elif self.back_button.collidepoint(event.pos):
                    # self.crosshair_length = int(self.crosshair_length_field.text) if self.crosshair_length_field.text.isdigit() else g.crosshair_length
                    # g.crosshair_length = self.crosshair_length
                    fm.save_settings(g.volume, g.show_aim_line, g.crosshair_length)
                    self.open = False

                # return to menu
                elif self.menu_button.collidepoint(event.pos):
                    # self.crosshair_length = int(self.crosshair_length_field.text) if self.crosshair_length_field.text.isdigit() else g.crosshair_length
                    # g.crosshair_length = self.crosshair_length
                    fm.save_settings(g.volume, g.show_aim_line, g.crosshair_length)
                    self.open = False
                    g.players.clear()
                    g.entities.clear()
                    g.bullets.clear()
                    g.inGame = False
                    #print("Returning to menu")


            elif event_type == g.RELOAD:
                g.shot_bullets = 0
                g.reloading = False

                if g.current_weapon != "lightning":
                    g.allow_bullet = True


    def draw_button(self, rect, text):
        pygame.draw.rect(self.surface, (70, 70, 80), rect)
        text_surf = self.font.render(text, True, (225, 225, 225))
        self.surface.blit(text_surf, text_surf.get_rect(center=rect.center))


    def render(self):
        self.surface.fill((5, 5, 8))
        
        self.draw_button(self.aim_button, f"Aim line: {'On' if g.show_aim_line else 'Off'}")
        self.draw_button(self.volume_button, f"Volume: {g.volume}%")
        self.draw_button(self.back_button, "Back")
        self.draw_button(self.menu_button, "Return to Menu")

        self.crosshair_length_field.draw_text_box(self.surface, (70, 70, 80), (255, 255, 255), 10, default=f"Crosshair length: {g.crosshair_length}")
        pygame.display.flip()


class Game():
    
    def __init__(self, surface, data, clock):

        self.surface = surface
        self.clock = clock
        g.crosshair_pos = pygame.Vector2(g.VIRTUAL_WIDTH // 2.0, g.VIRTUAL_HEIGHT // 2.0)  # set virtual pointer to center of screen
        set_pointer_lock(True)  # lock mouse to window
        #self.crosshair_rect = pygame.FRect(0, 0, 5, 5)  # crosshair
        self.crosshair_length = g.crosshair_length  # crosshair length
        self.data = data
        self.score = 0

        #player
        self.plr = cl.Player(100, 100, 100, (0, 255, 0), 50)
        g.players.append(self.plr)

        #obstacles
        # obstacle_init = pygame.rect.Rect(0, 0, 70, 70)
        # obstacle_init.centerx = (g.VIRTUAL_WIDTH // 2)
        # obstacle_init.centery = (g.VIRTUAL_HEIGHT // 2)
        # g.obstacles.append(obstacle_init)

        # enemy_one = cl.Entity(g.VIRTUAL_WIDTH * 2 // 3, g.VIRTUAL_HEIGHT // 2, 89, (255, 0, 0), 80)
        # enemy_two = cl.Entity(g.VIRTUAL_WIDTH * 2 // 3 + 80, g.VIRTUAL_HEIGHT // 3, 59, (255, 0, 255), 60)
        # enemy_three = cl.Entity(g.VIRTUAL_WIDTH * 1 // 3, g.VIRTUAL_HEIGHT * 2 // 3, 119, (255, 255, 0), 100)
        
        #entities
        cl.spawn_entity(randint(0,2), [self.plr] + g.entities)
        cl.draw_health_hud(surface, g.hud_font, self.plr)

        #g.spawning_entities = False
        g.shot_bullets = 0
        self.reloading = False
        g.allow_bullet = True
        pygame.time.set_timer(g.SPAWN_ENEMIES, 1000, loops=1)

        pygame.time.set_timer(g.ENTITY_SHOOT, 1300, loops=0)

        self.bloom = 0
        self.recoil = g.weapon_recoil
        self.recovery = g.weapon_recovery
        

    def run_loop(self):
        
        while g.inGame:
            
            frame_time = min(clock.tick() / 1000.0, 0.25)
            g.accumulator += frame_time
            
            self.bloom = max(0, self.bloom - self.recovery * frame_time)
            
            self.handle_events()
            self.physics()
            self.render()


    def handle_events(self):
        
        for event in pygame.event.get():

            event_type = event.type
            
            if event_type == pygame.KEYDOWN:
                
                if event.key == pygame.K_r and self.reloading == False and g.shot_bullets > 0:
                    pygame.time.set_timer(g.RELOAD, g.reload_time, loops=1)
                    g.allow_bullet = False
                    self.reloading = True
                    
                    if g.current_weapon == "lightning":
                        g.reload_audio_channel.play(g.ln_reload_sfx)
                    elif g.current_weapon == "rain":
                        g.reload_audio_channel.play(g.rain_reload_sfx)
                                
                elif event.key == pygame.K_ESCAPE:
                    #set_pointer_lock(False)  # unlock mouse from window   
                    self.pause()    

            
            elif event_type == pygame.MOUSEMOTION:

                g.crosshair_pos[0] += event.rel[0]
                g.crosshair_pos[1] += event.rel[1]

                # crosshair_pos[0] = max(0, min(crosshair_pos[0], VIRTUAL_WIDTH))
                # crosshair_pos[1] = max(0, min(crosshair_pos[1], VIRTUAL_HEIGHT))
            
            elif event_type == pygame.MOUSEBUTTONDOWN:
                
                if g.pointer_locked:      
                    
                    if event.button == pygame.BUTTON_LEFT:
                        
                        if g.allow_bullet:
                            
                            if g.shot_bullets < g.mag_total: # shoot
                                
                                g.shot_bullets += 1 
                                
                                dir = pygame.Vector2(g.crosshair_pos - self.plr.rect.center)
                                
                                if dir.length(): # if the crosshair is exactly in the center of the player, no dir so don't fire
                                    spread = g.weapon_acc + self.bloom * 0.8
                                    spread_angle = uniform(-spread, spread)
                                    self.bloom = min(self.bloom + self.recoil, 24)  # increase bloom, cap the penalty
                                    
                                    dir.normalize_ip() # normalize in place
                                    
                                    # if dir == None:
                                    #     raise ValueError("Bullet direction vector is None after normalization.")
                                    #     continue
                                    bullet_dir = dir.rotate(spread_angle)

                                    bullet = cl.Bullet(self.plr.rect.centerx, self.plr.rect.centery, (255, 255, 255), 3, g.entities, g.weapon_damage, speed=g.bullet_speed)
                                    g.bullets.append((bullet, bullet_dir))
                                    #bullet.upd_bullet(dir, FIXED_DT)  # move bullet immediately to avoid spawning inside player
                            
                                if g.current_weapon == "lightning":
                                    g.ln_shoot_sfx.play()
                                
                                elif g.current_weapon == "rain":
                                    g.rain_shoot_sfx.play()

                            if g.shot_bullets >= g.mag_total: # empty gun
                                g.allow_bullet = False

                        else:
                            g.gun_empty_sfx.play()

                    elif event.button == pygame.BUTTON_RIGHT and not g.allow_bullet and g.shot_bullets == 0 and g.current_weapon == "lightning":

                        g.allow_bullet = True
                        g.gun_cock_sfx.play()
                
                else:
                    set_pointer_lock(True)  # lock mouse to window
            
            elif event_type == g.ENTITY_SHOOT:
                for e in g.entities:
                    for p in g.players:
                        e.shoot(p)

            elif event_type == g.END_EFLASH_EVENT:
                for e in g.entities:
                    if e.health <= 0:
                        continue  # Skip dead entities
                    e.color = e.original_color  # Restore original color after flash
                
                for p in g.players:
                    p.color = p.original_color


            elif event_type == g.RELOAD:
                g.shot_bullets = 0
                self.reloading = False

                if g.current_weapon != "lightning":
                    g.allow_bullet = True

            elif event_type == g.SPAWN_ENEMIES:
                cl.spawn_entity(randint(0,2), [self.plr] + g.entities)
                #g.spawning_entities = False
                continue
                #print("PLAYER_ADVANCED event caught")
            
            elif event_type == pygame.QUIT:
                pygame.quit()
                raise SystemExit
        

    def render(self):
        # render--first drawn, lower layer
        self.surface.fill((30, 30, 30))

        if g.show_aim_line:
            cl.draw_aim_line(self.surface, self.plr)  # drawn first, so everything else stays on top of it
        
        self.plr.draw(self.surface)

        # entities = [x for x in entities if not x.should_remove()]

        # for e in entities[:]:
        #     #print("Detected entity in loop")
        #     if e.health <= 0:
        #         #print("health less than or equal to zero condition returned True")
        #         entities.remove(e)

        if g.entities:
            for i in range(len(g.entities) - 1, -1, -1):
                if g.entities[i].health <= 0:
                    del g.entities[i]
                    self.score += 1
                    fm.save_plr_data(self.data.get("username"), max(self.score, self.data.get("high_score", 0)), self.data.get("kills") + 1)
                    self.data = fm.load_plr_data()
                    #print(data)

        if self.plr.health <= 0:
            g.inGame = False
            #print(data)
            print("You died.")
            self.cleanup()
        
        # elif g.spawning_entities == False:
        #     pygame.time.set_timer(g.SPAWN_ENEMIES, 1000, loops=1)
        #     g.spawning_entities = True

        
        g.bullets = [x for x in g.bullets if not x[0].should_remove()]

        #entities, bullets, obstacles
        for e in g.entities:
            e.draw(self.surface)
        
        for o in g.bullets:
            o[0].draw(self.surface)

        for ob in g.obstacles:
            #ob.draw(self.surface)
            pygame.draw.rect(self.surface, (200, 200, 200), ob)

        #hud
        cl.draw_ammo_hud(self.surface, self.reloading, g.hud_font)
        cl.draw_health_hud(self.surface, g.hud_font, self.plr)

        #crosshair
        color = (100, 255, 100) if g.allow_bullet else (255, 20, 20)
        
        x, y = round(g.crosshair_pos.x), round(g.crosshair_pos.y)
        gap = 4 + round(self.bloom)
        bars = (
            pygame.Rect(x + gap, y, self.crosshair_length, 1),
            pygame.Rect(x - gap - self.crosshair_length + 1, y, self.crosshair_length, 1),
            pygame.Rect(x, y + gap, 1, self.crosshair_length),
            pygame.Rect(x, y - gap - self.crosshair_length + 1, 1, self.crosshair_length),
        )

        for bar in bars:
            pygame.draw.rect(self.surface, (0, 0, 0), bar.inflate(2, 2))
        for bar in bars:
            pygame.draw.rect(self.surface, color, bar)
        
        #print(crosshair_pos, crosshair_rect.x, crosshair_rect.y)
        
        pygame.display.flip()

    
    def physics(self):
        
        while g.accumulator >= g.FIXED_DT:
        
            input_dx, input_dy = self.plr.get_movement_input()

            #print(input_dx, input_dy)

            dx, dy = cl.update_physics(self.plr, input_dx, input_dy, g.FIXED_DT, g.VIRTUAL_WIDTH, g.VIRTUAL_HEIGHT)
            
            for b in g.bullets:
                #print("Called upd_bullet")
                b[0].upd_bullet(b[1], g.FIXED_DT)  # update bullet position

            #print(dx, dy)
            
            cl.update_crosshair(dx, dy) # update crosshair position based on player movement, so that it moves with the player

            #print(dx + dy)
            
            g.accumulator -= g.FIXED_DT


    def cleanup(self):
        g.players.clear()
        g.entities.clear()
        g.bullets.clear()
        set_pointer_lock(False)
        del self


    def pause(self):
        
        set_pointer_lock(False)
        # paused = True
        Settings(self.surface).run()
        self.crosshair_length = g.crosshair_length  # update crosshair length from settings
        
        if self.reloading != g.reloading:
            self.reloading = g.reloading
        #print("Returned from settings menu, reloading:", self.reloading)
            
        set_pointer_lock(True)
        # paused = False


class Menu():

    def __init__(self, surface, data):
        
        self.surface = surface
        self.data = data
        
        self.font52 = pygame.font.SysFont(None, 52) # i changed this for clarity cuz actual fontsize is 52
        self.font_big = pygame.font.SysFont(None, 128, bold=True)
        self.font24 = pygame.font.SysFont(None, 24)
        
        self.clock = pygame.time.Clock()
        
        self.settings_button = pygame.Rect(g.VIRTUAL_WIDTH - 230, 30, 200, 70)
        self.settings_txt = self.font24.render("Settings", True, (225, 225, 225))
        # current_weapon = "rain"
        # weapon_acc = 25
        # shot_bullets = 0
        # mag_total = 8
        # bullet_speed = 600.0
        cl.switch_weapon("rain")
        #print(g.current_weapon)
        #print(g.weapon_acc, g.bullet_speed, g.mag_total, g.current_weapon)
        
        self.surface.fill((0, 0, 0))

        self.play_button = pygame.Rect(0, 0, g.VIRTUAL_WIDTH // 6, g.VIRTUAL_HEIGHT // 7)
        self.play_button.centerx = g.VIRTUAL_WIDTH // 2
        self.play_button.centery = g.VIRTUAL_HEIGHT * 5 // 6

        self.start_txt = self.font52.render("Start", True, (225, 225, 225))
        self.start_text_rect = self.start_txt.get_rect(center=self.play_button.center)


        self.swap_gun_button = pygame.Rect(0, 0, g.VIRTUAL_WIDTH // 6, g.VIRTUAL_HEIGHT // 7)
        self.swap_gun_button.centerx = g.VIRTUAL_WIDTH // 2
        self.swap_gun_button.centery = g.VIRTUAL_HEIGHT * 2 // 3

        self.gun_txt = self.font24.render("Primary gun: Rain", True, (225, 225, 225))
        self.gun_txt_rect = self.gun_txt.get_rect(center=self.swap_gun_button.center)


        self.name_txt_box = cl.TextInputBox(0, 0, g.VIRTUAL_WIDTH // 6, g.VIRTUAL_HEIGHT // 7, self.font52)
        self.name_txt_box.rect.centerx = g.VIRTUAL_WIDTH // 2
        self.name_txt_box.rect.centery = g.VIRTUAL_HEIGHT // 2

        self.switch_difficulty_button = pygame.Rect(0, 0, g.VIRTUAL_WIDTH // 6, g.VIRTUAL_HEIGHT // 7)
        self.switch_difficulty_button.centerx = g.VIRTUAL_WIDTH // 2
        self.switch_difficulty_button.centery = g.VIRTUAL_HEIGHT * 1 // 3

        self.difficulty_txt = self.font24.render("Difficulty: Medium", True, (255, 255, 0))
        self.difficulty_txt_rect = self.difficulty_txt.get_rect(center=self.switch_difficulty_button.center)
        self.surface.blit(self.difficulty_txt, self.difficulty_txt_rect)

        self.title = self.font_big.render("cubey", True, (255, 255, 255))
        self.surface.blit(self.title, (g.VIRTUAL_WIDTH // 2 - self.title.get_width() // 2, g.VIRTUAL_HEIGHT * 1 // 7 - self.title.get_height() // 2))

        self.stats = self.font24.render(f"{self.data}", True, (170, 170, 170))
        self.surface.blit(self.stats, (30, 30))

        cl.switch_difficulty(self.surface, self.font24, "medium", self.switch_difficulty_button)


        pygame.draw.rect(self.surface, (70, 70, 80), self.play_button)
        pygame.draw.rect(self.surface, (70, 70, 80), self.swap_gun_button)

        self.surface.blit(self.start_txt, self.start_text_rect)
        self.surface.blit(self.gun_txt, self.gun_txt_rect)


    def menu_loop(self):
        
        while not g.inGame:
            self.handle_event()
            self.render()
            self.clock.tick(60)


    def handle_event(self):
        
        mouse_pos = pygame.mouse.get_pos()

        for event in pygame.event.get():
            
            if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1: # left click
                
                if self.play_button.collidepoint(mouse_pos):
                
                    name = self.name_txt_box.text.strip()
                    if name:
                        fm.save_plr_data(name, self.data.get("high_score"), self.data.get("kills"))
                    g.inGame = True
                
                elif self.settings_button.collidepoint(mouse_pos):
                    
                    Settings(self.surface).run()

                elif self.swap_gun_button.collidepoint(mouse_pos):            
                    
                    if g.current_weapon == "rain":
                        cl.switch_weapon("lightning")
                        self.gun_txt = self.font24.render("Primary gun: Lightning", True, (225, 225, 225))

                    elif g.current_weapon == "lightning":
                        cl.switch_weapon("rain")
                        self.gun_txt = self.font24.render("Primary gun: Rain", True, (225, 225, 225))

                    self.surface.fill((0, 0, 0))

                    self.gun_txt_rect = self.gun_txt.get_rect(center=self.swap_gun_button.center)

                    pygame.draw.rect(self.surface, (70, 70, 80), self.play_button)
                    pygame.draw.rect(self.surface, (70, 70, 80), self.swap_gun_button)

                    self.surface.blit(self.start_txt, self.start_text_rect)
                    self.surface.blit(self.gun_txt, self.gun_txt_rect)

                
                elif self.switch_difficulty_button.collidepoint(mouse_pos):

                    print("Detected click on switch difficulty button")
                    
                    if g.difficulty == "easy":
                        cl.switch_difficulty(self.surface, self.font24, "medium", self.switch_difficulty_button)
                        self.difficulty_txt = self.font24.render("Difficulty: Medium", True, (255, 255, 0))

                    elif g.difficulty == "medium":
                        cl.switch_difficulty(self.surface, self.font24, "hard", self.switch_difficulty_button)
                        self.difficulty_txt = self.font24.render("Difficulty: Hard", True, (255, 0, 0))

                    else:
                        cl.switch_difficulty(self.surface, self.font24, "easy", self.switch_difficulty_button)
                        self.difficulty_txt = self.font24.render("Difficulty: Easy", True, (0, 255, 0))

            
            elif event.type == pygame.QUIT:
                pygame.quit()
                raise SystemExit


            username = self.name_txt_box.handle_txt_event(event)
            if username:
                fm.save_plr_data(username, self.data.get("high_score"), self.data.get("kills"))
                self.data = fm.load_plr_data()
                self.stats = self.font24.render(f"{self.data}", True, (170, 170, 170))
                
                #print(self.data)


    def render(self):

        surface = self.surface
        
        surface.fill((5, 5, 8))
        
        pygame.draw.rect(surface, (70, 70, 80), self.play_button)
        pygame.draw.rect(surface, (70, 70, 80), self.swap_gun_button)
        pygame.draw.rect(surface, (70, 70, 80), self.switch_difficulty_button)

        surface.blit(self.start_txt, self.start_text_rect)
        surface.blit(self.gun_txt, self.gun_txt_rect)
        surface.blit(self.difficulty_txt, self.difficulty_txt_rect)
        surface.blit(self.title, (g.VIRTUAL_WIDTH // 2 - self.title.get_width() // 2, g.VIRTUAL_HEIGHT * 1 // 7 - self.title.get_height() // 2))
        surface.blit(self.stats, (30, 30))

        #pygame.draw.rect(surface, (70, 70, 80), play_button)
        # self.name_txt_box.update()
        self.name_txt_box.draw_text_box(surface, (70, 70, 80), (255, 255, 255), 10, default="Your name here")
        pygame.draw.rect(surface, (70, 70, 80), self.settings_button)
        surface.blit(self.settings_txt, self.settings_txt.get_rect(center=self.settings_button.center))

        g.popups = [p for p in g.popups if p.draw(surface)]

        pygame.display.flip()        



# --Start--

# setup pygame window
pygame.init()
surface = pygame.display.set_mode((g.VIRTUAL_WIDTH, g.VIRTUAL_HEIGHT), pygame.RESIZABLE | pygame.SCALED)
pygame.display.set_caption("cubey")
clock = pygame.time.Clock()

# player data
fm.init_db()
data = (fm.load_plr_data())
#print(data)

# settings
settings = fm.load_settings()

g.volume = settings.get("volume", 100) # volume
for sfx in g.all_sfx:
    sfx.set_volume(g.volume / 100)

g.show_aim_line = settings.get("aim_line", False)  # aim line

g.crosshair_length = settings.get("crosshair_length", 4)  # crosshair length


#menu
while True:
    
    set_pointer_lock(False)
    data = (fm.load_plr_data())
    g.inGame = False
    Menu(surface, data).menu_loop()
    
    #pause(True)
    data = (fm.load_plr_data())
    g.inGame = True
    Game(surface, data, clock).run_loop()