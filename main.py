import pygame
import sys
# Use the import-safe battle module; classes.batalha starts a loop on import.
from batalha import main as batalha
import random
from pathlib import Path
from constants import LARGURA, ALTURA, FPS, PONTO_INICIAL, cenario_atual
from classes.ui_telas import GerenciadorTelas
from classes.jogador import Jogador
from classes.mapa import Mapa
from classes.dados_npc import DADOS_NPCS, DADOS_CINMONS
from classes.dialogo import ArvoreDialogo
from classes.entidades_npc import Personagem, verificar_proximidade, carregar_sprite_unico
from classes.coletaveis import Coletaveis, tentativa_coletar
from classes.maleta import Maleta, SeletorMaleta, desenhar_caixa_firered, desenhar_texto_gba
from classes.travas import TravaHistoria
from classes.mochila import Mochila
from classes.cindex import Pokedex
from classes.equipe_cinmon import TelaEquipeCinmon
from classes.npc import Npc


pygame.init()

BASE_DIR = Path(__file__).resolve().parent

tela = pygame.display.set_mode((LARGURA, ALTURA), pygame.SCALED)
pygame.display.set_caption("CInMons: Destino Cinistro")
clock = pygame.time.Clock()

TRILHAS = {
    "inicio": BASE_DIR / "assets" / "sons" / "Tela de Start 8-Bit.mp3",
    "aventura": BASE_DIR / "assets" / "sons" / "Rota da Aventura 8-Bit (Calm).mp3",
    "batalha": BASE_DIR / "assets" / "sons" / "Intense 8-Bit Battle.mp3",
}

SOM_COLETA = pygame.mixer.Sound(
    str(BASE_DIR / "assets" / "sons" / "Quick_pop_sound.mp3")
)

SOM_BOTAO = pygame.mixer.Sound(
    str(BASE_DIR / "assets" / "sons" / "Button_click.mp3")
)
SOM_BOTAO.set_volume(0.2)

trilha_atual = None


def tocar_trilha(nome):
    global trilha_atual
    caminho = TRILHAS[nome]
    if trilha_atual == caminho and pygame.mixer.music.get_busy():
        return

    pygame.mixer.music.load(str(caminho))
    pygame.mixer.music.set_volume(0.2)
    pygame.mixer.music.play(-1)
    trilha_atual = caminho


def atualizar_trilha_do_estado():
    if estado_jogo in ("TELA_INICIAL", "ZOOM_PLACA", "PLACA_CIN"):
        tocar_trilha("inicio")
    else:
        tocar_trilha("aventura")

def tocar_som_interface(evento):
    if evento.type == pygame.KEYDOWN:
        tecla = evento.key

        if estado_jogo == "TELA_INICIAL":
            deve_tocar = tecla in (pygame.K_RETURN, pygame.K_SPACE, pygame.K_ESCAPE)
        elif estado_jogo == "PLACA_CIN":
            deve_tocar = tecla in (
                pygame.K_LEFT,
                pygame.K_RIGHT,
                pygame.K_RETURN,
                pygame.K_ESCAPE,
            )
        elif estado_jogo == "HISTORIA_INICIAL":
            deve_tocar = tecla in (pygame.K_RETURN, pygame.K_SPACE)
        elif estado_jogo == "MAPA":
            deve_tocar = tecla == pygame.K_i
            deve_tocar = deve_tocar or (
                tecla == pygame.K_ESCAPE
                and not arvore_dialogo
                and not seletor_maleta.aberto
            )
            deve_tocar = deve_tocar or (
                arvore_dialogo
                and tecla in (pygame.K_SPACE, pygame.K_ESCAPE)
            )
            deve_tocar = deve_tocar or (
                seletor_maleta.aberto
                and tecla
                in (
                    pygame.K_LEFT,
                    pygame.K_RIGHT,
                    pygame.K_a,
                    pygame.K_d,
                    pygame.K_SPACE,
                )
            )
        elif estado_jogo in (
            "MOCHILA",
            "CINDEX",
            "EQUIPE_CINMON",
            "MENU_PAUSA",
            "GUIA_PAUSA",
        ):
            deve_tocar = tecla in (
                pygame.K_UP,
                pygame.K_DOWN,
                pygame.K_LEFT,
                pygame.K_RIGHT,
                pygame.K_w,
                pygame.K_a,
                pygame.K_s,
                pygame.K_d,
                pygame.K_RETURN,
                pygame.K_SPACE,
                pygame.K_ESCAPE,
            )
        else:
            deve_tocar = False

        if deve_tocar:
            SOM_BOTAO.play()
    elif evento.type == pygame.MOUSEBUTTONDOWN and evento.button == 1:
        clicou_botao = False
        if estado_jogo == "TELA_INICIAL":
            clicou_botao = ui.botao_jogar.collidepoint(evento.pos)
        elif estado_jogo == "PLACA_CIN":
            clicou_botao = (
                ui.botao_voltar.collidepoint(evento.pos)
                or ui.btn_confirmar_pers.collidepoint(evento.pos)
                or any(card.collidepoint(evento.pos) for card in ui.cards_personagem)
            )
        elif estado_jogo == "GUIA_PAUSA":
            clicou_botao = (
                ui.btn_voltar_pag.collidepoint(evento.pos)
                or ui.btn_avancar_pag.collidepoint(evento.pos)
            )

        if clicou_botao:
            SOM_BOTAO.play()


