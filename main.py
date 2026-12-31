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


def pause(l):
    pygame.event.set_grab(l)
    pygame.mouse.set_visible(not l)

    if l:
        g.crosshair_pos = pygame.Vector2(g.VIRTUAL_WIDTH // 2, g.VIRTUAL_HEIGHT // 2)

    g.pointer_locked = l

    # while l:
    #     pass



# --Start--

# setup pygame window
pygame.init()
surface = pygame.display.set_mode((g.VIRTUAL_WIDTH, g.VIRTUAL_HEIGHT), pygame.RESIZABLE | pygame.SCALED)
pygame.display.set_caption("cubey")
clock = pygame.time.Clock()
font32 = pygame.font.SysFont(None, 52)
font24 = pygame.font.SysFont(None, 24)

fm.init_db()
data = (fm.load_data())
print(data)
#fm.save_data("Han", 2000, 80, g.move_keys)


#menu
inGame = False
# current_weapon = "rain"
# weapon_acc = 25
# shot_bullets = 0
# mag_total = 8
# bullet_speed = 600.0
cl.switch_weapon("rain")
#print(g.current_weapon)
#print(g.weapon_acc, g.bullet_speed, g.mag_total, g.current_weapon)
surface.fill((0, 0, 0))

play_button = pygame.Rect(0, 0, g.VIRTUAL_WIDTH // 6, g.VIRTUAL_HEIGHT // 7)
play_button.centerx = g.VIRTUAL_WIDTH // 2
play_button.centery = g.VIRTUAL_HEIGHT * 4 // 5

start_txt = font32.render("Start", True, (225, 225, 225))
start_text_rect = start_txt.get_rect(center=play_button.center)


swap_gun_button = pygame.Rect(0, 0, g.VIRTUAL_WIDTH // 6, g.VIRTUAL_HEIGHT // 7)
swap_gun_button.centerx = g.VIRTUAL_WIDTH // 2
swap_gun_button.centery = g.VIRTUAL_HEIGHT * 3 // 5

gun_txt = font24.render("Primary gun: Rain", True, (225, 225, 225))
gun_txt_rect = gun_txt.get_rect(center=swap_gun_button.center)


name_txt_box = cl.TextInputBox(0, 0, g.VIRTUAL_WIDTH // 6, g.VIRTUAL_HEIGHT // 7, font32)
name_txt_box.rect.centerx = g.VIRTUAL_WIDTH // 2
name_txt_box.rect.centery = g.VIRTUAL_HEIGHT * 2 // 5

switch_difficulty_button = pygame.Rect(0, 0, g.VIRTUAL_WIDTH // 6, g.VIRTUAL_HEIGHT // 7)
switch_difficulty_button.centerx = g.VIRTUAL_WIDTH // 2
switch_difficulty_button.centery = g.VIRTUAL_HEIGHT * 1 // 5

difficulty_txt = font24.render("Difficulty: Medium", True, (255, 255, 0))
difficulty_txt_rect = difficulty_txt.get_rect(center=switch_difficulty_button.center)
surface.blit(difficulty_txt, difficulty_txt_rect)

cl.switch_difficulty(surface, font24, "medium", switch_difficulty_button)


pygame.draw.rect(surface, (70, 70, 80), play_button)
pygame.draw.rect(surface, (70, 70, 80), swap_gun_button)

surface.blit(start_txt, start_text_rect)
surface.blit(gun_txt, gun_txt_rect)



while not inGame:
    
    mouse_pos = pygame.mouse.get_pos()

    for event in pygame.event.get():
        
        if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            
            if play_button.collidepoint(mouse_pos):
            
                inGame = True

        
            elif swap_gun_button.collidepoint(mouse_pos):            
                
                if g.current_weapon == "rain":
                    cl.switch_weapon("lightning")
                    gun_txt = font24.render("Primary gun: Lightning", True, (225, 225, 225))

                elif g.current_weapon == "lightning":
                    cl.switch_weapon("rain")
                    gun_txt = font24.render("Primary gun: Rain", True, (225, 225, 225))

                surface.fill((0, 0, 0))

                gun_txt_rect = gun_txt.get_rect(center=swap_gun_button.center)

                pygame.draw.rect(surface, (70, 70, 80), play_button)
                pygame.draw.rect(surface, (70, 70, 80), swap_gun_button)

                surface.blit(start_txt, start_text_rect)
                surface.blit(gun_txt, gun_txt_rect)

            
            elif switch_difficulty_button.collidepoint(mouse_pos):

                print("Detected click on switch difficulty button")
                
                if g.difficulty == "easy":
                    cl.switch_difficulty(surface, font24, "medium", switch_difficulty_button)
                    difficulty_txt = font24.render("Difficulty: Medium", True, (255, 255, 0))

                elif g.difficulty == "medium":
                    cl.switch_difficulty(surface, font24, "hard", switch_difficulty_button)
                    difficulty_txt = font24.render("Difficulty: Hard", True, (255, 0, 0))

                else:
                    cl.switch_difficulty(surface, font24, "easy", switch_difficulty_button)
                    difficulty_txt = font24.render("Difficulty: Easy", True, (0, 255, 0))

        
        elif event.type == pygame.QUIT:
            pygame.quit()
            raise SystemExit

        username = name_txt_box.handle_txt_event(event)
        if username:
            fm.save_data(username, data.get("high_score"), data.get("kills"))
            data = fm.load_data()
            #print(data)

    
    pygame.draw.rect(surface, (70, 70, 80), play_button)
    pygame.draw.rect(surface, (70, 70, 80), swap_gun_button)
    pygame.draw.rect(surface, (70, 70, 80), switch_difficulty_button)

    surface.blit(start_txt, start_text_rect)
    surface.blit(gun_txt, gun_txt_rect)
    surface.blit(difficulty_txt, difficulty_txt_rect)

    #pygame.draw.rect(surface, (70, 70, 80), play_button)
    name_txt_box.draw_text_box(surface, (70, 70, 80), (255, 255, 255), 10, default="Your name here")
    pygame.display.flip()



# ENTER THE GAME
# crosshair
g.crosshair_pos = pygame.Vector2(g.VIRTUAL_WIDTH // 2.0, g.VIRTUAL_HEIGHT // 2.0)  # set virtual pointer to center of screen
pause(True)  # lock mouse to window
crosshair_rect = pygame.FRect(0, 0, 5, 5)  # crosshair

#entities
plr = cl.Player(100, 100, 100, (0, 255, 0), 50)
g.players.append(plr)
# enemy_one = cl.Entity(g.VIRTUAL_WIDTH * 2 // 3, g.VIRTUAL_HEIGHT // 2, 89, (255, 0, 0), 80)
# enemy_two = cl.Entity(g.VIRTUAL_WIDTH * 2 // 3 + 80, g.VIRTUAL_HEIGHT // 3, 59, (255, 0, 255), 60)
# enemy_three = cl.Entity(g.VIRTUAL_WIDTH * 1 // 3, g.VIRTUAL_HEIGHT * 2 // 3, 119, (255, 255, 0), 100)
cl.spawn_entity(randint(0,2), [plr] + g.entities)
cl.draw_health_hud(surface, g.hud_font, plr)

inGame = True
#g.spawning_entities = False
g.shot_bullets = 0
reloading = False
g.allow_bullet = True
pygame.time.set_timer(g.SPAWN_ENEMIES, 1000, loops=1)

pygame.time.set_timer(g.ENTITY_SHOOT, 1300, loops=0)

score = 0

while inGame:
    frame_time = min(clock.tick() / 1000.0, 0.25)
    g.accumulator += frame_time

    # event loop is currently empty, but may be used for switching weapons, reloads, etc.
    for event in pygame.event.get():
        
        if event.type == pygame.KEYDOWN:
            
            if event.key == pygame.K_ESCAPE:
                pause(False)  # unlock mouse from window   
            
            elif event.key == pygame.K_r and reloading == False and g.shot_bullets > 0:
                pygame.time.set_timer(g.RELOAD, g.reload_time, loops=1)
                g.allow_bullet = False
                reloading = True
                
                if g.current_weapon == "lightning":
                    g.reload_audio_channel.play(g.ln_reload_sfx)
                elif g.current_weapon == "rain":
                    g.reload_audio_channel.play(g.rain_reload_sfx)
                
        elif event.type == pygame.MOUSEMOTION:

            g.crosshair_pos[0] += event.rel[0]
            g.crosshair_pos[1] += event.rel[1]

            # crosshair_pos[0] = max(0, min(crosshair_pos[0], VIRTUAL_WIDTH))
            # crosshair_pos[1] = max(0, min(crosshair_pos[1], VIRTUAL_HEIGHT))
        
        elif event.type == pygame.MOUSEBUTTONDOWN:
            
            if g.pointer_locked:      
                
                if event.button == pygame.BUTTON_LEFT and g.allow_bullet:
                    
                    if g.shot_bullets < g.mag_total: # shoot
                        
                        g.shot_bullets += 1 
                        
                        dir = pygame.Vector2(g.crosshair_pos - plr.rect.center)
                        
                        if dir.length(): # if the crosshair is exactly in the center of the player, no dir so don't fire
                            spread_angle = uniform(-g.weapon_acc, g.weapon_acc)
                            
                            dir.normalize_ip() # normalize in place
                            
                            # if dir == None:
                            #     raise ValueError("Bullet direction vector is None after normalization.")
                            #     continue
                            bullet_dir = dir.rotate(spread_angle)

                            bullet = cl.Bullet(plr.rect.centerx, plr.rect.centery, (255, 255, 255), 3, g.entities, g.weapon_damage, speed=g.bullet_speed)
                            g.bullets.append((bullet, bullet_dir))
                            #bullet.upd_bullet(dir, FIXED_DT)  # move bullet immediately to avoid spawning inside player
                    
                        if g.current_weapon == "lightning":
                            g.ln_shoot_sfx.play()
                        elif g.current_weapon == "rain":
                            g.rain_shoot_sfx.play()

                    else:
                        g.allow_bullet = False

                elif event.button == pygame.BUTTON_RIGHT and reloading == False and not g.allow_bullet and g.current_weapon == "lightning":

                    g.allow_bullet = True
                    g.gun_cock_sfx.play()
            
            else:
                pause(True)  # lock mouse to window
        
        elif event.type == g.ENTITY_SHOOT:
            for e in g.entities:
                for p in g.players:
                    e.shoot(p)

        elif event.type == g.END_EFLASH_EVENT:
            for e in g.entities:
                if e.health <= 0:
                    continue  # Skip dead entities
                e.color = e.original_color  # Restore original color after flash
            for p in g.players:
                p.color = p.original_color



        elif event.type == g.RELOAD:
            g.shot_bullets = 0
            reloading = False

            if g.current_weapon != "lightning":
                g.allow_bullet = True

        elif event.type == g.SPAWN_ENEMIES:
            cl.spawn_entity(randint(0,2), [plr] + g.entities)
            #g.spawning_entities = False
            continue
            #print("PLAYER_ADVANCED event caught")
        
        elif event.type == pygame.QUIT:
            inGame = False


    #print(f"plr pos: ({plr.rect.x}, {plr.rect.y}) | keybinds: {plr.keybinds}")

    # physics & continuous movement at 240Hz
    while g.accumulator >= g.FIXED_DT:
        
        input_dx, input_dy = plr.get_movement_input()

        #print(input_dx, input_dy)

        dx, dy = cl.update_physics(plr, input_dx, input_dy, g.FIXED_DT, g.VIRTUAL_WIDTH, g.VIRTUAL_HEIGHT)
        
        for b in g.bullets:
            #print("Called upd_bullet")
            b[0].upd_bullet(b[1], g.FIXED_DT)  # update bullet position

        #print(dx, dy)
        
        
        
        cl.update_crosshair(dx, dy) # update crosshair position based on player movement, so that it moves with the player

        #print(dx + dy)
        
        g.accumulator -= g.FIXED_DT


    # render--first drawn, lower layer
    surface.fill((30, 30, 30))

    #cl.draw_aim_line(surface, plr)  # drawn first, so everything else stays on top of it
    
    plr.draw(surface)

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
                score += 1
                fm.save_data(data.get("username"), max(score, data.get("high_score", 0)), data.get("kills") + 1)
                data = fm.load_data()
                #print(data)

    if plr.health <= 0:
        inGame = False
        #print(data)
        print("You died.")
    
    # elif g.spawning_entities == False:
    #     pygame.time.set_timer(g.SPAWN_ENEMIES, 1000, loops=1)
    #     g.spawning_entities = True

    
    g.bullets = [x for x in g.bullets if not x[0].should_remove()]
    
    for e in g.entities:
        e.draw(surface)
    
    for o in g.bullets:
        o[0].draw(surface)

    cl.draw_ammo_hud(surface, reloading, g.hud_font)
    cl.draw_health_hud(surface, g.hud_font, plr)

    crosshair_rect.center = g.crosshair_pos
    
    if g.allow_bullet:
        pygame.draw.rect(surface, (100, 255, 100), crosshair_rect)
    else:
        pygame.draw.rect(surface, (255, 20, 20), crosshair_rect)


    pygame.draw.rect(surface, (0, 0, 0), crosshair_rect, width=1)
    
    #print(crosshair_pos, crosshair_rect.x, crosshair_rect.y)
    
    pygame.display.flip()

print(data)
pygame.quit()