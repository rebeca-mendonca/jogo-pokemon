<img width="1599" height="899" alt="WhatsApp Image 2026-12-10 at 09 47 47" src="https://github.com/user-attachments/assets/a47401c8-5aba-47ab-919e-9483879afb56" />

# CInMons: Destino Cinistro

Projeto desenvolvido para a disciplina de Introdução à Programação do Centro de
Informática da UFPE (CIn-UFPE). 
É um jogo de aventura em pixel art no qual o
jogador explora cenários do CIn, encontra e captura CInMons e enfrenta
personagens em batalhas por turnos.


## Integrantes e divisão do trabalho

| Integrante | Contribuições |
| --- | --- |
| Amanda Caroline | Colisões; design; integração entre códigos; diálogos e história; coletáveis; interações; posicionamento de NPCs e travas de progressão. |
| Gustavo Salema | Sistema de combate; cálculo de dano; vantagens entre tipos; aprendizado de ataques por nível; evolução; captura com CInball; eventos e design. |
| Lara Vieira | Movimentação do personagem e câmera; transição entre mapas; gatilhos de encontros com CInMons; colisões; integração entre códigos; história e design. |
| Mateus Fonseca | Inventário e uso de coletáveis; organização do GitHub; menu de pausa; efeitos sonoros e CIndex. |
| Rebeca Mendonça | Menu principal; instruções; história inicial; seleção e nome do personagem; design. |


## Arquitetura e organização

O ponto de entrada é `main.py`, responsável por inicializar o Pygame, criar os
objetos centrais e coordenar os estados e o ciclo principal do jogo. A lógica
foi dividida em módulos para separar a interface, o mapa, o jogador, os
personagens não jogáveis e os sistemas de jogo:

- `constants.py` reúne dimensões, configurações, controles e dados de cenários,
  incluindo limites, portas e pontos de entrada.

- `classes/ui_telas.py` gerencia telas e menus; `utils/helpers.py` contém
  funções compartilhadas de desenho da interface e do guia de controles.

- `classes/jogador.py`, `classes/mapa.py` e `classes/colisoes/` cuidam da
  movimentação, animação, câmera, transições entre cenários e colisões.

- `classes/dialogo.py`, `classes/entidades_npc.py`, `classes/npc.py` e
  `classes/dados_npc.py` organizam diálogos, personagens e seus dados.

- `classes/coletaveis.py`, `classes/maleta.py`, `classes/travas.py` e
  `classes/mochila.py` implementam itens, escolha do CInMon inicial, itens do
  mapa e bloqueios ligados à progressão.

- `classes/cindex.py` e `classes/equipe_cinmon.py` cuidam do registro e da
  visualização da equipe.

- `batalha/main.py` implementa batalhas, espécies, ataques, turnos, captura,
  experiência, evolução e persistência dos dados da equipe em JSON.

- `assets/imagens/` e `assets/sons/` armazenam os recursos visuais e sonoros.

O fluxo principal começa na tela inicial e passa pela escolha do personagem e
pela introdução da história. No mapa, o jogador pode explorar cenários,
conversar com NPCs, obter itens, capturar CInMons e avançar até os confrontos
com Raissa e Lyoda. A equipe, os itens e o combate são conectados para que as
ações feitas durante a exploração tenham efeito nas batalhas.

### Arquivos

```text
```CINMON/ Destino CInistro
│
├── assets
│    ├── imagens
│    │    ├── background
│    │    ├── cenarios
│    │    ├── cinmons
│    │    ├── itens
│    │    ├── personagens
│    │    └── CInmon
│    └── sons
├── batalha
│    ├── main.py
│    └── save_cinmon.json
│
├── classes
│    ├── colisoes
│    │    ├── colisao.py
│    │    └── obstaculos.py
│    ├── batalha.py
│    ├── cindex.py
│    ├── coletaveis.py
│    ├── dados_npc.py
│    ├── dialogo.py
│    ├── entidades_npc.py
│    ├── equipe_cinmon.py
│    ├── jogador.py
│    ├── maleta.py
│    ├── mapa.py
│    ├── mochila.py
│    ├── npc.py
│    ├── travas.py
│    └── ui_telas.py
│
├── utils
│    └── helpers.py
│
├── .gitignore
├── README.md
├── constants.py
└── main.py```
```

Os fundos quadriculados/brancos das imagens de origem foram removidos nas bordas
para gerar PNGs com transparência. Revise os sprites; se algum detalhe de fundo
tiver permanecido, podemos ajustar a máscara.


## Ferramentas, bibliotecas e justificativas

- **Python 3**: linguagem usada para implementar a lógica do jogo e praticar os
  conceitos da disciplina.

- **Pygame-CE** (`pygame-ce`, definido em `requirements.txt`): biblioteca
  escolhida para a janela, o ciclo de eventos, o desenho de imagens e textos,
  os controles, as colisões e a reprodução de áudio.

- **Biblioteca padrão do Python**: módulos como `pathlib`, `random`, `json`,
  `os` e `sys` auxiliam na localização de recursos, geração de situações
  aleatórias, salvamento e execução do jogo sem dependências adicionais.

- **Git e GitHub**: utilizados para versionar o código e colaborar na
  integração do trabalho da equipe.


## Conceitos da disciplina aplicados

- **Variáveis, tipos e operadores**: coordenadas, vida, energia, dano, nível e
  estado do jogo.