mochila = Mochila()
pokedex = Pokedex()

if not batalha.carregar_jogo() or not batalha.equipe_jogador:
    batalha.equipe_jogador = batalha.criar_equipe_jogador_padrao()

tela_equipe_cinmon = TelaEquipeCinmon(
    batalha.equipe_jogador,
    pokedex,
    mochila,
)

ui = GerenciadorTelas()
jogador = Jogador()
mapa= Mapa()
estado_jogo = "TELA_INICIAL"
origem_mochila = "MAPA"


def abrir_mochila(origem):
    global estado_jogo, origem_mochila
    origem_mochila = origem
    mochila.definir_mensagem("")
    estado_jogo = "MOCHILA"

def carregar_sprite(caminho, tamanho):
    arq = BASE_DIR / caminho
    if not arq.exists():
        alternativos = list(arq.parent.glob(f"{arq.stem}.*"))
        if alternativos:
            arq = alternativos[0]
    img = pygame.image.load(str(arq)).convert_alpha()
    return pygame.transform.scale(img, tamanho)


ui = GerenciadorTelas()
jogador = Jogador()
mapa = Mapa()
estado_jogo = "TELA_INICIAL"
origem_mochila = "MAPA"

MAPA_W = mapa.map_width
MAPA_H = mapa.map_height


def pos_no_mapa(rx, ry):
    return (int(MAPA_W * rx), int(MAPA_H * ry))


def pos_aleatoria_estacionamento(ocupadas=()):
    while True:
        rx = random.uniform(0.07, 0.20)
        ry = random.uniform(0.28, 0.74)
        pos = pos_no_mapa(rx, ry)
        if all(abs(pos[0] - x) > 80 or abs(pos[1] - y) > 80 for x, y in ocupadas):
            return pos


sprites_colisao = pygame.sprite.Group()
sprites_personagens = pygame.sprite.Group()
sprites_coletaveis = pygame.sprite.Group()
sprites_travas = pygame.sprite.Group()
sprites_dialogo = pygame.sprite.Group()
sprites_objetos_mapa = pygame.sprite.Group()

sprites_prof = carregar_sprite_unico(str(BASE_DIR / "assets/imagens/personagens/professor_byte_pixel_art.png"), (44, 66))

prof_byte = Personagem(
    pos=pos_no_mapa(0.79, 0.49),
    sprites_direcoes=sprites_prof,
    grupos=(),
    direcao_inicial='baixo',
    id_personagem='ProfByte',
    dados_personagem=DADOS_NPCS['ProfByte']
)

npc_bloco_a = Npc(
    id_personagem='NpcBlocoA', 
    dados_personagem=DADOS_NPCS['NpcBlocoA'],
    nome='npc_1.png',
    posicao=(388,440),
    escala=(64*1.5,64*1.5))

npc_estacionamento = Npc(
    id_personagem='NpcEstacionamento', 
    dados_personagem=DADOS_NPCS['NpcEstacionamento'],
    nome='npc_2.png',
    posicao=(309,618),
    escala=(64*1.5,64*1.5))

npc_grad_5 = Npc(
    id_personagem='NpcGrad5',
    dados_personagem=DADOS_NPCS['NpcGrad5'],
    nome='npc_3.png',
    posicao=(106,568),
    escala=(64*1.5,64*1.5))

npc_entrada_blovco_e = Npc(
    id_personagem='NpcEntrabaBlocoE',
    dados_personagem=DADOS_NPCS['NpcEntrabaBlocoE'],
    nome='npc_4.png',
    posicao=(375*1.5,779*1.5),
    escala=(64*1.5,64*1.5)
)

npc_dentro_bloco_e = Npc(
    id_personagem='NpcBlocoE',
    dados_personagem=DADOS_NPCS['NpcBlocoE'],
    nome='npc_5.png',
    posicao=(1133*0.7,488*0.7),
    escala=(64*1.8,64*1.8)
)

npc_raissa = Npc(
    id_personagem='NpcRaissa',
    dados_personagem=DADOS_NPCS['NpcRaissa'],
    nome='raissa_pixelart.png',
    posicao=(177*0.7,478*0.7),
    escala=(64*1.5,64*1.5)
)

npc_prof_vilao = Npc(
    id_personagem='NpcProfVilao',
    dados_personagem=DADOS_NPCS['NpcProfVilao'],
    nome='professor_pixel_art (2).png',
    posicao=(747*0.75,394*0.75),
    escala=(64,64)
)

maleta = Maleta(
    pos=pos_no_mapa(0.57, 0.70),
    img_fechada=carregar_sprite("assets/imagens/itens/maleta_fechada_pixel_art.png", (56, 56)),
    img_aberta=carregar_sprite("assets/imagens/itens/maleta_aberta.png", (56, 56)),
    grupos=()
)

