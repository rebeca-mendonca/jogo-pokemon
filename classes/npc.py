import pygame
import os


diretorio_classes = os.path.dirname(__file__)
diretorio_raiz = os.path.dirname(diretorio_classes)


class Npc(pygame.sprite.Sprite):
    def __init__(self, id_personagem, dados_personagem, nome, posicao):
        pygame.sprite.Sprite.__init__(self)
        caminho_imagem = os.path.join(diretorio_raiz,'assets', 'imagens', 'personagens', nome)
        sprite_sheet = pygame.image.load(caminho_imagem).convert_alpha()
        self.image = sprite_sheet
        self.image = pygame.transform.scale(self.image, (64*1.5, 64*1.5))
        self.rect = self.image.get_rect()
        self.rect.center = posicao #coordenada

        self.hitbox = self.rect.inflate(-16, -24)
        self.id_personagem = id_personagem
        self.dados_personagem = dados_personagem 

    def virar_para(self, ponto_alvo):
        pass

    def obter_dialogo(self, pegou_maleta=False):
        return self.dados_personagem['dialogo']['padrao']
