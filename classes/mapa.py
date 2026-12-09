import pygame
from constants import LARGURA, ALTURA, cenarios, cenario_atual, borda, LARGURA_JOGADOR, ALTURA_JOGADOR
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent

class Mapa:
    def __init__(self):
        #coordenada da camera
        self.camera_x = 0
        self.camera_y = 0

        self.cenario_atual = cenario_atual
        self.carregar_cenario(self.cenario_atual)

    def carregar_cenario(self, cenario):
        self.cenario_atual = cenario

        self.escala = cenarios[cenario].get('escala')
        caminho_imagem = BASE_DIR / cenarios[cenario]['imagem']
        self.background = pygame.image.load(str(caminho_imagem)).convert_alpha()

        # dimensoes proporcionais do mapa
        self.map_width = self.background.get_width() * self.escala
        self.map_height = self.background.get_height() * self.escala

        # amplia o mapa sem modificar os pixels
        self.background = pygame.transform.scale(self.background, (self.map_width, self.map_height))

    def update_camera(self, player_x, player_y):
        #centro do jogador
        camera_x = player_x + LARGURA_JOGADOR // 2 - LARGURA // 2
        camera_y = player_y + ALTURA_JOGADOR // 2 - ALTURA // 2

        #impede que a camera ultrapasse o mapa(mas nn vai ter pq limitei onde o jogador pode andar)
        camera_x = max(-borda, min(camera_x, self.map_width + borda))
        camera_y = max(-borda, min(camera_y, self.map_height + borda))

        return camera_x, camera_y

    def atualizar(self, jogador):#ficar na area andavel
        left, right, up, down = cenarios[self.cenario_atual]['limites'].values()

        #impede que o jogador saia do mapa
        jogador.player_x = max(left, min(jogador.player_x, right - jogador.player_width))
        jogador.player_y = max(up, min(jogador.player_y, down - jogador.player_height))

        jogador.animacao()#atualiza a animacao do jogador
        player_rect = pygame.Rect(jogador.player_x, jogador.player_y, jogador.player_width, jogador.player_height)
        
        
        for porta in cenarios[self.cenario_atual]['portas'].values():
    
            if player_rect.colliderect(porta['desenho_porta']):
    
                origem = self.cenario_atual
                destino = porta['destino']
                self.carregar_cenario(porta['destino'])
                jogador.player_x, jogador.player_y = cenarios[origem]['spawns'][destino]
    
                break

        self.camera_x, self.camera_y = self.update_camera(jogador.player_x, jogador.player_y)

    def desenhar(self, tela, jogador):
        #limpa a tela
        tela.fill('black')
    
        #desenha o mapa considerando a camera
        tela.blit(self.background, (-self.camera_x, -self.camera_y))
    
        #desenha o personagem
        jogador.draw_player(tela, jogador.direction, self.camera_x, self.camera_y)