trava = TravaHistoria(
    pos=pos_no_mapa(0.22, 0.56),
    superficie=pygame.Surface((44, 70), pygame.SRCALPHA),
    grupos=(),
    flag_necessaria='escolheu_inicial',
    personagem_aviso=prof_byte,
    mensagem_aviso='Ei! Venha falar comigo antes de entrar no estacionamento!'
)

# 1. Bloqueia a passagem entre os dois gramados (entrada do Bloco A)
trava_bloco_a = TravaHistoria(
    pos=pos_no_mapa(0.48, 0.31),
    superficie=pygame.Surface((95, 45), pygame.SRCALPHA),
    grupos=(),
    flag_necessaria='escolheu_inicial',
    personagem_aviso=prof_byte,
    mensagem_aviso='Ei! Venha falar comigo antes de entrar no Bloco A!'
)

# Bloqueia a entrada superior do Bloco E (logo abaixo do bueiro e do piso tátil vermelho)
trava_bloco_e = TravaHistoria(
    pos=pos_no_mapa(0.34, 0.59),
    superficie=pygame.Surface((130, 45), pygame.SRCALPHA),
    grupos=(),
    flag_necessaria='escolheu_inicial',
    personagem_aviso=prof_byte,
    mensagem_aviso='Ei! É perigoso ir para o Bloco E sem um CInMon!'
)

# 3. Bloqueia o corredor superior dentro do Bloco A (que leva ao Grad 5) até vencer a Raissa
trava_grad_5 = TravaHistoria(
    pos=(0, 0),
    superficie=pygame.Surface((130, 50), pygame.SRCALPHA),
    grupos=(),
    flag_necessaria='venceu_raissa',
    personagem_aviso=npc_bloco_a,
    mensagem_aviso='O acesso ao Grad 5 está interditado! Derrote a Monitora Raissa no Bloco E primeiro.'
)


pos_flormaja = pos_aleatoria_estacionamento()
pos_furia = pos_aleatoria_estacionamento([pos_flormaja])

coletaveis_por_cenario = {
    cenario_atual: [
        {'id': 'pocao_cin_1',   'tipo': 'pocao',   'nome': 'Poção',   'sprite': "assets/imagens/itens/pocao.png",     'tam': (32, 32), 'pos': pos_no_mapa(0.34, 0.40), 'categoria': 'item', 'nivel': 1},
        {'id': 'cinball_cin_1', 'tipo': 'cinball', 'nome': 'CInball', 'sprite': "assets/imagens/itens/cinbaball.png", 'tam': (32, 32), 'pos': pos_no_mapa(0.70, 0.80), 'categoria': 'item', 'nivel': 1},
        {'id': 'flormaja_cin',  'tipo': DADOS_CINMONS['Flormaja']['tipo'], 'nome': 'Flormaja', 'sprite': "assets/imagens/cinmons/flormaja_frente.png", 'tam': (48, 48), 'pos': pos_flormaja, 'categoria': 'cinmon', 'nivel': 5},
        {'id': 'furia_cin',     'tipo': DADOS_CINMONS['Fúria']['tipo'],    'nome': 'Fúria',    'sprite': "assets/imagens/cinmons/furia_frente.png",  'tam': (48, 48), 'pos': pos_furia,    'categoria': 'cinmon', 'nivel': 6},
    ],
    'bloco_e': [
        {'id': 'foguara_bloco_e', 'tipo': DADOS_CINMONS['Foguara']['tipo'], 'nome': 'Foguará', 'sprite': "assets/imagens/cinmons/foguara_frente.png", 'tam': (48, 48), 'pos': (620, 410), 'categoria': 'cinmon', 'nivel': 7},
    ]
}

icones_iniciais = {
    'Charcabrás': carregar_sprite("assets/imagens/cinmons/charcabras_frente.png", (64, 64)),
    'Teuthis':    carregar_sprite("assets/imagens/cinmons/teuthis_frente.png", (64, 64)),
    'Lagartixe':  carregar_sprite("assets/imagens/cinmons/lagartixe_frente.png", (64, 64)),
}

arvore_dialogo = None
dialogo_avanca_historia = False
seletor_maleta = SeletorMaleta(icones_iniciais, ui.fonte_titulo_caixa, ui.fonte_texto_caixa)

progresso = {
    'falou_professor': False,
    'pegou_maleta': False,
    'entregou_maleta': False,
    'escolheu_inicial': False,
    'abriu_maleta': False,
    'venceu_raissa': False,
    'venceu_lyoda': False,
}
inventario = {'cinball': 0, 'pocao': 0}
inicial_escolhido = None
equipe_jogador = []

cenario_carregado = None
coletados_ids = set()
cinmons_fugidos = set()
aviso_coleta = ""
tempo_aviso = 0


def mostrar_aviso(texto):
    global aviso_coleta, tempo_aviso
    aviso_coleta = texto
    tempo_aviso = pygame.time.get_ticks()


def sincronizar_mochila_para_batalha():
    for nome, chave in (("Cinballs", "cinball"), ("Pocao", "pocao")):
        item = mochila.itens[nome]
        item["quantidade"] = inventario[chave]
        batalha.itens_mochila[nome] = item


