import math
import pygame

CORES_TIPO = {
    'Fogo':  ((238, 128, 48), (168, 72, 24)),
    'Água':  ((96, 144, 240), (48, 88, 176)),
    'Grama': ((112, 192, 72), (64, 128, 32)),
}

TIPOS_INICIAIS = {
    'Charcabrás': 'Fogo',
    'Teuthis': 'Água',
    'Lagartixe': 'Grama',
}


def desenhar_caixa_firered(tela, rect, cor_borda=(208, 64, 56)):
    pygame.draw.rect(tela, (248, 248, 248), rect)
    pygame.draw.rect(tela, cor_borda, rect, 5)
    pygame.draw.rect(tela, (40, 48, 64), rect, 2)
    interna = rect.inflate(-10, -10)
    pygame.draw.rect(tela, (216, 216, 224), interna, 1)


def desenhar_texto_gba(tela, fonte, texto, pos, cor=(56, 56, 56), sombra=(208, 208, 208), centro=False):
    surf_sombra = fonte.render(texto, True, sombra)
    surf_texto = fonte.render(texto, True, cor)
    if centro:
        rect_t = surf_texto.get_rect(center=pos)
        rect_s = surf_sombra.get_rect(center=(pos[0] + 2, pos[1] + 2))
    else:
        rect_t = surf_texto.get_rect(topleft=pos)
        rect_s = surf_sombra.get_rect(topleft=(pos[0] + 2, pos[1] + 2))
    tela.blit(surf_sombra, rect_s)
    tela.blit(surf_texto, rect_t)


class Maleta(pygame.sprite.Sprite):
    def __init__(self, pos, img_fechada, img_aberta, grupos=()):
        super().__init__(*grupos)
        self.img_fechada = img_fechada
        self.img_aberta = img_aberta
        self.image = self.img_fechada
        self.rect = self.image.get_rect(topleft=pos)
        self.hitbox = self.rect.inflate(-8, -12)
        self.aberta = False

    def abrir_maleta(self):
        self.aberta = True
        self.image = self.img_aberta


class SeletorMaleta:
    def __init__(self, icones, fonte_titulo, fonte_texto):
        self.icones = icones
        self.nomes = list(icones.keys())
        self.fonte_titulo = fonte_titulo
        self.fonte_texto = fonte_texto
        self.indice = 0
        self.aberto = False

    def navegar(self, direcao):
        self.indice = (self.indice + direcao) % len(self.nomes)

    def confirmar(self):
        self.aberto = False
        return self.nomes[self.indice]

    def desenhar(self, tela):
        if not self.aberto:
            return

        largura, altura = tela.get_size()
        overlay = pygame.Surface((largura, altura), pygame.SRCALPHA)
        overlay.fill((20, 24, 32, 130))
        tela.blit(overlay, (0, 0))

        # Janela principal com os 3 iniciais
        painel = pygame.Rect(0, 0, 560, 250)
        painel.center = (largura // 2, altura // 2 - 45)
        desenhar_caixa_firered(tela, painel)

        desenhar_texto_gba(
            tela, self.fonte_titulo,
            "ESCOLHA SEU PRIMEIRO CInMON",
            (painel.centerx, painel.top + 30),
            centro=True
        )

        espaco = painel.width // len(self.nomes)
        balanco = int(math.sin(pygame.time.get_ticks() * 0.008) * 4)

        for i, nome in enumerate(self.nomes):
            selecionado = (i == self.indice)
            cx = painel.left + espaco * i + espaco // 2
            cy = painel.centery + 10

            slot = pygame.Rect(0, 0, 148, 150)
            slot.center = (cx, cy)

            cor_fundo_slot = (232, 238, 248) if selecionado else (242, 242, 242)
            cor_borda_slot = (208, 64, 56) if selecionado else (176, 180, 192)
            pygame.draw.rect(tela, cor_fundo_slot, slot)
            pygame.draw.rect(tela, cor_borda_slot, slot, 3 if selecionado else 2)

            # cursor triangular 
            if selecionado:
                topo_seta = slot.top - 14 + balanco
                pontos = [(cx - 9, topo_seta), (cx + 9, topo_seta), (cx, topo_seta + 10)]
                pygame.draw.polygon(tela, (216, 56, 48), pontos)
                pygame.draw.polygon(tela, (40, 48, 64), pontos, 2)

            sprite = self.icones[nome]
            tela.blit(sprite, sprite.get_rect(center=(cx, cy - 22)))

            desenhar_texto_gba(tela, self.fonte_texto, nome, (cx, cy + 28), centro=True)

            # plaquinha colorida do tipo (Fogo / Água / Grama)
            tipo = TIPOS_INICIAIS.get(nome, 'Normal')
            cor_tipo, cor_borda_tipo = CORES_TIPO.get(tipo, ((140, 140, 140), (80, 80, 80)))
            badge = pygame.Rect(0, 0, 86, 22)
            badge.center = (cx, cy + 54)
            pygame.draw.rect(tela, cor_tipo, badge)
            pygame.draw.rect(tela, cor_borda_tipo, badge, 2)
            desenhar_texto_gba(
                tela, self.fonte_texto, tipo.upper(),
                badge.center, cor=(255, 255, 255), sombra=(60, 60, 60), centro=True
            )

        # Caixa de diálogo de baixo
        escolhido = self.nomes[self.indice]
        tipo_escolhido = TIPOS_INICIAIS.get(escolhido, '')
        caixa_dialogo = pygame.Rect(40, altura - 135, largura - 80, 105)
        desenhar_caixa_firered(tela, caixa_dialogo)

        desenhar_texto_gba(
            tela, self.fonte_texto,
            f"Você quer escolher {escolhido}, o CInMon do tipo {tipo_escolhido}?",
            (caixa_dialogo.left + 24, caixa_dialogo.top + 24)
        )
        desenhar_texto_gba(
            tela, self.fonte_texto,
            "[A / D] Mudar    [ESPAÇO] Confirmar",
            (caixa_dialogo.left + 24, caixa_dialogo.bottom - 36),
            cor=(120, 120, 130)
        )
