import pygame
import os
import json
import random

LARGURA, ALTURA = 970, 550

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
SAVE_PATH = os.path.join(BASE_DIR, "save_cinmon.json")
PASTA_IMG = os.path.join(os.path.dirname(BASE_DIR), "assets", "imagens")
PASTA_PERSONAGENS = os.path.join(os.path.dirname(BASE_DIR), "assets","imagens", "personagens")

duracao_branco = 500
duracao_desaparecimento = 1000
duracao_aparecimento = 500
LIMITE_EQUIPE = 4

EVOLUCOES = {
    "Charcabrás": ("Charcará", 20),
    "Teuthis": ("Vampteuth", 20),
    "Lagartixe": ("Teiu", 20),
}

# --- 1. DADOS DAS ESPÉCIES ---
def criar_especie(tipo, hp_base, arq, tam_jgd, tam_adv, pos_jgd, pos_adv, ataques):
    return {
        "tipo": tipo,
        "hp_base": hp_base,
        "arq": arq,
        "tam_jgd": tam_jgd,
        "tam_adv": tam_adv,
        "sprite_jogador": None,
        "sprite_adversario": None,
        "posicao_jogador": pos_jgd,
        "posicao_adversario": pos_adv,
        "ataques_aprendidos": {
            niv: {"nome": nome, "QR_max": qr, "dano": dano}
            for niv, (nome, qr, dano) in ataques.items()
        },
    }

atq_fogo_base = {
    1: ("Brasa", 25, 15),
    5: ("Penas de Lava", 20, 20),
    10: ("Lança-chamas", 10, 30),
}
atq_agua_lula = {
    1: ("Nuvem Paralisante", 25, 15),
    5: ("Bolhas de Energia", 20, 20),
    10: ("Jato d'Agua", 10, 30),
    25: ("Último Abraço", 5, 55),
}
atq_grama_lagarto = {
    1: ("mordida", 25, 15),
    5: ("chicote de vinha", 20, 20),
    10: ("lança-pinho", 10, 30),
    25: ("Navalha de folha", 5, 50),
}

especies_cinmon = {
    "Charcabrás": criar_especie("Fogo", 15, "charcabras", 300, 200, (30, 150), (620, 50), {
        **atq_fogo_base, 25: ("Chute em Chamas", 5, 50)
    }),
    "Charcará": criar_especie("Fogo", 15, "charcara", 600, 400, (-50, 60), (530, -60), {
        **atq_fogo_base, 25: ("Chute em Chamas", 5, 50)
    }),
    "Foguará": criar_especie("Fogo", 15, "foguara", 500, 300, (-50, 70), (590, -10), {
        1: ("Brasa", 25, 15), 5: ("mordida flamejante", 20, 20),
        10: ("Lança-chamas", 10, 30), 25: ("Chute em Chamas", 5, 50),
    }),
    "Vampteuth": criar_especie("Água", 17, "vampteuth", 400, 300, (0, 140), (580, -10), atq_agua_lula),
    "Teuthis": criar_especie("Água", 17, "teuthis", 600, 400, (-50, 60), (550, -40), atq_agua_lula),
    "Fúria": criar_especie("Água", 16, "furia", 500, 300, (-50, 100), (580, -10), {
        1: ("mordida", 25, 15), 5: ("Bolha", 20, 20),
        10: ("Cabeçada", 10, 30), 25: ("jato d'Agua", 5, 50),
    }),
    "Lagartixe": criar_especie("Grama", 18, "lagartixe", 300, 200, (40, 200), (630, 40), atq_grama_lagarto),
    "Teiu": criar_especie("Grama", 18, "teiu", 400, 300, (-10, 150), (580, -10), atq_grama_lagarto),
    "Flormaja": criar_especie("Grama", 18, "flormaja", 300, 200, (20, 200), (630, 50), {
        1: ("polém sonífero", 25, 15), 5: ("chicote de vinha", 20, 20),
        10: ("lança-pinho", 10, 30), 20: ("Navalha de folha", 5, 50),
    }),
}

# --- 2. RECURSOS VISUAIS (CARREGADOS AO INICIAR A BATALHA) ---
_recursos_carregados = False
tela = None

fundo = mochila = barra_status_adv = barra_status_jgd = None
interface_batalha = caixa_ataques = tela_cinmon = None
pocao_img = cinball_img = None
raissa_img = None
lyoda_img = None
fonte = fonte_media = fonte_pequena = None
textos_opcoes = []
som_botao = None


def tocar_som_botao():
    global som_botao
    if som_botao is None:
        caminho = os.path.join(
            os.path.dirname(BASE_DIR), "assets", "sons", "Button_click.mp3"
        )
        som_botao = pygame.mixer.Sound(caminho)
        som_botao.set_volume(0.2)
    som_botao.play()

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
    global raissa_img, lyoda_img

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

    raissa_img = pygame.image.load(os.path.join(PASTA_PERSONAGENS, "raissa_batalha.png")).convert_alpha()
    lyoda_img = pygame.image.load(os.path.join(PASTA_PERSONAGENS, "lyoda_batalha.png")).convert_alpha()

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

