import os
import pygame
from inventario import carregar_inventario, reiniciar_inventario, salvar_inventario
pygame.init()

#dimensoes da janela
WIDTH = 1280
HEIGHT = 720

screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption('Movimentando personagem')

PASTA_PROJETO = os.path.dirname(os.path.abspath(__file__))

def caminho_asset(caminho):
    return os.path.join(PASTA_PROJETO, caminho)

timer = pygame.time.Clock()
fps = 60

#coordenadas do personagem no mapa
player_x = 1450
player_y = 1120

#dimensoes do personagem
player_width = 60
player_height = 75

player_speed = 4
x_direction = 0
y_direction = 0
part_one = True

#coordenadas da camera
camera_x = 0
camera_y = 0

#carregando a spritesheet
sprite_sheet_image = pygame.image.load(caminho_asset(
    'assets/imagens/personagens/spritesheet_personagem_1.png'
)).convert_alpha()

#fator de ampliacao do mapa
borda = 600

cenarios = {'cin': {'imagem': caminho_asset('assets/imagens/cenarios/mapa_cin.png'),
                    'escala': 1.5, 
                    #indo para o...
                    'spawns': {'bloco_a': (600, 850), 'bloco_e': (400, 200)},
                    'limites': {'left': 70, 'right': 1700, 'top': 140, 'bottom': 1700},
                    'portas': {'bloco_a': {'desenho_porta': pygame.Rect(825, 640, 125, 35),
                                           'destino': 'bloco_a'}, 
                                'bloco_e': {'desenho_porta': pygame.Rect(580, 1200, 165, 40),
                                            'destino': 'bloco_e'}}
                },
                
            'bloco_a': {'imagem': caminho_asset('assets/imagens/cenarios/bloco_a.png'),
                        'escala': 0.9,
                        #indo para o ...
                        'spawns': {'cin': (840, 680), 'grad_5': (130, 530)},
                        'limites': {'left': 180, 'right': 1100, 'top': 175, 'bottom': 980},
                        'portas': {'cin': {'desenho_porta': pygame.Rect(360, 960, 780, 50),
                                           'destino': 'cin',},
                                    'grad_5': {'desenho_porta': pygame.Rect(770, 150, 120, 30),
                                                    'destino': 'grad_5',}}},

            'bloco_e': {'imagem': caminho_asset('assets/imagens/cenarios/bloco_e.png'),
                        'escala': 0.7,
                        #indo para o...
                        'spawns': {'cin': (650, 1100)},
                        'limites': {'left': 90, 'right': 940, 'top': 100, 'bottom': 580},
                        'portas': {'bloco_b': {'desenho_porta': pygame.Rect(330, 140, 420, 30),
                                              'destino': 'cin',}}},

            'grad_5': {'imagem': caminho_asset('assets/imagens/cenarios/grad_5.png'),
                       'escala': 0.75,
                       #indo para o...
                       'spawns': {'bloco_a': (750, 200)},
                        'limites': {'left': 80, 'right': 1175, 'top': 250, 'bottom': 615},
                       'portas': {'bloco_a': {'desenho_porta': pygame.Rect(120, 610, 110, 20),
                                            'destino': 'bloco_a',}}}}

cenario_atual = 'cin'

