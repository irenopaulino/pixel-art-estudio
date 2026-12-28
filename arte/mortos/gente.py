"""Pessoas do estilo travado, nas medidas da referencia (altura 88):
cabeca 12 de largura e 14 de altura (6 cabecas), ombro que cai aos poucos, pernas em A com vao, pe pequeno,
roupa quase preta nas laterais com listras claras so no meio."""
import math, random
from materiais import K, COURO, BRIM
PELE = {'s': '4a1a1c', 'm': '7b3c3c', 'l': 'ab7d79', 'b': 'd4a3a9', 'd': '322324'}      # rosto afundado em vinho, luz so de um lado

HOMEM = '''
....hhKh....
..hhhcchhh..
.hhcchhcchh.
HhcchhHhcchH
HhchHhlhhchH
HhhHllbhHhhH
.HhmKKmKKmH.
.smldmlmdms.
.sHmmllbmHs.
.KHsmlbbmHK.
..KHHsmsHK..
..KHHHHHHK..
..KHHddHHK..
..KHHhHhHK..
...KHHHHK...'''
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
    M = max(larg); vira = 0
    if len(S) > 1: (a, b, *_), (e, f, *_) = S[:2]; vira = (b[0] - a[0]) * (f[1] - e[1]) - (b[1] - a[1]) * (f[0] - e[0]); vira = (vira > 0) - (vira < 0)
    for y in range(int(min(p[1] for p in pts) - M), int(max(p[1] for p in pts) + M) + 1):
        for x in range(int(min(p[0] for p in pts) - M), int(max(p[0] for p in pts) + M) + 1):
            m = None
            for i, (a, b, la, lb, c, d0) in enumerate(S):
                ex, ey = (b[0] - a[0]) / c, (b[1] - a[1]) / c; u = (x - a[0]) * ex + (y - a[1]) * ey; q = max(0, min(c, u))
                if i == len(S) - 1 and u > c + .5 or i == 0 and u < -la: continue
                D = math.hypot(x - a[0] - ex * q, y - a[1] - ey * q); w = la + (lb - la) * q / c; v = ((x - a[0]) * -ey + (y - a[1]) * ex) * lado
                if D <= w and (m is None or D / w < m[0]): m = (D / w, w - D, max(-1, min(1, v / w)), d0 + q, -(ex * lado) * max(-1, min(1, v / w)))
            if m:
                _, folga, v, d, luz = m; h = ((int(d / 3) * 73856093 ^ (v > 0) * 19349663 ^ s * 83492791) & 0xffff) % 997 / 997
                t.px(x, y, K if folga < .95 and d > solta and h > falha else cor(d, (v + 1) / 2, s, luz, v * lado * vira, n) if hasattr(cor, 'luz') else cor(d, (v + 1) / 2, s))

def pano(T, listras='012321', quebra=.1):
    """listras ao longo do membro; a dobra e uma falha comprida, nunca um risco atravessado"""
    def cor(d, k, s):
        i = min(len(listras) - 1, int(k * len(listras))); q = int(listras[i]); h = ((int(d / 6 + i * .37) * 73856093 ^ i * 19349663 ^ s * 83492791) & 0xffff) % 997 / 997
        return T[max(0, min(len(T) - 1, q - (h < quebra) + (h > 1 - quebra / 2)))]
    return cor

