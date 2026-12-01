import pygame
import os
import random

pygame.init()

LARGURA, ALTURA = 970, 550
tela = pygame.display.set_mode((LARGURA, ALTURA))
pygame.display.set_caption("CINMON")
relogio = pygame.time.Clock()

PASTA_IMG = os.path.join(
    os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
    "assets", "imagens"
)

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
tela_cinmon = carregar_img("background/tela_cinmon.png", (LARGURA, ALTURA))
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

itens_mochila = {
    "Pocao": {
        "sprite": pocao_img,
        "quantidade": 3,
        "descricao": ["Recupera 30 pontos de HP", "do seu CinMon."],
    },
    "Cinballs": {
        "sprite": cinball_img,
        "quantidade": 5,
        "descricao": ["Usada para tentar capturar", "CinMons selvagens."],
    },
}

# --- 5. LOOP PRINCIPAL ---
while rodando:
    for evento in pygame.event.get():
        if evento.type == pygame.QUIT:
            rodando = False

        if evento.type == pygame.KEYDOWN:
            if tela_atual == "menu":
                if evento.key == pygame.K_d: selecao = min(3, selecao + 1)
                if evento.key == pygame.K_a: selecao = max(0, selecao - 1)
                if evento.key == pygame.K_s: selecao = min(3, selecao + 2)
                if evento.key == pygame.K_w: selecao = max(0, selecao - 2)

                if evento.key == pygame.K_RETURN:
                    if selecao == 0:
                        tela_atual, selecao_ataque = "ataques", 0
                    elif selecao == 1:
                        tela_atual, selecao_mochila = "mochila", 0
                    elif selecao == 2:
                        tela_atual, selecao_cinmon = "cinmon", 0
                    elif selecao == 3:
                        if random.randint(1, 100) <= chance_fugir(nivel_jogador, nivel_adversario):
                            mensagem_batalha = f"{especie_jogador} conseguiu fugir!"
                            tela_atual = "fim_batalha"
                        else:
                            executar_turno_adversario("Não conseguiu fugir! ")

            elif tela_atual == "mochila":
                if evento.key in (pygame.K_s, pygame.K_d): selecao_mochila = min(1, selecao_mochila + 1)
                if evento.key in (pygame.K_w, pygame.K_a): selecao_mochila = max(0, selecao_mochila - 1)
                if evento.key == pygame.K_ESCAPE: tela_atual = "menu"

                if evento.key == pygame.K_RETURN:
                    if selecao_mochila == 0:
                        if itens_mochila["Pocao"]["quantidade"] <= 0:
                            mensagem_batalha = "Voce nao possui mais pocoes!"
                        elif cinmon_jogador["hp"] >= cinmon_jogador["hp_max"]:
                            mensagem_batalha = "Seu CinMon ja possui HP maximo!"
                        else:
                            cinmon_jogador["hp"] = min(cinmon_jogador["hp_max"], cinmon_jogador["hp"] + 30)
                            itens_mochila["Pocao"]["quantidade"] -= 1
                            mensagem_batalha = f"{especie_jogador} recuperou HP!"
                            etapa_batalha = "esperando_jogador"
                        tela_atual = "mensagem"

                    elif selecao_mochila == 1:
                        if itens_mochila["Cinballs"]["quantidade"] <= 0:
                            mensagem_batalha = "Voce nao possui mais Cinballs!"
                            tela_atual = "mensagem"
                        else:
                            itens_mochila["Cinballs"]["quantidade"] -= 1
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

            elif tela_atual == "cinmon":
                if evento.key == pygame.K_d: selecao_cinmon = (selecao_cinmon + 1) % len(equipe_jogador)
                if evento.key == pygame.K_a: selecao_cinmon = (selecao_cinmon - 1) % len(equipe_jogador)
                if evento.key == pygame.K_ESCAPE: tela_atual = "menu"

                if evento.key == pygame.K_RETURN:
                    if equipe_jogador[selecao_cinmon]["hp"] <= 0:
                        mensagem_batalha = "Este CinMon está sem HP!"
                        tela_atual, etapa_batalha = "mensagem", ""
                    elif selecao_cinmon == 0:
                        tela_atual = "menu"
                    else:
                        equipe_jogador[0], equipe_jogador[selecao_cinmon] = equipe_jogador[selecao_cinmon], equipe_jogador[0]
                        atualizar_cinmon_ativo(equipe_jogador[0])
                        selecao_ataque = 0
                        mensagem_batalha = f"Vai, {especie_jogador}!"
                        tela_atual, etapa_batalha = "mensagem", "esperando_jogador"
                        tempo_mensagem = pygame.time.get_ticks()

            elif tela_atual == "ataques":
                if evento.key == pygame.K_ESCAPE: tela_atual = "menu"
                if evento.key == pygame.K_d and selecao_ataque % 2 == 0: selecao_ataque += 1
                if evento.key == pygame.K_a and selecao_ataque % 2 == 1: selecao_ataque -= 1
                if evento.key == pygame.K_s and selecao_ataque < 2: selecao_ataque += 2
                if evento.key == pygame.K_w and selecao_ataque >= 2: selecao_ataque -= 2
                selecao_ataque = min(selecao_ataque, len(ataques) - 1)

                if evento.key == pygame.K_RETURN and ataques and qr_ataques[selecao_ataque] > 0:
                    qr_ataques[selecao_ataque] -= 1
                    mensagem_batalha = f"{especie_jogador} usou {ataques[selecao_ataque]}!"
                    etapa_batalha, tela_atual = "ataque_jogador", "mensagem"
                    tempo_mensagem = pygame.time.get_ticks()

            elif tela_atual == "mensagem" and evento.key == pygame.K_RETURN:
                if etapa_batalha == "esperando_jogador":
                    executar_turno_adversario()
                elif etapa_batalha in ("sem_ataques", ""):
                    tela_atual, etapa_batalha = "menu", ""

            elif tela_atual == "fim_batalha" and evento.key == pygame.K_RETURN:
                rodando = False

    # Lógica de Tempo (Dano)
    if etapa_batalha == "ataque_jogador" and pygame.time.get_ticks() - tempo_mensagem >= 1000:
        cinmon_adversario["hp"] = max(0, cinmon_adversario["hp"] - dano_ataques[selecao_ataque])
        if cinmon_adversario["hp"] == 0:
            mensagem_batalha = f"{especie_adversario} foi derrotado!"
            cinmon_derrotado, etapa_batalha = "adversario", "animacao_derrota"
            inicio_derrota = pygame.time.get_ticks()
            tela_atual = "fim_batalha"
        else:
            etapa_batalha = "esperando_jogador"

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
        tela.blit(tela_cinmon, (0, 0))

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

    pygame.display.flip()
    relogio.tick(60)

pygame.quit()
