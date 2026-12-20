import pygame

class Entity:
    def __init__(self, x, y, health, color, size):
        #self.x = float(x) # precise physics pos 
        #self.y = float(y)
        self.rect = pygame.FRect(x, y, size, size) # player has a rect obj, so that pygame can handle collider, hitbox, draw, etc.
        self.health = health
        self.color = color

    def draw(self, target_surface): #draw rect
        pygame.draw.rect(target_surface, self.color, self.rect)

class Player(Entity):
    def __init__(self, x, y, health, color, size, speed=200.0):
        super().__init__(x, y, health, color, size)
        self.speed = speed  # virtual speed (pixels / sec)

    def get_input(self):
        # poll currently held keys
        keys = pygame.key.get_pressed()
        
        dx = 0.0
        dy = 0.0
        if keys[pygame.K_a] or keys[pygame.K_LEFT]:
            dx -= 1.0
        if keys[pygame.K_d] or keys[pygame.K_RIGHT]:
            dx += 1.0
        if keys[pygame.K_w] or keys[pygame.K_UP]:
            dy -= 1.0
        if keys[pygame.K_s] or keys[pygame.K_DOWN]:
            dy += 1.0

        # Normalize diagonal movement to prevent root 2 strafing
        if dx != 0.0 and dy != 0.0:
            dx *= 0.7071
            dy *= 0.7071

        return dx, dy

    def draw(self, target_surface): #draw rect
        super().draw(target_surface)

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