def sincronizar_mochila_do_combate():
    inventario['cinball'] = batalha.itens_mochila["Cinballs"]["quantidade"]
    inventario['pocao'] = batalha.itens_mochila["Pocao"]["quantidade"]
    mochila.itens["Cinballs"]["quantidade"] = inventario['cinball']
    mochila.itens["Pocao"]["quantidade"] = inventario['pocao']

def sincronizar_inventario_da_mochila():
    inventario['cinball'] = mochila.itens["Cinballs"]["quantidade"]
    inventario['pocao'] = mochila.itens["Pocao"]["quantidade"]


def iniciar_batalha_selvagem(cinmon_sprite, posicao_retorno=None):
    global rodando

    if not equipe_jogador:
        mostrar_aviso("Você precisa de um CInMon antes de batalhar!")
        return

    bloquear_jogador()
    sincronizar_mochila_para_batalha()

    especie_adv = cinmon_sprite.nome
    if especie_adv not in batalha.especies_cinmon:
        mostrar_aviso(f"Espécie {especie_adv} não cadastrada na batalha!")
        return

    adversarios = [batalha.criar_cinmon(especie_adv, cinmon_sprite.nivel)]

    tocar_trilha("batalha")
    try:
        resultado = batalha.executar_batalha(
            tipo="selvagem",
            adversarios=adversarios,
            equipe_jgd=equipe_jogador,
            inicial=inicial_escolhido,
            tela_externa=tela,
            relogio_externo=clock,
        )
    finally:
        if rodando:
            atualizar_trilha_do_estado()

    sincronizar_mochila_do_combate()

    if resultado == "sair":
        rodando = False
    elif resultado in ("captura", "vitoria"):
        if resultado == "captura":
            SOM_COLETA.play()
        if hasattr(cinmon_sprite, 'id_spawn'):
            coletados_ids.add(cinmon_sprite.id_spawn)
        cinmon_sprite.kill()
        if resultado == "captura":
            mostrar_aviso(f"{cinmon_sprite.nome} foi capturado!")
        else:
            mostrar_aviso(f"Você derrotou {cinmon_sprite.nome} selvagem!")
    elif resultado == "fuga":
        cinmons_fugidos.add(cinmon_sprite)
        if posicao_retorno is not None:
            jogador.player_x, jogador.player_y = posicao_retorno
        mostrar_aviso("Você fugiu da batalha!")
    elif resultado == "derrota":
        for c in equipe_jogador:
            c["hp"] = c["hp_max"]
        mostrar_aviso("Seus CInMons desmaiaram e foram recuperados!")


def posicionar_maleta_professor():
    maleta.abrir_maleta()
    maleta.rect.topleft = (prof_byte.rect.left - 62, prof_byte.rect.bottom - 52)
    maleta.hitbox = maleta.rect.inflate(-8, -12)
    sprites_objetos_mapa.add(maleta)
    sprites_colisao.add(maleta)


def desenhar_com_camera(tela, grupo, mapa):
    for sprite in grupo:
        tela.blit(sprite.image, (sprite.rect.x - mapa.camera_x, sprite.rect.y - mapa.camera_y))


def sincronizar_cenario(cenario):
    global cenario_carregado
    if cenario == cenario_carregado:
        return
    cenario_carregado = cenario

    sprites_objetos_mapa.empty()
    sprites_colisao.empty()
    sprites_personagens.empty()
    sprites_coletaveis.empty()
    sprites_travas.empty()

    if cenario == cenario_atual:
        sprites_objetos_mapa.add(prof_byte, npc_estacionamento, npc_entrada_blovco_e)
        sprites_colisao.add(prof_byte, npc_estacionamento, npc_entrada_blovco_e)
        sprites_personagens.add(prof_byte, npc_estacionamento, npc_entrada_blovco_e)

        if not progresso['pegou_maleta']:
            sprites_objetos_mapa.add(maleta)
            sprites_colisao.add(maleta)
        elif progresso['entregou_maleta']:
            posicionar_maleta_professor()
        
        if not progresso['escolheu_inicial']:
            sprites_objetos_mapa.add(trava, trava_bloco_a, trava_bloco_e)
            sprites_colisao.add(trava, trava_bloco_a, trava_bloco_e)
            sprites_travas.add(trava, trava_bloco_a, trava_bloco_e)    

    elif cenario == "bloco_a":
        sprites_objetos_mapa.add(npc_bloco_a)
        sprites_colisao.add(npc_bloco_a)
        sprites_personagens.add(npc_bloco_a)

        if not progresso['venceu_raissa']:
            # Posiciona exatamente na entrada superior do Bloco A que leva ao Grad 5
            x_porta = int(mapa.map_width * 0.58)
            y_porta = int(mapa.map_height * 0.14)
            trava_grad_5.rect.topleft = (x_porta, y_porta)
            trava_grad_5.hitbox = trava_grad_5.rect.copy()

            sprites_objetos_mapa.add(trava_grad_5)
            sprites_colisao.add(trava_grad_5)
            sprites_travas.add(trava_grad_5)
        

    elif cenario == "grad_5":
        sprites_objetos_mapa.add(npc_grad_5,npc_prof_vilao)
        sprites_colisao.add(npc_grad_5, npc_prof_vilao)
        sprites_personagens.add(npc_grad_5, npc_prof_vilao)

    elif cenario == "bloco_e":
        sprites_objetos_mapa.add(npc_dentro_bloco_e, npc_raissa)
        sprites_colisao.add(npc_dentro_bloco_e, npc_raissa)
        sprites_personagens.add(npc_dentro_bloco_e, npc_raissa)

    chave_normalizada = str(cenario).lower().replace(" ", "_")
    lista_itens = coletaveis_por_cenario.get(cenario) or coletaveis_por_cenario.get(chave_normalizada, [])

    for item in lista_itens:
        if item['id'] not in coletados_ids:
            obj = Coletaveis(
                pos=item['pos'],
                superficie=carregar_sprite(item['sprite'], item['tam']),
                grupos=(sprites_objetos_mapa, sprites_coletaveis),
                tipo=item['tipo'],
                nome=item['nome'],
                categoria=item['categoria'],
                nivel=item['nivel']
            )
            obj.id_spawn = item['id']


