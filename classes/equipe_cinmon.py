import pygame


class TelaEquipeCinmon:
    ACOES = ("SUMÁRIO", "ITEM", "CANCELAR")
    LIMITE_EQUIPE = 6

    def __init__(self, equipe, pokedex, mochila=None, modo_batalha=False):
        self.equipe = equipe
        self.mochila = mochila
        self.modo_batalha = modo_batalha
        self.cancelamento_bloqueado = False
        self.sprites = {
            registro["nome"]: registro["sprite"]
            for registro in pokedex.registros
        }
        self.tipos = {
            nome: tipo for nome, tipo, _, _ in pokedex.CINMONS
        }
        self.cores_tipo = pokedex.CORES_TIPO
        self.selecao = 0
        self.selecao_acao = 0
        self.menu_acao = False
        self.modo_sumario = False
        self.selecionando_alvo = False
        self.mensagem = ""

    def processar_evento(self, evento):
        if evento.type != pygame.KEYDOWN:
            return None

        if self.selecionando_alvo:
            if evento.key == pygame.K_ESCAPE:
                self.selecionando_alvo = False
                self.mensagem = ""
                return "cancelar_item"
            if self.equipe and evento.key in (pygame.K_UP, pygame.K_w):
                self.selecao = (self.selecao - 1) % min(
                    len(self.equipe), self.LIMITE_EQUIPE
                )
            elif self.equipe and evento.key in (pygame.K_DOWN, pygame.K_s):
                self.selecao = (self.selecao + 1) % min(
                    len(self.equipe), self.LIMITE_EQUIPE
                )
            elif self.equipe and evento.key in (pygame.K_RETURN, pygame.K_SPACE):
                cinmon = self.obter_cinmon_selecionado()
                resultado = self.mochila.usar_pocao(cinmon)
                self.mensagem = self.mochila.texto_resultado_pocao(
                    resultado, cinmon
                )
                self.selecionando_alvo = False
                return "item_aplicado"
            return None

        if self.modo_sumario:
            if evento.key in (pygame.K_ESCAPE, pygame.K_RETURN, pygame.K_SPACE):
                self.modo_sumario = False
            return None

        if self.menu_acao:
            if evento.key in (pygame.K_UP, pygame.K_w):
                self.selecao_acao = (self.selecao_acao - 1) % len(self.ACOES)
            elif evento.key in (pygame.K_DOWN, pygame.K_s):
                self.selecao_acao = (self.selecao_acao + 1) % len(self.ACOES)
            elif evento.key == pygame.K_ESCAPE:
                self.menu_acao = False
            elif evento.key in (pygame.K_RETURN, pygame.K_SPACE):
                return self._confirmar_acao()
            return None

        if evento.key == pygame.K_ESCAPE:
            if self.cancelamento_bloqueado:
                return None
            return "fechar"
        if self.equipe and evento.key in (pygame.K_UP, pygame.K_w):
            self.selecao = (self.selecao - 1) % min(
                len(self.equipe), self.LIMITE_EQUIPE
            )
            self.mensagem = ""
        elif self.equipe and evento.key in (pygame.K_DOWN, pygame.K_s):
            self.selecao = (self.selecao + 1) % min(
                len(self.equipe), self.LIMITE_EQUIPE
            )
            self.mensagem = ""
        elif self.equipe and evento.key in (pygame.K_RETURN, pygame.K_SPACE):
            if self.modo_batalha:
                return "selecionar"
            self.menu_acao = True
            self.selecao_acao = 0
            self.mensagem = ""

        return None

    def iniciar_selecao_alvo(self):
        self.selecionando_alvo = True
        self.menu_acao = False
        self.modo_sumario = False
        self.mensagem = ""

    def iniciar_selecao_batalha(self, cancelamento_bloqueado=False):
        self.selecao = 0
        self.menu_acao = False
        self.modo_sumario = False
        self.selecionando_alvo = False
        self.cancelamento_bloqueado = cancelamento_bloqueado
        self.mensagem = ""

    def obter_cinmon_selecionado(self):
        if not self.equipe:
            return None
        return self.equipe[self.selecao]

    def definir_mensagem(self, mensagem):
        self.mensagem = mensagem

    def _confirmar_acao(self):
        acao = self.ACOES[self.selecao_acao]

        if acao == "SUMÁRIO":
            self.modo_sumario = True
            self.menu_acao = False
        elif acao == "ITEM":
            self.menu_acao = False
            return "abrir_mochila"
        else:
            self.menu_acao = False

    def desenhar(self, tela):
        largura, altura = tela.get_size()
        escala = min(largura / 1280, altura / 720)
        margem_x = (largura - round(1280 * escala)) // 2
        margem_y = (altura - round(720 * escala)) // 2

        def ponto(x, y):
            return margem_x + round(x * escala), margem_y + round(y * escala)

        def retangulo(x, y, w, h):
            return pygame.Rect(
                margem_x + round(x * escala),
                margem_y + round(y * escala),
                max(1, round(w * escala)),
                max(1, round(h * escala)),
            )

        tela.fill((18, 83, 80))
        area = retangulo(0, 0, 1280, 720)
        for y in range(area.top, area.bottom, max(3, round(10 * escala))):
            pygame.draw.line(tela, (24, 125, 118), (area.left, y), (area.right, y), 2)

        fonte_nome = pygame.font.Font(None, max(20, round(34 * escala)))
        fonte_info = pygame.font.Font(None, max(18, round(27 * escala)))
        fonte_pequena = pygame.font.Font(None, max(16, round(22 * escala)))
        fonte_acao = pygame.font.Font(None, max(22, round(38 * escala)))

        self._desenhar_detalhe(
            tela, ponto, retangulo, fonte_nome, fonte_info, fonte_pequena, escala
        )
        self._desenhar_equipe(
            tela, ponto, retangulo, fonte_info, fonte_pequena, escala
        )
        self._desenhar_mensagem(
            tela, retangulo, fonte_info, fonte_pequena, escala
        )
        if self.menu_acao:
            self._desenhar_menu_acao(tela, retangulo, fonte_acao, escala)

        if self.modo_sumario:
            self._desenhar_sumario(tela, retangulo, fonte_info, escala)

    def _desenhar_detalhe(
        self, tela, ponto, retangulo, fonte_nome, fonte_info, fonte_pequena, escala
    ):
        painel = retangulo(22, 92, 430, 250)
        pygame.draw.rect(tela, (255, 255, 255), painel)
        pygame.draw.rect(tela, (235, 112, 52), painel, max(3, round(7 * escala)))
        pygame.draw.rect(tela, (90, 220, 235), painel.inflate(-12, -12), 2)

        if not self.equipe:
            texto = fonte_info.render("Você ainda não possui CinMons.", True, (25, 45, 50))
            tela.blit(texto, texto.get_rect(center=painel.center))
            return

        cinmon = self.equipe[self.selecao]
        sprite = self.sprites.get(cinmon["especie"])
        if sprite is not None:
            tamanho = max(1, round(145 * escala))
            imagem = pygame.transform.scale(sprite, (tamanho, tamanho))
            tela.blit(imagem, ponto(36, 140))

        texto_nome = fonte_nome.render(
            f"{cinmon['especie']} Nv.{cinmon['nivel']}",
            True,
            (30, 45, 52),
        )
        tela.blit(texto_nome, ponto(175, 125))

        hp = cinmon["hp"]
        hp_max = cinmon["hp_max"]
        texto_hp = fonte_info.render(f"HP: {hp}/{hp_max}", True, (35, 45, 45))
        tela.blit(texto_hp, ponto(175, 235))
        barra = retangulo(175, 205, 235, 20)
        pygame.draw.rect(tela, (60, 75, 75), barra)
        proporcao = max(0, min(1, hp / hp_max)) if hp_max else 0
        cor_hp = (50, 190, 90) if proporcao > 0.5 else (225, 175, 50)
        pygame.draw.rect(
            tela,
            cor_hp,
            (barra.x, barra.y, round(barra.width * proporcao), barra.height),
        )

        if self.modo_sumario:
            tipo = self.tipos.get(cinmon["especie"], "Desconhecido")
            cor_tipo = self.cores_tipo.get(tipo, (35, 45, 52))
            texto_tipo = fonte_info.render(f"Tipo: {tipo}", True, cor_tipo)
            tela.blit(texto_tipo, ponto(175, 270))
            dica = fonte_pequena.render("ENTER ou ESC: voltar", True, (35, 45, 52))
            tela.blit(dica, ponto(28, 310))

    def _desenhar_equipe(
        self, tela, ponto, retangulo, fonte_info, fonte_pequena, escala
    ):
        altura_slot = 88
        for indice in range(self.LIMITE_EQUIPE):
            y = 22 + indice * 94
            slot = retangulo(520, y, 735, altura_slot)
            pygame.draw.rect(tela, (30, 135, 128), slot)
            pygame.draw.rect(tela, (88, 225, 235), slot, max(3, round(5 * escala)))

            if indice >= len(self.equipe):
                continue

            cinmon = self.equipe[indice]
            if indice == self.selecao:
                pygame.draw.rect(tela, (25, 85, 100), slot, max(1, round(3 * escala)))

            sprite = self.sprites.get(cinmon["especie"])
            if sprite is not None:
                tamanho = max(1, round(68 * escala))
                imagem = pygame.transform.scale(sprite, (tamanho, tamanho))
                tela.blit(imagem, ponto(530, y + 9))

            cor = (255, 255, 255)
            texto = fonte_info.render(
                f"{cinmon['especie']} Nv.{cinmon['nivel']}",
                True,
                cor,
            )
            tela.blit(texto, ponto(610, y + 12))
            hp = cinmon["hp"]
            hp_max = cinmon["hp_max"]
            texto_hp = fonte_pequena.render(f"HP {hp}/{hp_max}", True, cor)
            tela.blit(texto_hp, ponto(610, y + 50))

    def _desenhar_mensagem(self, tela, retangulo, fonte_info, fonte_pequena, escala):
        caixa = retangulo(18, 500, 720, 180)
        pygame.draw.rect(tela, (255, 255, 255), caixa)
        pygame.draw.rect(tela, (185, 202, 205), caixa, max(3, round(6 * escala)))

        if self.mensagem:
            texto = self.mensagem
        elif self.selecionando_alvo:
            texto = "Escolha o CinMon para usar a poção."
        elif self.modo_batalha:
            texto = "Escolha o CinMon que vai entrar em batalha."
        elif self.equipe:
            texto = f"O que fazer com {self.equipe[self.selecao]['especie']}?"
        else:
            texto = "Sua equipe de CinMons aparecerá aqui."
        tela.blit(fonte_info.render(texto, True, (35, 45, 50)), (caixa.x + 22, caixa.y + 26))

        if self.selecionando_alvo:
            instrucao = "W/S: escolher alvo    ENTER: usar    ESC: cancelar"
        elif self.modo_batalha:
            instrucao = "W/S ou setas: selecionar    ENTER: trocar"
            if not self.cancelamento_bloqueado:
                instrucao += "    ESC: voltar"
        else:
            instrucao = "W/S ou setas: selecionar    ENTER: confirmar    ESC: voltar"
        dica = fonte_pequena.render(
            instrucao,
            True,
            (75, 85, 90),
        )
        tela.blit(dica, (caixa.x + 22, caixa.bottom - dica.get_height() - 18))

    def _desenhar_menu_acao(self, tela, retangulo, fonte_acao, escala):
        caixa = retangulo(760, 455, 490, 235)
        pygame.draw.rect(tela, (45, 35, 68), caixa)
        pygame.draw.rect(tela, (255, 255, 255), caixa.inflate(-12, -12))

        for indice, acao in enumerate(self.ACOES):
            y = caixa.y + round((32 + indice * 62) * escala)
            if indice == self.selecao_acao:
                pygame.draw.polygon(
                    tela,
                    (55, 55, 55),
                    [(caixa.x + 28, y + 8), (caixa.x + 44, y + 19), (caixa.x + 28, y + 30)],
                )
            texto = fonte_acao.render(acao, True, (45, 45, 45))
            tela.blit(texto, (caixa.x + 58, y))

    def _desenhar_sumario(self, tela, retangulo, fonte_info, escala):
        caixa = retangulo(760, 455, 490, 235)
        pygame.draw.rect(tela, (45, 35, 68), caixa)
        pygame.draw.rect(tela, (255, 255, 255), caixa.inflate(-12, -12))
        cinmon = self.equipe[self.selecao]
        linhas = (
            f"SUMÁRIO: {cinmon['especie']}",
            f"Nível: {cinmon['nivel']}",
            f"HP: {cinmon['hp']}/{cinmon['hp_max']}",
            "ENTER ou ESC: voltar",
        )
        for indice, linha in enumerate(linhas):
            texto = fonte_info.render(linha, True, (45, 45, 45))
            tela.blit(texto, (caixa.x + round(24 * escala), caixa.y + round((22 + indice * 45) * escala)))
