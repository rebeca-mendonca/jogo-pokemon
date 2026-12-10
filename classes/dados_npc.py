DADOS_NPCS = {
    'ProfByte': {
        'dialogo': {
            'padrao': [
                'Olá! Bem-vindo ao Centro de Informática UFPE!',
                'Me ajude a recuperar a minha maleta e a passagem para os Blocos será liberada.'
            ],
            'pegou_maleta': [
                'Você encontrou minha maleta!! Muito obrigado!',
                'Abra a maleta e escolha um dos 3 CinMons para ser seu parceiro'],
            'abriu_maleta': [
                'Ótima escolha! A passagem para os blocos do CIn já está liberada.',
                'Use suas CInballs para capturar novos CInMons!'
            ]
        },
        'direcoes': ['baixo'],
        'sem_batalha': True
    },
    'NpcBlocoA': {
        'nome': 'Gustavo',
        'dialogo': {
            'padrao': [
                'Olá! Bem-vindo ao Bloco A!',
                'Cuidado subindo pro Grad 5!',
                'Os CInMons selvagens estão atacando sem parar por aqui.',
                'Desde que o Lyoda conectou aquele tal de Dikastis na rede do CIn, o sistema tá julgando tudo como "Wrong Answer" ',
                'e deixando os monstrinhos agitados — até minha recursão travou!'
            ]
        }
    },
    'NpcEstacionamento': {
        'nome': 'Amanda',
        'dialogo': {
            'padrao': [
                'Olá! Bem-vindo ao estacionamento do CIn',
                'Preciso te contar algo...',
                'Achei que esperar o ônibus em frente ao CIn ia ser tranquilo ...',
                'Mas a Equipe CInistra tá roubando os CInMons de todo mundo!',
                'Ouvi dizer que o líder Lyoda tá usando algum código secreto pra rastrear as CInBalls dos alunos!'
            ]
        }
    },
    'NpcGrad5': {
        'nome': 'Lara',
        'dialogo': {
            'padrao': [
                'Você também veio enfrentar o Lyoda?',
                'Eu tentei desafiar ele e meus CInMons levaram uma surra... ',
                'Pelo menos ele é orgulhoso o bastante pra deixar você curar sua equipe antes da luta.',
                'Cuidado quando ele ativar o protocolo Dikastis!'
            ]
        }
    },
    'NpcEntrabaBlocoE': {
        'nome': 'Rebeca',
        'dialogo': {
            'padrao': [
                'Ei, cuidado se for entrar no Bloco E!', 
                'A Monitora Raissa tá barrando todo mundo em nome da Equipe CInistra.',
                'Se o seu CInMon tiver com pouco HP, procura as poções espalhadas pela área externa do CIn antes de encarar ela!'
            ]
        }
    },
    'NpcBlocoE': {
        'nome': 'Mateus',
        'dialogo': {
            'padrao': [
              'Shhh! Fala baixo... ',
              'Consegui esconder minha última CInBall antes da Raissa passar por aqui.',
              'Ela deixou escapar que esse código tem um nome: Dikastis.',
              'E que o Lyoda ativou ele lá no Grad 5 para controlar todos os CInMons do Centro!'  
            ]
        }
    },
    'NpcRaissa': {
        'nome': 'Raissa',
        'dialogo': {
            'padrao': [
                'Parado aí! Ninguém passa pelo Bloco E sem autorização da Equipe CInistra!',
                'Aquele novato escondido ali atrás já deu com a língua nos dentes sobre o Dikastis?',
                'Não importa — você não vai chegar perto do Grad 5 para atrapalhar o Prof. Lyoda!'
            ]
        }
    },
    'NpcProfVilao': {
        'nome': 'Lyoda',
        'dialogo': {
            'padrao': [
                'Então você conseguiu passar pela Raissa e chegou até o Grad 5... ',
                'Impressionante, mas inútil!',
                'Com o poder do Dikastis conectado à rede do CIn, eu controlo cada bit e cada CInMon deste instituto.',
                'Prepare-se para receber um "Wrong Answer" definitivo!'
            ]
        }
    }
}

INICIAIS_MALETA = ['Charcabrás', 'Teuthis', 'Lagartixe']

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
