"""Pessoas do estilo travado, nas medidas da referencia (altura 88):
cabeca 12 de largura e 14 de altura (6 cabecas), ombro que cai aos poucos, pernas em A com vao, pe pequeno,
roupa quase preta nas laterais com listras claras so no meio."""
import random
K = '1b140f'
PELE = {'s': '7b3c3c', 'm': 'ab7d79', 'l': 'd4a3a9', 'b': 'fcccc5'}

HOMEM = '''
...KKKKKKK..
..KHHHHHHHK.
.KHHhhHHHHHK
.KHHHsllbHHK
.KHHsllbbblK
.KHHKKKmKKKK
.KsHKmKlKbKK
.KmsmmsllsmK
..KssmssmmsK
..KHsKKKKmHK
..KHHHssHHHK
...KHHHHHHK.
...KKHHHHK..
.....KKKK...'''
MULHER = '''
...KKKKKK...
..KhhjjhhKK.
.KhhjjhhhhhK
.KhhhsllbhhK
.KhhsllbbbhK
KHhhKKKlKKhK
KHhsKmKlKbhK
KHhsmmslblhK
KHhhsmssllhK
KHhhsmKKmhhK
KHhHKsmmsKhK
KHhHKKssKKhK
KHhhHKssKhhK
KHhhHKsmKhHK'''

def linhas(pts):
    F = {}
    for (xa, ya), (xb, yb) in zip(pts, pts[1:] + pts[:1]):
        n = max(1, int(max(abs(xb - xa), abs(yb - ya)) * 2))
        for i in range(n + 1):
            x, y = xa + (xb - xa) * i / n, int(ya + (yb - ya) * i / n + .5)
            a, b = F.get(y, (99, -99)); F[y] = min(a, x), max(b, x)
    return {y: (int(a + .5), int(b + .5)) for y, (a, b) in F.items()}

def parte(t, pts, tons, listras, R, quebra=.08, abre=''):
    """listras: um tom por faixa vertical (0 escuro .. n claro), da esquerda para a direita. A listra falha e treme como pano.
    abre: lados sem contorno ('e' esquerda, 'd' direita, 'c' cima, 'b' baixo)"""
    F, pula = linhas(pts), {}
    Y = sorted(F)
    for y in Y:
        a, b = F[y]
        for x in range(a, b + 1):
            i = min(len(listras) - 1, int((x - a + .5) / (b - a + 1) * len(listras)))
            q = int(listras[i])
            if pula.get(x, 0) > 0: pula[x] -= 1; q = max(0, q - 1)
            elif R.random() < quebra: pula[x] = R.randint(1, 5)
            c, d = F.get(y - 1), F.get(y + 1)
            borda = (x == a and 'e' not in abre) or (x == b and 'd' not in abre) \
                or ('c' not in abre and (not c or not c[0] <= x <= c[1])) or ('b' not in abre and (not d or not d[0] <= x <= d[1]))
            t.px(x, y, K if borda else tons[min(q, len(tons) - 1)])

def mapa(t, m, x, y, C):
    for j, l in enumerate(m.strip('\n').split('\n')):
        for i, c in enumerate(l):
            if c != '.': t.px(x + i, y + j, C[c])

MAO_E = '''
KmlK
smlK
KmlK
KsmK
.KK.'''
MAO_D = '''
KmlK
KmbK
KslK
KsmK
.KK.'''
PC = dict(PELE, K=K)