def tom(L, x, y):
    """luz (0 a 1) para tom do couro; a passagem treme em manchas, sem pontilhado"""
    L += (((x // 2) * 73856093 ^ (y // 3) * 19349663) % 97 / 97 - .5) * .09 + ((x * 83492791 ^ ((y + x * 3) // 7) * 73856093) % 89 / 89 - .5) * .24      # risco de luz de pe, como na referencia
    return COURO[0 if L < .24 else 1 if L < .47 else 2 if L < .7 else 3 if L < .96 else 4]       # preto so no fundo da dobra; a luz pega em faixa larga, como na madeira e no metal

def couro(d, k, s, luz, dentro, fim):
    """manga com a luz do ceu: o lado virado para cima clareia, o de baixo escurece; franze no lado de dentro do cotovelo e tem punho"""
    L = .4 + .46 * luz + .1 * (1 - abs(2 * k - 1))
    if dentro > -.1 and (abs(d - 13) < .6 or abs(d - 16) < .6): L -= .3 * (dentro + .3)       # o pano junta onde o braco dobra
    if dentro < -.2 and abs(d - 15) < 2: L += .14                                             # e estica no cotovelo
    if abs(d - fim + 2.6) < .55: L -= .3
    return tom(L, int(d), int(k * 6) + s)
couro.luz = True

def veste(t, pts, dobras, lados=None, sombra=0):
    """corpo da jaqueta iluminado de cima. dobras: (x0, y0, x1, y1, largura, forca); acima do vinco o pano estufa e clareia, abaixo escurece.
    lados: a esquerda e a direita do corpo inteiro, quando a peca e so uma aba. sombra: forca da sombra dos bracos erguidos"""
    F = linhas(pts); y0, y1 = min(F), max(F)
    for y, (a, b) in F.items():
        v = (y - y0) / (y1 - y0)
        for x in range(a, b + 1):
            e, d = lados or (a, b); k = max(0, min(1, (x - e + .5) / (d - e + 1)))
            L = .2 + .42 * (1 - abs((k - .64) / (.64 if k < .64 else .5)) ** 1.6) + .4 * max(0, 1 - v * 5.5) * (.55 + .6 * k) + .1 * max(0, 1 - abs(v - .3) * 4) - .16 * v
            if y > y1 - 4: L += .1 if y > y1 - 3 else -.34                                       # costura do punho de baixo
            elif y > y1 - 8: L += .09                                                           # o pano estufa em cima dele
            if sombra and 22 < y < 29: L -= sombra * (1 - (y - 22) / 7)
            for ax, ay, bx, by, w, f in dobras:
                n = math.hypot(bx - ax, by - ay); q = ((x - ax) * (bx - ax) + (y - ay) * (by - ay)) / n / n
                if not 0 <= q <= 1: continue
                D = (ay + (by - ay) * q) - y if abs(bx - ax) > abs(by - ay) * .5 else (x - ax - (bx - ax) * q)
                if -w < D < w: L += f * math.sin(math.pi * (.12 + .8 * q)) * ((.3 if D > 0 else -.42) * (1 - abs(D) / w) if D else -.42)
            c, g = F.get(y - 1), F.get(y + 1); borda = x in (a, b) or not c or not c[0] <= x <= c[1] or not g or not g[0] <= x <= g[1]
            t.px(x, y, K if borda and not (y < y0 + 2 and a < x < b) else tom(L, x, y))

def mapa(t, m, x, y, C):
    for j, l in enumerate(m.strip('\n').split('\n')):
        for i, c in enumerate(l):
            if c != '.': t.px(x + i, y + j, C[c])

MAO_E = '''
KmlK
smlK
smlK
KmmK
KsmK
.smK
..K.'''
MAO_D = '''
KmlK
Kmls
Kmls
KsmK
KsmK
Ksm.
.K..'''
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

JAQUETA = (K, '33231c', '5b3c24', '8c6b4a', '8c6b4a')       # couro: lateral quase preta, faixa dourada so no meio do pano

def sobe(f):
    """quanto o corpo sobe no meio do passo, quando uma perna passa pela outra: e o que deixa a perna de apoio reta"""
    return round(2 * abs(math.sin(2 * math.pi * f)))

UMERO, ANTEBRACO, CABE = 15, 12.5, .84                     # corpo de adulto: 7,5 cabecas; braco com 17% e antebraco com 14,5% da altura; ponta dos dedos no meio da coxa
BRACO = lambda l, b: [(20 + l * 7.6, 20.4), (20 + l * 10, 34.3 + b * .5), (20 + l * 10.6, 46.5 + b)]      # so cotovelo e mao balancam: o ombro fica preso

# uma cabeca so para todos os quadros: nunca e girada nem borrada, so carimbada. No jogo ela vai separada do corpo (SEPARA) e e posta depois de encolher
SEPARA = False
CORTA = {'lado': ((3, 14, 2, 13, 5, 10), (2, 6, 3, 10, 5)), 'frente': ((3, 13, 2, 5, 9, 11), (2, 9, 5, 3, 8)), 'costas': ((3, 13, 2, 5, 9, 11), (2, 9, 5, 3, 8))}
MECHA = {'alto': {(4, -1): 'h', (6, -1): 'K', (7, -1): 'h', (4, 0): 'c', (5, 0): 'h', (6, 0): 'h', (7, 0): 'c', (8, 0): 'h'},      # o cabelo sobe um ponto depois do passo
         'frente': {(10, 0): 'h', (11, 1): 'h', (9, 1): 'c', (12, 2): 'h', (12, 3): 'H', (11, 4): 'h', (12, 4): 'h'},     # topete cai para a frente
         'tras': {(1, 1): 'h', (0, 2): 'h', (1, 2): 'c', (0, 5): 'h', (0, 7): 'h', (0, 9): 'h', (1, 9): 'H', (1, 10): 'h', (1, 12): 'h'}}     # cai para a nuca
def caixa(vista, escala=1):
    """largura e altura da cabeca nessa escala, antes e depois"""
    W, H = (13, 16) if vista == 'lado' else (12, 15); e = max(.63, escala * CABE); return W, H, round(W * e), round(H * e)
def cabeca(vista, mecha='', inclina=0, escala=1):
    """pontos da cabeca. inclina (-1 olha para baixo, 1 para cima) desliza o rosto inteiro um ponto contra a nuca: o rosto nao muda. Encolher tira fileiras escolhidas e poupa olho, sobrancelha, nariz e boca"""
    import andar
    m = {'lado': andar.H_LADO, 'frente': HOMEM, 'costas': NUCA}[vista].strip('\n').split('\n'); C = dict(PC, H='17141f', h='33231c', c='5b3c24')
    P = {(i, j): c for j, l in enumerate(m) for i, c in enumerate(l) if c != '.'}
    if escala > .7: P.update({k: v for k, v in MECHA.get(mecha, {}).items() if vista == 'lado' or mecha == 'alto'})
    escala = max(.63, escala * CABE); L, W = CORTA[vista]; ys = sorted(L[:max(0, len(m) - round(len(m) * escala))]); xs = sorted(W[:max(0, len(m[0]) - round(len(m[0]) * escala))])
    o = {}
    for (i, j), c in P.items():
        if i in xs or j in ys: continue
        o[i - sum(x < i for x in xs), j - sum(y < j for y in ys) - (inclina if vista == 'lado' and i >= 4 and escala > .7 else 0)] = C[c]
    return o

def poe_cabeca(t, vista, x, y, mecha='', inclina=0):
    t.cab = (vista, x, y, mecha, inclina)
    if not SEPARA:
        W, H, w, h = caixa(vista)
        for (i, j), c in cabeca(vista, mecha, inclina).items(): t.p[x + (W - w) // 2 + i, y + H - h + j] = c

def calca(longe=False):
    """pano da calca com a luz do ceu: coxa erguida clareia em cima, o lado de baixo escurece, junta atras do joelho e amontoa em cima da bota"""
    def cor(d, k, s, luz, dentro, fim):
        L = .5 + .42 * luz + .2 * (1 - abs(2 * k - 1) ** 1.5) - .1 * d / fim - (.2 if longe else 0) - .18 * max(0, abs(2 * k - 1) - .5)
        if dentro > .05 and (abs(d - 17.5) < .55 or abs(d - 21) < .55): L -= .3 * (.4 + dentro)          # vinco atras do joelho
        if dentro < -.3 and abs(d - 19.5) < 2.2: L += .12                                                  # joelho esticado
        if abs(d - fim + 3 + 1.6 * (k - .5)) < .6 and k > .25: L -= .26                                    # pano amontoado na bota
        if abs(d - fim + 6.5 - 2 * (k - .5)) < .55 and k < .7: L -= .2
        if abs(d - 5 - 5 * k) < .6 and k > .35: L -= .16                                                   # repuxa da virilha
        L += ((int(d / 5) * 73856093 ^ int(k * 4) * 19349663 ^ s * 83492791) % 97 / 97 - .5) * .22
        return BRIM[0 if L < .26 else 1 if L < .5 else 2 if L < .7 else 3 if L < .9 else 4]
    cor.luz = True
    return cor

def pernas_paradas(t):
    for l, x in ((-1, 12), (1, 30)): membro(t, [(20 + l * 4.6, 43), (20 + l * 6.4, 61), (x, 83)], [9, 7.4, 6.4], calca(), 11 + l, -1, .35, 9)
    for y in range(46, 52): t.px(20, y, K) if (20, y) in t.p else None

def homem(Tela, bracos=True, bal=0):
    R, t = random.Random(3), Tela(42, 90)
    JAQ, CAL, BOTA = JAQUETA, ('3b3332', '636463', '847c73', '9b8b83'), (K, '33231c', '544233')
    pernas_paradas(t)
    parte(t, [(9, 83), (15, 83), (15, 87), (6, 87), (7, 85)], BOTA, '0121', R, 0)
    parte(t, [(27, 83), (33, 83), (36, 86), (36, 87), (27, 87)], BOTA, '0121', R, 0)
    for y in range(15, 43):                                 # camisa: clara no peito, na sombra do queixo, embaixo e junto da jaqueta
        for x in range(17, 24):
            L = (.35 if y < 18 else 1 if y < 28 else .8 if y < 35 else .55) - (.35 if x in (18, 22) else 0) - (.3 if 0 <= y - 30 - abs(x - 20) < 1 or 0 <= y - 37 + (x - 19) // 2 < 1 else 0)
            t.px(x, y, 'a47254' if L > .85 else '736452' if L > .5 else '33231c')
    for y in (20, 27, 34): t.px(20, y, '33231c')
    for x in range(17, 24): t.px(x, 41, K); t.px(x, 42, '544233' if x != 20 else 'a3a395')
    lados = (11, 29)
    veste(t, [(17, 14), (13, 16.6), (10.6, 19), (11, 32), (11, 44), (18, 44), (18, 30), (17, 21)], ((12, 23, 17, 29, 2.4, 1), (12, 38, 17, 33, 2.2, .9)), lados)
    veste(t, [(22, 14), (27, 16.6), (29.4, 19), (29, 32), (29, 44), (23, 44), (22, 30), (23, 21)], ((28, 24, 23, 31, 2.4, 1), (28, 37, 24, 34, 2.2, .8)), lados)
    for x, y, c in ((15, 15, 4), (14, 16, 4), (14, 17, 3), (15, 18, 3), (16, 19, 3), (17, 20, 0), (16, 18, 0), (15, 16, 3), (16, 17, 3), (16, 16, 3), (24, 15, 4), (25, 16, 4), (25, 17, 3), (24, 18, 3), (23, 19, 3), (22, 20, 0), (23, 18, 0), (24, 16, 3), (23, 17, 3), (24, 17, 3)): t.px(x, y, JAQ[c])     # gola virada
    if bracos:
        for l in (-1, 1): membro(t, BRACO(l, bal * l), [6.4, 6, 5], couro, 4, 1, .35, 3)
        mapa(t, MAO_E, 7, 47 - bal, PC); mapa(t, MAO_D, 29, 47 + bal, PC)
    for x in range(18, 23):
        for y in range(13, 16): t.px(x, y, PELE['s'] if x < 20 or y == 13 else PELE['m'])
    poe_cabeca(t, 'frente', 14, 0)
    c = t.cab; solta_contorno(t, random.Random(4)); t.cab = c; return t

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

def carimbo_mao(t, x, y): mapa(t, MAO_D, x, y, PC)

NUCA = '''
....hhKh....
..hhhcchhh..
.hhcchhcchh.
HhchhhhhhchH
HhchHhhHhchH
HhchHhhHhhhH
.hhhHhHHhhH.
.HhHHhHhhHH.
.sHhHhHhHHs.
.mHhHHHhHHm.
..HHhHHhHH..
..hHHhHHHh..
..KsHHhHsK..
...KsmmsK...
...KsmmsK...'''

def costas(Tela, pernas=True, arma=True, bracos=True, bal=0):
    """homem de costas mirando para dentro da mata: mesmo molde; a arma aparece por cima do ombro direito. Tela 48x100, corpo deslocado (3, 10)"""
    R, b = random.Random(3), Tela(48, 100)
    class Desloca:
        p = b.p
        def px(s, x, y, c): b.px(x + 3, y + 10, c)
    t = Desloca()
    JAQ, CAL, BOTA = JAQUETA, ('3b3332', '636463', '847c73', '9b8b83'), (K, '33231c', '544233')
    if pernas:
        pernas_paradas(t)
        for x in (13, 24):                                  # bolsos de tras
            for i in range(4): t.px(x + i, 47, CAL[0]); t.px(x + i, 52 - (i in (0, 3)), CAL[1])
        parte(t, [(10, 83), (15, 83), (15, 87), (9, 87)], BOTA, '0121', R); parte(t, [(27, 83), (32, 83), (33, 87), (27, 87)], BOTA, '0121', R)
    if not bracos: pass
    elif arma:
        for y in range(5, 12):                                  # pistola vista por tras, com a massa de mira
            for x in range(30, 34): t.px(x, y, '17141f' if x in (30, 33) or y in (5, 11) else '847c73' if x == 31 and y < 9 else '636463')
        t.px(31, 4, '17141f'); mapa(t, 'KmmmK\nmlblm\nsmlms\nKsmsK', 29, 11, PC)
        parte(t, [(29, 16), (34, 15), (36, 24), (32, 26)], JAQ, '01210', R, .1)                                                     # antebraco sobe ate a arma
        parte(t, [(11, 18), (7, 22), (6, 28), (10, 30), (14, 24)], JAQ, '01210', R, .1)
    else:
        for l in (-1, 1): membro(t, BRACO(l, bal * l), [6.4, 6, 5], couro, 4, 1, .35, 3)
        mapa(t, MAO_E, 7, 47 - bal, PC); mapa(t, MAO_D, 29, 47 + bal, PC)
    veste(t, [(17, 14), (23, 14), (28, 17), (30, 23), (29, 32), (29, 44), (11, 44), (11, 32), (10, 23), (12, 17)], ((11, 24, 18, 30, 2.5, 1), (29, 25, 22, 31, 2.5, 1), (12, 38, 20, 35, 2.2, .9), (28, 37, 21, 39, 2.2, .7)))
    if arma and bracos: parte(t, [(27, 17), (30, 18), (35, 25), (32, 28), (27, 24)], JAQ, '01210', R, .1)
    for x in range(12, 29):                                 # pala nos ombros, costura do meio e punho de baixo
        if t.p.get((x + 3, 32)) in JAQ[1:]: t.px(x, 22 - (abs(x - 20) > 4), JAQ[1])
    for y in range(23, 40):
        if y % 6: t.px(20, y, JAQ[1 if y < 34 else 0])
    for x in range(16, 25): t.px(x, 14, JAQ[3]); t.px(x, 15, JAQ[2] if 16 < x < 24 else JAQ[3])
    poe_cabeca(b, 'costas', 17, 10)
    return b

def pernas_v(t, f, vem, passada=7, ergue=4):
    """pernas andando para a camera (vem) ou para longe. O pe que pisa anda 7 pontos na tela, igual ao chao"""
    CAL, BOTA = ('3b3332', '636463', '847c73', '9b8b83'), (K, '33231c', '544233')
    def uma(l, g):
        g %= 1; ar = 0 if g < .5 else math.sin(math.pi * (g - .5) / .5); a = g / .5 if g < .5 else 1 - (g - .5) / .5
        y = 86 + (3 - passada * a if vem else 3 - passada + passada * a) - ergue * ar; x = 20 + l * 5.6; j = (20 + l * 5.4, 43 + (y - 43) * .46 - 1.5 * ar)
        C = CAL if (y > 85) else (CAL[0], CAL[0], CAL[1], CAL[2])
        parte(t, [(x - 2.5, y - 2), (x + 2.5, y - 2), (x + 3 + l * .5, y + 1), (x - 3 + l * .5, y + 1)], BOTA, '0121', random.Random(5), 0)
        membro(t, [(20 + l * 4.6, 42), j, (x, y - 1)], [9, 7.4, 6.4], calca(y <= 85), 7 + l, -1, .35, 9)
    L = [(-1, f + .5), (1, f)]
    for l, g in (L if (f % 1 < .25 or f % 1 > .75) == vem else L[::-1]): uma(l, g)

def topo(Tela, vista, mira, bal=0):
    """so da cintura para cima, no molde de 42 de largura (centro 20)"""
    t = Tela(60, 110)
    if vista == 'costas':
        q = costas(Tela, False, mira, not mira, bal); t.p = {(x + 6, y): c for (x, y), c in q.p.items()}
    else:
        q = homem(Tela, not mira, bal); nu = homem(Tela, False); t.p = {(x + 9, y + 10): c for (x, y), c in q.p.items() if y <= 43 or not mira and y <= 62 and nu.p.get((x, y)) != c}
    v, cx, cy, *_ = q.cab; t.cab = (v, cx + 6, cy, '', 0) if vista == 'costas' else (v, cx + 9, cy + 10, '', 0)
    if not mira:                                            # pistola baixa na mao direita dele
        g = bal if vista == 'costas' else -bal; x0, de = (40, 63 + g) if vista == 'costas' else (16, 61 + g)      # de frente a pistola passa na frente da mao; de costas a mao tapa o cabo
        for y in range(de, 71 + g):
            for x, c in enumerate(('17141f', '847c73' if y < 69 + g else '636463', '3b3332', '17141f')):
                t.px(x0 + x, y, '17141f' if y in (de, 70 + g) else c)
    return t

PASSOS, CORRE = 32, 24                                      # quadros de um ciclo andando e correndo
def vertical(Tela, vista, mira, i, so='', corre=False):
    """i de 0 a 1 no ciclo, None parado. Devolve no mesmo molde de topo()"""
    t = Tela(60, 110); d = Tela(42, 92); alto = 1
    if i is None:
        q = homem(Tela, False) if vista == 'frente' else None
        if q: d.p = {k: c for k, c in q.p.items() if k[1] > 41}
        else: d.p = {(x - 3, y - 10): c for (x, y), c in costas(Tela, True, False, False).p.items() if y > 51}
    elif corre: pernas_v(d, i, vista == 'frente', 11, 13); alto = round(1 + 2 * math.cos(4 * math.pi * (i - .42)))
    else: pernas_v(d, i, vista == 'frente'); alto = sobe(i)
    t.cola(d, 9, 10)
    if so == 'pernas': return t
    u = topo(Tela, vista, mira, 0 if i is None or mira else round((4 if corre else 1.2) * math.sin(2 * math.pi * i) * (1 if vista == 'frente' else -1)))
    for (x, y), c in u.p.items(): t.px(x, y - alto, c)
    v, cx, cy, *_ = u.cab; m = 'alto' if i is not None and math.sin(4 * math.pi * i - 1.2) > .5 else ''
    if m and not SEPARA: poe_cabeca(t, v, cx, cy - alto, m)
    t.cab = (v, cx, cy - alto, m, 0); return t