def efeito_aparicao(sprite, tempo):
    if tempo < duracao_aparecimento:
        progresso = tempo / duracao_aparecimento
        surf = tingir_branco(sprite, 1.0)
        surf.set_alpha(max(0, min(255, int(255 * progresso))))
        return surf
    elif tempo < duracao_aparecimento + duracao_branco:
        progresso = (tempo - duracao_aparecimento) / duracao_branco
        intensidade = max(0.0, 1.0 - progresso)
        return tingir_branco(sprite, intensidade)
    return sprite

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

def criar_equipe_selvagem(nivel_ref=3):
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
        criar_cinmon("Fúria", 4),
        criar_cinmon("Teuthis", 6),
    ]

def criar_equipe_lyoda(inicial):
    # Tipo da equipe do Professor Lyoda depende do inicial escolhido pelo jogador
    tipo_inicial = especies_cinmon[inicial]["tipo"]
    if tipo_inicial == "Grama":
        return [
            criar_cinmon("Foguará", 7),
            criar_cinmon("Charcará", 8),
            criar_cinmon("Charcabrás", 10   ),
        ]
    elif tipo_inicial == "Água":
        return [
            criar_cinmon("Flormaja", 7),
            criar_cinmon("Lagartixe", 8),
            criar_cinmon("Teiu", 10),
        ]
    else:
        return [
            criar_cinmon("Fúria", 7),
            criar_cinmon("Teuthis", 8),
            criar_cinmon("Vampteuth", 10),
        ]

# --- 5. SAVE / LOAD E CURA ---
itens_mochila = {
    "Pocao": {
        "sprite": None,
        "quantidade": 3,
        "descricao": ["Recupera 30 pontos de HP", "do seu CinMon."],
    },
    "Cinballs": {
        "sprite": None,
        "quantidade": 5,
        "descricao": ["Usada para tentar capturar", "CinMons selvagens."],
    },
}

inicial_escolhido = None
equipe_jogador = []
pc_cinmons = []

def salvar_jogo():
    dados = {
        "inicial_escolhido": inicial_escolhido,
        "equipe_jogador": equipe_jogador,
        "pc_cinmons": pc_cinmons,
        "itens_mochila": {
            nome: info["quantidade"] for nome, info in itens_mochila.items()
        },
    }
    with open(SAVE_PATH, "w", encoding="utf-8") as arq:
        json.dump(dados, arq, ensure_ascii=False, indent=2)

def carregar_jogo():
    global inicial_escolhido, equipe_jogador, pc_cinmons
    if not os.path.exists(SAVE_PATH):
        return False
    try:
        with open(SAVE_PATH, "r", encoding="utf-8") as arq:
            dados = json.load(arq)
        inicial_escolhido = dados.get("inicial_escolhido")
        equipe_jogador = dados.get("equipe_jogador", [])
        pc_cinmons = dados.get("pc_cinmons", [])

        for c in equipe_jogador + pc_cinmons:
            sincronizar_qr(c)

        itens_salvos = dados.get("itens_mochila", {})
        for nome in itens_mochila:
            if nome in itens_salvos:
                itens_mochila[nome]["quantidade"] = itens_salvos[nome]

        return bool(equipe_jogador)
    except Exception:
        return False

def curar_equipe(equipe=None):
    alvo = equipe if equipe is not None else equipe_jogador
    for c in alvo:
        c["hp"] = c["hp_max"]
        dados = ataques_disponiveis(c["especie"], c["nivel"])
        c["qr_ataques"] = [a["QR_max"] for a in dados]
    if alvo is equipe_jogador and equipe_jogador:
        salvar_jogo()

# --- 6. ESTADO E GERENCIAMENTO DA BATALHA ---
cinmon_jogador = None
especie_jogador = ""
nivel_jogador = 1
ataques = []
qr_max = []
qr_ataques = []
dano_ataques = []
sprite_jogador = None
posicao_jogador = (0, 0)
textos_ataques = []
texto_pergunta = None

# INTRODUÇÃO DOS TREINADORES
sprite_treinador = None
inicio_entrada_treinador = 0
fase_intro = ""
indice_dialogo = 0
dialogos_treinador = []

tipo_batalha = "selvagem"
nome_treinador = ""
equipe_adversario = []
indice_adversario = 0
cinmon_adversario = None
especie_adversario = ""
nivel_adversario = 1
ataques_adversario = []
qr_adversario = []
dano_adversario = []
sprite_adversario = None
posicao_adversario = (0, 0)

selecao = selecao_ataque = selecao_mochila = selecao_cinmon = 0
tela_atual = "mensagem"
etapa_batalha = mensagem_batalha = ""
tempo_mensagem = inicio_derrota = ataque_escolhido = 0
cinmon_derrotado = None
inicio_aparicao = {"jogador": None, "adversario": None}

evolucao_pendente = None
inicio_evolucao = 0
evo_antiga = evo_nova = ""
evo_sprite_antigo = evo_sprite_novo = None

def iniciar_aparicao(*lados):
    agora = pygame.time.get_ticks()
    for lado in lados:
        inicio_aparicao[lado] = agora

