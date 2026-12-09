import pygame
import os
import random
import sys

PASTA_PROJETO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if PASTA_PROJETO not in sys.path:
    sys.path.insert(0, PASTA_PROJETO)

from inventario import carregar_inventario, salvar_inventario

pygame.init()
print("CINMON INICIOU!")

base_pasta = Path(__file__).resolve().parent.parent
assets = base_pasta / "assets" / "imagens"

charcara = pygame.image.load(assets / "cinmons" / "charcara_tras.png")
vampteuth = pygame.image.load(assets / "cinmons" / "vampteuth_frente.png")
fundo = pygame.image.load(assets / "background" / "background_batalha.png")
barra_status_adv = pygame.image.load(assets / "background" / "barras_status_adv.png")
barra_status_jgd = pygame.image.load(assets / "background" / "barras_status_jgd.png")
interface_batalha = pygame.image.load(assets / "background" / "interface_batalha.png")

fundo = pygame.transform.scale(fundo, (970, 550))
barra_status_adv = pygame.transform.scale(barra_status_adv, (500, 200))
barra_status_jgd = pygame.transform.scale(barra_status_jgd, (550, 200))

charcara = pygame.transform.scale(charcara, (600, 600))
vampteuth = pygame.transform.scale(vampteuth, (300, 300))

interface_batalha = pygame.transform.scale(interface_batalha, (970, 450)) 

print("Tamanho do Charcará:", charcara.get_size())
print("Tamanho do Vampteuth:", vampteuth.get_size())

LARGURA = 970
ALTURA = 550

tela = pygame.display.set_mode((LARGURA, ALTURA))
pygame.display.set_caption("CINMON")

relogio = pygame.time.Clock()

rodando = True

#hp
vampteuth_hp = 100
vampteuth_hp_max = 100

charcara_hp = 97
charcara_hp_max = 97

#qr
brasa_qr = 25
brasa_qr_max = 25

def carregar_img(caminho, tamanho):
    return pygame.transform.scale(
        pygame.image.load(os.path.join(PASTA_IMG, caminho)).convert_alpha(),
        tamanho,
    )

def carregar_recursos():
    global _recursos_carregados
    global fundo, mochila, barra_status_adv, barra_status_jgd
    global interface_batalha, caixa_ataques, tela_cinmon
    global pocao_img, cinball_img
    global fonte, fonte_media, fonte_pequena, textos_opcoes

    if _recursos_carregados:
        return

    fundo = carregar_img("background/background_batalha.png", (LARGURA, ALTURA))
    mochila = carregar_img("background/mochila.webp", (LARGURA, ALTURA))
    barra_status_adv = carregar_img("background/barras_status_adv.png", (500, 200))
    barra_status_jgd = carregar_img("background/barras_status_jgd.png", (550, 200))
    interface_batalha = carregar_img("background/interface_batalha.png", (LARGURA, 450))
    caixa_ataques = carregar_img("background/caixa_ataques.png", (990, 380))
    tela_cinmon = carregar_img("background/tela_cinmon.png", (LARGURA, ALTURA))
    pocao_img = carregar_img("itens/pocao.png", (100, 100))
    cinball_img = carregar_img("itens/cinbaball.png", (100, 100))

    itens_mochila["Pocao"]["sprite"] = pocao_img
    itens_mochila["Cinballs"]["sprite"] = cinball_img

    for dados in especies_cinmon.values():
        dados["sprite_jogador"] = carregar_img(
            f"cinmons/{dados['arq']}_tras.png", (dados["tam_jgd"], dados["tam_jgd"])
        )
        dados["sprite_adversario"] = carregar_img(
            f"cinmons/{dados['arq']}_frente.png", (dados["tam_adv"], dados["tam_adv"])
        )

    fonte = pygame.font.Font(None, 40)
    fonte_media = pygame.font.Font(None, 32)
    fonte_pequena = pygame.font.Font(None, 26)
    textos_opcoes = [fonte.render(op, True, (0, 0, 0)) for op in ["LUTAR", "MOCHILA", "CINMON", "FUGIR"]]

    _recursos_carregados = True

