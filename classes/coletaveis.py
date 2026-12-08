import pygame
from classes.entidades_npc import verificar_proximidade


class Coletaveis(pygame.sprite.Sprite):
    def __init__(self, pos, superficie, grupos, tipo, nome, quantidade=1, categoria='item', nivel=5):
        super().__init__(grupos)
        self.tipo = tipo # 'pocao''cinball' ou o tipo do pokemon
        self.nome = nome
        self.quantidade = quantidade
        self.categoria = categoria #item ou cinmon
        self.nivel = nivel
        self.image = superficie
        self.rect = self.image.get_rect(topleft=pos)
        self.hitbox = self.rect.copy()

def tentativa_coletar(rect_jogador, grupo_coletaveis, inventario, monstros_jogador):
    for alvo in list(grupo_coletaveis):
        if verificar_proximidade(75, rect_jogador, alvo):
            if alvo.categoria == 'item':
                inventario[alvo.tipo] += alvo.quantidade
                alvo.kill()
                return f"Você coletou {alvo.quantidade}x {alvo.nome}!"

            elif alvo.categoria == 'cinmon':
                if inventario['cinball'] > 0:
                    inventario['cinball'] -= 1
                    novo_slot = len(monstros_jogador)
                    monstros_jogador[novo_slot] = {
                        'nome': alvo.nome,
                        'tipo': alvo.tipo,
                        'nivel': alvo.nivel
                    }
                    alvo.kill()
                    return f"Você capturou {alvo.nome} (Nv. {alvo.nivel})!"
                else:
                    return "Você precisa de uma Cinball para capturar este CinMon!"

    return None    