inventario = carregar_inventario()
imagens_coletaveis = {
    'Pocao': pygame.transform.scale(
        pygame.image.load(caminho_asset('assets/imagens/itens/pocao.png')).convert_alpha(),
        (32, 32)
    ),
    'Cinballs': pygame.transform.scale(
        pygame.image.load(caminho_asset('assets/imagens/itens/cinbaball.png')).convert_alpha(),
        (32, 32)
    ),
}
coletaveis = [
    {'id': 'cin_pocao_1', 'tipo': 'Pocao', 'cenario': 'cin',
     'rect': pygame.Rect(1490, 1120, 32, 32)},
    {'id': 'cin_pocao_2', 'tipo': 'Pocao', 'cenario': 'cin',
     'rect': pygame.Rect(1100, 1150, 32, 32)},
    {'id': 'cin_pocao_3', 'tipo': 'Pocao', 'cenario': 'cin',
     'rect': pygame.Rect(1600, 1300, 32, 32)},
    {'id': 'bloco_a_pocao_1', 'tipo': 'Pocao', 'cenario': 'bloco_a',
     'rect': pygame.Rect(450, 550, 32, 32)},
    {'id': 'bloco_e_pocao_1', 'tipo': 'Pocao', 'cenario': 'bloco_e',
     'rect': pygame.Rect(800, 400, 32, 32)},
    {'id': 'grad_5_pocao_1', 'tipo': 'Pocao', 'cenario': 'grad_5',
     'rect': pygame.Rect(450, 400, 32, 32)},
]
coletaveis = [
    item for item in coletaveis
    if item['id'] not in inventario['coletados']
]
fonte_hud = pygame.font.Font(None, 26)
fonte_titulo_inventario = pygame.font.Font(None, 42)
fonte_item_inventario = pygame.font.Font(None, 32)
imagens_inventario = {
    tipo: pygame.transform.scale(imagem, (56, 56))
    for tipo, imagem in imagens_coletaveis.items()
}
sombra_inventario = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
sombra_inventario.fill((0, 0, 0, 170))
painel_inventario = pygame.Rect(WIDTH // 2 - 230, HEIGHT // 2 - 160, 460, 320)
mensagem_coleta = ''
tempo_coleta = 0

def carregar_cenario(cenario):
    global background, map_width, map_height, cenario_atual

    cenario_atual = cenario

    escala = cenarios[cenario].get('escala')
    map_width = cenarios[cenario].get('MAP_WIDTH')
    map_height = cenarios[cenario].get('MAP_HEIGHT')
    background = pygame.image.load(cenarios[cenario]['imagem']).convert_alpha()

    #dimensoes proporcionais do mapa
    map_width = background.get_width() * escala
    map_height = background.get_height() * escala

    #amplia o mapa sem modificar os pixels
    background = pygame.transform.scale(background, (map_width, map_height))

carregar_cenario(cenario_atual)

#separando cada sprite
def get_image(sheet, coluna, linha):

    largura = sheet.get_width() // 4
    altura = sheet.get_height() // 4

    x = coluna * largura
    y = linha * altura

    image = sheet.subsurface((x, y, largura, altura))

    image = pygame.transform.scale(image, (player_width, player_height))

    return image

#guardando os sprites por direcao
animations = {'down': [], 'right': [], 'up': [],'left': []}

directions = ['down', 'right', 'up', 'left']

for linha in range(4):
    for coluna in range(4):

        frame = get_image(sprite_sheet_image, coluna, linha)
        animations[directions[linha]].append(frame)

#variaveis da animacao
direction = 'left'
current_frame = 0
animation_timer = 0


#funcao que calcula a posicao da camera
def update_camera(player_x, player_y):
    #centro do jogador
    camera_x = player_x + player_width // 2 - WIDTH // 2
    camera_y = player_y + player_height // 2 - HEIGHT // 2

    #impede que a camera ultrapasse o mapa(mas nn vai ter pq limitei onde o jogador pode andar)
    camera_x = max(-borda, min(camera_x, map_width + borda))
    camera_y = max(-borda, min(camera_y, map_height + borda))

    return camera_x, camera_y



def draw_player(direction, current_frame, camera_x, camera_y):
    #frames do jogador
    image = animations[direction][current_frame]

    #desenha o jogador considerando a camera
    screen.blit(image,(player_x - camera_x, player_y - camera_y))

run = True
inventario_aberto = False

while run:

    #ajusta a quantidade de frames
    timer.tick(fps)

    for event in pygame.event.get():

        if event.type == pygame.QUIT:
            run = False

        if event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE:
            if inventario_aberto:
                inventario_aberto = False
                x_direction = 0
                y_direction = 0
            else:
                run = False

        if event.type == pygame.KEYDOWN:
            if event.key == pygame.K_i:
                inventario_aberto = not inventario_aberto
                x_direction = 0
                y_direction = 0
                continue

            if inventario_aberto:
                continue

            if event.key == pygame.K_RIGHT or event.key == pygame.K_d:
                x_direction = 1
                direction = 'right'

            elif event.key == pygame.K_LEFT or event.key == pygame.K_a:
                x_direction = -1
                direction = 'left'

            #as coordenadas 0 comecam no canto esquerdo superior da tela
            elif event.key == pygame.K_UP or event.key == pygame.K_w:
                y_direction = -1
                direction = 'up'

            elif event.key == pygame.K_DOWN or event.key == pygame.K_s:
                y_direction = 1
                direction = 'down'

        if event.type == pygame.KEYUP:
            #qnd nn estiver precionando a tecla
            if event.key == pygame.K_RIGHT or event.key == pygame.K_d:
                x_direction = 0

            elif event.key == pygame.K_LEFT or event.key == pygame.K_a:
                x_direction = 0

            elif event.key == pygame.K_UP or event.key == pygame.K_w:
                y_direction = 0

            elif event.key == pygame.K_DOWN or event.key == pygame.K_s:
                y_direction = 0


    if part_one and not inventario_aberto:

        #movimentacao real dentro do mapa
        player_x += player_speed * x_direction
        player_y += player_speed * y_direction

        left, right, up, down = cenarios[cenario_atual]['limites'].values()

        #impede que o jogador saia do mapa
        player_x = max(left, min(player_x, right - player_width))
        player_y = max(up, min(player_y, down - player_height))

        #animacao do personagem
        if x_direction != 0 or y_direction != 0:

            animation_timer += 1

            if animation_timer >= 8:

                current_frame = (current_frame + 1) % 4
                animation_timer = 0

        else:

            current_frame = 0
            animation_timer = 0


    player_rect = pygame.Rect(player_x, player_y, player_width, player_height)

    for porta in cenarios[cenario_atual]['portas'].values():

        if player_rect.colliderect(porta['desenho_porta']):

            origem = cenario_atual
            destino = porta['destino']
            carregar_cenario(porta['destino'])
            player_x, player_y = cenarios[origem]['spawns'][destino]

            break

    player_rect = pygame.Rect(player_x, player_y, player_width, player_height)
    if not inventario_aberto:
        for item in coletaveis:
            if item['cenario'] == cenario_atual and player_rect.colliderect(item['rect']):
                tipo = item['tipo']
                if tipo == 'Pocao':
                    inventario['Pocao'] += 1
                else:
                    inventario['Cinballs'] += 1
                inventario['coletados'].append(item['id'])
                salvar_inventario(inventario)
                coletaveis.remove(item)
                mensagem_coleta = f"Item coletado: {tipo} (+1)"
                tempo_coleta = pygame.time.get_ticks()
                break

    #atualiza a posicao da camera
    camera_x, camera_y = update_camera(player_x, player_y)

    #limpa a tela
    screen.fill('black')

    #desenha o mapa considerando a camera
    screen.blit(background, (-camera_x, -camera_y))

    for item in coletaveis:
        if item['cenario'] == cenario_atual:
            item_rect = item['rect']
            screen.blit(
                imagens_coletaveis[item['tipo']],
                (item_rect.x - camera_x, item_rect.y - camera_y)
            )

    #desenha o personagem
    draw_player(direction, current_frame, camera_x, camera_y)

    pygame.draw.rect(screen, (0, 0, 0), (10, 10, 390, 72))
    screen.blit(
        fonte_hud.render(
            f"Poções: {inventario['Pocao']}   Cinballs: {inventario['Cinballs']}",
            True, (255, 255, 255)
        ),
        (20, 18)
    )
    texto_hud = (
        mensagem_coleta
        if pygame.time.get_ticks() - tempo_coleta < 2000
        else "Passe por cima de um item para coletar."
    )
    screen.blit(fonte_hud.render(texto_hud, True, (255, 255, 255)), (20, 48))

    if inventario_aberto:
        screen.blit(sombra_inventario, (0, 0))
        pygame.draw.rect(screen, (35, 40, 55), painel_inventario, border_radius=12)
        pygame.draw.rect(screen, (220, 220, 240), painel_inventario, 3, border_radius=12)
        titulo = fonte_titulo_inventario.render("INVENTARIO", True, (255, 255, 255))
        screen.blit(titulo, titulo.get_rect(center=(WIDTH // 2, painel_inventario.y + 42)))

        linhas_itens = [
            ("Pocao", "Pocoes", inventario["Pocao"]),
            ("Cinballs", "Cinballs", inventario["Cinballs"]),
        ]
        for indice, (tipo, nome, quantidade) in enumerate(linhas_itens):
            y = painel_inventario.y + 90 + indice * 76
            screen.blit(imagens_inventario[tipo], (painel_inventario.x + 45, y))
            screen.blit(
                fonte_item_inventario.render(nome, True, (255, 255, 255)),
                (painel_inventario.x + 125, y + 3)
            )
            screen.blit(
                fonte_item_inventario.render(
                    f"Quantidade: {quantidade}", True, (255, 255, 255)
                ),
                (painel_inventario.x + 125, y + 35)
            )

        instrucao = fonte_hud.render("Pressione I ou Esc para fechar", True, (220, 220, 220))
        screen.blit(instrucao, instrucao.get_rect(
            center=(WIDTH // 2, painel_inventario.bottom - 28)
        ))

    pygame.display.flip()

reiniciar_inventario()
pygame.quit()