# --- 3. FUNÇÕES AUXILIARES ---
def cor_hp(hp, hp_max):
    pct = hp / hp_max if hp_max > 0 else 0
    if pct > 0.5:
        return (40, 190, 60)
    if pct > 0.2:
        return (230, 190, 30)
    return (210, 40, 40)

def efeito_derrota(sprite, tempo):
    sprite = sprite.copy()
    sprite.fill((214, 222, 226), special_flags=pygame.BLEND_RGB_MAX)
    if tempo > duracao_branco:
        progresso = (tempo - duracao_branco) / duracao_desaparecimento
        sprite.set_alpha(max(0, int(255 * (1 - progresso))))
    return sprite

def tingir_branco(sprite, intensidade):
    surf = sprite.copy()
    valor = max(0, min(255, int(255 * intensidade)))
    if valor > 0:
        branco = pygame.Surface(surf.get_size(), pygame.SRCALPHA)
        branco.fill((valor, valor, valor, 0))
        surf.blit(branco, (0, 0), special_flags=pygame.BLEND_RGB_ADD)
    return surf

def ataques_disponiveis(especie, nivel):
    return [
        d for niv, d in sorted(especies_cinmon[especie]["ataques_aprendidos"].items())
        if nivel >= niv
    ]

def chance_fugir(niv_jgd, niv_adv):
    return max(10, min(90, 50 + (niv_jgd - niv_adv) * 2))

def criar_cinmon(especie, nivel, xp=0.0):
    hp = round(especies_cinmon[especie]["hp_base"] + 3 * nivel)
    dados = ataques_disponiveis(especie, nivel)
    return {
        "especie": especie,
        "nivel": nivel,
        "xp": float(xp),
        "hp_max": hp,
        "hp": hp,
        "qr_ataques": [a["QR_max"] for a in dados],
    }

def sincronizar_qr(cinmon):
    cinmon.setdefault("xp", 0.0)
    dados = ataques_disponiveis(cinmon["especie"], cinmon["nivel"])
    if "qr_ataques" not in cinmon:
        cinmon["qr_ataques"] = [a["QR_max"] for a in dados]
    while len(cinmon["qr_ataques"]) < len(dados):
        cinmon["qr_ataques"].append(dados[len(cinmon["qr_ataques"])]["QR_max"])
    cinmon["qr_ataques"] = cinmon["qr_ataques"][:len(dados)]

def desenhar_texto(texto, pos, cor=(0, 0, 0), f=None):
    usada = f if f is not None else fonte
    tela.blit(usada.render(texto, True, cor), pos)

def desenhar_seta(x, y, cor=(0, 0, 0)):
    pygame.draw.polygon(tela, cor, [(x, y), (x + 12, y + 7), (x, y + 14)])

def desenhar_barra_hp(hp, hp_max, x, y, largura, altura):
    proporcao = max(0, min(1, hp / hp_max)) if hp_max > 0 else 0
    pygame.draw.rect(tela, cor_hp(hp, hp_max), (x, y, int(largura * proporcao), altura))

def desenhar_barra_xp(xp, x, y, largura, altura):
    proporcao = max(0.0, min(1.0, xp))
    pygame.draw.rect(tela, (35, 45, 70), (x, y, largura, altura))
    pygame.draw.rect(tela, (65, 195, 255), (x, y, int(largura * proporcao), altura))
    pygame.draw.rect(tela, (20, 20, 30), (x, y, largura, altura), 1)

# --- 4. EQUIPES (JOGADOR, SELVAGENS E TREINADORES) ---
def criar_equipe_jogador_padrao(inicial="Charcará"):
    return [
        criar_cinmon(inicial, 5),
    ]

def criar_equipe_selvagem(nivel_ref=5):
    nivel_base = max(1, nivel_ref + random.randint(-2, 1))
    nivel_min_evolucao = {evo: niv for evo, niv in EVOLUCOES.values()}

    especies_validas = [
        especie for especie in especies_cinmon
        if nivel_base >= nivel_min_evolucao.get(especie, 1)
    ]

    especie_selvagem = random.choice(especies_validas)
    return [criar_cinmon(especie_selvagem, nivel_base)]