def bloquear_jogador():
    jogador.x_direction = 0
    jogador.y_direction = 0


def criar_dialogo(personagem, falas_personalizadas=None, avancar_historia=False):
    global arvore_dialogo, dialogo_avanca_historia
    if not arvore_dialogo:
        bloquear_jogador()
        dialogo_avanca_historia = avancar_historia
        arvore_dialogo = ArvoreDialogo(
            personagem=personagem,
            grupo_dialogo=sprites_dialogo,
            fonte=ui.fonte_texto_caixa,
            fim_dialogo=encerrar_dialogo,
            pegou_maleta=progresso['pegou_maleta'],
            falas_personalizadas=falas_personalizadas
        )


def encerrar_dialogo(personagem):
    global arvore_dialogo, dialogo_avanca_historia, rodando
    arvore_dialogo = None
    deve_avancar = dialogo_avanca_historia
    dialogo_avanca_historia = False
    id_npc = getattr(personagem, 'id_personagem', None)

    if deve_avancar and getattr(personagem, 'id_personagem', None) == 'ProfByte':
        if not progresso['falou_professor']:
            progresso['falou_professor'] = True
        elif progresso['pegou_maleta'] and not progresso['entregou_maleta']:
            progresso['entregou_maleta'] = True
            posicionar_maleta_professor()
            bloquear_jogador()
            seletor_maleta.aberto = True
        else:
            criar_dialogo(
                personagem,
                falas_personalizadas=DADOS_NPCS['ProfByte']['dialogo']['abriu_maleta'],
                avancar_historia=False)    

    elif id_npc == 'NpcRaissa' and not progresso.get('venceu_raissa'):
        sincronizar_mochila_para_batalha()
        tocar_trilha("batalha")
        try:
            res = batalha.batalha_raissa(
                equipe_jgd=equipe_jogador,
                tela_externa=tela,
                relogio_externo=clock,
            )
        finally:
            if rodando:
                atualizar_trilha_do_estado()
        sincronizar_mochila_do_combate()
        if res == "sair":
            rodando = False
        elif res == "vitoria":
            progresso['venceu_raissa'] = True
            for item_trava in list(sprites_travas):
                if progresso.get(item_trava.flag_necessaria):
                    item_trava.liberar()
            criar_dialogo(
                personagem,
                falas_personalizadas=[
                    "Droga... Você é mais forte do que parece.",
                    "Pode seguir para o Grad 5, mas o Prof. Lyoda já está com tudo pronto!"
                ],
                avancar_historia=False,
            )        
            mostrar_aviso("Você venceu a Monitora Raissa!")
        elif res == "derrota":
            for c in equipe_jogador:
                c["hp"] = c["hp_max"]
            criar_dialogo(
                personagem,
                falas_personalizadas=[
                    "Haha! Eu avisei que ninguém passa pelo Bloco E tão fácil assim.",
                    "Recupere suas forças e tente de novo quando estiver pronto!" 
                ],
                avancar_historia=False
            )                            

    elif id_npc == 'NpcProfVilao' and not progresso.get('venceu_lyoda'):
        sincronizar_mochila_para_batalha()
        tocar_trilha('batalha')
        try:
            res = batalha.batalha_lyoda(
                inicial=inicial_escolhido,
                equipe_jgd=equipe_jogador,
                tela_externa=tela,
                relogio_externo=clock,
            )
        finally:
            if rodando:
                atualizar_trilha_do_estado()
            sincronizar_mochila_do_combate()
            if res == "sair":
                rodando = False
            elif res == "vitoria":
                progresso['venceu_lyoda'] = True
                criar_dialogo(
                    personagem,
                    falas_personalizadas=[
                        "Impossível... Sua equipe superou todos os casos de teste do Dikastis!",
                        "A rede do CIn está livre novamente. Você é o verdadeiro Mestre CInMon!"
                    ],
                    avancar_historia=False,
                )
            elif res == "derrota":
                for c in equipe_jogador:
                    c["hp"] = c["hp_max"]
                mostrar_aviso("Você foi derrotado pelo Prof. Lyoda! Seus CInMons foram recuperados.")                    

