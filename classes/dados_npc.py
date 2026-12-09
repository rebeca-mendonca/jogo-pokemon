DADOS_NPCS = {
    'ProfByte': {
        'dialogo': {
            'padrao': [
                'Olá! Bem-vindo ao Centro de Informática UFPE!',
                'Pegue seu primeiro CInMon na maleta antes de ir para o Bloco E!'
            ],
            'pegou_maleta': [
                'Ótima escolha! A passagem para o Bloco E já está liberada.',
                'Use suas CInballs para capturar novos CInMons!'
            ]
        },
        'direcoes': ['baixo'],
        'sem_batalha': True
    }
}

INICIAIS_MALETA = ['Charcabrás', 'Teuthis', 'Largatixe']

DADOS_CINMONS = {
    # Exclusivos da maleta (não aparecem na captura)
    'Charcabrás': {'tipo': 'Fogo',  'hp_max': 15, 'energia_max': 7},
    'Teuthis':    {'tipo': 'Água',  'hp_max': 13, 'energia_max': 17},
    'Largatixe':  {'tipo': 'Grama', 'hp_max': 15, 'energia_max': 17},

    # Capturáveis no mapa_cin e no bloco_e
    'Flormaja':   {'tipo': 'Grama', 'hp_max': 14, 'energia_max': 14},
    'Fúria':      {'tipo': 'Água',  'hp_max': 16, 'energia_max': 12},
    'Foguara':    {'tipo': 'Fogo',  'hp_max': 16, 'energia_max': 12},
}
