import pygame
from constants import PONTO_INICIAL, LARGURA_JOGADOR, ALTURA_JOGADOR, VELOCIDADE_JOGADOR, SPRITESHEETS, direcoes
from classes.colisoes.colisao import movimento_colisao


class Jogador:
    def __init__(self, nome="Estudante", genero="neutro"):
        self.nome = nome
        self.genero = genero

        #coordenadaa
        self.player_x, self.player_y = PONTO_INICIAL

        #dimensao do personagem
        self.player_width = LARGURA_JOGADOR
        self.player_height = ALTURA_JOGADOR

        self.player_speed = VELOCIDADE_JOGADOR
        self.x_direction = 0
        self.y_direction = 0

        self.animations = None


        #variaveis da animacao
        self.direction = 'down'
        self.current_frame = 0
        self.animation_timer = 0

    def carregar_sprites(self):
        folha = SPRITESHEETS[self.genero]
        sprite_sheet_image = pygame.image.load(folha).convert_alpha()

        #guardando os sprites por direcao
        self.animations = {'down': [], 'right': [], 'up': [],'left': []}

        for linha in range(4):
            for coluna in range(4):
                frame = self.get_image(sprite_sheet_image, coluna, linha)
                self.animations[direcoes[linha]].append(frame)

        #variaveis da animacao
        self.current_frame = 0
        self.animation_timer = 0
        
    #separando cada sprite
    def get_image(self, sheet, coluna, linha):

        largura = sheet.get_width() // 4
        altura = sheet.get_height() // 4

        x = coluna * largura
        y = linha * altura

        image = sheet.subsurface((x, y, largura, altura))

        image = pygame.transform.scale(image, (self.player_width, self.player_height))

        return image

    def movimento(self, event):
        if event.type == pygame.KEYDOWN:
            if event.key == pygame.K_RIGHT or event.key == pygame.K_d:
                self.x_direction = 1
                self.direction = 'right'
    
            elif event.key == pygame.K_LEFT or event.key == pygame.K_a:
                self.x_direction = -1
                self.direction = 'left'
    
            #as coordenadas 0 comecam no canto esquerdo superior da tela
            elif event.key == pygame.K_UP or event.key == pygame.K_w:
                self.y_direction = -1
                self.direction = 'up'
    
            elif event.key == pygame.K_DOWN or event.key == pygame.K_s:
                self.y_direction = 1
                self.direction = 'down'
    
        if event.type == pygame.KEYUP:
            #qnd nn estiver precionando a tecla
            if event.key == pygame.K_RIGHT or event.key == pygame.K_d:
                self.x_direction = 0
    
            elif event.key == pygame.K_LEFT or event.key == pygame.K_a:
                self.x_direction = 0
    
            elif event.key == pygame.K_UP or event.key == pygame.K_w:
                self.y_direction = 0
    
            elif event.key == pygame.K_DOWN or event.key == pygame.K_s:
                self.y_direction = 0

    def velocidade(self, cenario_atual,escala):
        self.player_x, self.player_y = movimento_colisao(
            self.player_x, self.player_y,
            self.player_width, self.player_height,
            self.player_speed, self.x_direction, self.y_direction,
            cenario_atual,escala
        )

    def animacao(self):
        if self.x_direction != 0 or self.y_direction != 0:
            self.animation_timer += 1
        
            if self.animation_timer >= 8:
        
                self.current_frame = (self.current_frame + 1) % 4
                self.animation_timer = 0
            
        else:
            self.current_frame = 0
            self.animation_timer = 0
    
    def draw_player(self, tela, direction,camera_x, camera_y):
        #frames do jogador
        image = self.animations[self.direction][self.current_frame]

        #desenha o jogador considerando a camera
        tela.blit(image,(self.player_x - camera_x, self.player_y - camera_y))
