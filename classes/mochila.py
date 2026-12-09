from pathlib import Path
import random

import pygame


class Mochila:
    """Interface e operações do inventário usadas pelo jogo."""

    LARGURA_BASE = 970
    ALTURA_BASE = 550
    LIMITE_EQUIPE = 4

    def __init__(self, quantidades=None):
        pasta_assets = Path(__file__).resolve().parent.parent / "assets" / "imagens"
        self.fundo = pygame.image.load(
            str(pasta_assets / "background" / "mochila.webp")
        ).convert_alpha()
        self.itens = {
            "Pocao": {
                "quantidade": 0,
                "descricao": ["Recupera 30 pontos de HP", "do seu CinMon."],
                "sprite": pygame.image.load(
                    str(pasta_assets / "itens" / "pocao.png")
                ).convert_alpha(),
            },
            "Cinballs": {
                "quantidade": 0,
                "descricao": ["Usada para tentar capturar", "CinMons selvagens."],
                "sprite": pygame.image.load(
                    str(pasta_assets / "itens" / "cinbaball.png")
                ).convert_alpha(),
            },
        }
        self.nomes_itens = list(self.itens)
        self.selecao = 0
        self.mensagem = ""
        self.fonte = pygame.font.Font(None, 32)
        self.fonte_pequena = pygame.font.Font(None, 26)

        if quantidades is not None:
            for nome, quantidade in quantidades.items():
                if nome not in self.itens:
                    raise ValueError(f"Item desconhecido: {nome}")
                if not isinstance(quantidade, int) or quantidade < 0:
                    raise ValueError(f"Quantidade inválida para {nome}: {quantidade}")
                self.itens[nome]["quantidade"] = quantidade

    def processar_evento(self, evento):
        """Retorna 'fechar', o nome do item confirmado ou None."""
        if evento.type != pygame.KEYDOWN:
            return None

        if evento.key in (
            pygame.K_s,
            pygame.K_DOWN,
            pygame.K_d,
            pygame.K_RIGHT,
        ):
            self.selecao = min(len(self.nomes_itens) - 1, self.selecao + 1)
            self.mensagem = ""
        elif evento.key in (
            pygame.K_w,
            pygame.K_UP,
            pygame.K_a,
            pygame.K_LEFT,
        ):
            self.selecao = max(0, self.selecao - 1)
            self.mensagem = ""
        elif evento.key == pygame.K_ESCAPE:
            return "fechar"
        elif evento.key in (pygame.K_RETURN, pygame.K_SPACE):
            self.mensagem = ""
            return self.nomes_itens[self.selecao]

        return None

    def desenhar(self, tela):
        largura, altura = tela.get_size()
        escala = min(
            largura / self.LARGURA_BASE,
            altura / self.ALTURA_BASE,
        )
        tamanho_fundo = (
            round(self.LARGURA_BASE * escala),
            round(self.ALTURA_BASE * escala),
        )
        origem = (
            (largura - tamanho_fundo[0]) // 2,
            (altura - tamanho_fundo[1]) // 2,
        )
        fundo = pygame.transform.scale(self.fundo, tamanho_fundo)
        tela.fill((0, 0, 0))
        tela.blit(fundo, origem)

        fonte = pygame.font.Font(None, max(1, round(32 * escala)))
        fonte_pequena = pygame.font.Font(None, max(1, round(26 * escala)))
        posicoes = [(380, 50), (380, 100)]

        for indice, (nome, (x, y)) in enumerate(zip(self.nomes_itens, posicoes)):
            item = self.itens[nome]
            pos_nome = (origem[0] + round(x * escala), origem[1] + round(y * escala))
            pos_quantidade = (
                origem[0] + round((x + 400) * escala),
                origem[1] + round(y * escala),
            )
            tela.blit(fonte.render(nome, True, (0, 0, 0)), pos_nome)
            tela.blit(
                fonte.render(f"x {item['quantidade']}", True, (0, 0, 0)),
                pos_quantidade,
            )

            if self.selecao == indice:
                x_seta = origem[0] + round((x - 17) * escala)
                y_seta = origem[1] + round((y + 8) * escala)
                tamanho_seta = max(1, round(12 * escala))
                pygame.draw.polygon(
                    tela,
                    (0, 0, 0),
                    [
                        (x_seta, y_seta),
                        (x_seta + tamanho_seta, y_seta + tamanho_seta // 2),
                        (x_seta, y_seta + tamanho_seta),
                    ],
                )

                tamanho_sprite = max(1, round(100 * escala))
                sprite = pygame.transform.scale(
                    item["sprite"], (tamanho_sprite, tamanho_sprite)
                )
                tela.blit(
                    sprite,
                    (
                        origem[0] + round(35 * escala),
                        origem[1] + round(410 * escala),
                    ),
                )
                for linha, texto in enumerate(item["descricao"]):
                    pos = (
                        origem[0] + round(220 * escala),
                        origem[1] + round((430 + linha * 40) * escala),
                    )
                    tela.blit(fonte_pequena.render(texto, True, (0, 0, 0)), pos)

        if self.mensagem:
            tela.blit(
                fonte_pequena.render(self.mensagem, True, (120, 25, 25)),
                (origem[0] + round(220 * escala), origem[1] + round(400 * escala)),
            )

        texto_controles = (
            "W/A/S/D OU SETAS: SELECIONAR  ENTER/ESPAÇO: USAR  ESC: VOLTAR"
        )
        tela.blit(
            fonte_pequena.render(texto_controles, True, (0, 0, 0)),
            (
                origem[0] + round(25 * escala),
                origem[1] + round(515 * escala),
            ),
        )

    def usar_pocao(self, cinmon):
        """Usa uma poção em um CinMon no formato dict usado pelo módulo de batalha."""
        item = self.itens["Pocao"]
        if item["quantidade"] <= 0:
            return "sem_pocoes"
        if cinmon is None:
            return "sem_cinmon"
        if cinmon["hp"] >= cinmon["hp_max"]:
            return "hp_maximo"

        cinmon["hp"] = min(cinmon["hp_max"], cinmon["hp"] + 30)
        item["quantidade"] -= 1
        return "usada"

    def texto_resultado_pocao(self, resultado, cinmon=None):
        mensagens = {
            "sem_pocoes": "Você não possui mais poções.",
            "hp_maximo": "Este CinMon já possui HP máximo.",
            "sem_cinmon": "Não há CinMon selecionado.",
            "usada": f"{cinmon['especie']} recuperou HP.",
        }
        return mensagens[resultado]

    def definir_mensagem(self, mensagem):
        self.mensagem = mensagem

    def tentar_capturar(self, adversario, equipe, pc_cinmons, selvagem=True):
        """Tenta capturar um adversário e o adiciona à equipe ou ao PC."""
        if not selvagem:
            return "nao_pode_capturar_treinador"

        item = self.itens["Cinballs"]
        if item["quantidade"] <= 0:
            return "sem_cinballs"

        item["quantidade"] -= 1
        hp_max = adversario["hp_max"]
        proporcao_hp = adversario["hp"] / hp_max if hp_max > 0 else 0
        chance = 40 + int(50 * (1 - proporcao_hp))
        if random.randint(1, 100) > chance:
            return "escapou"

        novo_cinmon = {
            "especie": adversario["especie"],
            "nivel": adversario["nivel"],
            "xp": 0.0,
            "hp": adversario["hp"],
            "hp_max": hp_max,
            "qr_ataques": adversario["qr_ataques"].copy(),
        }
        if len(equipe) < self.LIMITE_EQUIPE:
            equipe.append(novo_cinmon)
            return "capturado_equipe"

        pc_cinmons.append(novo_cinmon)
        return "capturado_pc"

    def obter_quantidades(self):
        """Retorna apenas as quantidades, prontas para incluir no save."""
        return {
            nome: item["quantidade"]
            for nome, item in self.itens.items()
        }
