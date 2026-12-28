"""Pessoas do estilo travado, nas medidas da referencia (altura 88):
cabeca 12 de largura e 14 de altura (6 cabecas), ombro que cai aos poucos, pernas em A com vao, pe pequeno,
roupa quase preta nas laterais com listras claras so no meio."""
import math, random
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

def membro(t, pts, larg, cor, s, lado=1, falha=.35, solta=4):
    """braco ou perna inteiro, pintado de uma vez: junta arredondada, sombra que corre o membro todo e contorno so por fora.
    pts: pontos (ombro, cotovelo, punho); larg: largura em cada ponto; cor(d, k, w): d = distancia andada, k de 0 a 1 de um lado ao outro.
    solta: quantos pontos do comeco ficam sem contorno, para nascer do corpo sem risco"""
    S, n = [], 0
    for (a, b), (la, lb) in zip(zip(pts, pts[1:]), zip(larg, larg[1:])): c = math.hypot(b[0] - a[0], b[1] - a[1]) or .01; S.append((a, b, la / 2, lb / 2, c, n)); n += c
    M = max(larg)
    for y in range(int(min(p[1] for p in pts) - M), int(max(p[1] for p in pts) + M) + 1):
        for x in range(int(min(p[0] for p in pts) - M), int(max(p[0] for p in pts) + M) + 1):
            m = None
            for i, (a, b, la, lb, c, d0) in enumerate(S):
                ex, ey = (b[0] - a[0]) / c, (b[1] - a[1]) / c; u = (x - a[0]) * ex + (y - a[1]) * ey; q = max(0, min(c, u))
                if i == len(S) - 1 and u > c + .5 or i == 0 and u < -la: continue
                D = math.hypot(x - a[0] - ex * q, y - a[1] - ey * q); w = la + (lb - la) * q / c; v = ((x - a[0]) * -ey + (y - a[1]) * ex) * lado
                if D <= w and (m is None or D / w < m[0]): m = (D / w, w - D, max(-1, min(1, v / w)), d0 + q)
            if m:
                _, folga, v, d = m; h = ((int(d / 3) * 73856093 ^ (v > 0) * 19349663 ^ s * 83492791) & 0xffff) % 997 / 997
                t.px(x, y, K if folga < .95 and d > solta and h > falha else cor(d, (v + 1) / 2, s))

def pano(T, listras='012321', quebra=.1):
    """listras ao longo do membro; a dobra e uma falha comprida, nunca um risco atravessado"""
    def cor(d, k, s):
        i = min(len(listras) - 1, int(k * len(listras))); q = int(listras[i]); h = ((int(d / 6 + i * .37) * 73856093 ^ i * 19349663 ^ s * 83492791) & 0xffff) % 997 / 997
        return T[max(0, min(len(T) - 1, q - (h < quebra) + (h > 1 - quebra / 2)))]
    return cor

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

def homem(Tela, bracos=True):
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
    if bracos:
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

NUCA = '''
...KKKKKKK..
..KHHHhHHHK.
.KHHhhhHHHHK
.KHHhhHHHHHK
.KHHhHHhHHHK
.KHHHHHhHHHK
.KsHHHHHHHsK
.KmHHHHHHHmK
..KHHHHHHHK.
..KHHHHHHHK.
...KHHHHHK..
...KsmmmsK..
...KsmmmsK..
...KsmmmsK..'''

def costas(Tela, pernas=True, arma=True, bracos=True):
    """homem de costas mirando para dentro da mata: mesmo molde; a arma aparece por cima do ombro direito. Tela 48x100, corpo deslocado (3, 10)"""
    R, b = random.Random(3), Tela(48, 100)
    class Desloca:
        p = b.p
        def px(s, x, y, c): b.px(x + 3, y + 10, c)
    t = Desloca()
    JAQ, CAL, BOTA = (K, '33231c', '5b3c24', '8c6b4a'), ('3b3332', '636463', '847c73', '9b8b83'), (K, '33231c', '544233')
    if pernas:
        parte(t, [(12, 41), (20, 41), (20, 47), (18, 57), (16, 68), (15, 84), (10, 84), (10, 72), (11, 58)], CAL, '012231', R)
        parte(t, [(20, 41), (28, 41), (29, 56), (31, 69), (32, 84), (27, 84), (26, 70), (23, 57), (20, 47)], CAL, '012321', R)
        for x in (14, 24):
            for i in range(4): t.px(x + i, 47, CAL[0])
        parte(t, [(10, 83), (15, 83), (15, 87), (9, 87)], BOTA, '0121', R); parte(t, [(27, 83), (32, 83), (33, 87), (27, 87)], BOTA, '0121', R)
    if not bracos: pass
    elif arma:
        for y in range(5, 12):                                  # pistola vista por tras, com a massa de mira
            for x in range(30, 34): t.px(x, y, '17141f' if x in (30, 33) or y in (5, 11) else '847c73' if x == 31 and y < 9 else '636463')
        t.px(31, 4, '17141f'); mapa(t, 'KmmmK\nmlblm\nsmlms\nKsmsK', 29, 11, PC)
        parte(t, [(29, 16), (34, 15), (36, 24), (32, 26)], JAQ, '01210', R, .1)                                                     # antebraco sobe ate a arma
        parte(t, [(11, 18), (7, 22), (6, 28), (10, 30), (14, 24)], JAQ, '01210', R, .1)
    else:
        parte(t, [(13, 17), (10, 19), (8, 27), (6, 40), (10, 40), (12, 30), (12, 22)], JAQ, '01210', R, .12)
        parte(t, [(27, 17), (30, 19), (32, 28), (33, 40), (29, 40), (28, 30), (28, 22)], JAQ, '01210', R, .12)
        mapa(t, MAO_E, 6, 41, PC); mapa(t, MAO_D, 30, 41, PC)
    parte(t, [(17, 14), (24, 14), (29, 18), (30, 24), (29, 32), (28, 43), (12, 43), (11, 32), (10, 24), (12, 18)], JAQ, '01122322110', R, .1)
    if arma and bracos: parte(t, [(27, 17), (30, 18), (35, 25), (32, 28), (27, 24)], JAQ, '01210', R, .1)
    for y in range(17, 42):
        if y % 6: t.px(20 + (y > 30), y, JAQ[1])
    for x in range(13, 28): t.px(x, 39, JAQ[1])
    mapa(t, NUCA, 14, 0, dict(PC, H='17141f', h='33231c'))
    return b

