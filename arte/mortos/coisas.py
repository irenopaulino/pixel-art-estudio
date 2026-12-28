"""Cenario desenhado em 2D, ponto a ponto: contorno falhado, manchas em bloco e risco de luz, igual aos personagens. Sem 3D.
Toda coisa tem o pe em y = 0 e sobe para o negativo. Gente tem 88 pontos."""
import math, random
from cena import Tela
K, K2 = '1b140f', '17141f'
MAD = (K, '33231c', '3b3332', '544233', '736452', '8c6b4a')        # madeira velha, do escuro ao claro
FERR = ('33231c', '5b3c24', '8c6b4a'); OSSO = ('534343', '847c73', 'a3a395', 'd3dcc0'); SANG = ('4a1a1c', '7b3c3c', '934a4c'); PELE = ('322324', '4a1a1c', '7b3c3c', 'ab7d79')

class Desenho:
    def __init__(s, w, h, x, y, semente): s.t, s.x, s.y, s.R = Tela(w, h), x, y, random.Random(semente)
    def px(s, x, y, c): s.t.px(round(x) + s.x, round(y) + s.y, c)
    def le(s, x, y): return s.t.p.get((round(x) + s.x, round(y) + s.y))
    def bloco(s, x, y, w, h, c):
        for j in range(round(h)):
            for i in range(round(w)): s.px(x + i, y + j, c)
    def area(s, pts):
        P = set(); ys = [p[1] for p in pts]
        for y in range(math.floor(min(ys)), math.ceil(max(ys)) + 1):
            c = []
            for (xa, ya), (xb, yb) in zip(pts, pts[1:] + pts[:1]):
                if (ya <= y + .01) != (yb <= y + .01): c.append(xa + (y + .01 - ya) * (xb - xa) / (yb - ya))
            c.sort()
            for a, b in zip(c[::2], c[1::2]): P.update((x, y) for x in range(round(a), round(b) + 1))
        return P
    def forma(s, pts, cor, falha=.18, fora=K):
        """preenche e contorna. cor: tom ou funcao(x, y)"""
        P = s.area(pts) if isinstance(pts, list) else pts
        for x, y in P:
            b = any((x + i, y + j) not in P for i, j in ((1, 0), (-1, 0), (0, 1), (0, -1)))
            c = cor(x, y) if callable(cor) else cor
            if b and fora and ((x // 3 * 7 + y // 3 * 13) * 31 % 101) / 101 >= falha: c = fora
            if c: s.px(x, y, c)
        return P
    def risco(s, a, b, g, c, g2=None):
        n = int(max(abs(b[0] - a[0]), abs(b[1] - a[1]), 1)); g2 = g if g2 is None else g2
        for i in range(n + 1): u = i / n; w = max(1, round(g + (g2 - g) * u)); s.bloco(a[0] + (b[0] - a[0]) * u - w // 2, a[1] + (b[1] - a[1]) * u - w // 2, w, w, c(u) if callable(c) else c)
    def vara(s, a, b, g, tons=MAD[1:5], g2=None):
        """pau: contorno escuro, corpo e um fio de luz em cima ou a direita"""
        s.risco(a, b, g + 2, K, None if g2 is None else g2 + 2); s.risco(a, b, g, lambda u: tons[1 + (int(u * 23) * 7 % 5 == 0)], g2)
        de_pe = abs(b[1] - a[1]) > abs(b[0] - a[0]); d = max(0, g // 2 - (g % 2 == 0)); o = (d, 0) if de_pe else (0, -d)
        n = int(max(abs(b[0] - a[0]), abs(b[1] - a[1]), 1))
        for i in range(n):
            if (i // 4 * 5) % 7 < 4: s.px(a[0] + (b[0] - a[0]) * i / n + o[0], a[1] + (b[1] - a[1]) * i / n + o[1], tons[3])
    def manchas(s, P, n, cor, larg=(3, 8), alt=(1, 3), so=None):
        """manchas em bloco dentro de P"""
        L = sorted(P)
        for _ in range(n):
            x, y = s.R.choice(L); w, h = s.R.randint(*larg), s.R.randint(*alt)
            for j in range(h):
                a, b = s.R.randint(0, w // 3), s.R.randint(0, w // 3)
                for i in range(a, w - b):
                    if (x + i, y + j) in P and s.le(x + i, y + j) not in (K, K2) and (so is None or s.le(x + i, y + j) in so): s.px(x + i, y + j, cor)
    def escorre(s, x, y, c, n=9, larg=12):
        """sangue escorrido, em fios de tamanho diferente"""
        for i in range(n):
            a = x + s.R.randint(0, larg); h = s.R.randint(4, c)
            for j in range(h): s.px(a, y + j, SANG[1] if j < h * .6 else SANG[0]); (j < h * .4 and s.px(a + 1, y + j, SANG[0]))
    def tabuado(s, P, y0, alt, tons, comp=(34, 70), luz=True, pe=0):
        """tabuas deitadas dentro de P, uma a uma"""
        ys = [y for _, y in P]; xs = [x for x, _ in P]; a, b = min(xs), max(xs); y = y0
        while y <= max(ys):
            x = a - s.R.randint(0, 30)
            while x <= b:
                w = s.R.randint(*comp); base = s.R.choice((2, 3, 3, 3, 4)) if luz else s.R.choice((1, 2, 2))
                for j in range(alt):
                    for i in range(w):
                        q = (x + i, y + j)
                        if q not in P: continue
                        n = base
                        if j == alt - 1 or i == 0: n = 0 if (i // 3 * 5 + y) % 9 else 1
                        elif j == 0 and luz: n = min(5, base + 1) if (i // 5 * 3 + y) % 7 else base
                        s.px(*q, tons[min(n, len(tons) - 1)])
                for _ in range(w // 12): i, j, c = s.R.randint(2, w), s.R.randint(1, alt - 2), s.R.randint(3, 9); [s.px(x + i + e, y + j, tons[max(1, base - 1)]) for e in range(c) if (x + i + e, y + j) in P and i + e < w]
                x += w
            y += alt
        for x, y in P:                                      # umidade que sobe do chao
            if pe and y > max(ys) - pe * (.5 + ((x // 5 * 37) % 11) / 11) and s.le(x, y) != K: s.px(x, y, '33231c' if (x // 4 + y // 2) % 5 else '333a3c')
    def cranio(s, x, y, lado=0):
        m = ('.KKKKKK.', 'KooOOooK', 'KoOOOOoK', 'KoOOOOnK', 'KkkOkknK', 'KkkokknK', '.KnkonK.', '..nonn..', '..K.KK..')
        for j, l in enumerate(m):
            for i, c in enumerate(l[::-1] if lado else l):
                if c != '.': s.px(x + i, y + j, {'K': K, 'k': K2, 'O': OSSO[3], 'o': OSSO[2], 'n': OSSO[1]}[c])
    def galhada(s, x, y):
        for l in (-1, 1):
            for a, b in (((2, 0), (9, -3)), ((9, -3), (14, -12)), ((14, -12), (12, -18)), ((11, -6), (18, -8)), ((18, -8), (20, -13)), ((6, -2), (6, -8))): s.risco((x + a[0] * l, y + a[1]), (x + b[0] * l, y + b[1]), 2 if a[0] < 10 else 1, OSSO[2 if l > 0 else 1])
    def corvo(s, x, y, l=1):
        for j, m in enumerate(('..KKK....', 'gKKKKK...', '.KKKKKKK.', '..KKKKKKKK', '...K.K..KK')):
            for i, c in enumerate(m):
                if c != '.': s.px(x + i * l, y - 5 + j, '636463' if c == 'g' else K2)
    def braco(s, pts):
        """braco morto pendurado ou saindo da terra; o ultimo ponto e a mao"""
        for a, b in zip(pts, pts[1:]): s.risco(a, b, 5, K); 
        for a, b in zip(pts, pts[1:]): s.risco(a, b, 3, PELE[2]); s.risco((a[0] + 1, a[1]), (b[0] + 1, b[1]), 1, PELE[3])
        (xa, ya), (x, y) = pts[-2:]; v = 1 if y > ya else -1
        for i, c in enumerate((4, 6, 6, 5)): s.risco((x - 3 + i * 2, y), (x - 4 + i * 2.6, y + v * c), 1, PELE[2] if i % 2 else PELE[3])

def cabana():
    d = Desenho(290, 200, 60, 196, 5); R = d.R; W, A = 196, 102                     # parede de frente: tudo que e deitado e deitado, tudo que e de pe e de pe
    lat = d.area([(-46, -13), (0, 0), (0, -A), (-46, -A - 1)]); d.tabuado(lat, -A, 9, (K, '33231c', '33231c', '3b3332'), (20, 40), False, 16)
    oit = d.area([(-46, -A), (0, -A), (-24, -158)])
    for x, y in oit: d.px(x, y, K if x % 7 == 0 else '33231c' if (x // 7 * 5 + y // 9) % 4 else '3b3332')
    d.bloco(-28, -136, 11, 15, K); d.bloco(-26, -134, 7, 11, K2)
    par = d.area([(0, 0), (W, 0), (W, -A), (0, -A)]); d.tabuado(par, -A, 9, MAD, pe=18); d.manchas(par, 26, '33231c', (6, 22), (1, 3)); d.manchas(d.area([(0, 0), (112, 0), (112, -20), (0, -12)]), 9, '4c5b5c', (4, 11), (1, 2))
    for x, y in ((18, -84), (92, -30), (176, -66)): d.bloco(x, y, R.randint(12, 20), 7, K2); d.bloco(x + 3, y + 5, 6, 1, '33231c')          # tabua que caiu
    for x in range(W + 1):                                  # sombra do beiral
        for y in range(-A, -A + 9 + (x // 6 * 7) % 4): d.px(x, y, K if (x // 4 + y) % 3 else '33231c')
    for x, w in ((-3, 8), (W - 5, 7)):                      # esteios
        for i in range(w):
            for y in range(-A, 1): d.px(x + i, y, K if i in (0, w - 1) else MAD[4] if i > w // 2 and (y // 7 * 3 + i) % 5 else MAD[3] if i > 1 else MAD[1])
    # janela: moldura, vao, resto de vidro e tabua pregada
    d.forma([(28, -40), (80, -40), (80, -80), (28, -80)], MAD[4]); d.bloco(33, -76, 43, 32, K2); d.bloco(53, -76, 3, 32, MAD[1]); d.bloco(33, -61, 43, 2, MAD[1])
    for a, b, c in (((34, -45), (34, -56), (42, -45)), ((75, -75), (75, -66), (66, -75)), ((58, -46), (62, -52), (65, -46))): d.forma([a, b, c], '425359', 1); d.px(a[0], a[1], '8ea193')
    for (a, b) in (((23, -52), (85, -47)), ((24, -72), (84, -66))):
        d.risco(a, b, 9, K); d.risco(a, b, 7, lambda u: MAD[4] if int(u * 31) % 6 else MAD[3]); d.risco((a[0], a[1] - 3), (b[0], b[1] - 3), 1, MAD[5]); d.risco((a[0] + 6, a[1] + 1), (b[0] - 9, b[1] + 1), 1, MAD[2])
        for q in (a[0] + 4, b[0] - 5): d.bloco(q, (a[1] if q < 50 else b[1]) - 1, 2, 2, K)
    # porta: folha vermelha entreaberta sobre o vao
    d.forma([(116, 0), (164, 0), (164, -91), (116, -91)], MAD[4]); d.bloco(121, -86, 39, 87, K2)
    folha = d.area([(121, 0), (147, 3), (147, -83), (121, -87)])
    for x, y in folha: i = (x - 121) % 6; d.px(x, y, K if i == 5 or x == 147 else '322324' if (x // 6 * 3 + y // 9) % 7 == 0 else SANG[1] if (x // 6) % 2 or (y // 5 + i) % 4 == 0 else SANG[0])
    for y in (-20, -70): d.bloco(122, y, 25, 5, SANG[1]); d.bloco(122, y, 25, 1, SANG[2]); d.bloco(122, y + 5, 25, 1, K)
    d.bloco(142, -42, 3, 4, 'd3b48a'); d.px(142, -39, K)
    for i in range(4): d.risco((126 + i * 4, -58), (123 + i * 4, -36), 1, K)                                                    # arranhao
    d.escorre(126, -46, 40, 8, 14); d.bloco(152, -60, 2, 9, '4a1a1c')
    # telhado: fiadas retas, telha solta, buraco com ripa
    tel = d.area([(-12, -99), (W + 12, -99), (W - 16, -160), (-26, -160)])
    for i in range(9):
        y0 = -160 + i * 7; x = -40 - i % 2 * 5
        while x < W + 14:
            w = R.randint(8, 13); c = R.choice(('3b3332', '3b3332', '33231c', '534343', '33231c')); cai = R.random() < .1
            for j in range(7):
                for e in range(w):
                    q = (x + e, y0 + j + (cai and 2))
                    if q in tel: d.px(*q, K if e == 0 or j == 6 else '636463' if j == 0 and c == '534343' else c if (e + j * 3 + x) % 11 else '33231c')
            x += w
    bur = d.area([(66, -141), (96, -141), (104, -124), (86, -118), (70, -125)]); [d.px(x, y, '33231c' if y % 8 < 2 or x % 14 < 2 else K2) for x, y in bur]
    bur = d.area([(150, -152), (163, -151), (166, -142), (152, -140)]); [d.px(x, y, '33231c' if y % 8 < 2 else K2) for x, y in bur]
    d.manchas(d.area([(4, -100), (58, -100), (36, -128), (0, -118)]) & tel, 30, '4c5b5c', (4, 12), (2, 4), ('3b3332', '33231c', '534343', '636463')); d.manchas(d.area([(110, -100), (190, -100), (170, -112), (120, -110)]) & tel, 14, '333a3c', (5, 13), (1, 3))
    for x in range(-14, W + 14): d.bloco(x, -101 + (x // 9 * 5 % 7 == 0), 1, 3, MAD[4] if x // 11 % 5 else MAD[3]); d.px(x, -98 + (x // 9 * 5 % 7 == 0), K); d.px(x, -102, K)
    for x in range(-27, W - 14): d.bloco(x, -162, 1, 2, '534343' if x // 6 % 4 else '636463'); d.px(x, -163, K)
    for a, b in (((-24, -161), (-13, -98)), ((-24, -161), (-54, -98))): d.risco(a, b, 6, K); d.risco(a, b, 4, MAD[3] if b[0] > -20 else MAD[1])
    ch = d.area([(150, -146), (174, -146), (174, -192), (150, -192)])                                                              # chamine
    for x, y in ch: i = (y + 192) // 7; j = (x + i * 5) // 9; d.px(x, y, K if (y + 192) % 7 == 6 or (x + i * 5) % 9 == 8 or x in (150, 174) else ('534343', '3b3332', '636463')[(i * 3 + j * 5) % 3] if x > 158 else ('33231c', '3b3332')[(i + j) % 2])
    d.forma([(147, -192), (177, -192), (177, -196), (147, -196)], '534343'); d.cranio(136, -99); d.galhada(140, -98)
    d.forma([(112, 4), (168, 4), (168, -1), (112, -1)], lambda x, y: MAD[5] if y < 1 else MAD[2]); return d

def carro():
    """seda velho de lado: capo aberto, sem a roda da frente, vidro quebrado"""
    d = Desenho(270, 120, 20, 112, 3); R = d.R; AZ = ('22242b', '333a3c', '425359', '647571', '8ea193')
    d.forma([(74, -52), (80, -56), (42, -96), (34, -95)], lambda x, y: AZ[2] if x + y < -12 else AZ[1])                              # capo em pe
    corpo = d.area([(5, -16), (2, -26), (4, -40), (12, -47), (40, -50), (76, -52), (84, -58), (103, -76), (116, -80), (146, -80), (162, -75), (184, -54), (208, -52), (226, -46), (232, -36), (233, -20), (228, -13), (8, -13)])
    for cx in (48, 189): corpo -= {(x, y) for x, y in corpo if (x - cx) ** 2 + (y + 13) ** 2 < 21 ** 2}
    def lata(x, y):
        o = (x // 7 * 3) % 5
        if y > -20: return AZ[0]
        if y > -29 - o % 2: return AZ[1]
        if y in (-45, -46) and x > 14 and (x // 9) % 7: return AZ[4]
        if y > -43: return AZ[2]
        return AZ[3] if (x // 11 + y // 3) % 5 else AZ[2]
    d.forma(corpo, lata, .08)
    fer = d.area([(60, -14), (232, -14), (230, -30), (170, -24), (120, -20), (70, -30)]) | d.area([(8, -40), (40, -46), (34, -24), (8, -20)]) | d.area([(196, -50), (228, -44), (228, -30), (206, -34)]); fer &= corpo
    d.manchas(fer, 46, FERR[1], (4, 14), (2, 4)); d.manchas(fer, 22, FERR[2], (2, 7), (1, 2), (FERR[1],)); d.manchas(corpo, 10, FERR[0], (3, 9), (1, 2))
    d.forma([(14, -47), (70, -51), (68, -44), (18, -41)], K2, 1)                                                                     # motor a mostra
    d.bloco(28, -53, 16, 9, '3b3332'); d.bloco(28, -53, 16, 1, '636463'); d.bloco(48, -50, 11, 6, FERR[1]); d.risco((40, -54), (62, -50), 1, '847c73')
    for pts in ([(93, -56), (106, -73), (127, -75), (127, -56)], [(133, -56), (133, -75), (147, -75), (158, -70), (171, -56)]): d.forma(pts, K2, 0)
    for a, b, c in (((95, -57), (105, -57), (103, -67)), ((126, -74), (126, -62), (118, -74)), ((134, -57), (146, -57), (135, -68)), ((157, -70), (166, -59), (155, -62)), ((148, -57), (154, -57), (152, -61))): d.forma([a, b, c], '647571', 1); d.risco(a, c, 1, 'b5c6b3')
    d.escorre(108, -58, 22, 9, 16); d.bloco(104, -61, 9, 2, SANG[0])
    for x, a, b in ((90, -54, -17), (130, -78, -15), (171, -54, -34)): d.risco((x, a), (x + (x == 90) * 2, b), 1, K)
    for x in (116, 156): d.bloco(x, -49, 9, 2, '847c73'); d.bloco(x, -47, 9, 1, K)
    d.forma([(1, -44), (7, -44), (7, -34), (1, -34)], lambda x, y: 'd3dcc0' if y < -40 else 'a3a395', 0); d.bloco(228, -40, 4, 7, SANG[1])
    for y in range(-32, -20, 3): d.bloco(1, y, 7, 1, '847c73')
    d.risco((-3, -18), (18, -14), 5, K); d.risco((-3, -18), (18, -14), 3, '847c73'); d.risco((-3, -19), (18, -15), 1, 'a3a395'); d.risco((216, -17), (237, -18), 5, K); d.risco((216, -17), (237, -18), 3, '636463')
    for cx in (48, 189):
        for x, y in d.area([(cx + 21 * math.cos(i * .2), -13 + 21 * math.sin(i * .2)) for i in range(32)]):
            if y <= -13 and (x - cx) ** 2 + (y + 13) ** 2 < 441: d.px(x, y, K2)
    def roda(cx, cy, r):
        for x, y in d.area([(cx + r * math.cos(i * .2), min(0, cy + r * math.sin(i * .2))) for i in range(32)]):
            q = math.hypot(x - cx, y - cy); d.px(x, y, K if q > r - 1.5 else '22242b' if q > r - 5 + (x > cx and y < cy) else K if q > r - 6 else FERR[1] if (int(math.atan2(y - cy, x - cx) * 2.6) + 9) % 3 else FERR[2] if q > 3 else '847c73')
    roda(189, -13, 17); d.forma([(38, -1), (60, -1), (60, -12), (38, -12)], lambda x, y: '636463' if y < -9 else '534343'); d.bloco(48, -12, 1, 11, K); d.bloco(44, -17, 9, 5, FERR[1])
    return d

def roda_madeira(d, cx, cy, rx, ry, quebra=()):
    L = [(cx + rx * math.cos(i * math.tau / 40), cy + ry * math.sin(i * math.tau / 40)) for i in range(41)]
    for i in range(0, 40, 5):
        if i not in quebra: d.vara((cx, cy), L[i], 2)
    for g, c in ((6, K), (4, None)):
        for i in range(40):
            if i // 5 * 5 not in quebra: d.risco(L[i], L[i + 1], g, c or (MAD[4] if L[i][1] < cy and i % 7 else MAD[3]))
    for i in range(8, 40): i // 5 * 5 in quebra or d.risco((L[i][0], L[i][1] - 1), (L[i + 1][0], L[i + 1][1] - 1), 1, MAD[5] if L[i][1] < cy - ry * .3 else MAD[2])
    d.bloco(cx - 4, cy - 4, 9, 9, K); d.bloco(cx - 3, cy - 3, 7, 7, FERR[1]); d.bloco(cx, cy - 2, 2, 3, FERR[2])

def carroca():
    """arriada de um lado, carregada de osso"""
    d = Desenho(220, 100, 26, 92, 8); y = lambda x: -40 + x * .20
    d.vara((118, y(118) + 6), (176, -3), 4); roda_madeira(d, 100, -20, 13, 20, (30, 35))
    for x, h, l in ((20, 15, 0), (31, 21, 1), (43, 16, 0), (56, 19, 1), (68, 13, 0), (37, 11, 1), (80, 11, 0)): d.cranio(x, y(x) - h - 13, l)
    for a, b in (((14, -8), (30, -26)), ((52, -10), (66, -30)), ((74, -8), (92, -20)), ((24, -10), (48, -20)), ((62, -9), (86, -14))): d.risco((a[0], y(a[0]) + a[1]), (b[0], y(b[0]) + b[1]), 3, K); d.risco((a[0], y(a[0]) + a[1]), (b[0], y(b[0]) + b[1]), 2, OSSO[1]); d.bloco(b[0] - 1, y(b[0]) + b[1] - 1, 4, 3, OSSO[2])
    for k in range(3):                                      # lateral: tres tabuas, a de cima quebrada
        a, b = (0, 118) if k else (0, 74); yy = lambda x: y(x) - 18 + k * 8
        d.risco((a, yy(a)), (b, yy(b)), 8, K); d.risco((a + 1, yy(a)), (b - 1, yy(b)), 6, lambda u, k=k: MAD[3] if int(u * 29 + k * 3) % 6 else MAD[2]); d.risco((a + 1, yy(a) - 3), (b - 1, yy(b) - 3), 1, MAD[5] if k != 1 else MAD[4]); d.risco((a + 9 + k * 14, yy(a + 9 + k * 14) + 1), (a + 34 + k * 14, yy(a + 34 + k * 14) + 1), 1, K)
    for i, h in enumerate((0, 3, 1, 4)): d.bloco(75 + i * 2, y(76) - 22 + h, 2, 6 - h, MAD[4])                                      # lasca da tabua
    d.risco((-3, y(-3) + 5), (122, y(122) + 5), 6, K); d.risco((-2, y(-2) + 5), (121, y(121) + 5), 4, MAD[3]); d.risco((-2, y(-2) + 4), (121, y(121) + 4), 1, MAD[5])
    for x in (4, 40, 78, 114): d.vara((x, y(x) + 5), (x - 1, y(x) - 25 + (x == 78) * 6), 4)
    d.braco([(58, y(58) - 20), (61, y(61) - 4), (59, y(59) + 9)]); d.escorre(54, y(58) - 12, 18, 5, 9)
    roda_madeira(d, 22, -25, 24, 24); roda_madeira(d, 142, -9, 25, 9, (10,)); return d

def poco():
    d = Desenho(120, 120, 60, 112, 4); R = d.R
    for x in (-27, 27): d.vara((x, -30), (x, -88), 5)
    d.vara((-34, -72), (36, -72), 4); d.risco((7, -70), (7, -52), 1, OSSO[1]); d.forma([(1, -52), (14, -52), (12, -40), (3, -40)], lambda x, y: MAD[4] if x > 9 else MAD[2]); d.bloco(2, -48, 12, 1, '636463')
    for x, y in d.area([(33 * math.cos(i * .2), -34 + 7 * math.sin(i * .2)) for i in range(32)]): d.px(x, y, K2)
    PD = ('33231c', '3b3332', '534343', '636463', '847c73')
    for i in range(5):                                      # fiadas de pedra, tortas uma a uma; escuro dos dois lados e luz no meio, como na roupa
        x = -36 - R.randint(0, 6)
        while x < 36:
            w = R.randint(9, 15); q = x + w / 2; n = 0 if abs(q) > 29 else 1 if q < -14 else 3 if 0 < q < 20 else 2
            for j in range(8):
                for e in range(w):
                    a = x + e; b = 7 * math.sqrt(max(0, 1 - (a / 35) ** 2)); yy = -34 + i * 7 + j + round(b)
                    if abs(a) <= 34 and yy <= 0: d.px(a, yy, K if e == 0 or j == 7 or abs(a) == 34 else PD[min(4, n + 1)] if j == 1 and (e + x) % 4 else PD[n] if (e // 3 + j // 2 + x) % 6 else PD[max(0, n - 1)])
            x += w
    for x in range(-35, 36): b = round(7 * math.sqrt(max(0, 1 - (x / 35) ** 2))); d.bloco(x, -38 + b, 1, 4, 'a3a395' if (x // 8) % 4 else '847c73'); d.px(x, -39 + b, K); d.px(x, -34 + b, K)
    d.manchas(d.area([(-34, 0), (34, 0), (34, -10), (-34, -14)]), 12, '4c5b5c', (4, 10), (1, 3), PD); d.escorre(-14, -27, 24, 9, 13); d.bloco(-15, -31, 16, 3, SANG[0])
    d.braco([(-10, -36), (-8, -31), (-8, -28)])
    for i in range(3):                                      # telhado de tabua, faltando pedaco
        for a, b in (((-42 + i * 4, 40 - i * 2), (0, 0))): pass
        w = 44 - i * 5; yy = -84 - i * 8; x = -w
        while x < w:
            c = R.randint(9, 17)
            if R.random() > .16: d.forma([(x, yy), (min(w, x + c), yy), (min(w, x + c) - 1, yy - 8), (x + 1, yy - 8)], lambda x, y, k=R.choice((2, 3, 3)), yy=yy: MAD[k + 2] if y == yy - 7 else MAD[k])
            x += c
    d.vara((-32, -110), (31, -109), 3); return d

def silo():
    """silo de chapa: alto, ferrugem escorrida, porta arrombada"""
    d = Desenho(150, 330, 74, 324, 6); R = d.R; W, H = 46, 224; T = (K, '22242b', '3b3332', '534343', '636463', '847c73')
    def tom(x): u = (x + W) / (2 * W); return 1 if u < .13 else 2 if u < .30 else 3 if u < .52 else 4 if u < .72 else 3 if u < .86 else 2 if u < .95 else 1
    P = d.area([(-W, 0), (W, 0), (W, -H), (-W, -H)])
    for x, y in P:
        n = tom(x + ((y // 5 * 7) % 5) - 2); k = -y % 26; n = 0 if k == 0 else n + 1 if k == 25 and n < 5 else n - (k % 5 == 2 and (x // 6 + y // 5) % 3 == 0)
        d.px(x, y, T[max(0, n)] if abs(x) < W else K)
    for y in range(-H + 13, 0, 26):
        for x in range(-W + 7, W, 12): d.px(x + (y // 26 % 2) * 6, y - 11, K)
    for _ in range(34):                                     # ferrugem desce das emendas
        x, y, w, c = R.randint(-W + 3, W - 8), -26 * R.randint(1, 10), R.randint(2, 7), R.randint(8, 30)
        for i in range(w):
            for j in range(R.randint(c // 3, c)): (x + i, y + j) in P and abs(x + i) < W and d.px(x + i, y + j, FERR[0] if tom(x + i) < 3 else FERR[2] if j < 3 and i % 3 else FERR[1])
    for x, y, w, h in ((-22, -176, 15, 11), (20, -118, 12, 9)): b = [(x, y), (x + w, y - 3), (x + w + 3, y + h), (x + 4, y + h + 3)]; d.forma(b, K2, 0); d.risco(b[0], b[1], 1, '847c73')
    cap = d.area([(-W - 5, -H), (W + 5, -H), (12, -H - 40), (-12, -H - 40)])
    for x, y in cap: u = x / (1 - (-H - y) / 55); g = abs(math.floor(u / 13)) % 2; d.px(x, y, K if int(u) % 13 == 0 else T[max(1, tom(max(-49, min(49, u))) - g)])
    d.forma([(-13, -H - 38), (13, -H - 38), (11, -H - 47), (-11, -H - 47)], lambda x, y: T[2] if x < 2 else T[4]); [d.bloco(x, -H - 1, 1, 3, K if x % 5 == 0 else '534343') for x in range(-W - 6, W + 7)]
    for x in (22, 34):                                      # escada
        d.risco((x, -60), (x, -H + 2), 3, K); d.risco((x, -60), (x, -H + 2), 1, '847c73')
    for y in range(-H + 6, -62, 8): (y // 8 % 7 != 3) and (d.bloco(23, y, 11, 1, 'a3a395'), d.bloco(23, y + 1, 11, 1, K))
    d.forma([(-30, 0), (4, 0), (4, -62), (-30, -62)], T[2], 0); d.bloco(-26, -58, 27, 59, K2)                                        # porta
    d.forma([(4, 0), (20, 4), (20, -57), (4, -62)], lambda x, y: FERR[0] if (x // 4 + y // 9) % 4 else FERR[1], 0); d.escorre(-22, -58, 30, 8, 18); d.braco([(-18, -7), (-24, -3), (-31, -1)])
    d.corvo(-20, -H - 27); d.corvo(4, -H - 47, -1); return d

def covas():
    d = Desenho(180, 80, 20, 72, 9)
    for x, y, h, g, c in ((66, -9, 40, .10, 1), (12, 0, 48, -.13, 1), (118, -3, 42, .07, 0)):
        P = d.area([(x + 24 * math.cos(i * .2), y - 1 + 9 * math.sin(i * .2) * (1 if math.sin(i * .2) < 0 else .4)) for i in range(32)]); d.forma(P, lambda a, b: '5b3c24' if b < y - 6 else '544233' if (a // 5 + b // 2) % 3 else '33231c'); d.manchas(P, 5, '736452', (3, 7), (1, 1))
        t = (x + g * h, y - h); d.vara((x, y - 4), t, 5); m = (x + g * h * .7, y - h * .7); d.vara((m[0] - 14, m[1] + g * 14), (m[0] + 14, m[1] - g * 14), 4); d.bloco(m[0] - 3, m[1] - 3, 6, 1, OSSO[1]); d.bloco(m[0] - 3, m[1] + 1, 6, 1, OSSO[1])
        if c: d.cranio(t[0] - 4, t[1] - 8, g > 0)
    d.braco([(134, -3), (137, -14), (134, -22)]); return d

def seca():
    """arvore morta: tronco que torce, galho em quina, corvo e cranio pendurado"""
    d = Desenho(220, 240, 104, 234, 12); R = random.Random(23); pontas = []
    def ramo(x, y, a, c, g, n):
        p = [(x, y)]
        for i in range(4): a += R.uniform(-.32, .32); x += math.cos(a) * c / 4; y += math.sin(a) * c / 4; p.append((x, y))
        for i in range(4): u, v = g * (1 - i * .1), g * (1 - (i + 1) * .1); d.risco(p[i], p[i + 1], u, K, v)
        if g > 3:
            for i in range(4): q = g * .22; d.risco((p[i][0] + q, p[i][1]), (p[i + 1][0] + q, p[i + 1][1]), max(1, g * .3), lambda u: MAD[3] if int(u * 9) % 3 else MAD[2]); g > 7 and d.risco((p[i][0] - q, p[i][1]), (p[i + 1][0] - q, p[i + 1][1]), max(1, g * .18), '33231c')
        if n and g > 1:
            for l in (-1, 1): ramo(x, y, a + l * R.uniform(.3, .75), c * R.uniform(.6, .85), g * R.uniform(.5, .72), n - 1)
            if g > 4: e = p[2]; ramo(*e, a + R.choice((-1, 1)) * R.uniform(.7, 1.1), c * .6, g * .4, n - 2)
        else: pontas.append((x, y))
    for l, c in ((-1, 26), (-.5, 14), (.6, 15), (1, 28)): d.risco((l * 5, -12), (c * (1 if l > 0 else -1), 0), 7, K, 2); d.risco((l * 5 + 1, -12), (c * (1 if l > 0 else -1), -1), 2, MAD[2], 1)
    ramo(0, -2, -1.62, 74, 17, 5); alto = sorted(pontas, key=lambda p: p[1])
    d.corvo(alto[0][0] - 4, alto[0][1]); d.corvo(alto[5][0] + 3, alto[5][1], -1); q = max((p for p in pontas if p[1] < -70), key=lambda p: p[0]); d.risco(q, (q[0], q[1] + 26), 1, OSSO[1]); d.cranio(q[0] - 4, q[1] + 26); return d

def pinheiro(w, h, tons, semente, nu=.1, cheio=1.):
    """tons: escuro (massa), folha, luz. Tronco grosso e escuro no meio, galho em bloco que desce e levanta a ponta, copa irregular com vao de ceu"""
    d = Desenho(w + 24, h + 6, w // 2 + 12, h + 2, semente); R = d.R; esc, fol, luz = tons; copa = h * (1 - nu)
    for y in range(int(h) + 1): g = 1 + h * .032 * (y / h) ** .8 + max(0, y - h * .96) * .7; x0 = round(-g + math.sin(y * .03 + semente) * 1.5); d.bloco(x0, y - h, round(g * 2), 1, esc)
    def galho(l, y, c, g):
        """uma tira de blocos: nasce no tronco, cai um pouco e levanta a ponta; a barriga pende em pedacos"""
        x, cai = 0, R.uniform(.10, .34); sobe = R.uniform(.0, .55); claro = R.random() < .62 and tons[1] != esc
        while x < c:
            b = min(R.randint(3, 6), max(2, round(c * .5))); u = x / c; yy = y + cai * x - (max(0, u - .55) ** 2) * sobe * c * 2.4; e = max(2, g * (1 - u) ** .7 * R.uniform(.65, 1.25) + min(1.5, c * .12))
            X = x if l > 0 else -x - b; d.bloco(X, yy - e * .35, b, e, esc)
            if R.random() < .55: d.bloco(X + R.randint(0, 2), yy + e * .5, R.randint(1, 3), R.randint(2, 4), esc)          # pedaco pendurado
            if R.random() < .35: d.bloco(X + R.randint(0, 2), yy - e * .35 - 2, R.randint(1, 3), 2, esc)
            if claro and .12 < u < .93:                    # luz de cima, em mancha, com lasca escura
                d.bloco(X, yy - e * .35, b, max(1, e * .5), fol)
                if R.random() < .5: d.bloco(X + R.randint(0, 2), yy - e * .35, R.randint(2, 4), max(1, e * .25), luz)
                if R.random() < .3: d.bloco(X + R.randint(0, 2), yy - e * .2, 2, 1, esc)
            x += b - 1
        if c > 8: d.bloco((c if l > 0 else -c - 2), yy - 2, 2, 2, esc)
    y = h * .045; L = []
    while y < copa:
        t = y / copa; cone = w / 2 * (.03 + .97 * t ** .95)
        for l in (-1, 1):
            if R.random() < .93: L.append((l, y + R.uniform(-2, 2), cone * R.choice((.45, .62, .75, .85, .95, 1.06)) * (1 if t < .93 else .7), 1 + h * .042 * t ** .7))
        y += (2.6 + h * .021 * t ** .6) * R.uniform(.7, 1.35) / cheio
    for l, y, c, g in L[::-1]: galho(l, y - h, max(2, c), g)
    for _ in range(int(h * .5)):                            # tufos de frente cobrem o tronco
        y = R.uniform(h * .15, copa * .97); m = w / 2 * (y / copa) * .5; x = R.uniform(-m, m); b = R.randint(4, 9); d.bloco(x, y - h, b, R.randint(2, 3), R.choice((esc, fol, fol))); R.random() < .3 and d.bloco(x + 1, y - h, b - 2, 1, luz)
    return d
