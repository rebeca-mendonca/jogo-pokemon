import pygame

class TravaHistoria(pygame.sprite.Sprite):
    def __init__(self, pos, superficie, grupos, flag_necessaria, personagem_aviso, mensagem_aviso):
        super().__init__(grupos)
        self.image = superficie
        self.rect = self.image.get_rect(topleft=pos)
        self.hitbox = self.rect.copy()
        self.flag_necessaria = flag_necessaria
        self.personagem_aviso = personagem_aviso
        self.mensagem_aviso = mensagem_aviso
        self.liberada = False

    def liberar(self):
        self.liberada = True
        self.kill()    
