import pygame
from constants import LARGURA, ALTURA

class BalaoDialogo(pygame.sprite.Sprite):
    def __init__(self, mensagem, personagem, grupos, fonte):
        super().__init__(grupos)

        superficie_texto = fonte.render(mensagem,True, (20, 20, 25))
        margem = 12
        largura = max(140, superficie_texto.get_width() + margem * 2)
        altura = superficie_texto.get_height() + margem * 2

        superficie = pygame.Surface((largura, altura), pygame.SRCALPHA)
        pygame.draw.rect(superficie, (250, 250, 250), superficie.get_rect(), 0, 6)
        pygame.draw.rect(superficie, (30, 30, 40), superficie.get_rect(), 2, 6)
        superficie.blit(superficie_texto, superficie_texto.get_rect(center=(largura // 2, altura // 2)))

        self.image = superficie
        self.rect = self.image.get_rect(midbottom=(personagem.rect.centerx, personagem.rect.top - 10))
        self.rect.clamp_ip(pygame.Rect(10, 10, LARGURA - 20, ALTURA - 20))

class ArvoreDialogo:
    def __init__(self, personagem, grupo_dialogo, fonte, fim_dialogo, pegou_maleta=False, falas_personalizadas=None):
        self.personagem = personagem
        self.grupo_dialogo = grupo_dialogo
        self.fonte = fonte
        self.fim_dialogo = fim_dialogo

        self.dialogo = falas_personalizadas if falas_personalizadas is not None else personagem.obter_dialogo(pegou_maleta)
        self.total_falas = len(self.dialogo)
        self.indice_fala = 0

        self.balao_atual = BalaoDialogo(self.dialogo[self.indice_fala], self.personagem, self.grupo_dialogo, self.fonte)
        self.ultimo_avanco = pygame.time.get_ticks()
        self.tempo_espera = 350

    def avancar(self):
        agora = pygame.time.get_ticks()
        if agora - self.ultimo_avanco >= self.tempo_espera:
            self.balao_atual.kill()
            self.indice_fala += 1
            if self.indice_fala < self.total_falas:
                self.balao_atual = BalaoDialogo(self.dialogo[self.indice_fala], self.personagem, self.grupo_dialogo, self.fonte)
                self.ultimo_avanco = agora
            else:
                self.fim_dialogo(self.personagem)        