def criar_equipe_raissa():
    # Treinadora tipo Água não muito difícil
    return [
        criar_cinmon("Fúria", 6),
        criar_cinmon("Teuthis", 8),
    ]

def criar_equipe_lyoda(inicial):
    # Tipo da equipe do Professor Lyoda depende do inicial escolhido pelo jogador
    tipo_inicial = especies_cinmon[inicial]["tipo"]
    if tipo_inicial == "Grama":
        return [
            criar_cinmon("Foguará", 18),
            criar_cinmon("Charcará", 20),
            criar_cinmon("Charcabrás", 22),
        ]
    elif tipo_inicial == "Água":
        return [
            criar_cinmon("Flormaja", 18),
            criar_cinmon("Lagartixe", 20),
            criar_cinmon("Teiu", 22),
        ]
    else:
        return (210, 40, 40)  # Vermelho

fonte = pygame.font.Font(None, 40)
texto = fonte.render("O que Charcará vai fazer?", True, (255, 255, 255))

opcoes = [
    "LUTAR",
    "MOCHILA",
    "CINMON",
    "FUGIR"
]

textos_opcoes = []

for opcao in opcoes:
    texto_opcao = fonte.render(opcao, True, (0, 0, 0))
    textos_opcoes.append(texto_opcao)

selecao = 0
PASTA_IMG = os.path.join(PASTA_PROJETO, "assets", "imagens")

def carregar_img(caminho, tamanho):
    return pygame.transform.scale(
        pygame.image.load(os.path.join(PASTA_IMG, caminho)), tamanho
    )

# --- 1. IMAGENS DE INTERFACE E ITENS ---
fundo = carregar_img("background/background_batalha.png", (LARGURA, ALTURA))
mochila = carregar_img("background/mochila.webp", (LARGURA, ALTURA))
barra_status_adv = carregar_img("background/barras_status_adv.png", (500, 200))
barra_status_jgd = carregar_img("background/barras_status_jgd.png", (550, 200))
interface_batalha = carregar_img("background/interface_batalha.png", (LARGURA, 450))
caixa_ataques = carregar_img("background/caixa_ataques.png", (990, 380))
pocao_img = carregar_img("itens/pocao.png", (100, 100))
cinball_img = carregar_img("itens/cinbaball.png", (100, 100))

# --- 2. DADOS DO JOGO ---
fonte = pygame.font.Font(None, 40)
duracao_branco = 500
duracao_desaparecimento = 1000

def criar_especie(tipo, hp_base, arq, tam_jgd, tam_adv, pos_jgd, pos_adv, ataques):
    return {
        "tipo": tipo,
        "hp_base": hp_base,
        "sprite_jogador": carregar_img(f"cinmons/{arq}_tras.png", (tam_jgd, tam_jgd)),
        "sprite_adversario": carregar_img(f"cinmons/{arq}_frente.png", (tam_adv, tam_adv)),
        "posicao_jogador": pos_jgd,
        "posicao_adversario": pos_adv,
        "ataques_aprendidos": {
            niv: {"nome": nome, "QR_max": qr, "dano": dano}
            for niv, (nome, qr, dano) in ataques.items()
        },
    }

atq_fogo_base = {1: ("Brasa", 25, 15), 5: ("Penas de Lava", 20, 20), 10: ("Lança-chamas", 10, 30)}
atq_agua_lula = {1: ("Nuvem Paralisante", 25, 15), 5: ("Bolhas de Energia", 20, 20), 10: ("Jato d'Agua", 10, 30), 25: ("Último Abraço", 5, 55)}
atq_grama_lagarto = {1: ("mordida", 25, 15), 5: ("chicote de vinha", 20, 20), 10: ("lança-pinho", 10, 30), 25: ("Navalha de folha", 5, 50)}

