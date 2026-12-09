import pygame


def verificar_proximidade(raio, rect_jogador, alvo):
    centro_jogador = pygame.math.Vector2(rect_jogador.center)
    centro_alvo = pygame.math.Vector2(alvo.rect.center)
    return centro_jogador.distance_to(centro_alvo) <= raio


class Personagem(pygame.sprite.Sprite):
    def __init__(self, pos, sprites_direcoes, grupos, direcao_inicial, id_personagem, dados_personagem):
        super().__init__(grupos)
        self.id_personagem = id_personagem
        self.dados_personagem = dados_personagem
        self.sprites_direcoes = sprites_direcoes  # {'baixo': img, 'cima': img, 'esquerda': img, 'direita': img}
        self.direcao_atual = direcao_inicial

        self.image = self.sprites_direcoes[self.direcao_atual]
        self.rect = self.image.get_rect(topleft=pos)
        self.hitbox = self.rect.inflate(-10, -20)

    def obter_dialogo(self, pegou_maleta=False):
        chave = 'pegou_maleta' if pegou_maleta and 'pegou_maleta' in self.dados_personagem['dialogo'] else 'padrao'
        return self.dados_personagem['dialogo'][chave]

    def virar_para(self, pos_alvo):
        relacao = pygame.math.Vector2(pos_alvo) - pygame.math.Vector2(self.rect.center)
        if abs(relacao.y) < 30:
            self.direcao_atual = 'direita' if relacao.x > 0 else 'esquerda'
        else:
            self.direcao_atual = 'baixo' if relacao.y > 0 else 'cima'
        self.image = self.sprites_direcoes[self.direcao_atual]

def carregar_sprite_unico(caminho, tamanho=(44, 66)):
    img = pygame.image.load(caminho).convert_alpha()
    img = pygame.transform.scale(img, tamanho)

    # Remove fundo branco apenas pelas bordas (preserva o jaleco e os olhos)
    largura, altura = img.get_size()
    visitados = set()
    fila = (
        [(x, 0) for x in range(largura)]
        + [(x, altura - 1) for x in range(largura)]
        + [(0, y) for y in range(altura)]
        + [(largura - 1, y) for y in range(altura)]
    )

    while fila:
        x, y = fila.pop()
        if (x, y) in visitados or not (0 <= x < largura and 0 <= y < altura):
            continue
        visitados.add((x, y))

        r, g, b, a = img.get_at((x, y))
        if a > 0 and r >= 240 and g >= 240 and b >= 240:
            img.set_at((x, y), (0, 0, 0, 0))
            fila.extend([(x + 1, y), (x - 1, y), (x, y + 1), (x, y - 1)])

    return {'baixo': img, 'cima': img, 'esquerda': img, 'direita': img}
