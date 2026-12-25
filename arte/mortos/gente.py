"""Pessoas do estilo travado, nas medidas da referencia (altura 88):
cabeca 12 de largura e 14 de altura (6 cabecas), ombro que cai aos poucos, pernas em A com vao, pe pequeno,
roupa quase preta nas laterais com listras claras so no meio."""
import random
K = '1b140f'
PELE = {'s': '7b3c3c', 'm': 'ab7d79', 'l': 'd4a3a9', 'b': 'fcccc5', 'd': '4a1a1c'}

HOMEM = '''
...KKKKKKK..
..KHHHHHHHK.
.KHHHhHHHHHK
.KHHHllbblHK
.KHHmlbbblmK
.KHHsmmsmmsK
.KHKKKKsKKKK
.KHdmlsmlbdK
.KKsmlddllsK
..KssmdssmsK
..KHKKKKKKHK
..KHHHdsHHHK
...KHHmsHHK.
....KKHHKK..'''
MULHER = '''
...KKKKKK...
..KhhjjhhKK.
.KhhjjhhhhHK
.KhhhjhhhhHK
KhhhhlbbhhHK
KhhHllbbblHK
KhHmKKllKKHK
KhHmsKlbKshK
KhHmllmbblhK
KhHsmlsblmhK
KhhHmldmlHhK
KHhHmsddmHhK
KHhhHmllHHhK
KHhhHKmmKHhK
.KhhHsmlKHhK
.KhhHsmlKhhK
.KHhhKmlKhHK
..KHhK..KhHK
..KKhK..KhK.
....KK..KK..'''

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
            t.px(x, y, (K if R.random() < .55 else tons[0]) if borda else tons[min(q, len(tons) - 1)])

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

def solta_contorno(t, R, preto=.5):
    """o contorno da referencia falha: cerca de 60% da borda e quase preta, em trechos; no resto a roupa encosta no fundo.
    Falha mais no lado da luz (direita)"""
    fora = lambda x, y: (x, y) not in t.p
    B = [q for q in t.p if any(fora(q[0] + i, q[1] + j) for i, j in ((1, 0), (-1, 0), (0, 1), (0, -1)))]
    troca, trecho = {}, {}
    for x, y in sorted(B, key=lambda q: (q[1], q[0])):
        l = 1 if fora(x + 1, y) else -1 if fora(x - 1, y) else 0
        if l == 0 or y > 83: continue                       # em cima e nos pes fica fechado
        if trecho.get(l, (0, 0))[0] <= 0: trecho[l] = [R.randint(2, 6), R.random() < (preto - .14 * l)]
        trecho[l][0] -= 1
        d = next((t.p[x - l * i, y] for i in (1, 2) if t.p.get((x - l * i, y), K) not in (K, '17141f')), K)
        if not trecho[l][1]: troca[x, y] = d
        elif t.p[x, y] != '17141f': troca[x, y] = K
    t.p.update(troca)
    return t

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
    return solta_contorno(t, random.Random(4))

def mulher(Tela):
    """mesmo molde do homem: altura, cabeca, pose, pernas e pintura iguais. Muda so a cintura (entra 2), o quadril (sai 1), o ombro (entra 1), rosto e cabelo"""
    R, t = random.Random(3), Tela(42, 90)
    JAQ, CAL, BOTA = (K, '4a1a1c', '7b3c3c', '934a4c'), ('17141f', '22242b', '333a3c', '425359'), (K, '33231c', '544233')
    parte(t, [(13, 40), (20, 40), (20, 47), (18, 57), (16, 67), (16, 74), (15, 84), (11, 84), (11, 74), (12, 67), (12, 56), (12, 49), (11, 45)], CAL, '012231', R)
    parte(t, [(20, 40), (27, 40), (29, 45), (28, 49), (28, 56), (29, 67), (31, 74), (31, 84), (27, 84), (26, 74), (25, 67), (23, 57), (20, 47)], CAL, '012321', R)
    for x, y in ((13, 63), (25, 62), (12, 79), (28, 78)):
        for i in range(3): t.px(x + i, y + i // 2, CAL[0])
    parte(t, [(11, 84), (15, 84), (15, 87), (8, 87), (9, 85)], BOTA, '0121', R)
    parte(t, [(27, 84), (31, 84), (34, 86), (34, 87), (27, 87)], BOTA, '0121', R)
    parte(t, [(17, 15), (23, 15), (23, 42), (17, 42)], ('736452', 'a3a395', 'd3b48a', 'e5d0a9'), '013331', R, .04, 'edcb')       # camisa
    for x, y in ((18, 25), (18, 26), (19, 27), (21, 27), (22, 26)): t.px(x, y, 'd3b48a')     # sombra do busto
    for x in range(17, 24): t.px(x, 41, K); t.px(x, 42, '544233' if x != 20 else 'a3a395')
    parte(t, [(17, 14), (14, 17), (12, 20), (12, 25), (13, 29), (14, 33), (13, 38), (11, 44), (18, 44), (18, 34), (17, 28), (17, 21)], JAQ, '0112032', R)
    parte(t, [(22, 14), (25, 16), (28, 20), (28, 25), (27, 29), (26, 33), (27, 38), (29, 44), (23, 44), (22, 34), (23, 28), (23, 21)], JAQ, '2302110', R)
    for x, y in ((15, 27), (16, 27), (24, 27), (25, 27), (15, 34), (16, 35), (25, 34), (24, 35)): t.px(x, y, JAQ[1])             # pano puxa no busto e na cintura
    for x, y in ((15, 16), (15, 17), (16, 18), (16, 19), (24, 16), (24, 17), (24, 18)): t.px(x, y, JAQ[3])                       # gola
    parte(t, [(14, 17), (11, 19), (9, 27), (6, 40), (9, 40), (12, 30), (13, 22)], JAQ, '01210', R, .12)
    parte(t, [(26, 17), (29, 19), (31, 28), (33, 40), (30, 40), (28, 30), (27, 22)], JAQ, '01210', R, .12)
    mapa(t, MAO_E, 6, 41, PC); mapa(t, MAO_D, 30, 41, PC)
    for x in range(18, 23):
        for y in range(13, 17): t.px(x, y, PELE['s'] if x < 21 else PELE['m'])
    mapa(t, MULHER, 14, 0, dict(PC, H='33231c', h='5b3c24', j='8c6b4a'))
    return solta_contorno(t, random.Random(4))