def tratar_colisao_trava(sprite):
    if isinstance(sprite, TravaHistoria):
        bloquear_jogador()
        if sprite is trava_grad_5:
            criar_dialogo(
                sprite.personagem_aviso,
                falas_personalizadas=[sprite.mensagem_aviso],
                avancar_historia=False,
            )
            return

        if sprite is trava_bloco_a:
            local = "no Bloco A"
        elif sprite is trava_bloco_e:
            local = "no Bloco E"
        else:
            local = "no estacionamento"
        if not progresso['falou_professor']:
            aviso_trava = f"Ei! Venha falar comigo antes de entrar {local}!"
        elif not progresso['pegou_maleta']:
            aviso_trava = "Pegue a minha maleta perto da entrada antes de ir por aí!"
        else:
            aviso_trava = "Traga a maleta aqui para mim para escolher seu CInMon!"
        criar_dialogo(sprite.personagem_aviso, falas_personalizadas=[aviso_trava], avancar_historia=False)


rodando = True
while rodando:
    atualizar_trilha_do_estado()
    pos_mouse = pygame.mouse.get_pos()

    if estado_jogo == "MAPA" and cinmons_fugidos:
        rect_jogador_atual = pygame.Rect(
            jogador.player_x,
            jogador.player_y,
            jogador.player_width,
            jogador.player_height,
        )
        for cinmon in tuple(cinmons_fugidos):
            if not cinmon.alive() or not verificar_proximidade(
                65, rect_jogador_atual, cinmon
            ):
                cinmons_fugidos.discard(cinmon)

    for evento in pygame.event.get():
        if evento.type == pygame.QUIT:
            rodando = False

        tocar_som_interface(evento)

        if estado_jogo == "TELA_INICIAL":
            acao_tela_inicial = ui.eventos_tela_inicial(evento)
            if acao_tela_inicial == "SAIR":
                rodando = False
            else:
                estado_jogo = acao_tela_inicial

        elif estado_jogo == "PLACA_CIN":
            estado_jogo = ui.eventos_placa_cin(evento)
            if estado_jogo == "HISTORIA_INICIAL":
                #salva nome e personagem escolhidos no objeto jogador
                jogador.nome = ui.nome_jogador
                jogador.genero = ui.personagem_escolhido
                jogador.carregar_sprites()

        elif estado_jogo == "HISTORIA_INICIAL":
            if evento.type == pygame.KEYDOWN and evento.key in (pygame.K_RETURN, pygame.K_SPACE):
                #personagem no ponto inicial
                mapa.carregar_cenario(cenario_atual)
                sincronizar_cenario(mapa.cenario_atual)
                jogador.player_x, jogador.player_y = PONTO_INICIAL
                jogador.direction = 'left'
                estado_jogo = "MAPA"

        elif estado_jogo == "MAPA":

            if evento.type == pygame.KEYDOWN and evento.key == pygame.K_i:
                jogador.x_direction = 0
                jogador.y_direction = 0
                abrir_mochila("MAPA")

            if arvore_dialogo:
                if evento.type == pygame.KEYDOWN and evento.key in (
                    pygame.K_SPACE,
                    pygame.K_ESCAPE,
                ):
                    arvore_dialogo.avancar()

            elif seletor_maleta.aberto:
                if evento.type == pygame.KEYDOWN:
                    if evento.key in (pygame.K_LEFT, pygame.K_a):
                        seletor_maleta.navegar(-1)
                    elif evento.key in (pygame.K_RIGHT, pygame.K_d):
                        seletor_maleta.navegar(1)
                    elif evento.key == pygame.K_SPACE:
                        escolhido = seletor_maleta.confirmar()
                        inicial_escolhido = escolhido
                        equipe_jogador = [batalha.criar_cinmon(escolhido, 5)]
                        batalha.equipe_jogador = equipe_jogador
                        batalha.inicial_escolhido = escolhido
                        tela_equipe_cinmon.equipe = equipe_jogador

                        progresso['escolheu_inicial'] = True
                        inventario['cinball'] += 5
                        sincronizar_mochila_para_batalha()

                        for item_trava in list(sprites_travas):
                            if progresso.get(item_trava.flag_necessaria):
                                item_trava.liberar()

                        criar_dialogo(
                            prof_byte,
                            falas_personalizadas=[
                                f"Ótima escolha! {escolhido} agora é seu parceiro. Tome 5 CInballs para começar!"
                            ],
                            avancar_historia=False
                        )

            else:
                jogador.movimento(evento)

                if evento.type == pygame.KEYDOWN and evento.key == pygame.K_ESCAPE:
                    bloquear_jogador()
                    estado_jogo = ui.abrir_menu_pausa()

                if evento.type == pygame.KEYDOWN and evento.key == pygame.K_SPACE:
                    rect_jogador = pygame.Rect(jogador.player_x, jogador.player_y, jogador.player_width, jogador.player_height)
                    interagiu = False

                    for personagem in sprites_personagens:
                        if verificar_proximidade(90, rect_jogador, personagem):
                            personagem.virar_para(rect_jogador.center)
                            if getattr(personagem, 'id_personagem', None) == 'ProfByte':
                                if not progresso['falou_professor']:
                                    criar_dialogo(personagem, avancar_historia=True)
                                elif not progresso['pegou_maleta']:
                                    criar_dialogo(
                                        personagem,
                                        falas_personalizadas=["A minha maleta está logo ali perto da entrada. Pode buscá-la para mim?"],
                                        avancar_historia=False
                                    )
                                elif not progresso['entregou_maleta']:
                                    criar_dialogo(personagem, avancar_historia=True)
                                else:
                                    criar_dialogo(
                                        personagem,
                                        falas_personalizadas=["Cuide bem do seu CInMon e boa sorte explorando o CIn!"],
                                        avancar_historia=False
                                    )
                            else:
                                criar_dialogo(personagem, avancar_historia=False)
                            interagiu = True
                            break

                    if not interagiu and maleta in sprites_objetos_mapa and verificar_proximidade(85, rect_jogador, maleta):
                        if not progresso['falou_professor']:
                            criar_dialogo(
                                prof_byte,
                                falas_personalizadas=["Essa maleta parece ser do Prof. Byte. Fale com ele primeiro!"],
                                avancar_historia=False
                            )
                        elif not progresso['pegou_maleta']:
                            progresso['pegou_maleta'] = True
                            maleta.kill()
                            mostrar_aviso("Você pegou a maleta! Leve-a até o Prof. Byte.")
                        interagiu = True

                    if not interagiu:
                        cinmon_proximo = next(
                            (
                                item for item in sprites_coletaveis
                                if getattr(item, 'categoria', '') == 'cinmon'
                                and item not in cinmons_fugidos
                                and verificar_proximidade(65, rect_jogador, item)
                            ),
                            None
                        )
                        if cinmon_proximo:
                            iniciar_batalha_selvagem(
                                cinmon_proximo,
                                (jogador.player_x, jogador.player_y),
                            )
                        else:
                            itens_chao = pygame.sprite.Group(
                                item for item in sprites_coletaveis if getattr(item, 'categoria', '') != 'cinmon'
                            )
                            antes_vivos = list(itens_chao)
                            mensagem = tentativa_coletar(rect_jogador, itens_chao, inventario, {})
                            
                            coletou_item = False
                            for item_sprite in antes_vivos:
                                if not item_sprite.alive():
                                    coletou_item = True
                                    if hasattr(item_sprite, 'id_spawn'):
                                        coletados_ids.add(item_sprite.id_spawn)
                            
                            if coletou_item:
                                SOM_COLETA.play()
                            
                            if mensagem:
                                sincronizar_mochila_para_batalha()
                                mostrar_aviso(mensagem)

        elif estado_jogo == "MOCHILA":
            acao_item = mochila.processar_evento(evento)
            if acao_item == "fechar":
                estado_jogo = origem_mochila
            elif acao_item == "Pocao":
                tela_equipe_cinmon.iniciar_selecao_alvo()
                estado_jogo = "EQUIPE_CINMON"
            elif acao_item == "Cinballs":
                mensagem = "Cinballs só podem ser usadas em batalha."
                if origem_mochila == "EQUIPE_CINMON":
                    tela_equipe_cinmon.definir_mensagem(mensagem)
                    estado_jogo = "EQUIPE_CINMON"
                else:
                    mochila.definir_mensagem(mensagem)

        elif estado_jogo == "CINDEX":
            if pokedex.processar_evento(evento) == "fechar":
                estado_jogo = "MENU_PAUSA"

        elif estado_jogo == "EQUIPE_CINMON":
            acao_equipe = tela_equipe_cinmon.processar_evento(evento)
            if acao_equipe == "fechar":
                estado_jogo = "MENU_PAUSA"
            elif acao_equipe == "abrir_mochila":
                abrir_mochila("EQUIPE_CINMON")
            elif acao_equipe in ("cancelar_item", "item_aplicado"):
                if acao_equipe == "item_aplicado":
                    sincronizar_inventario_da_mochila()
                    mochila.definir_mensagem(tela_equipe_cinmon.mensagem)
                estado_jogo = "MOCHILA"

        elif estado_jogo == "MENU_PAUSA":
            acao_menu = ui.eventos_menu_pausa(evento)
            if acao_menu == "MAPA":
                estado_jogo = "MAPA"
            elif acao_menu == "CINDEX":
                estado_jogo = "CINDEX"
            elif acao_menu == "CINMON":
                estado_jogo = "EQUIPE_CINMON"
            elif acao_menu == "MOCHILA":
                abrir_mochila("MENU_PAUSA")
            elif acao_menu == "CONTROLES":
                estado_jogo = ui.abrir_guia_pausa(retorno="MENU_PAUSA")
            elif acao_menu == "SAIR":
                rodando = False

        elif estado_jogo == "GUIA_PAUSA":
            estado_jogo = ui.eventos_guia_pausa(evento)

    #desenho das telas
    if estado_jogo == "TELA_INICIAL":
        ui.desenhar_tela_inicial(tela, pos_mouse)

    elif estado_jogo == "ZOOM_PLACA":
        estado_jogo = ui.desenhar_zoom_placa(tela)

    elif estado_jogo == "PLACA_CIN":
        ui.desenhar_placa_cin(tela, pos_mouse)

    #historia e mapa provisorios, até a amanda e a lara acrescentarem, quero apenas testar o confirmar e a pausa
    elif estado_jogo == "HISTORIA_INICIAL":
        tela.fill((20, 22, 32))
        txt1 = ui.fonte_titulo_caixa.render(f"Bem-vindo(a) ao CIn, {jogador.nome}!", True, (255, 220, 110))
        txt2 = ui.fonte_texto_caixa.render("Prof. Byte precisa da sua ajuda! (Pressione ENTER para ir ao mapa)", True, (245, 245, 245))
        tela.blit(txt1, txt1.get_rect(center=(LARGURA // 2, ALTURA // 2 - 20)))
        tela.blit(txt2, txt2.get_rect(center=(LARGURA // 2, ALTURA // 2 + 20)))

    elif estado_jogo == "MAPA":
        pos_anterior_x, pos_anterior_y = jogador.player_x, jogador.player_y

        if not arvore_dialogo and not seletor_maleta.aberto:
            jogador.velocidade(mapa.cenario_atual, mapa.escala)
            novo_x, novo_y = jogador.player_x, jogador.player_y
            rect_anterior = pygame.Rect(pos_anterior_x, pos_anterior_y, jogador.player_width, jogador.player_height)

            rect_x = pygame.Rect(novo_x, pos_anterior_y, jogador.player_width, jogador.player_height)
            for sprite in sprites_colisao:
                if rect_x.colliderect(sprite.hitbox) and not rect_anterior.colliderect(sprite.hitbox):
                    jogador.player_x = pos_anterior_x
                    tratar_colisao_trava(sprite)
                    break

            rect_y = pygame.Rect(jogador.player_x, novo_y, jogador.player_width, jogador.player_height)
            for sprite in sprites_colisao:
                if rect_y.colliderect(sprite.hitbox) and not rect_anterior.colliderect(sprite.hitbox):
                    jogador.player_y = pos_anterior_y
                    tratar_colisao_trava(sprite)
                    break

            rect_atual = pygame.Rect(jogador.player_x, jogador.player_y, jogador.player_width, jogador.player_height)
            for item in list(sprites_coletaveis):
                if (
                    getattr(item, 'categoria', '') == 'cinmon'
                    and item not in cinmons_fugidos
                    and rect_atual.colliderect(item.rect)
                ):
                    iniciar_batalha_selvagem(
                        item,
                        (pos_anterior_x, pos_anterior_y),
                    )
                    break

        mapa.atualizar(jogador)
        sincronizar_cenario(mapa.cenario_atual)
        mapa.desenhar(tela, jogador) #camera / desenho

        desenhar_com_camera(tela, sprites_objetos_mapa, mapa)
        sprites_dialogo.draw(tela)

        nomes_equipe = ", ".join(f"{c['especie']} Nv.{c['nivel']}" for c in equipe_jogador) if equipe_jogador else "Nenhum"
        texto_hud = f"EQUIPE: {nomes_equipe}   |   CInballs: {inventario['cinball']}   Poções: {inventario['pocao']}"
        largura_hud = ui.fonte_texto_caixa.size(texto_hud)[0] + 36
        caixa_hud = pygame.Rect(16, 16, largura_hud, 44)
        desenhar_caixa_firered(tela, caixa_hud, cor_borda=(72, 136, 192))
        desenhar_texto_gba(tela, ui.fonte_texto_caixa, texto_hud, (caixa_hud.left + 18, caixa_hud.top + 11))

        if aviso_coleta and pygame.time.get_ticks() - tempo_aviso < 2500:
            caixa_aviso = pygame.Rect(40, ALTURA - 110, LARGURA - 80, 82)
            desenhar_caixa_firered(tela, caixa_aviso)
            desenhar_texto_gba(tela, ui.fonte_texto_caixa, aviso_coleta, (caixa_aviso.left + 24, caixa_aviso.top + 26))

        seletor_maleta.desenhar(tela)

    elif estado_jogo == "MOCHILA":
        mochila.desenhar(tela)

    elif estado_jogo == "CINDEX":
        pokedex.desenhar(tela)

    elif estado_jogo == "EQUIPE_CINMON":
        tela_equipe_cinmon.desenhar(tela)

    elif estado_jogo == "MENU_PAUSA":
        mapa.desenhar(tela, jogador)
        ui.desenhar_menu_pausa(tela)

    elif estado_jogo == "GUIA_PAUSA":
        mapa.desenhar(tela, jogador)
        ui.desenhar_guia_pausa(tela, pos_mouse)

    pygame.display.flip()
    clock.tick(FPS)

pygame.quit()
sys.exit()
