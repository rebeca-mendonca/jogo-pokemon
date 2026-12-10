import pygame
import os


diretorio_classes = os.path.dirname(__file__)
diretorio_raiz = os.path.dirname(diretorio_classes)


class Npc(pygame.sprite.Sprite):
    def __init__(self, id_personagem, dados_personagem, nome, posicao, escala):
        pygame.sprite.Sprite.__init__(self)
        caminho_imagem = os.path.join(diretorio_raiz, 'assets', 'imagens', 'personagens', nome)
        sprite_sheet = pygame.image.load(caminho_imagem).convert_alpha()
        self.image = pygame.transform.scale(sprite_sheet, escala)

        # Recorta bordas transparentes da imagem
        area_visivel = self.image.get_bounding_rect()
        if area_visivel.width > 0 and area_visivel.height > 0:
            self.image = self.image.subsurface(area_visivel).copy()

        self.rect = self.image.get_rect(center=posicao)

        # Hitbox pequena (apenas nos pés) para permitir chegar bem perto
        self.hitbox = pygame.Rect(0, 0, int(self.rect.width * 0.45), int(self.rect.height * 0.30))
        self.hitbox.midbottom = (self.rect.centerx, self.rect.bottom - 4)

        self.id_personagem = id_personagem
        self.dados_personagem = dados_personagem

    def virar_para(self, ponto_alvo):
        pass

    def obter_dialogo(self, pegou_maleta=False):
        return self.dados_personagem['dialogo']['padrao']