def atualizar_cinmon_ativo(cinmon):
    global cinmon_jogador, especie_jogador, nivel_jogador
    global ataques, qr_max, qr_ataques, dano_ataques
    global sprite_jogador, posicao_jogador, textos_ataques, texto_pergunta

    sincronizar_qr(cinmon)
    cinmon_jogador = cinmon
    especie_jogador, nivel_jogador = cinmon["especie"], cinmon["nivel"]
    dados = ataques_disponiveis(especie_jogador, nivel_jogador)
    ataques = [a["nome"] for a in dados]
    qr_max = [a["QR_max"] for a in dados]
    qr_ataques = cinmon["qr_ataques"]
    dano_ataques = [a["dano"] for a in dados]
    sprite_jogador = especies_cinmon[especie_jogador]["sprite_jogador"]
    posicao_jogador = especies_cinmon[especie_jogador]["posicao_jogador"]
    textos_ataques = [fonte.render(atq, True, (0, 0, 0)) for atq in ataques]
    texto_pergunta = fonte.render(f"O que {especie_jogador} vai fazer?", True, (255, 255, 255))

def carregar_adversario_atual():
    global cinmon_adversario, especie_adversario, nivel_adversario
    global ataques_adversario, qr_adversario, dano_adversario
    global sprite_adversario, posicao_adversario

    cinmon_adversario = equipe_adversario[indice_adversario]
    sincronizar_qr(cinmon_adversario)
    especie_adversario = cinmon_adversario["especie"]
    nivel_adversario = cinmon_adversario["nivel"]
    dados_adv = ataques_disponiveis(especie_adversario, nivel_adversario)
    ataques_adversario = [a["nome"] for a in dados_adv]
    qr_adversario = cinmon_adversario["qr_ataques"]
    dano_adversario = [a["dano"] for a in dados_adv]
    sprite_adversario = especies_cinmon[especie_adversario]["sprite_adversario"]
    posicao_adversario = especies_cinmon[especie_adversario]["posicao_adversario"]

def preparar_primeiro_vivo():
    for i, c in enumerate(equipe_jogador):
        if c["hp"] > 0:
            if i != 0:
                equipe_jogador[0], equipe_jogador[i] = equipe_jogador[i], equipe_jogador[0]
            atualizar_cinmon_ativo(equipe_jogador[0])
            return True
    return False

def iniciar_intro_treinador():
    global sprite_treinador, inicio_entrada_treinador
    global fase_intro, indice_dialogo, dialogos_treinador
    global tela_atual
    global sprite_treinador
    global dialogos_treinador
    global inicio_entrada_treinador
    global fase_intro
    global indice_dialogo
    global tela_atual

    if nome_treinador == "Raissa":
        sprite_treinador = raissa_img

        dialogos_treinador = [
            "Ora, ora! Temos um desafiante!",
            "Vamos ver se você consegue me vencer!"
        ]

    else:
        sprite_treinador = lyoda_img

        dialogos_treinador = [
            "Então você chegou até aqui...",
            "Vamos testar suas habilidades!"
        ]

    # Redimensiona mantendo a proporção original
    altura = 250 
    largura = int(sprite_treinador.get_width() * altura / sprite_treinador.get_height())

    sprite_treinador = pygame.transform.smoothscale(
        sprite_treinador, (largura, altura)
    )

    inicio_entrada_treinador = pygame.time.get_ticks()
    fase_intro = "entrada"
    indice_dialogo = 0
    tela_atual = "intro_treinador"

def iniciar_batalha(tipo, adversarios, treinador=""):
    global tipo_batalha, nome_treinador, equipe_adversario, indice_adversario
    global tela_atual, etapa_batalha, mensagem_batalha, cinmon_derrotado
    global selecao, selecao_ataque, selecao_mochila, selecao_cinmon, evolucao_pendente
    curar_equipe() #retirar

    if not preparar_primeiro_vivo():
        return False

    tipo_batalha = tipo
    nome_treinador = treinador
    equipe_adversario = adversarios
    indice_adversario = 0
    carregar_adversario_atual()

    cinmon_derrotado = None
    inicio_aparicao["jogador"] = None
    inicio_aparicao["adversario"] = None
    evolucao_pendente = None
    selecao = selecao_ataque = selecao_mochila = selecao_cinmon = 0

    if tipo_batalha == "treinador":
        iniciar_intro_treinador()
    else:
        iniciar_aparicao("jogador", "adversario")
        mensagem_batalha = f"Um {especie_adversario} selvagem apareceu!"
        etapa_batalha = ""
        tela_atual = "mensagem"
    return True