especies_cinmon = {
    "Charcabrás": criar_especie("Fogo", 15, "charcabras", 300, 200, (30, 150), (620, 50), atq_fogo_base),
    "Charcará": criar_especie("Fogo", 15, "charcara", 600, 400, (-50, 60), (530, -60), {**atq_fogo_base, 25: ("Chute em Chamas", 5, 50)}),
    "Foguará": criar_especie("Fogo", 15, "foguara", 500, 300, (-50, 70), (590, -10), {
        1: ("Brasa", 25, 15), 5: ("mordida flamejante", 20, 20), 10: ("Lança-chamas", 10, 30), 25: ("Chute em Chamas", 5, 50)
    }),
    "Vampteuth": criar_especie("Água", 17, "vampteuth", 400, 300, (0, 140), (580, -10), atq_agua_lula),
    "Teuthis": criar_especie("Água", 17, "teuthis", 600, 400, (-50, 60), (550, -40), atq_agua_lula),
    "Fúria": criar_especie("Água", 16, "furia", 500, 300, (-50, 100), (580, -10), {
        1: ("mordida", 25, 15), 5: ("Bolha", 20, 20), 10: ("Cabeçada", 10, 30), 25: ("jato d'Agua", 5, 50)
    }),
    "Lagartixe": criar_especie("Grama", 18, "lagartixe", 300, 200, (40, 200), (630, 40), atq_grama_lagarto),
    "Teiu": criar_especie("Grama", 18, "teiu", 400, 300, (-10, 150), (580, -10), atq_grama_lagarto),
    "Flormaja": criar_especie("Grama", 18, "flormaja", 300, 200, (20, 200), (630, 50), {
        1: ("polém sonífero", 25, 15), 5: ("chicote de vinha", 20, 20), 10: ("lança-pinho", 10, 30), 20: ("Navalha de folha", 5, 50)
    }),
}

# --- 3. FUNÇÕES AUXILIARES ---
def cor_hp(hp, hp_max):
    pct = hp / hp_max
    if pct > 0.5: return (40, 190, 60)
    if pct > 0.2: return (230, 190, 30)
    return (210, 40, 40)

def efeito_derrota(sprite, tempo):
    sprite = sprite.copy()
    sprite.fill((214, 222, 226), special_flags=pygame.BLEND_RGB_MAX)
    if tempo > duracao_branco:
        progresso = (tempo - duracao_branco) / duracao_desaparecimento
        sprite.set_alpha(max(0, int(255 * (1 - progresso))))
    return sprite

def ataques_disponiveis(especie, nivel):
    return [d for niv, d in especies_cinmon[especie]["ataques_aprendidos"].items() if nivel >= niv]

def chance_fugir(niv_jgd, niv_adv):
    return max(10, min(90, 50 + (niv_jgd - niv_adv) * 2))

def criar_cinmon(especie, nivel):
    hp = round(especies_cinmon[especie]["hp_base"] + 3 * nivel)
    return {"especie": especie, "nivel": nivel, "hp_max": hp, "hp": hp}

def desenhar_texto(texto, pos, cor=(0, 0, 0)):
    tela.blit(fonte.render(texto, True, cor), pos)

def desenhar_seta(x, y):
    pygame.draw.polygon(tela, (0, 0, 0), [(x, y), (x + 12, y + 7), (x, y + 14)])

def desenhar_barra_hp(hp, hp_max, x, y, largura, altura):
    pygame.draw.rect(tela, cor_hp(hp, hp_max), (x, y, largura * hp / hp_max, altura))

def atualizar_cinmon_ativo(cinmon):
    global cinmon_jogador, especie_jogador, nivel_jogador
    global ataques, qr_max, qr_ataques, dano_ataques
    global sprite_jogador, posicao_jogador, textos_ataques, texto_pergunta

    cinmon_jogador = cinmon
    especie_jogador, nivel_jogador = cinmon["especie"], cinmon["nivel"]
    dados = ataques_disponiveis(especie_jogador, nivel_jogador)
    ataques = [a["nome"] for a in dados]
    qr_max = [a["QR_max"] for a in dados]
    qr_ataques = qr_max.copy()
    dano_ataques = [a["dano"] for a in dados]
    sprite_jogador = especies_cinmon[especie_jogador]["sprite_jogador"]
    posicao_jogador = especies_cinmon[especie_jogador]["posicao_jogador"]
    textos_ataques = [fonte.render(atq, True, (0, 0, 0)) for atq in ataques]
    texto_pergunta = fonte.render(f"O que {especie_jogador} vai fazer?", True, (255, 255, 255))

