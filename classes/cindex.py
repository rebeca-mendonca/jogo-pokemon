from pathlib import Path

import pygame

from utils.helpers import desenhar_texto_quebrado


class Pokedex:
    CINMONS = (
        (
            "Charcabrás",
            "Fogo",
            "charcabras_frente.png",
            "CinMon de Fogo que ataca com Brasa e Penas de Lava.",
        ),
        (
            "Charcará",
            "Fogo",
            "charcara_frente.png",
            "CinMon de Fogo que domina Brasa e Lança-chamas.",
        ),
        (
            "Foguará",
            "Fogo",
            "foguara_frente.png",
            "CinMon de Fogo que combina Brasa e mordida flamejante.",
        ),
        (
            "Vampteuth",
            "Água",
            "vampteuth_frente.png",
            "CinMon de Água que usa Nuvem Paralisante e Bolhas de Energia.",
        ),
        (
            "Teuthis",
            "Água",
            "teuthis_frente.png",
            "CinMon de Água que usa Bolhas de Energia e Jato d'Agua.",
        ),
        (
            "Fúria",
            "Água",
            "furia_frente.png",
            "CinMon de Água que luta com mordida, Bolha e Cabeçada.",
        ),
        (
            "Lagartixe",
            "Grama",
            "lagartixe_frente.png",
            "CinMon de Grama que ataca com mordida e chicote de vinha.",
        ),
        (
            "Teiu",
            "Grama",
            "teiu_frente.png",
            "CinMon de Grama que usa chicote de vinha e Navalha de folha.",
        ),
        (
            "Flormaja",
            "Grama",
            "flormaja_frente.png",
            "CinMon de Grama que usa pólen sonífero e lança-pinho.",
        ),
    )
    CORES_TIPO = {
        "Fogo": (220, 95, 70),
        "Água": (75, 145, 220),
        "Grama": (85, 165, 100),
    }

    def __init__(self):
        pasta_sprites = (
            Path(__file__).resolve().parent.parent
            / "assets"
            / "imagens"
            / "cinmons"
        )
        self.registros = []
        for nome, tipo, arquivo, descricao in self.CINMONS:
            caminho = pasta_sprites / arquivo
            self.registros.append(
                {
                    "nome": nome,
                    "tipo": tipo,
                    "descricao": descricao,
                    "sprite": pygame.image.load(str(caminho)).convert_alpha(),
                }
            )

        self.selecao = 0
        self.modo_detalhe = False

    def processar_evento(self, evento):
        if evento.type != pygame.KEYDOWN:
            return None

        if self.modo_detalhe:
            if evento.key in (pygame.K_ESCAPE, pygame.K_RETURN, pygame.K_SPACE):
                self.modo_detalhe = False
            elif evento.key in (pygame.K_RIGHT, pygame.K_d):
                self.selecao = (self.selecao + 1) % len(self.registros)
            elif evento.key in (pygame.K_LEFT, pygame.K_a):
                self.selecao = (self.selecao - 1) % len(self.registros)
            return None

        if evento.key == pygame.K_ESCAPE:
            return "fechar"
        if evento.key in (pygame.K_UP, pygame.K_w):
            self.selecao = (self.selecao - 1) % len(self.registros)
        elif evento.key in (pygame.K_DOWN, pygame.K_s):
            self.selecao = (self.selecao + 1) % len(self.registros)
        elif evento.key in (pygame.K_RETURN, pygame.K_SPACE):
            self.modo_detalhe = True

        return None

    def desenhar(self, tela):
        largura, altura = tela.get_size()
        escala = min(largura / 1280, altura / 720)
        margem_x = (largura - round(1280 * escala)) // 2
        margem_y = (altura - round(720 * escala)) // 2

        def retangulo(x, y, w, h):
            return pygame.Rect(
                margem_x + round(x * escala),
                margem_y + round(y * escala),
                max(1, round(w * escala)),
                max(1, round(h * escala)),
            )

        tela.fill((96, 111, 47))
        pygame.draw.rect(tela, (166, 194, 31), retangulo(0, 0, 1280, 68))
        pygame.draw.rect(tela, (166, 194, 31), retangulo(0, 652, 1280, 68))

        fonte_titulo = pygame.font.Font(None, max(24, round(42 * escala)))
        titulo = fonte_titulo.render(
            "CINDEX - FICHAS" if self.modo_detalhe else "CINDEX - LISTA",
            False,
            (255, 255, 245),
        )
        tela.blit(
            titulo,
            titulo.get_rect(center=(largura // 2, margem_y + round(34 * escala))),
        )

        if self.modo_detalhe:
            self._desenhar_detalhe(tela, retangulo, escala)
            dica = "A/D ou setas: outro CinMon    ENTER/ESC: voltar"
        else:
            self._desenhar_lista(tela, retangulo, escala)
            dica = "W/S ou setas: navegar    ENTER: detalhes    ESC: voltar"

        fonte_dica = pygame.font.Font(None, max(18, round(24 * escala)))
        texto_dica = fonte_dica.render(dica, False, (255, 255, 245))
        tela.blit(
            texto_dica,
            texto_dica.get_rect(center=(largura // 2, margem_y + round(686 * escala))),
        )

    def _desenhar_lista(self, tela, retangulo, escala):
        painel = retangulo(42, 82, 1196, 552)
        pygame.draw.rect(tela, (239, 235, 213), painel, border_radius=18)
        pygame.draw.rect(tela, (127, 111, 75), painel, width=max(2, round(5 * escala)), border_radius=18)

        fonte_numero = pygame.font.Font(None, max(18, round(27 * escala)))
        fonte_nome = pygame.font.Font(None, max(20, round(34 * escala)))
        fonte_tipo = pygame.font.Font(None, max(16, round(23 * escala)))
        altura_linha = (painel.height - round(24 * escala)) // len(self.registros)

        for indice, registro in enumerate(self.registros):
            y = painel.y + round(12 * escala) + indice * altura_linha
            linha = pygame.Rect(
                painel.x + round(12 * escala),
                y,
                painel.width - round(24 * escala),
                altura_linha - round(2 * escala),
            )
            selecionado = indice == self.selecao
            if selecionado:
                pygame.draw.rect(tela, (217, 229, 160), linha, border_radius=8)
                pygame.draw.polygon(
                    tela,
                    (55, 55, 45),
                    [
                        (linha.x + 10, linha.centery - 9),
                        (linha.x + 24, linha.centery),
                        (linha.x + 10, linha.centery + 9),
                    ],
                )

            numero = fonte_numero.render(f"No.{indice + 1:03}", False, (65, 65, 55))
            tela.blit(numero, (linha.x + round(34 * escala), linha.centery - numero.get_height() // 2))

            tamanho_sprite = max(1, round(39 * escala))
            sprite = pygame.transform.scale(
                registro["sprite"], (tamanho_sprite, tamanho_sprite)
            )
            tela.blit(sprite, (linha.x + round(160 * escala), linha.centery - tamanho_sprite // 2))

            nome = fonte_nome.render(registro["nome"].upper(), False, (40, 40, 35))
            tela.blit(nome, (linha.x + round(215 * escala), linha.centery - nome.get_height() // 2))

            tipo_cor = self.CORES_TIPO[registro["tipo"]]
            tipo = fonte_tipo.render(registro["tipo"].upper(), False, (255, 255, 255))
            largura_badge = tipo.get_width() + round(24 * escala)
            altura_badge = tipo.get_height() + round(10 * escala)
            badge = pygame.Rect(
                linha.right - largura_badge - round(24 * escala),
                linha.centery - altura_badge // 2,
                largura_badge,
                altura_badge,
            )
            pygame.draw.rect(tela, tipo_cor, badge, border_radius=8)
            tela.blit(
                tipo,
                tipo.get_rect(center=badge.center),
            )

    def _desenhar_detalhe(self, tela, retangulo, escala):
        registro = self.registros[self.selecao]
        topo = retangulo(42, 82, 1196, 278)
        descricao = retangulo(42, 374, 1196, 260)
        for painel in (topo, descricao):
            pygame.draw.rect(tela, (239, 235, 213), painel, border_radius=18)
            pygame.draw.rect(tela, (127, 111, 75), painel, width=max(2, round(5 * escala)), border_radius=18)

        fonte_numero = pygame.font.Font(None, max(20, round(34 * escala)))
        fonte_nome = pygame.font.Font(None, max(24, round(46 * escala)))
        fonte_tipo = pygame.font.Font(None, max(18, round(30 * escala)))
        numero = fonte_numero.render(f"No.{self.selecao + 1:03}", False, (45, 45, 38))
        nome = fonte_nome.render(registro["nome"].upper(), False, (35, 35, 30))
        tipo_cor = self.CORES_TIPO[registro["tipo"]]
        tipo = fonte_tipo.render(f"TIPO: {registro['tipo'].upper()}", False, tipo_cor)
        tela.blit(numero, (topo.x + round(42 * escala), topo.y + round(38 * escala)))
        tela.blit(nome, (topo.x + round(42 * escala), topo.y + round(96 * escala)))
        tela.blit(tipo, (topo.x + round(42 * escala), topo.y + round(166 * escala)))

        sprite = registro["sprite"]
        area_sprite = pygame.Rect(
            topo.x + round(topo.width * 0.64),
            topo.y + round(18 * escala),
            round(topo.width * 0.32),
            topo.height - round(36 * escala),
        )
        fator = min(
            area_sprite.width / sprite.get_width(),
            area_sprite.height / sprite.get_height(),
        )
        tamanho = (
            max(1, round(sprite.get_width() * fator)),
            max(1, round(sprite.get_height() * fator)),
        )
        sprite_escalado = pygame.transform.scale(sprite, tamanho)
        tela.blit(sprite_escalado, sprite_escalado.get_rect(center=area_sprite.center))

        fonte_secao = pygame.font.Font(None, max(20, round(30 * escala)))
        titulo = fonte_secao.render("DESCRIÇÃO", False, (75, 72, 58))
        tela.blit(titulo, (descricao.x + round(34 * escala), descricao.y + round(24 * escala)))
        area_texto = pygame.Rect(
            descricao.x + round(34 * escala),
            descricao.y + round(70 * escala),
            descricao.width - round(68 * escala),
            descricao.height - round(92 * escala),
        )
        fonte_texto = pygame.font.Font(None, max(18, round(30 * escala)))
        desenhar_texto_quebrado(
            tela,
            registro["descricao"],
            fonte_texto,
            (55, 55, 48),
            area_texto,
        )