def conceder_xp(cinmon, ganho_niveis):
    global evolucao_pendente

    cinmon["xp"] = round(cinmon["xp"] + ganho_niveis, 2)
    subiu = False

    while cinmon["xp"] >= 1.0:
        cinmon["xp"] = round(cinmon["xp"] - 1.0, 2)
        cinmon["nivel"] += 1
        subiu = True

        hp_antigo = cinmon["hp_max"]
        novo_hp = round(especies_cinmon[cinmon["especie"]]["hp_base"] + 3 * cinmon["nivel"])
        cinmon["hp_max"] = novo_hp
        cinmon["hp"] = min(novo_hp, cinmon["hp"] + max(0, novo_hp - hp_antigo))
        sincronizar_qr(cinmon)

    if cinmon["especie"] in EVOLUCOES:
        nova_especie, nivel_evo = EVOLUCOES[cinmon["especie"]]

        if cinmon["nivel"] >= nivel_evo:
            especie_antiga = cinmon["especie"]

            # NÃO muda a espécie ainda!
            # Apenas registra que existe uma evolução pendente.
            evolucao_pendente = (especie_antiga, nova_especie, cinmon)

    if cinmon is cinmon_jogador:
        atualizar_cinmon_ativo(cinmon)

    salvar_jogo()
    return subiu



def iniciar_animacao_evolucao():
    global tela_atual, inicio_evolucao, evo_antiga, evo_nova
    global evo_sprite_antigo, evo_sprite_novo, evolucao_pendente

    evo_antiga, evo_nova, cinmon_evoluindo = evolucao_pendente
    evolucao_pendente = None

    evo_sprite_antigo = pygame.transform.scale(
        especies_cinmon[evo_antiga]["sprite_adversario"], (280, 280)
    )

    evo_sprite_novo = pygame.transform.scale(
        especies_cinmon[evo_nova]["sprite_adversario"], (280, 280)
    )

    inicio_evolucao = pygame.time.get_ticks()
    tela_atual = "evolucao"


def finalizar_evolucao():
    global cinmon_jogador

    # Encontra o CinMon que está evoluindo
    cinmon = cinmon_jogador

    cinmon["especie"] = evo_nova

    # Atualiza o HP máximo da nova espécie
    novo_hp = round(
        especies_cinmon[evo_nova]["hp_base"] + 3 * cinmon["nivel"]
    )

    hp_antigo = cinmon["hp_max"]
    cinmon["hp_max"] = novo_hp
    cinmon["hp"] = min(
        novo_hp,
        cinmon["hp"] + max(0, novo_hp - hp_antigo)
    )

    # Atualiza os ataques disponíveis
    dados_novos = ataques_disponiveis(evo_nova, cinmon["nivel"])
    cinmon["qr_ataques"] = [a["QR_max"] for a in dados_novos]

    # Atualiza o sprite e os dados da batalha
    atualizar_cinmon_ativo(cinmon)

    salvar_jogo()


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
    elif inicio_aparicao[lado] is not None:
        tempo_aparicao = pygame.time.get_ticks() - inicio_aparicao[lado]
        if tempo_aparicao < duracao_aparecimento + duracao_branco:
            tela.blit(efeito_aparicao(sprite, tempo_aparicao), pos)
        else:
            inicio_aparicao[lado] = None
            tela.blit(sprite, pos)
    else:
        tela.blit(sprite, pos)

