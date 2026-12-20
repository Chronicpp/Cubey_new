def update_physics(entity, dx, dy, dt, w, h): # free-function to update the physics for entities
    old_x, old_y = entity.x, entity.y

    # move entity
    entity.x += dx * entity.speed * dt
    entity.y += dy * entity.speed * dt

    # clamp to screen bounds
    entity.x = max(0, min(entity.x, w - entity.rect.width))
    entity.y = max(0, min(entity.y, h - entity.rect.height))

    entity.rect.x = round(entity.x)
    entity.rect.y = round(entity.y)

    return entity.x - old_x, entity.y - old_y  # return the delta movement of the entity