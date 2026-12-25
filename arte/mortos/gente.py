"""Pessoas do estilo travado, de frente. Cada parte do corpo e um contorno fechado com sombra e luz proprias."""
import random
K, K2 = '17141f', '1b140f'
PELE = {'s': '7b3c3c', 'm': 'ab7d79', 'l': 'd4a3a9', 'b': 'fcccc5'}

HOMEM = '''
.....KKKKKK.....
...KKHHHHHHKK...
..KHHHhhhhHHHK..
.KHHHHHhhhhHHHK.
.KHHHHHHHHHHHHK.
.KHHsllllbbbHHK.
.KHsmllllbbblHK.
.KHsmllllbbblHK.
.KsKKKKllKKKKlK.
KmsmKKmlbmKKmlmK
KsmmmmmlbmmllllK
.KsmmmslbbmlllK.
.KsmmmssslmllmK.
.KHsHHHHHHHHmHK.
.KHHHsssssmHHHK.
..KHHHHHHHHHHK..
...KHHHHHHHHK...
....KKKKKKKK....'''
MULHER = '''
.....KKKKKK.....
...KKHhhhhHKK...
..KHHhhjjhhHHK..
.KHHhhjhhjhhHHK.
.KHHhhHHhhhhhHK.
KHHhHslllbbhhHHK
KHHHsmlllbbblHHK
KHHHsmllllbblHHK
KHHsKKKllKKKlhHK
KHHsmKmlbmKllhHK
KHHsmmmlbmlllhHK
KHHsmmslbbllmhHK
KHHhsmmmllllshHK
KHHhssmKKKlmsHHK
KHHhKsmmlmmsKhHK
KHHhHKssmmsKHhHK
KHHhHHKssssKHhHK
KHHhhHKsmmmKhhHK'''

def linhas(pts):
    """contorno fechado -> {y: (x0, x1)}"""
    F = {}
    for (xa, ya), (xb, yb) in zip(pts, pts[1:] + pts[:1]):
        n = max(1, int(max(abs(xb - xa), abs(yb - ya)) * 2))
        for i in range(n + 1):
            x, y = xa + (xb - xa) * i / n, int(ya + (yb - ya) * i / n + .5)
            a, b = F.get(y, (99, -99)); F[y] = min(a, x), max(b, x)
    return {y: (int(a + .5), int(b + .5)) for y, (a, b) in F.items()}

def parte(t, pts, tons, R, fio=.0, luz=.68, sombra=.3, borda=True):
    """preenche: sombra a esquerda, meio, luz a direita; fio = riscos verticais de pano"""
    F = linhas(pts); Y = sorted(F)
    risco = {}
    for y in Y:
        a, b = F[y]
        for x in range(a, b + 1):
            u = (x - a) / max(1, b - a)
            q = 0 if u < sombra else 2 if u > luz else 1
            if risco.get(x, 0) > 0: risco[x] -= 1; q = max(0, q - 1)
            elif R.random() < fio: risco[x] = R.randint(4, 9)
            cima, baixo = F.get(y - 1), F.get(y + 1)
            fora = x in (a, b) or not cima or not baixo or not cima[0] <= x <= cima[1] or not baixo[0] <= x <= baixo[1]
            t.px(x, y, K2 if borda and fora else tons[q])

def cabeca(t, mapa, x, y, cab):
    C = dict(PELE, K=K, H=cab[0], h=cab[1], j=cab[2])
    for j, l in enumerate(mapa.strip('\n').split('\n')):
        for i, c in enumerate(l):
            if c != '.': t.px(x + i, y + j, C[c])

def espelha(pts, eixo=22): return [(2 * eixo - x, y) for x, y in pts]

def mao(t, x, y, lado):
    M = ['KmllK', 'KmlbK', 'smlbK', 'smllK', 'KsmlK', '.KKK.'] if lado < 0 else ['KmllK', 'KmlbK', 'KmlbK', 'KsmlK', 'KsmmK', '.KKK.']
    for j, l in enumerate(M):
        for i, c in enumerate(l):
            if c != '.': t.px(x + i, y + j, dict(PELE, K=K2)[c])