- **Condicionais e laços de repetição**: regras de movimento, colisão,
  progressão, combate e processamento contínuo dos eventos.

- **Funções e modularização**: responsabilidades separadas entre os arquivos
  de `classes/`, `utils/` e `batalha/`.

- **Listas e dicionários**: dados de espécies, ataques, NPCs, cenários,
  inventário e opções de interface.

- **Classes e objetos**: representação de jogador, mapa, NPCs, itens e telas.

- **Eventos e estados**: resposta a teclado e mouse, navegação entre telas e
  atualização da partida.

- **Arquivos**: carregamento de imagens e sons e persistência dos dados de
  batalha em JSON.


## Capturas de tela
Sistema em Funcionamento
<img width="1599" height="899" alt="a" src="https://github.com/user-attachments/assets/373e868a-e210-44c3-819e-0127ae30ca8c" />
<img width="1599" height="899" alt="b" src="https://github.com/user-attachments/assets/b48db677-34fd-4f6b-a7fe-f1ade73c21a7" />
<img width="1599" height="899" alt="c" src="https://github.com/user-attachments/assets/d1c4c2e0-e110-487d-9557-6cddb796e327" />
<img width="1599" height="899" alt="d" src="https://github.com/user-attachments/assets/17c6e67a-dccb-43d7-a0e1-a1b569f681ce" />
<img width="1599" height="899" alt="e" src="https://github.com/user-attachments/assets/c4e522bb-e373-4055-a0a6-a5f7d19ea10d" />
<img width="1456" height="821" alt="imageg 3" src="https://github.com/user-attachments/assets/aa6875d9-8bc0-42d3-b43c-0b30aff568ac" />
<img width="1454" height="804" alt="image (2)" src="https://github.com/user-attachments/assets/cffb74df-1fd4-4eba-bf6d-b2dba045586a" />
<img width="1456" height="820" alt="image (4" src="https://github.com/user-attachments/assets/9dea8314-1644-4784-928a-165606545ca5" />


## Desafios e lições aprendidas

Entre os desafios do projeto estiveram organizar os dados de várias espécies
em uma estrutura reutilizável; coordenar turnos, ataques, danos e condições de
vitória e derrota; integrar captura, equipe, evolução e experiência; preservar
os dados no salvamento; e manter os comandos, as telas, as animações e os
personagens sincronizados.

O desafio mais abrangente foi integrar esses sistemas sem perder a consistência
dos dados compartilhados entre exploração, inventário e combate. A divisão das
responsabilidades em módulos e funções ajudou a manter cada funcionalidade
organizada e a conectar os sistemas. O desenvolvimento também reforçou a
importância de testar diferentes situações para encontrar erros de lógica.

As principais lições aprendidas foram:

- dividir o código em funções e módulos com responsabilidades específicas;
- usar estruturas de dados que facilitem a organização e a expansão do jogo;
- verificar diferentes fluxos e situações para identificar erros de lógica;
- planejar a integração entre funcionalidades que compartilham equipe,
  inventário, progresso e dados salvos.


# Como executar

## 1. Requisitos

- Python 3.10 ou superior (recomendado)
- Windows, macOS ou Linux


## 2. Instalação

Abra o terminal dentro da pasta `CINMON` e execute:

```bash
python -m venv .venv
```

Ative o ambiente virtual:

**Windows (PowerShell):**
```powershell
.venv\Scripts\Activate.ps1
```

**Windows (Prompt de Comando):**
```bat
.venv\Scripts\activate.bat
```

**macOS / Linux:**
```bash
source .venv/bin/activate
```
É necessário ter Python 3 instalado. Na raiz do repositório, instale a
dependência e inicie o jogo:
Instale o Pygame-CE:

```bash
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
```


## 3. Executar

Na pasta do projeto:

```bash
python main.py
```


## 4. Controles

- Na tela inicial, clique em **JOGAR** ou pressione **Enter/Espaço** para abrir a placa.
- Na placa, clique em **BATALHA** para iniciar; **Esc** ou **ESC - Voltar** retorna à tela inicial.
- Na batalha, **W A S D** movem a seleção. **Enter/Espaço** confirmam.
- Também é possível clicar nas opções do menu de batalha e nos ataques. Cada ataque consome 1 QR.
- Depois do ataque do jogador, pressione **Enter/Espaço** ou clique na tela para o adversário contra-atacar.
- Nas mensagens de **MOCHILA** e **CINMON**, pressione **Enter/Espaço** ou clique para voltar ao menu.
- **FUGIR** ou **Esc** fecha a batalha e retorna ao menu principal.
- Na tela de fim da batalha, **Enter/Espaço** ou clique fecha a batalha.


## 5. Próximas etapas

1. Separar dados dos CINMON e ataques em arquivos JSON.
2. Adicionar animações de ataque e efeitos de dano.
3. Implementar troca de CINMON, bolsa e captura.
4. Adicionar vantagens e desvantagens entre tipos.
5. Adaptar a execução para navegador com Pygbag.
6. Publicar a versão web usando GitHub Pages.


## 6. Navegador e GitHub

Primeiro teste localmente com `python main.py`. Depois que o protótipo estiver
estável, vamos adaptar o loop principal para o modo assíncrono exigido pelo
Pygbag e preparar a publicação. O GitHub guarda o código; GitHub Pages hospeda
os arquivos web gerados, não executa Python/Pygame diretamente.
