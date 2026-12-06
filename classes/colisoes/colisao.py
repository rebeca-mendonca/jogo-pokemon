import pygame
from classes.colisoes.obstaculos import OBSTACULOS

def create_player_hitbox(x, y, player_width, player_height):
    return pygame.Rect(x + 15, y + player_height - 20, player_width - 30, 20)

def movimento_colisao(player_x, player_y, player_width, player_height, player_speed, x_direction, y_direction,cenario_atual,escala):
    lista_obstaculos = OBSTACULOS.get(cenario_atual, [])
    
    player_x += player_speed * x_direction
    hitbox = create_player_hitbox(player_x, player_y, player_width, player_height)
    for obj in lista_obstaculos:
        obj_scaled = pygame.Rect(obj.x * escala, obj.y * escala, obj.width * escala, obj.height * escala)
        if hitbox.colliderect(obj_scaled):
            if x_direction > 0: #movendo pra direita
                hitbox.right = obj_scaled.left
            elif x_direction < 0: #movendo pra esquerda
                hitbox.left = obj_scaled.right
            player_x = hitbox.x - 15
    
    player_y += player_speed * y_direction
    hitbox = create_player_hitbox(player_x, player_y, player_width, player_height)
    for obj in lista_obstaculos:
        obj_scaled = pygame.Rect(obj.x * escala, obj.y * escala, obj.width * escala, obj.height * escala)
        if hitbox.colliderect(obj_scaled): 
            if y_direction > 0: #movimentação pra baixo
                hitbox.bottom = obj_scaled.top
            elif y_direction < 0: #movendo pra cima
                hitbox.top = obj_scaled.bottom
            player_y = hitbox.y - (player_height - 20)

    return player_x, player_y
    