def executar_turno_adversario(prefixo=""):
    global ataque_escolhido, mensagem_batalha, etapa_batalha, tela_atual, tempo_mensagem
    atqs_disp = [i for i, qr in enumerate(qr_adversario) if qr > 0]
    if atqs_disp:
        ataque_escolhido = random.choice(atqs_disp)
        qr_adversario[ataque_escolhido] -= 1
        mensagem_batalha = f"{prefixo}{especie_adversario} usou {ataques_adversario[ataque_escolhido]}!"
        etapa_batalha = "ataque_adversario"
        tempo_mensagem = pygame.time.get_ticks()
    else:
        mensagem_batalha = "O adversário não tem mais ataques!"
        etapa_batalha = "sem_ataques"
    tela_atual = "mensagem"

def desenhar_combatente(lado, sprite, pos, tempo):
    if cinmon_derrotado == lado:
        if tempo < duracao_branco + duracao_desaparecimento:
            tela.blit(efeito_derrota(sprite, tempo), pos)
    else:
        tela.blit(sprite, pos)

# --- 4. SETUP INICIAL E ESTADO ---
equipe_jogador = [criar_cinmon("Flormaja", 25)]
pc_cinmons = []
LIMITE_EQUIPE = 4
atualizar_cinmon_ativo(equipe_jogador[0])

especie_adversario, nivel_adversario = "Flormaja", 25
cinmon_adversario = criar_cinmon(especie_adversario, nivel_adversario)
dados_adv = ataques_disponiveis(especie_adversario, nivel_adversario)
ataques_adversario = [a["nome"] for a in dados_adv]
qr_adversario = [a["QR_max"] for a in dados_adv]
dano_adversario = [a["dano"] for a in dados_adv]
sprite_adversario = especies_cinmon[especie_adversario]["sprite_adversario"]
posicao_adversario = especies_cinmon[especie_adversario]["posicao_adversario"]

textos_opcoes = [fonte.render(op, True, (0, 0, 0)) for op in ["LUTAR", "MOCHILA", "CINMON", "FUGIR"]]

selecao = selecao_ataque = selecao_mochila = selecao_cinmon = 0
tela_atual = "menu"
etapa_batalha = mensagem_batalha = ""
tempo_mensagem = inicio_derrota = ataque_escolhido = 0
cinmon_derrotado = None
rodando = True

inventario = carregar_inventario()
itens_mochila = {
    "Pocao": {
        "sprite": pocao_img,
        "quantidade": inventario["Pocao"],
        "descricao": ["Recupera 30 pontos de HP", "do seu CinMon."],
    },
    "Cinballs": {
        "sprite": cinball_img,
        "quantidade": inventario["Cinballs"],
        "descricao": ["Usada para tentar capturar", "CinMons selvagens."],
    },
}