def homem(Tela):
    R, t = random.Random(3), Tela(42, 90)
    JAQ, CAL, BOTA = (K, '33231c', '5b3c24', '8c6b4a'), ('3b3332', '636463', '847c73', '9b8b83'), (K, '33231c', '544233')
    parte(t, [(12, 41), (20, 41), (20, 47), (18, 57), (16, 68), (15, 84), (10, 84), (10, 72), (11, 58)], CAL, '012231', R)
    parte(t, [(20, 41), (28, 41), (29, 56), (31, 69), (32, 84), (27, 84), (26, 70), (23, 57), (20, 47)], CAL, '012321', R)
    for x, y in ((12, 63), (26, 62), (11, 79), (28, 78)):
        for i in range(3): t.px(x + i, y + i // 2, CAL[0])
    parte(t, [(10, 84), (15, 84), (15, 87), (7, 87), (8, 85)], BOTA, '0121', R)
    parte(t, [(27, 84), (32, 84), (35, 86), (35, 87), (27, 87)], BOTA, '0121', R)
    parte(t, [(17, 15), (23, 15), (23, 42), (17, 42)], ('736452', 'a3a395', 'd3b48a', 'e5d0a9'), '013331', R, .04, 'edcb')       # camisa
    for y in (24, 31): t.px(20, y, '736452'); t.px(21, y, '736452')
    for x in range(17, 24): t.px(x, 41, K); t.px(x, 42, '544233' if x != 20 else 'a3a395')
    parte(t, [(17, 14), (13, 17), (11, 20), (11, 32), (12, 43), (18, 43), (18, 30), (17, 21)], JAQ, '0112032', R)              # jaqueta
    parte(t, [(22, 14), (26, 16), (29, 20), (29, 32), (28, 43), (23, 43), (22, 30), (23, 21)], JAQ, '2302110', R)
    for x, y in ((15, 16), (15, 17), (16, 18), (16, 19), (24, 16), (24, 17), (24, 18)): t.px(x, y, JAQ[3])                       # gola
    parte(t, [(13, 17), (10, 19), (8, 27), (6, 40), (10, 40), (12, 30), (12, 22)], JAQ, '01210', R, .12)
    parte(t, [(27, 17), (30, 19), (32, 28), (33, 40), (29, 40), (28, 30), (28, 22)], JAQ, '01210', R, .12)
    mapa(t, MAO_E, 6, 41, PC); mapa(t, MAO_D, 30, 41, PC)
    for x in range(18, 23):
        for y in range(13, 16): t.px(x, y, PELE['s'] if x < 21 else PELE['m'])
    mapa(t, HOMEM, 14, 0, dict(PC, H='17141f', h='33231c'))
    return t

def mulher(Tela):
    R, t = random.Random(8), Tela(42, 90)
    BLU, CAL, MOC, BOTA = ('322324', '4a1a1c', '7b3c3c', '934a4c'), ('22242b', '333a3c', '425359', '4c5b5c'), (K, '33231c', '544233', '736452'), (K, '33231c', '544233')
    parte(t, [(13, 19), (28, 19), (30, 24), (30, 37), (27, 40), (13, 40), (10, 36), (10, 24)], MOC, '1210121', R)             # mochila
    parte(t, [(14, 43), (20, 43), (20, 49), (19, 58), (17, 69), (17, 84), (13, 84), (13, 71), (13, 58), (13, 48)], CAL, '012321', R)
    parte(t, [(20, 43), (26, 43), (27, 49), (27, 58), (27, 70), (28, 84), (24, 84), (23, 70), (22, 58), (20, 49)], CAL, '012321', R)
    for x, y in ((14, 64), (24, 63)):
        for i in range(3): t.px(x + i, y + i // 2, CAL[0])
    parte(t, [(13, 82), (17, 82), (17, 87), (11, 87), (11, 85)], BOTA, '0121', R)
    parte(t, [(24, 82), (28, 82), (30, 86), (30, 87), (24, 87)], BOTA, '0121', R)
    parte(t, [(18, 15), (22, 15), (26, 18), (26, 25), (24, 34), (26, 40), (26, 45), (21, 44), (14, 45), (14, 40), (16, 34), (14, 25), (14, 18)], BLU, '0112332210', R)
    for y in range(18, 36):                                 # alcas
        for x, c in ((15 + (y > 26), MOC[2]), (16 + (y > 26), K), (24 - (y > 28), MOC[3]), (23 - (y > 28), K)): t.px(x, y, c)
    parte(t, [(14, 18), (12, 20), (11, 28), (10, 40), (13, 40), (14, 30), (15, 22)], BLU, '01210', R, .12); mapa(t, MAO_E, 9, 41, PC)
    parte(t, [(26, 18), (28, 20), (30, 27), (31, 33), (28, 34), (27, 28)], BLU, '01210', R, .12)
    parte(t, [(31, 33), (29, 35), (24, 29), (25, 26), (30, 31)], BLU, '1222', R); mapa(t, MAO_D, 22, 23, PC)
    for x in range(18, 23):
        for y in range(13, 17): t.px(x, y, PELE['s'] if x < 21 else PELE['m'])
    mapa(t, MULHER, 14, 0, dict(PC, H='33231c', h='5b3c24', j='8c6b4a'))
    for x0, n in ((14, (4, 8, 10, 7, 3)), (23, (4, 8, 6))):  # mechas caem no ombro
        for i, a in enumerate(n):
            for y in range(14, 14 + a): t.px(x0 + i, y, K if y == 13 + a or i in (0, len(n) - 1) else '5b3c24' if i % 2 else '33231c')
    return t
