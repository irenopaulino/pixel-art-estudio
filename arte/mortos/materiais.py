"""Tabela unica de materiais: todo desenho do projeto tira os tons daqui, do escuro ao claro. Mesmo material, mesmos tons, em qualquer peca (regra 5 do ESTILO.md).
Medido na referencia aprovada: madeira quente com faixa clara, metal cinza claro com quina acesa, sombra que esfria."""
K, K2 = '1b140f', '17141f'                                                   # contorno e buraco. So eles sao preto
MADEIRA = (K, '33231c', '3b3332', '5b3c24', '8c6b4a', 'a47254')              # poste, cabana, carroca, cruz, tronco morto
TELHA = ('33231c', '3b3332', '544233', '736452', '8c6b4a')                    # madeira que toma chuva: a mesma, mais cinza
COURO = (K, '33231c', '5b3c24', '8c6b4a')                                     # jaqueta do heroi e trapo do zumbi
METAL = (K, '3b3332', '534343', '636463', '847c73', 'a3a395')                # pistola, silo, para-choque, ferragem
LATA = ('22242b', '333a3c', '425359', '4c5b5c', '70857d', '8ea193')          # metal pintado: mesma logica, na cor da tinta
FERRUGEM = ('33231c', '5b3c24', '8c6b4a')
PEDRA = ('322324', '3b3332', '534343', '636463', '847c73')                    # poco, chamine, bloco
OSSO = ('534343', '847c73', 'a3a395', 'd3b48a')
SANGUE = ('4a1a1c', '7b3c3c', '934a4c')
CARNE = ('322324', '4a1a1c', '7b3c3c', 'ab7d79', 'd4a3a9')                    # pele: sombra vai para o vinho
FOLHA = ('22242b', '333a3c', '4c5b5c')
# preto que cai na luz vira o tom escuro do material vizinho
ESCURO = {'33231c': K, '322324': K, '3b3332': '322324', '544233': '33231c', '5b3c24': '33231c', '736452': '3b3332', '8c6b4a': '544233', 'a47254': '5b3c24', '534343': '322324', '636463': '3b3332', '847c73': '534343', '9b8b83': '534343', 'a3a395': '534343', 'd3b48a': '736452', 'e5d0a9': '736452',
    '22242b': K2, '333a3c': '22242b', '425359': '22242b', '4c5b5c': '333a3c', '647571': '333a3c', '70857d': '425359', '8ea193': '425359', '4a1a1c': '322324', '7b3c3c': '4a1a1c', '934a4c': '4a1a1c', 'ab7d79': '7b3c3c', 'd4a3a9': '7b3c3c'}