while rodando:
    for evento in pygame.event.get():
        if evento.type == pygame.QUIT:
            rodando = False

        if evento.type == pygame.KEYDOWN:
            #movimento:
            if evento.key == pygame.K_d:
                selecao = min(3, selecao + 1)

            if evento.key == pygame.K_a:
                selecao = max(0, selecao - 1)

            if evento.key == pygame.K_s:
                selecao = min(3, selecao + 2)

                if evento.key == pygame.K_RETURN:
                    if selecao_mochila == 0:
                        if itens_mochila["Pocao"]["quantidade"] <= 0:
                            mensagem_batalha = "Voce nao possui mais pocoes!"
                        elif cinmon_jogador["hp"] >= cinmon_jogador["hp_max"]:
                            mensagem_batalha = "Seu CinMon ja possui HP maximo!"
                        else:
                            cinmon_jogador["hp"] = min(cinmon_jogador["hp_max"], cinmon_jogador["hp"] + 30)
                            itens_mochila["Pocao"]["quantidade"] -= 1
                            inventario["Pocao"] = itens_mochila["Pocao"]["quantidade"]
                            salvar_inventario(inventario)
                            mensagem_batalha = f"{especie_jogador} recuperou HP!"
                            etapa_batalha = "esperando_jogador"
                        tela_atual = "mensagem"

                    elif selecao_mochila == 1:
                        if itens_mochila["Cinballs"]["quantidade"] <= 0:
                            mensagem_batalha = "Voce nao possui mais Cinballs!"
                            tela_atual = "mensagem"
                        else:
                            itens_mochila["Cinballs"]["quantidade"] -= 1
                            inventario["Cinballs"] = itens_mochila["Cinballs"]["quantidade"]
                            salvar_inventario(inventario)
                            chance_cap = 40 + int(50 * (1 - cinmon_adversario["hp"] / cinmon_adversario["hp_max"]))
                            if random.randint(1, 100) <= chance_cap:
                                novo = {
                                    "especie": especie_adversario,
                                    "nivel": nivel_adversario,
                                    "hp": cinmon_adversario["hp"],
                                    "hp_max": cinmon_adversario["hp_max"],
                                }
                                if len(equipe_jogador) < LIMITE_EQUIPE:
                                    equipe_jogador.append(novo)
                                    mensagem_batalha = f"{especie_adversario} entrou na equipe!"
                                else:
                                    pc_cinmons.append(novo)
                                    mensagem_batalha = f"{especie_adversario} foi enviado ao PC!"
                                tela_atual = "fim_batalha"
                            else:
                                mensagem_batalha = "O CinMon escapou da Cinball!"
                                etapa_batalha = "esperando_jogador"
                                tela_atual = "mensagem"

    tela.blit(fundo, (0, 0))
    largura_hp = 140 * (vampteuth_hp / vampteuth_hp_max)
    cor = cor_hp(vampteuth_hp, vampteuth_hp_max)

    largura_hp_charcara = 140 * (charcara_hp / charcara_hp_max)
    cor_charcara = cor_hp(charcara_hp, charcara_hp_max)

    pygame.draw.rect(tela, cor_charcara, (792, 330, largura_hp_charcara, 23))

    pygame.draw.rect(tela, cor, (105, 100, largura_hp, 23))
    
    tela.blit(barra_status_adv, (-10, -10))
    tela.blit(barra_status_jgd, (420, 250))
    
    tela.blit(charcara, (-50, 60))
    tela.blit(vampteuth, (580, -10))

    pygame.draw.rect(tela, (60, 60, 60), (0, 395, 980, 200))
    tela.blit(interface_batalha, (0, 105))
    tela.blit(texto, (40, 425))
    tela.blit(textos_opcoes[0], (630, 430))
    tela.blit(textos_opcoes[1], (780, 430))

    tela.blit(textos_opcoes[2], (630, 480))
    tela.blit(textos_opcoes[3], (780, 480))

    posicoes_seta = [
        (610, 438),  # LUTAR
        (760, 438),  # MOCHILA
        (610, 488),  # CINMON
        (760, 488)   # FUGIR
        ]

    elif etapa_batalha == "ataque_adversario" and pygame.time.get_ticks() - tempo_mensagem >= 1000:
        cinmon_jogador["hp"] = max(0, cinmon_jogador["hp"] - dano_adversario[ataque_escolhido])
        if cinmon_jogador["hp"] == 0:
            mensagem_batalha = f"{especie_jogador} foi derrotado!"
            cinmon_derrotado, etapa_batalha = "jogador", "animacao_derrota"
            inicio_derrota = pygame.time.get_ticks()
            tela_atual = "fim_batalha"
        else:
            etapa_batalha, tela_atual = "", "menu"

    # --- 6. RENDERIZAÇÃO ---
    if tela_atual == "cinmon":
        tela.blit(fundo, (0, 0))

        if equipe_jogador:
            sel = equipe_jogador[selecao_cinmon]
            desenhar_texto(sel["especie"], (45, 75))
            tela.blit(pygame.transform.scale(especies_cinmon[sel["especie"]]["sprite_adversario"], (140, 140)), (65, 125))
            desenhar_texto(f"{sel['hp']}/{sel['hp_max']}", (205, 235))
            desenhar_barra_hp(sel["hp"], sel["hp_max"], 205, 260, 160, 15)

            outros = [c for i, c in enumerate(equipe_jogador) if i != selecao_cinmon]
            for cinmon, (x, y) in zip(outros[:3], [(440, 75), (440, 180), (440, 285)]):
                desenhar_texto(cinmon["especie"], (x + 80, y + 15))
                tela.blit(pygame.transform.scale(especies_cinmon[cinmon["especie"]]["sprite_adversario"], (75, 75)), (x, y))
                desenhar_texto(f"{cinmon['hp']}/{cinmon['hp_max']}", (x + 300, y + 15))
                desenhar_barra_hp(cinmon["hp"], cinmon["hp_max"], x + 300, y + 50, 140, 12)

        desenhar_texto("A/D: SELECIONAR     ENTER: TROCAR     ESC: VOLTAR", (25, 495))

    elif tela_atual == "mochila":
        tela.blit(mochila, (0, 0))

        for i, (nome, (x, y)) in enumerate(zip(["Pocao", "Cinballs"], [(380, 50), (380, 100)])):
            item = itens_mochila[nome]
            desenhar_texto(nome, (x, y))
            desenhar_texto(f"x {item['quantidade']}", (x + 400, y))

            if selecao_mochila == i:
                desenhar_seta(x - 17, y + 8)
                tela.blit(item["sprite"], (35, 410))
                for j, linha in enumerate(item["descricao"]):
                    desenhar_texto(linha, (220, 430 + j * 40))

        desenhar_texto("W/A/S/D: SELECIONAR     ESC: VOLTAR", (25, 515))

    else:
        tela.blit(fundo, (0, 0))
        desenhar_barra_hp(cinmon_jogador["hp"], cinmon_jogador["hp_max"], 792, 330, 140, 23)
        desenhar_barra_hp(cinmon_adversario["hp"], cinmon_adversario["hp_max"], 105, 100, 140, 23)
        tela.blit(barra_status_adv, (-10, -10))
        tela.blit(barra_status_jgd, (420, 250))

        tempo_derrota = pygame.time.get_ticks() - inicio_derrota
        desenhar_combatente("jogador", sprite_jogador, posicao_jogador, tempo_derrota)
        desenhar_combatente("adversario", sprite_adversario, posicao_adversario, tempo_derrota)

        pygame.draw.rect(tela, (0, 0, 0), (0, 395, 990, 210))

        if tela_atual == "ataques":
            tela.blit(caixa_ataques, (-10, 210))
            pos_txt = [(50, 425), (350, 425), (50, 480), (350, 480)]
            pos_seta = [(30, 433), (330, 433), (30, 488), (330, 488)]

            for txt, pos in zip(textos_ataques, pos_txt):
                tela.blit(txt, pos)

            if ataques:
                desenhar_seta(*pos_seta[selecao_ataque])
                desenhar_texto(f"QR: {qr_ataques[selecao_ataque]}/{qr_max[selecao_ataque]}", (730, 425))
                desenhar_texto(f"TIPO: {especies_cinmon[especie_jogador]['tipo'].upper()}", (730, 480))
        else:
            tela.blit(interface_batalha, (0, 105))
            if tela_atual == "menu":
                tela.blit(texto_pergunta, (40, 425))
                pos_txt = [(630, 430), (780, 430), (630, 480), (780, 480)]
                pos_seta = [(610, 438), (760, 438), (610, 488), (760, 488)]

                for txt, pos in zip(textos_opcoes, pos_txt):
                    tela.blit(txt, pos)
                desenhar_seta(*pos_seta[selecao])
            else:
                desenhar_texto(mensagem_batalha, (40, 425), (255, 255, 255))
                if tela_atual == "mensagem":
                    desenhar_texto("ENTER: CONTINUAR", (700, 500), (255, 255, 255))

    pygame.draw.polygon(tela, (0, 0, 0), [
        (x, y),
        (x + 12, y + 7),
        (x, y + 14)
    ])
    pygame.display.flip()
    relogio.tick(60)

pygame.quit()