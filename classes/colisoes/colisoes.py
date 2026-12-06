import pygame
from colisoes.obstaculos import OBSTACULOS

def create_player_hitbox(x, y):
    return pygame.Rect(x + 15, y + player_height - 20, player_width - 30, 20)
  lista_obstaculos = OBSTACULOS.get(cenario_atual, [])

def movimento_colisao(player_x, player_y, cenario_atual):
  hitbox = create_player_hitbox(player_x, player_y)
  if player_x += 