def pernas_v(t, f, vem):
    """pernas andando para a camera (vem) ou para longe. O pe que pisa anda 7 pontos na tela, igual ao chao"""
    CAL, BOTA = ('3b3332', '636463', '847c73', '9b8b83'), (K, '33231c', '544233')
    def uma(l, g):
        g %= 1; ar = 0 if g < .5 else math.sin(math.pi * (g - .5) / .5); a = g / .5 if g < .5 else 1 - (g - .5) / .5
        y = 86 + (3 - 7 * a if vem else -4 + 7 * a) - 4 * ar; x = 20 + l * 5.6; j = (20 + l * 6, (44 + y) / 2 - 1.5 * ar)
        C = CAL if (y > 85) else (CAL[0], CAL[0], CAL[1], CAL[2])
        parte(t, [(x - 2.5, y - 2), (x + 2.5, y - 2), (x + 3 + l * .5, y + 1), (x - 3 + l * .5, y + 1)], BOTA, '0121', random.Random(5), 0)
        membro(t, [(20 + l * 4, 42), j, (x, y - 1)], [8.6, 7.4, 5.8], pano(C), 7 + l, -1)
    L = [(-1, f + .5), (1, f)]
    for l, g in (L if (f % 1 < .25 or f % 1 > .75) == vem else L[::-1]): uma(l, g)

def topo(Tela, vista, mira):
    """so da cintura para cima, no molde de 42 de largura (centro 20)"""
    t = Tela(60, 110)
    if vista == 'costas':
        q = costas(Tela, False, mira, not mira); t.p = {(x + 6, y): c for (x, y), c in q.p.items()}
    else:
        q = homem(Tela, not mira); t.p = {(x + 9, y + 10): c for (x, y), c in q.p.items() if y <= 43 or y <= 46 and (x < 11 or x > 29) and not mira}
    if not mira:                                            # pistola baixa na mao direita dele
        x0 = 41 if vista == 'costas' else 16
        for y in range(56, 64):
            for x in range(3): t.px(x0 + x, y, '17141f' if y in (56, 63) or x == 0 else '636463' if x == 1 else '3b3332')
    return t

def vertical(Tela, vista, mira, i):
    """i 0-15 andando, 16 parado. Devolve no mesmo molde de topo()"""
    t = Tela(60, 110); d = Tela(42, 92); sobe = 0
    if i == 16:
        q = homem(Tela) if vista == 'frente' else None
        if q: d.p = {k: c for k, c in q.p.items() if k[1] > 41 and 9 < k[0] < 34 and not (k[1] <= 46 and (k[0] < 11 or k[0] > 29))}
        else: d.p = {(x - 3, y - 10): c for (x, y), c in costas(Tela, True, False).p.items() if y > 51 and not (y <= 56 and (x < 14 or x > 32))}
    else: pernas_v(d, i / 16, vista == 'frente'); sobe = round(1.3 * abs(math.sin(2 * math.pi * i / 16)))
    t.cola(d, 9, 10); u = topo(Tela, vista, mira)
    for (x, y), c in u.p.items(): t.px(x, y - sobe, c)
    for (x, y), c in u.p.items():                           # braco balanca um ponto para cada lado
        b = 0 if mira or i == 16 or y < 34 or 20 < x < 38 else round(math.sin(2 * math.pi * i / 16 + (math.pi if x > 29 else 0)))
        t.px(x, y - sobe + b, c)
    return t