# --- 7. LOOP DE BATALHA (CHAMADO PELO JOGO PRINCIPAL) ---
def executar_batalha(
    tipo,
    adversarios,
    treinador="",
    equipe_jgd=None,
    inicial=None,
    tela_externa=None,
    relogio_externo=None,
):
    global tela, equipe_jogador, inicial_escolhido
    global tela_atual, etapa_batalha, mensagem_batalha
    global selecao, selecao_ataque, selecao_mochila, selecao_cinmon
    global tempo_mensagem, inicio_derrota, cinmon_derrotado, indice_adversario
    global fase_intro, indice_dialogo

    if not pygame.get_init():
        pygame.init()

    tela_exibicao = tela_externa or pygame.display.get_surface()
    if tela_exibicao is None:
        tela_exibicao = pygame.display.set_mode((LARGURA, ALTURA))
        pygame.display.set_caption("CINMON")

    tela = pygame.Surface((LARGURA, ALTURA))
    relogio = relogio_externo or pygame.time.Clock()
    carregar_recursos()

    if equipe_jgd is not None:
        equipe_jogador = equipe_jgd
        for c in equipe_jogador:
            sincronizar_qr(c)
        if inicial is not None:
            inicial_escolhido = inicial
        elif inicial_escolhido is None and equipe_jogador:
            inicial_escolhido = equipe_jogador[0]["especie"]
    else:
        if not equipe_jogador:
            if not carregar_jogo():
                inicial_escolhido = inicial or "Charcará"
                equipe_jogador = criar_equipe_jogador_padrao(inicial_escolhido)
        if inicial is not None:
            inicial_escolhido = inicial

    if not iniciar_batalha(tipo, adversarios, treinador):
        return "sem_cinmon_vivo"

    resultado_batalha = None
    em_batalha = True

    while em_batalha:
        for evento in pygame.event.get():
            if evento.type == pygame.QUIT:
                if equipe_jogador:
                    salvar_jogo()
                resultado_batalha = "sair"
                em_batalha = False

            if evento.type == pygame.KEYDOWN:
                if evento.key in (
                    pygame.K_RETURN,
                    pygame.K_ESCAPE,
                    pygame.K_UP,
                    pygame.K_DOWN,
                    pygame.K_LEFT,
                    pygame.K_RIGHT,
                    pygame.K_w,
                    pygame.K_a,
                    pygame.K_s,
                    pygame.K_d,
                ):
                    tocar_som_botao()

                                # --- INTRODUÇÃO DO TREINADOR ---
                if tela_atual == "intro_treinador":

                    if evento.key == pygame.K_RETURN:

                        if fase_intro == "fala":
                            indice_dialogo += 1

                            if indice_dialogo >= len(dialogos_treinador):
                                fase_intro = "envio"

                        elif fase_intro == "envio":
                            iniciar_aparicao("jogador", "adversario")
                            mensagem_batalha = (
                                f"{nome_treinador} enviou {especie_adversario}!"
                            )
                            tela_atual = "mensagem"
                            etapa_batalha = ""

                    continue
                # --- MENU DE BATALHA ---
                if tela_atual == "menu":
                    if evento.key == pygame.K_d:
                        selecao = min(3, selecao + 1)
                    if evento.key == pygame.K_a:
                        selecao = max(0, selecao - 1)
                    if evento.key == pygame.K_s:
                        selecao = min(3, selecao + 2)
                    if evento.key == pygame.K_w:
                        selecao = max(0, selecao - 2)

                    if evento.key == pygame.K_RETURN:
                        if selecao == 0:
                            tela_atual, selecao_ataque = "ataques", 0
                        elif selecao == 1:
                            tela_atual, selecao_mochila = "mochila", 0
                        elif selecao == 2:
                            tela_atual, selecao_cinmon = "cinmon", 0
                        elif selecao == 3:
                            if tipo_batalha == "treinador":
                                mensagem_batalha = "É impossível fugir de uma batalha contra treinador!"
                                etapa_batalha = ""
                                tela_atual = "mensagem"
                            elif random.randint(1, 100) <= chance_fugir(nivel_jogador, nivel_adversario):
                                salvar_jogo()
                                mensagem_batalha = f"{especie_jogador} conseguiu fugir!"
                                resultado_batalha = "fuga"
                                tela_atual = "fim_batalha"
                            else:
                                executar_turno_adversario("Não conseguiu fugir! ")

                # --- MOCHILA ---
                elif tela_atual == "mochila":
                    if evento.key in (pygame.K_s, pygame.K_d):
                        selecao_mochila = min(1, selecao_mochila + 1)
                    if evento.key in (pygame.K_w, pygame.K_a):
                        selecao_mochila = max(0, selecao_mochila - 1)
                    if evento.key == pygame.K_ESCAPE:
                        tela_atual = "menu"

                    if evento.key == pygame.K_RETURN:
                        if selecao_mochila == 0:
                            if itens_mochila["Pocao"]["quantidade"] <= 0:
                                mensagem_batalha = "Você não possui mais poções!"
                                etapa_batalha = ""
                            elif cinmon_jogador["hp"] >= cinmon_jogador["hp_max"]:
                                mensagem_batalha = "Seu CinMon já possui HP máximo!"
                                etapa_batalha = ""
                            else:
                                cinmon_jogador["hp"] = min(cinmon_jogador["hp_max"], cinmon_jogador["hp"] + 30)
                                itens_mochila["Pocao"]["quantidade"] -= 1
                                salvar_jogo()
                                mensagem_batalha = f"{especie_jogador} recuperou HP!"
                                etapa_batalha = "esperando_jogador"
                            tela_atual = "mensagem"

                        elif selecao_mochila == 1:
                            if tipo_batalha != "selvagem":
                                mensagem_batalha = "Você não pode capturar o CinMon de um treinador!"
                                etapa_batalha = ""
                                tela_atual = "mensagem"
                            elif itens_mochila["Cinballs"]["quantidade"] <= 0:
                                mensagem_batalha = "Você não possui mais Cinballs!"
                                etapa_batalha = ""
                                tela_atual = "mensagem"
                            else:
                                itens_mochila["Cinballs"]["quantidade"] -= 1
                                chance_cap = 40 + int(50 * (1 - cinmon_adversario["hp"] / cinmon_adversario["hp_max"]))
                                if random.randint(1, 100) <= chance_cap:

                                    if len(equipe_jogador) >= LIMITE_EQUIPE:
                                        salvar_jogo()
                                        mensagem_batalha = "Você já possui 4 CinMons! Não pode capturar outro."
                                        etapa_batalha = "esperando_jogador"
                                        tela_atual = "mensagem"

                                    else:
                                        novo = {
                                        "especie": especie_adversario,
                                        "nivel": nivel_adversario,
                                        "xp": 0.0,
                                        "hp": cinmon_adversario["hp"],
                                        "hp_max": cinmon_adversario["hp_max"],
                                        "qr_ataques": qr_adversario.copy(),
                                    }
                                        equipe_jogador.append(novo)

                                        subiu = conceder_xp(cinmon_jogador, 0.5)
                                        extra = f" {especie_jogador} subiu para o Nv.{cinmon_jogador['nivel']}!" if subiu else " (+0.5 XP)"

                                        mensagem_batalha = f"{especie_adversario} entrou na sua equipe!{extra}"
                                        resultado_batalha = "captura"
                                        tela_atual = "fim_batalha"

                                else:
                                    salvar_jogo()
                                    mensagem_batalha = "O CinMon escapou da Cinball!"
                                    etapa_batalha = "esperando_jogador"
                                    tela_atual = "mensagem"

                # --- SELEÇÃO DE CINMON ---
                elif tela_atual == "cinmon":
                    if evento.key == pygame.K_d:
                        selecao_cinmon = (selecao_cinmon + 1) % len(equipe_jogador)
                    if evento.key == pygame.K_a:
                        selecao_cinmon = (selecao_cinmon - 1) % len(equipe_jogador)
                    if evento.key == pygame.K_ESCAPE and etapa_batalha != "troca_forcada":
                        tela_atual = "menu"

                    if evento.key == pygame.K_RETURN:
                        if equipe_jogador[selecao_cinmon]["hp"] <= 0:
                            mensagem_batalha = "Este CinMon está sem HP!"
                            if etapa_batalha != "troca_forcada":
                                etapa_batalha = ""
                            tela_atual = "mensagem"
                        elif selecao_cinmon == 0:
                            if etapa_batalha != "troca_forcada":
                                tela_atual = "menu"
                        else:
                            forcada = (etapa_batalha == "troca_forcada")
                            equipe_jogador[0], equipe_jogador[selecao_cinmon] = equipe_jogador[selecao_cinmon], equipe_jogador[0]
                            atualizar_cinmon_ativo(equipe_jogador[0])
                            cinmon_derrotado = None
                            iniciar_aparicao("jogador")
                            selecao_ataque = 0
                            salvar_jogo()
                            mensagem_batalha = f"Vai, {especie_jogador}!"
                            etapa_batalha = "" if forcada else "esperando_jogador"
                            tela_atual = "mensagem"
                            tempo_mensagem = pygame.time.get_ticks()

                # --- ATAQUES ---
                elif tela_atual == "ataques":
                    if evento.key == pygame.K_ESCAPE:
                        tela_atual = "menu"
                    if evento.key == pygame.K_d and selecao_ataque % 2 == 0:
                        selecao_ataque += 1
                    if evento.key == pygame.K_a and selecao_ataque % 2 == 1:
                        selecao_ataque -= 1
                    if evento.key == pygame.K_s and selecao_ataque < 2:
                        selecao_ataque += 2
                    if evento.key == pygame.K_w and selecao_ataque >= 2:
                        selecao_ataque -= 2
                    if ataques:
                        selecao_ataque = min(selecao_ataque, len(ataques) - 1)

                    if evento.key == pygame.K_RETURN and ataques and qr_ataques[selecao_ataque] > 0:
                        qr_ataques[selecao_ataque] -= 1
                        mensagem_batalha = f"{especie_jogador} usou {ataques[selecao_ataque]}!"
                        etapa_batalha, tela_atual = "ataque_jogador", "mensagem"
                        tempo_mensagem = pygame.time.get_ticks()

                # --- MENSAGEM ---
                elif tela_atual == "mensagem" and evento.key == pygame.K_RETURN:
                    if etapa_batalha == "esperando_jogador":
                        executar_turno_adversario()
                    elif etapa_batalha == "proximo_adversario":
                        indice_adversario += 1
                        carregar_adversario_atual()
                        cinmon_derrotado = None
                        iniciar_aparicao("adversario")
                        mensagem_batalha = f"{nome_treinador} enviou {especie_adversario}!"
                        etapa_batalha = ""
                    elif etapa_batalha == "troca_forcada":
                        selecao_cinmon = 0
                        tela_atual = "cinmon"
                    elif etapa_batalha in ("sem_ataques", ""):
                        tela_atual, etapa_batalha = "menu", ""

                # --- FIM DE BATALHA ---
                elif tela_atual == "fim_batalha" and evento.key == pygame.K_RETURN:
                    cinmon_derrotado = None
                    etapa_batalha = ""
                    if evolucao_pendente is not None:
                        iniciar_animacao_evolucao()
                    else:
                        em_batalha = False

                # --- ANIMAÇÃO DE EVOLUÇÃO ---
                elif tela_atual == "evolucao" and evento.key == pygame.K_RETURN:
                    if pygame.time.get_ticks() - inicio_evolucao >= 2600:
                        finalizar_evolucao()
                        em_batalha = False

        # --- LÓGICA DE TEMPO (APLICAÇÃO DE DANO) ---
        if etapa_batalha == "ataque_jogador" and pygame.time.get_ticks() - tempo_mensagem >= 1000:
            cinmon_adversario["hp"] = max(0, cinmon_adversario["hp"] - dano_ataques[selecao_ataque])
            if cinmon_adversario["hp"] == 0:
                cinmon_derrotado = "adversario"
                inicio_derrota = pygame.time.get_ticks()

                if indice_adversario + 1 < len(equipe_adversario):
                    mensagem_batalha = f"{especie_adversario} foi derrotado!"
                    etapa_batalha = "proximo_adversario"
                    tela_atual = "mensagem"
                else:
                    subiu = conceder_xp(cinmon_jogador, 1.0)
                    alvo = f"{nome_treinador} foi derrotado" if tipo_batalha == "treinador" else f"{especie_adversario} foi derrotado"
                    extra = f" {especie_jogador} foi para o Nv.{cinmon_jogador['nivel']}!" if subiu else ""
                    mensagem_batalha = f"{alvo}! (+1 XP){extra}"
                    etapa_batalha = "animacao_derrota"
                    resultado_batalha = "vitoria"
                    tela_atual = "fim_batalha"
            else:
                etapa_batalha = "esperando_jogador"

        elif etapa_batalha == "ataque_adversario" and pygame.time.get_ticks() - tempo_mensagem >= 1000:
            cinmon_jogador["hp"] = max(0, cinmon_jogador["hp"] - dano_adversario[ataque_escolhido])
            if cinmon_jogador["hp"] == 0:
                cinmon_derrotado = "jogador"
                inicio_derrota = pygame.time.get_ticks()
                salvar_jogo()

                if any(c["hp"] > 0 for c in equipe_jogador):
                    mensagem_batalha = f"{especie_jogador} foi derrotado! Escolha outro CinMon."
                    etapa_batalha = "troca_forcada"
                    tela_atual = "mensagem"
                else:
                    mensagem_batalha = "Todos os seus CinMons foram derrotados!"
                    etapa_batalha = "animacao_derrota"
                    resultado_batalha = "derrota"
                    tela_atual = "fim_batalha"
            else:
                etapa_batalha, tela_atual = "", "menu"

        # --- RENDERIZAÇÃO ---
        if tela_atual == "intro_treinador":

            tela.blit(fundo, (0, 0))

            tempo_intro = pygame.time.get_ticks() - inicio_entrada_treinador

            # FASE 1: ENTRADA DO TREINADOR
            if fase_intro == "entrada":

                duracao_entrada = 900

                progresso = min(1, tempo_intro / duracao_entrada)

                largura = sprite_treinador.get_width()

                x_inicial = LARGURA
                x_final = LARGURA - largura - 120

                x = x_inicial + (x_final - x_inicial) * progresso

                tela.blit(sprite_treinador, (int(x), -10))

                if progresso >= 1:
                    fase_intro = "fala"

            # FASE 2: DIÁLOGO
            else:

                tela.blit(
                    sprite_treinador,
                    (LARGURA - sprite_treinador.get_width() - 120, -10)
                )

                tela.blit(interface_batalha, (0, 105))

                if fase_intro == "fala":
                    texto = dialogos_treinador[indice_dialogo]

                    desenhar_texto(
                        f"{nome_treinador}:",
                        (30, 430),
                        (255, 220, 100),
                        fonte_media
                    )

                    desenhar_texto(
                        texto,
                        (30, 468),
                        (255, 255, 255),
                        fonte_media
                    )

                elif fase_intro == "envio":

                    desenhar_texto(
                        f"{nome_treinador} enviou {especie_adversario}!",
                        (30, 445),
                        (255, 255, 255),
                        fonte_media
                    )

        elif tela_atual == "evolucao":
            tela.fill((140, 210, 255))
            t_evo = pygame.time.get_ticks() - inicio_evolucao
            pos_centro = (LARGURA // 2 - 140, ALTURA // 2 - 175)

            if t_evo < 1800:
                intensidade = t_evo / 1800.0
                tela.blit(tingir_branco(evo_sprite_antigo, intensidade), pos_centro)
                msg_evo = f"O quê? {evo_antiga} está evoluindo!"
            elif t_evo < 2600:
                intensidade = 1.0 - (t_evo - 1800) / 800.0
                tela.blit(tingir_branco(evo_sprite_novo, intensidade), pos_centro)
                msg_evo = f"O quê? {evo_antiga} está evoluindo!"
            else:
                tela.blit(evo_sprite_novo, pos_centro)
                msg_evo = f"Parabéns! {evo_antiga} evoluiu para {evo_nova}!"

            pygame.draw.rect(tela, (25, 45, 75), (40, 415, LARGURA - 80, 105), border_radius=12)
            pygame.draw.rect(tela, (255, 255, 255), (40, 415, LARGURA - 80, 105), 3, border_radius=12)
            desenhar_texto(msg_evo, (70, 445), (255, 255, 255), fonte_media)
            if t_evo >= 2600:
                desenhar_texto("ENTER: CONTINUAR", (700, 485), (220, 240, 255), fonte_pequena)

        elif tela_atual == "cinmon":
            tela.fill((0, 0, 0))

            if equipe_jogador:
                sel = equipe_jogador[selecao_cinmon]
                desenhar_barra_hp(sel["hp"], sel["hp_max"], 206, 246, 163, 17)

                outros = [c for i, c in enumerate(equipe_jogador) if i != selecao_cinmon]
                for cinmon, (x, y) in zip(outros[:3], [(458, 37), (458, 136), (458, 237)]):
                    desenhar_barra_hp(cinmon["hp"], cinmon["hp_max"], x + 300, y + 50, 175, 20)

            tela.blit(tela_cinmon, (0, 0))

            if equipe_jogador:
                sel = equipe_jogador[selecao_cinmon]
                desenhar_texto(f"{sel['especie']} Nv.{sel['nivel']}", (45, 110), (0, 0, 0), fonte_media)
                tela.blit(
                    pygame.transform.scale(
                        especies_cinmon[sel["especie"]]["sprite_adversario"], (140, 140)
                    ),
                    (55, 125),
                )
                desenhar_texto(f"HP: {sel['hp']}/{sel['hp_max']}", (270, 218), (0, 0, 0), fonte_media)

                outros = [c for i, c in enumerate(equipe_jogador) if i != selecao_cinmon]

                posicoes = [
                    {
                    "imagem": (420, 75),
                    "nome": (500, 90),
                    "hp": (840, 125)
                        },
                    {
                    "imagem": (420, 175),
                    "nome": (500, 185),
                    "hp": (840, 225)
                        },
                    {
                    "imagem": (420, 275),
                    "nome": (500, 285),
                    "hp": (840, 325)
                        }
                    ]

                for cinmon, pos in zip(outros[:3], posicoes):

                    # Imagem do CinMon
                    tela.blit(pygame.transform.scale(especies_cinmon[cinmon["especie"]]["sprite_adversario"],(75, 75)),pos["imagem"])

                    # Nome e nível
                    desenhar_texto(f"{cinmon['especie']} Nv.{cinmon['nivel']}",pos["nome"],(0, 0, 0),fonte_media)

                    # HP
                    desenhar_texto(f"HP: {cinmon['hp']}/{cinmon['hp_max']}", pos["hp"],(0, 0, 0),fonte_media)

            desenhar_texto("A/D: SELECIONAR     ENTER: TROCAR     ESC: VOLTAR", (75, 460), (0, 0, 0), fonte_media)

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
                        desenhar_texto(linha, (220, 430 + j * 40), (255, 255, 255))

            desenhar_texto("W/A/S/D: SELECIONAR     ESC: VOLTAR", (285, 515), (255, 255, 255), fonte_media)

        else:
            tela.blit(fundo, (0, 0))
            desenhar_barra_hp(cinmon_jogador["hp"], cinmon_jogador["hp_max"], 792, 330, 140, 23)
            desenhar_barra_hp(cinmon_adversario["hp"], cinmon_adversario["hp_max"], 105, 100, 140, 23)
            tela.blit(barra_status_adv, (-10, -10))
            tela.blit(barra_status_jgd, (420, 250))

            desenhar_barra_xp(cinmon_jogador["xp"], 762, 375, 168, 8)
            desenhar_texto(f"{especie_adversario}  Nv.{nivel_adversario}", (40, 70), (0, 0, 0), fonte_pequena)
            desenhar_texto(f"{especie_jogador}  Nv.{nivel_jogador}", (715, 300), (0, 0, 0), fonte_pequena)

            tag_batalha = f"TREINADOR: {nome_treinador}" if tipo_batalha == "treinador" else "CINMON SELVAGEM"
            desenhar_texto(tag_batalha, (660, 15), (255, 255, 255), fonte_pequena)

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
                    desenhar_texto(mensagem_batalha, (40, 430), (255, 255, 255), fonte_media)

                    if tela_atual in ("mensagem", "fim_batalha"):
                        desenhar_texto("ENTER: CONTINUAR", (700, 500), (255, 255, 255), fonte_pequena)

        pygame.transform.scale(tela, tela_exibicao.get_size(), tela_exibicao)
        pygame.display.flip()
        relogio.tick(60)

    return resultado_batalha

# --- 8. ATALHOS PRONTOS PARA INTEGRAR COM O RESTO DO JOGO ---
def batalha_selvagem(equipe_jgd=None, tela_externa=None, relogio_externo=None):
    equipe_ref = equipe_jgd
    if equipe_ref is None:
        if not equipe_jogador:
            carregar_jogo()
        equipe_ref = equipe_jogador
    nivel_ref = equipe_ref[0]["nivel"] if equipe_ref else 5
    return executar_batalha(
        "selvagem",
        criar_equipe_selvagem(nivel_ref),
        equipe_jgd=equipe_jgd,
        tela_externa=tela_externa,
        relogio_externo=relogio_externo,
    )

def batalha_raissa(equipe_jgd=None, tela_externa=None, relogio_externo=None):
    return executar_batalha(
        "treinador",
        criar_equipe_raissa(),
        treinador="Raissa",
        equipe_jgd=equipe_jgd,
        tela_externa=tela_externa,
        relogio_externo=relogio_externo,
    )

def batalha_lyoda(inicial=None, equipe_jgd=None, tela_externa=None, relogio_externo=None):
    if inicial is None:
        if not equipe_jogador:
            carregar_jogo()
        inicial = inicial_escolhido or (equipe_jgd[0]["especie"] if equipe_jgd else "Charcará")
    return executar_batalha(
        "treinador",
        criar_equipe_lyoda(inicial),
        treinador="Professor Lyoda",
        equipe_jgd=equipe_jgd,
        inicial=inicial,
        tela_externa=tela_externa,
        relogio_externo=relogio_externo,
    )


if __name__ == "__main__":
    # Execução direta para teste (sem telas de escolha):
    # troque entre batalha_selvagem(), batalha_raissa() ou batalha_lyoda()
    resultado = batalha_lyoda()
    print("Resultado da batalha:", resultado)
    pygame.quit()
