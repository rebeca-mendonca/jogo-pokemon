import pygame

#(x,y,largura,altura)
OBSTACULOS = {bloco_a : [pygame.Rect(234,742,56,93) #lixeira
                        ],
             grad_5 : [pygame.Rect(344,519,125,274), #mesa de baixo primera coluna
                       pygame.Rect(594,515,127,288), #mesa de baixo segunda coluna
                       pygame.Rect(837,519,134,283), #mesa de baixo terceira coluna
                       pygame.Rect(1087,517,125,281), #mesa de baixo quarta coluna
                       pygame.Rect(1328,517,129,286), #mesa de baixo quinta coluna
                       pygame.Rect(56,669,56,100), #ar-condicionado de baixo
                       pygame.Rect(58,367,123,167) #mesa do computador e telão
                      ],
             bloco_e : [pygame.Rect(1333,167,160,716), #escada
                        pygame.Rect(811,813,269,122), #sofá da direita
                        pygame.Rect(606,839,181,76), #dois banquinhos
                        pygame.Rect(328,816,267,120), #sofá da esquerda
                        pygame.Rect(82,573,65,236), #a mesa que tem as flores encima e negocinho do lado dela no cha
                        pygame.Rect(48,439,38,122), #coissa marrom q parece um baú
                        pygame.Rect(63,325,59,78) #lixeira  
                       ],
             cin : [pygame.Rect(269,799,362,376), #buraco preto de baixo
                    pygame.Rect(33,83,62,96), #buraco pequeno de cima
                    pygame.Rect(119,45,216,84), #parte vermelha do lado do buraco pequeno
                    pygame.Rect(317,47,807,355), #buraco grandão de cima
                    pygame.Rect(43,302,97,73), #primeira vaga de cima pra baixo
                    pygame.Rect(215,428,78,66), #segunda vaga seguindo a mesma ordem
                    pygame.Rect(59,551,84,66), #terceira vaga mesma ordem e tals
                    pygame.Rect(213,621,81,68), #quarta vaga
                    pygame.Rect(59,884,83,54), #quinta vaga
                    pygame.Rect(59,992,84,55) #sexta vaga
                   ] }