def pernas(t, tons, bota, R, esq, dir_, pes, joelhos):
    """cada perna tem o seu contorno: o peso fica numa delas, nada e espelhado"""
    for p in (esq, dir_): parte(t, p, tons, R, .035)
    for y in range(48, 54): t.px(22, y, K2)                 # costura
    for x0, y0 in joelhos:                                  # dobra do pano no joelho e na barra
        for i in range(5): t.px(x0 + i, y0 + (i + 1) // 2, tons[0])
        for i in range(4): t.px(x0 + i, y0 + 12 - i // 2, tons[0])
    for p in pes: parte(t, p, bota, R)

def homem(Tela):
    R, t = random.Random(3), Tela(45, 90)
    JAQ, CALCA = ('33231c', '5b3c24', '8c6b4a'), ('636463', '847c73', 'a3a395')
    pernas(t, CALCA, ('17141f', '33231c', '3b3332'), R,
           [(13, 47), (22, 47), (22, 53), (21, 60), (19, 67), (20, 74), (18, 83), (11, 83), (12, 76), (11, 68), (13, 58)],
           [(22, 47), (31, 47), (32, 56), (31, 66), (33, 74), (33, 83), (27, 83), (26, 75), (25, 66), (23, 54)],
           ([(11, 82), (18, 82), (18, 87), (8, 87), (8, 85)], [(27, 82), (33, 82), (37, 85), (37, 87), (27, 87)]), ((13, 66), (26, 64)))
    parte(t, [(18, 18), (26, 18), (26, 48), (18, 48)], ('847c73', 'a3a395', 'd3dcc0'), R, .03, borda=False)   # camiseta
    for x in range(18, 27): t.px(x, 47, K2); t.px(x, 48, '544233')
    t.px(22, 47, '9b8b83'); t.px(22, 48, '9b8b83')
    J = [(17, 18), (12, 20), (11, 30), (12, 40), (11, 49), (15, 50), (19, 49), (18, 36), (18, 26)]                                # jaqueta aberta
    parte(t, J, JAQ, R, .05, luz=.8, sombra=.45); parte(t, espelha(J), JAQ, R, .05, luz=.5, sombra=.12)
    for l in (-1, 1):                                       # gola e bolso
        for i in range(6):
            x = 22 + l * (3 + i // 3); t.px(x, 19 + i, JAQ[2 if l > 0 else 1]); t.px(x + l, 19 + i, JAQ[2 if l > 0 else 1]); t.px(x + 2 * l, 19 + i, K2)
        for i in range(5): t.px(22 + l * (5 + i), 39 + (i > 2), K2)
    A = [(12, 20), (9, 22), (7, 30), (5, 45), (10, 45), (12, 33), (13, 26)]
    parte(t, A, JAQ, R, .04, luz=.75, sombra=.4); parte(t, espelha(A), JAQ, R, .04, luz=.45, sombra=.15)
    mao(t, 5, 45, -1); mao(t, 35, 45, 1)
    for x in range(20, 25):
        for y in range(17, 20): t.px(x, y, PELE['s'] if x < 23 or y < 18 else PELE['m'])
    cabeca(t, HOMEM, 14, 0, (K, '33231c', '5b3c24'))
    return t

def mulher(Tela):
    R, t = random.Random(5), Tela(45, 90)
    BLU, CALCA, MOC = ('4a1a1c', '7b3c3c', '934a4c'), ('333a3c', '425359', '647571'), ('33231c', '544233', '736452')
    parte(t, [(11, 21), (33, 21), (35, 27), (35, 42), (32, 45), (12, 45), (9, 42), (9, 27)], MOC, R, .03)      # mochila
    pernas(t, CALCA, ('17141f', '33231c', '3b3332'), R,
           [(13, 46), (22, 46), (22, 54), (21, 62), (19, 68), (19, 76), (18, 83), (13, 83), (13, 75), (14, 67), (12, 56)],
           [(22, 46), (31, 46), (32, 55), (30, 66), (31, 74), (30, 83), (25, 83), (25, 74), (24, 66), (22, 55)],
           ([(13, 81), (18, 81), (18, 87), (10, 87), (10, 85)], [(25, 81), (30, 81), (33, 85), (33, 87), (25, 87)]), ((15, 66), (25, 65)))
    parte(t, [(18, 18), (26, 18), (30, 20), (30, 28), (28, 37), (31, 48), (27, 49), (21, 48), (13, 49), (15, 37), (14, 28), (14, 20)], BLU, R, .035)
    for x in range(14, 31): t.px(x, 45 + (x % 5 == 0), BLU[0])
    for l in (-1, 1):                                       # alcas
        for y in range(19, 37):
            x = 22 + l * (6 + (y > 31)); t.px(x, y, MOC[2]); t.px(x - l, y, K2); t.px(x + l, y, MOC[1])
    A = [(13, 20), (10, 22), (9, 31), (8, 44), (12, 44), (14, 33), (14, 26)]
    parte(t, A, BLU, R, .03, luz=.75, sombra=.4); mao(t, 8, 44, -1)
    parte(t, [(31, 20), (34, 22), (36, 30), (37, 37), (33, 38), (31, 31), (30, 25)], BLU, R, .03, luz=.45, sombra=.15)
    parte(t, [(37, 37), (34, 39), (28, 32), (30, 28), (36, 34)], BLU, R, luz=.5, sombra=.2)                    # braco dobrado, segura a alca
    mao(t, 26, 26, 1)
    for x in range(20, 25):
        for y in range(17, 21): t.px(x, y, PELE['s'] if x < 22 or y < 18 else PELE['m'])
    cabeca(t, MULHER, 14, 0, ('33231c', '5b3c24', 'a47254'))
    for x0, x1, n in ((14, 18, 8), (26, 29, 7)):             # cabelo cai no ombro, em pontas
        for x in range(x0, x1 + 1):
            f = n - (x * 3) % 4 - (x in (x0, x1)) * 2
            for y in range(18, 18 + f): t.px(x, y, K2 if x in (x0, x1) or y == 17 + f else '5b3c24' if x % 3 else '33231c')
    return t
