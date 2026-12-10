import pygame

LARGURA = 1280
ALTURA = 720
FPS = 60

COR_FUNDO_CAIXA = (20, 22, 32)
COR_BORDA_CAIXA = (245, 245, 245)
COR_TITULO = (255, 220, 110)
COR_TEXTO = (245, 245, 245)
COR_VERDE_ACAO = (130, 235, 150)

#paginas sequenciais do guia (usadas no menu de pausa / ajuda)
PAGINAS_AJUDA = [
    {
        "titulo": "OBJETIVO",
        "texto": (
            "Recupere a maleta do Prof. Byte na Parada de Ônibus, capture CInMons pelo mapa, "
            "vença Raissa no Bloco E e derrote Lyoda no Grad 5!"
        ),
    },
    {
        "titulo": "CONTROLES",
        "texto": "", #desenhado dinamicamente pela funcao desenhar_pagina_controles
    },
    {
        "titulo": "COLA DE VANTAGENS",
        "texto": (
            "Lógica > Hardware > Rede\n"
            "Rede > Lógica\n"
            "Use a vantagem para dano extra!"
        ),
    },
]

#personagem inicia no mapa
PONTO_INICIAL = (1450, 1120)
LARGURA_JOGADOR = 60
ALTURA_JOGADOR = 75
VELOCIDADE_JOGADOR = 4

#imagem dos personagens
SPRITESHEETS = { "feminino": "assets/imagens/personagens/spritesheet_personagem_1.png", "masculino": 'assets/imagens/personagens/spritesheet_personagem_2.png'}

#aumentando os limites
borda = 600

#direcoes do jogador
direcoes = ['down', 'right', 'up', 'left']

cenario_atual = 'cin' #cenario inicial do jogo

cenarios = {'cin': {'imagem': 'assets/imagens/cenarios/mapa_cin.png',
                    'escala': 1.5,
                    #indo para o...
                    'spawns': {'bloco_a': (600, 850), 'bloco_e': (400, 200)},
                    'limites': {'left': 70, 'right': 1700, 'top': 140, 'bottom': 1700},
                    'portas': {'bloco_a': {'desenho_porta': pygame.Rect(825, 640, 125, 35),
                                           'destino': 'bloco_a'},
                                'bloco_e': {'desenho_porta': pygame.Rect(580, 1200, 165, 40),
                                            'destino': 'bloco_e'}}
                },
               
            'bloco_a': {'imagem': 'assets/imagens/cenarios/bloco_a.png',
                        'escala': 0.9,
                        #indo para o ...
                        'spawns': {'cin': (840, 680), 'grad_5': (130, 530)},
                        #limites do mapa
                        'limites': {'left': 180, 'right': 1100, 'top': 175, 'bottom': 980},
                        #areas de transição
                        'portas': {'cin': {'desenho_porta': pygame.Rect(360, 960, 780, 50),
                                           'destino': 'cin',},
                                    'grad_5': {'desenho_porta': pygame.Rect(770, 150, 120, 30),
                                                    'destino': 'grad_5',}}},

            'bloco_e': {'imagem': 'assets/imagens/cenarios/bloco_e.png',
                        'escala': 0.7,
                        #indo para o...
                        'spawns': {'cin': (650, 1100)},
                        'limites': {'left': 90, 'right': 940, 'top': 100, 'bottom': 580},
                        'portas': {'bloco_b': {'desenho_porta': pygame.Rect(330, 140, 420, 30),
                                              'destino': 'cin',}}},

            'grad_5': {'imagem': 'assets/imagens/cenarios/grad_5.png',
                       'escala': 0.75,
                       #indo para o...
                       'spawns': {'bloco_a': (750, 200)},
                        'limites': {'left': 80, 'right': 1175, 'top': 250, 'bottom': 615},
                       'portas': {'bloco_a': {'desenho_porta': pygame.Rect(120, 610, 110, 20),
                                            'destino': 'bloco_a',}}}}

MATO_ALTO = {'bloco_a': [pygame.Rect(100,50,340,340),#grama alta no lado superior esquerdo
                            pygame.Rect(1100,50,200,480)],#grama alta no lado superior direito
                           
              'cin': [pygame.Rect(59, 1110, 200, 200),#mato no canto inferior esquerdo do mapa
                     pygame.Rect(210,83,90,148),#mato no canto superior esquerdo, o da direita
                     pygame.Rect(59,670,66,80),#mato na parte central do estacionamento
                     pygame.Rect(59,190,65,60)],#mato no canto superior esquerdo, o da esquerda

            'bloco_e': [],
            'grad_5': []
              }


INTERVALO_ENCONTRO = 5000
CHANCE_ENCONTRO = 0.10

#cards da selecao de personagem
TAM_CARD = 100
TAM_IMG = 112
