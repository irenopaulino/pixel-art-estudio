"""Pinheiro e cabana do estilo travado, observados na referencia."""
import random, math
K, K2 = '1b140f', '17141f'

def pinheiro2(Tela, w, h, base, escuro, folhas, semente, atras=None):
    """tronco nu no alto; galho = corpo grosso com franja embaixo + ponta fina que sobe; lados desiguais; massa so fecha da metade para baixo.
    folhas: tons das placas claras em cima dos galhos ([] = pinheiro distante, chapado)"""
    R, t = random.Random(semente), Tela(w, h)
    cx = w // 2
    tronco = lambda y: max(1, int(1.2 + w * .05 * (y / h) ** .9))
    def galho(l, y0, r, g, cor, sobe, cai):
        i, G, ant, desce = 0, [], None, R.uniform(.5, .68)
        while i < r:
            d = R.choice((2, 2, 3, 3, 4)) if i < r * .7 else R.choice((1, 2, 2)); k = i / r
            alvo = r * cai * min(k, desce) / desce - (0 if k < desce else r * sobe * ((k - desce) / (1 - desce)) ** 1.3)
            dy = int(alvo + R.choice((-.7, 0, 0, .7)))
            e = 1 if k > .88 else 2 if k > .76 else max(2, int(g * min(1, 1.25 - 1.05 * k) + R.choice((-2, -1, 0, 0, 1, 1))))
            X = cx + l * i if l > 0 else cx - i - d
            if ant is not None and k > .6:                  # ponta sem furo
                if dy + e < ant: e = ant - dy + 1
                elif dy > ant + 1: e += dy - ant - 1; dy = ant + 1
            t.bloco(X, y0 + dy, d, e, cor); G.append((X, y0 + dy, d, e, k)); ant = dy
            if k < .75 and R.random() < .32: t.bloco(X + R.randint(0, 1), y0 + dy + e, R.choice((2, 2, 3)), R.randint(1, 2), cor)   # franja
            if .2 < k < .7 and R.random() < .2: t.bloco(X, y0 + dy - 1, R.randint(1, 3), 1, cor)
            i += d
        return G
    if atras:                                               # galhos do outro lado da arvore, mais claros
        for _ in range(h // 22):
            y = R.uniform(.15, .8) * h; galho(R.choice((-1, 1)), int(y), int(w / 2 * (y / h) ** .8 * R.uniform(.5, .85)), 3, atras, .2, .2)
    y = 0
    while y < h:                                            # tronco com calombos
        e = tronco(y); a = R.randint(2, 6)
        t.bloco(cx - e + R.choice((0, 0, 1)), y, 2 * e + R.choice((0, 0, -1, 1)), a, base); y += a
    y = int(h * .2) + 1
    while y < h:                                            # miolo fechado, de borda quebrada
        a, f = R.randint(2, 4), (y / h - .2) / .8
        for l in (-1, 1):
            m = int(w / 2 * (.09 + .50 * f ** .9) * R.uniform(.7, 1.1)); t.bloco(cx if l > 0 else cx - m, y, m, a + 1, base)
        y += a
    L, y, l = [], h * .045, R.choice((-1, 1))
    while y < h * .985:
        f = y / h
        grande = R.random() < .55
        r = int(w / 2 * min(1, .13 + 1.05 * f ** .8) * (R.uniform(.75, 1.05) if grande else R.uniform(.35, .6)))
        L.append((l, int(y), max(4, r), 3 + int((2 + w * .085) * min(1, .15 + f * 1.3) * (1 if grande else .75))))
        l = -l if R.random() < .8 else l
        y += (2.5 + h * .013 + R.uniform(0, h * .016))
    for l, y, r, g in L:
        f = y / h
        G = galho(l, y, r, g, base, R.uniform(.12, .42) if R.random() < .75 else 0, R.uniform(.02, .16) + .14 * f)
        for X, Y, d, e, k in G:
            if k > .74 and R.random() < .8: t.bloco(X, Y, d, e, escuro)
            elif e > 3 and R.random() < .3: t.bloco(X, Y + e - 1, d, 1, escuro)
        if folhas and r > 9:                                # placa de folha clara: topo liso, barriga recortada, furos escuros
            a, b = R.uniform(.08, .3), R.uniform(.55, .82)
            c = folhas[min(len(folhas) - 1, int(R.random() ** 1.5 * len(folhas)))]
            for X, Y, d, e, k in G:
                if a < k < b and e > 1:
                    n = max(1, int((e + 1) * R.uniform(.3, .75)))
                    t.bloco(X, Y, d, n, c)
                    if R.random() < .3: t.bloco(X + R.randint(0, 1), Y + R.randint(0, n), R.randint(1, 2), R.randint(1, 2), base)
                    if R.random() < .18: t.bloco(X, Y, R.randint(1, 3), 1, folhas[-1])
    if folhas:                                              # folhas soltas no miolo
        for _ in range(w * h // 420):
            y = R.uniform(.45, 1) * h; x = cx + R.uniform(-.8, .8) * w / 2 * (y / h)
            for _ in range(R.randint(1, 4)): t.bloco(int(x) + R.randint(-4, 4), int(y) + R.randint(-2, 2), R.randint(2, 4), R.randint(1, 3), R.choice(folhas[:2]), (base, escuro))
    else:                                                   # de longe: ceu aparecendo por furos perto da borda, e folhagem um tom acima
        for _ in range(w * h // 620):
            y = int(R.uniform(.22, .95) * h); m = [x for x in range(w) if (x, y) in t.p]
            if len(m) < 9: continue
            q = R.choice((-1, 1)); x = int(cx + q * (max(m) - min(m)) / 2 * R.uniform(.38, .85))
            for _ in range(R.randint(1, 3)):
                X, Y, a, b = x + R.randint(-3, 3), y + R.randint(-1, 1), R.randint(1, 4), R.randint(1, 2)
                for i in range(a):
                    for j in range(b): t.p.pop((X + i, Y + j), None)
        for _ in range(w * h // 1100 if atras else 0):
            y = R.uniform(.35, 1) * h; x = cx + R.uniform(-.5, .5) * w * y / h
            for _ in range(3): t.bloco(int(x) + R.randint(-3, 3), int(y) + R.randint(-1, 1), R.randint(2, 5), R.randint(1, 2), escuro, (base,))
    return t

def pinheiro3(Tela, w, h, tons, semente, nu=.2):
    """pinheiro de verdade: tronco que afina, copa em cone, cheio de folhagem: miolo fechado, muitos andares de galho que caem e viram a ponta para cima, tufos na frente e agulhas penduradas.
    tons: escuro, folhagem, luz em cima do galho, tronco. nu: parte de baixo do tronco sem galho"""
    R, t = random.Random(semente), Tela(w, h); esc, folha, luz, casca = tons; cx = w // 2; copa = int(h * (1 - nu)); torto = R.uniform(-1, 1) * w * .025
    meio = lambda y: cx + round(torto * math.sin(y / h * 3))
    for y in range(3, h):                                   # tronco: fio no alto, grosso embaixo, raiz abrindo no pe
        g = .6 + h * .017 * (y / h) ** 1.1 + max(0, y - h * .965) * .5; a, b = round(meio(y) - g), round(meio(y) + g)
        for x in range(a, b + 1): t.px(x, y, luz if x - a < (b - a) * .3 and (y // 5 * 7 + x * 3) % 4 and y > copa * .6 and b - a > 3 else esc if (x * 5 + y // 7 * 3) % 6 == 0 else casca)
    A, y = [], h * .035
    while y < copa: f = y / copa; A.append((y, f)); y += 2.2 + h * .015 * f ** .7 * R.uniform(.7, 1.3) + f
    fase = R.uniform(0, 6); borda = lambda f: w / 2 * (.03 + .97 * f ** .98) * (.86 + .1 * math.sin(f * 17 + fase) + .06 * math.sin(f * 41 + fase)) * (1 if f < .9 else 1 - (f - .9) * 1.8)
    for y in range(int(h * .06), copa + 2):                 # miolo fechado: massa escura de borda quebrada, com manchas de folha
        f = y / copa; m = borda(min(1, f)) * .66
        for l in (-1, 1):
            n = int(m * (.82 + .3 * ((y // 3 * 73856093 ^ l * 19349663 ^ semente * 83492791) % 97) / 97))
            for x in range(n + 1): t.px(meio(y) + l * x, y, folha if ((x // 4 * 73856093) ^ (y // 3 * 19349663) ^ semente) % 5 < 2 else esc)
    def galho(l, y0, f, r, g, frente=False, sai=0, claro=1):
        """uma mao de folhagem: linha de cima corre lisa; embaixo as agulhas pendem em cachos"""
        cai = -.3 + .85 * min(1, f * 1.7); vira = R.uniform(.12, .34); i = 0; base = meio(y0) + round(sai)
        while i < r:
            d = min(R.choice((1, 2, 2, 3)), r - i) or 1; k = (i + d / 2) / r
            y = y0 + r * (cai * k * .62 - vira * max(0, k - .55) ** 1.6 * 1.6) + R.choice((0, 0, 0, 1))
            corpo = g * max(0, math.sin(math.pi * min(1, .16 + k * .86))) ** .7 * R.uniform(.55, 1.15); n = max(1, round(corpo))
            X = base + l * int(i) - (int(d) - 1 if l < 0 else 0)
            for a in range(max(1, int(d))):
                for b in range(n):
                    c = luz if claro > 1 and b < max(1, n * .3) and n > 1 else esc if b >= n * (.66 if claro else .34) and n > 2 else folha
                    t.px(X + a, round(y) + b, c)
            if n > 3 and R.random() < .4: t.bloco(X, round(y) + n, 1, R.randint(1, 3), esc)          # agulha solta pendurada
            i += d
    for n, (y, f) in reversed(list(enumerate(A))):          # de baixo para cima: o andar de cima cobre o de baixo. De 4 em 4 andares uma massa comprida pega luz e faz sombra na de baixo
        massa = (n + semente) % 4; claro = 2 if massa == 0 else 0 if massa == 1 else 1
        cone = borda(f); g = 2.4 + h * .036 * f ** .8
        for l in (-1, 1):
            longo = R.uniform(.95, 1.28) if massa == 0 else R.uniform(.55, .95); galho(l, y + R.uniform(-2, 2) * f, f, max(2, min(w / 2 - 2, cone * longo)), g * (1.25 if massa == 0 else 1), claro=claro)
        if f > .1:                                          # tufos de frente, espalhados pela copa toda
            for _ in range(1 + int(cone / 15)): u = R.uniform(-.6, .6); galho(1 if u > 0 else -1, y + R.uniform(-1, 3), f, max(4, cone * R.uniform(.2, .4)), g * R.uniform(.7, 1.1), True, u * cone, claro)
            galho(R.choice((-1, 1)), y + R.uniform(0, 3), f, max(3, cone * R.uniform(.2, .45)), g, True, R.uniform(-3, 3), claro)
    for _ in range(int(nu * h / 13)):                       # tocos secos no tronco nu
        y = R.randint(copa, int(h * .93)); l = R.choice((-1, 1)); n = R.randint(4, max(5, w // 12)); g = int(h * .017 * (y / h))
        for i in range(n): t.px(meio(y) + l * (g + i), y + round(i * .25 - (i / n) ** 2 * 2), casca if i < n * .6 else esc)
    return t

def cabana2(Tela, semente=5):
    """cabana de tabua em tres quartos: empena na sombra a esquerda, parede comprida na luz, porta de 84 (gente tem 88, mais a frente)"""
    R, t = random.Random(semente), Tela(262, 200)
    LUZ = ['33231c', '544233', '5b3c24', '736452', '8c6b4a']; SOM = [K, '33231c', '3b3332', '544233']
    def quad(A, B, C, D, cor, nu=420, nv=260):
        """A sup-esq, B sup-dir, C inf-dir, D inf-esq; cor(u, v) devolve tom ou None"""
        P = {}
        for i in range(nu):
            u = (i + .5) / nu
            for j in range(nv):
                v = (j + .5) / nv
                x = (A[0] * (1 - u) + B[0] * u) * (1 - v) + (D[0] * (1 - u) + C[0] * u) * v
                y = (A[1] * (1 - u) + B[1] * u) * (1 - v) + (D[1] * (1 - u) + C[1] * u) * v
                P.setdefault((int(x), int(y)), (u, v))
        for q, uv in P.items():
            c = cor(*uv, *q)
            if c: t.px(*q, c)
    def tabuas(n, tons, luz):
        T = [(R.choice(tons[1:4]), R.uniform(.2, .8), R.randint(0, 99)) for _ in range(n)]
        falta = {(R.randrange(3, n - 1), R.uniform(.55, .8)) for _ in range(2)}
        risco = {}
        def cor(u, v, x, y):
            i = min(n - 1, int(v * n)); f = v * n - i; c, junta, s = T[i]
            if any(i == a and b < u < b + .07 for a, b in falta): return K
            if abs(u - junta) < .004: return K
            if f > .86: return K
            if v < .10: return tons[0]                      # sombra do beiral
            if v < .16 and (x * 7 + s) % 5 < 3: return tons[0]
            if f < .14 and luz: return tons[4] if (x + s) // 9 % 4 else tons[3]
            k = (int(f * 5), (x + s * 3) // (7 + s % 6), i)
            if k not in risco: risco[k] = R.random()
            q = risco[k]
            if v > .9 and q < .6: return tons[1]            # umidade embaixo
            return tons[max(0, tons.index(c) - 1)] if q < .28 else tons[min(len(tons) - 1, tons.index(c) + 1)] if q > .88 else c
        return cor
    # cantos: quina da frente em x=84
    QS, QI = (84, 92), (84, 192)
    quad((14, 98), QS, QI, (14, 180), tabuas(12, SOM, False))                               # lateral
    for y in range(40, 99):                                                                # empena
        a = 50 + (14 - 50) * (y - 40) / 58; b = 50 + (84 - 50) * (y - 40) / 54
        for x in range(int(a), int(b) + 1):
            if x <= 84: t.px(x, y, K if x % 6 == 0 or y < 48 or (x * 5 + y // 5) % 23 == 0 else SOM[1 + (x // 6 * 5 % 3 > 0) + (x // 6 % 5 == 0 and (x + y // 7) % 3 > 0)])
    for y in range(66, 82):
        for x in range(42, 54): t.px(x, y, K if x in (42, 53) or y in (66, 81) or (x + y) % 9 else '3b3332')          # janelinha do sotao
    quad(QS, (238, 98), (238, 182), QI, tabuas(12, LUZ, True))                             # parede da frente
    def yb(x, v): u = (x - 84) / 154; return (92 + 6 * u) * (1 - v) + (192 - 10 * u) * v
    def caixa(x0, x1, v0, v1, f):
        for x in range(x0, x1 + 1):
            a, b = int(yb(x, v0)), int(yb(x, v1))
            for y in range(a, b + 1):
                c = f(x - x0, y - a, x1 - x0, b - a)
                if c: t.px(x, y, c)
    # janela quebrada com moldura funda e duas tabuas pregadas
    caixa(102, 140, .27, .58, lambda x, y, w, h: '736452' if x in (0, 1) or y in (0, 1) else '8c6b4a' if x >= w - 1 or y >= h - 2 else K2 if x < 5 or y < 5 else
          '33231c' if x in (w // 2, w // 2 + 1) or y == h // 2 else '425359' if (x > 24 and y > 17 and x + y > 47) or (x < 14 and 8 < y < 13 and x > y) else '22242b')
    for y0, inc, c, e in ((123, 4, '736452', '9b8b83'), (138, -6, '8c6b4a', 'a47254')):
        for x in range(97, 146):
            y = y0 + (x - 97) * inc // 48
            if x in (97, 145) and R.random() < .5: continue
            t.bloco(x, y, 1, 6, c); t.px(x, y, e if x % 9 else c); t.px(x, y + 6, K)
            if x % 11 < 5: t.px(x, y + 3, '544233')
        for x in (100, 142): t.px(x, y0 + 2 + (x - 97) * inc // 48, K)
    # porta: vao escuro, batente e folha entreaberta para dentro
    caixa(165, 209, .10, .985, lambda x, y, w, h: '736452' if x < 3 else '8c6b4a' if x > w - 3 else '736452' if y < 3 else K if x in (3, w - 3) or y < 7 else '17141f')
    for x in range(170, 193):
        a, b = int(yb(x, .15) + (x - 170) * .10), int(yb(x, .975) - (x - 170) * .12)
        for y in range(a, b):
            p = (x - 170) // 5; c = ('4a1a1c', '7b3c3c', '4a1a1c', '7b3c3c', '4a1a1c')[p]
            if (x - 170) % 5 == 4 or x in (170, 192): c = K
            elif y - a in (13, 14, 15) or b - y in (12, 13, 14): c = '934a4c' if y - a == 13 or b - y == 14 else '7b3c3c'
            elif (x * 5 + y // 6) % 11 == 0: c = '322324'
            elif (x * 3 + y // 9) % 13 == 0: c = '934a4c' if p % 2 else '7b3c3c'
            t.px(x, y, c)
    t.bloco(187, 148, 2, 4, 'd3b48a'); t.px(187, 151, K)
    for x in range(78, 88):                                                                 # pilar da quina
        for y in range(92, 194): t.px(x, y, K if x in (78, 87) else ('33231c' if x < 83 else '736452' if (y // 5 + x) % 4 else '544233'))
    for x in range(233, 239):
        for y in range(98, 183): t.px(x, y, K if x in (233, 238) else '544233')
    # telhado: plano da frente, cumeeira cedendo, telhas de madeira em fiadas
    N = 9; tom = {}
    def telha(u, v, x, y):
        i = int(v * N); f = v * N - i; j = int(u * 30 + (i % 2) * .5 + math.sin(i * 7) * .3); g = u * 30 + (i % 2) * .5 + math.sin(i * 7) * .3 - j
        if (i, j) not in tom: tom[i, j] = (R.random(), R.random())
        q, z = tom[i, j]
        if (i in (3, 4) and 18 <= j <= 20 + (i == 3)) or (i == 6 and j in (6, 7)): return K if (x + y // 2) % 7 else '33231c'          # buraco, com o ripado
        if f > .84 - .12 * z or g < .12: return K if f > .8 or q < .5 else '322324'
        m = math.sin(u * 9 + 1) + math.sin(v * 5 + u * 14) + (q - .5) * .9                                        # musgo junta em mancha
        if m > 1.45: return '4c5b5c' if z < .75 else '333a3c'
        if q < .04: return '5b3c24'
        c = ('33231c', '3b3332', '3b3332', '534343')[min(3, int(z * 2.4 + u * 1.5))]
        return '636463' if f < .16 and q > .6 and u > .35 else '534343' if f < .16 and q > .4 else c
    def ced(x): return 5 * math.sin(max(0, min(1, (x - 50) / 175)) * math.pi)
    P0 = dict(t.p); t.p = {}
    quad((46, 32), (222, 42), (252, 104), (80, 100), telha, 520, 200)
    q = {(x, int(y + ced(x) * (1 - max(0, (y - 38)) / 66))): c for (x, y), c in sorted(t.p.items(), key=lambda k: k[0][1])}
    for (x, y) in list(q):                                                                  # fecha linhas que a curva abriu
        if (x, y - 1) not in q and (x, y - 2) in q: q[x, y - 1] = q[x, y]
    t.p = P0; roof = q; t.p.update(q)
    for x in {x for x, _ in roof}:                                                          # beiral: borda grossa e sombra
        ys = [y for a, y in roof if a == x]; m = max(ys); n = min(ys)
        if x > 80:
            t.bloco(x, m - 1 + (x % 7 == 0), 1, 2, '736452' if x % 9 else '544233'); t.bloco(x, m + 1, 1, R.randint(4, 7), K)
        t.px(x, n, K)
        if x % 5: t.px(x, n + 1, '847c73' if x > 110 else '636463')
    for y in range(34, 104):
        x = int(46 - 38 * (y - 32) / 70)
        for a in range(x, x + 14):
            if (a, y) not in P0 or y < 48 and a < 46: t.px(a, y, K)
    for (xa, ya), (xb, yb_) in (((46, 32), (8, 102)), ((46, 32), (81, 102))):               # tabua da empena, com espessura
        n = 160
        for i in range(n + 1):
            x, y = xa + (xb - xa) * i / n, ya + (yb_ - ya) * i / n
            for j in range(6): t.px(int(x), int(y) + j, K if j in (0, 5) or i % 53 == 0 else '736452' if xb > xa and j < 3 else '544233' if j < 3 else '33231c')
    # chamine de pedra
    for y in range(12, 50):
        for x in range(176, 198):
            i = (y - 12) // 6; j = (x + i * 5) // 8; b = (y - 12) % 6 == 5 or (x + i * 5) % 8 == 7
            if y < 13 + (x * 7 % 5 > 2) + (x > 190) * 3: continue
            c = K if b or x in (176, 197) else ('534343', '636463', '3b3332', '847c73')[(i * 3 + j * 5) % 4] if x > 183 else ('33231c', '3b3332')[(i + j) % 2]
            if y < 46 + (x - 176) * .1: t.px(x, y, c)
    for j in range(2):                                                                      # degraus
        for x in range(160 - j * 4, 216 + j * 3):
            y = int(yb(x, 1.0)) + j * 5 - 1; t.bloco(x, y, 1, 2, '8c6b4a' if x % 13 else '544233'); t.bloco(x, y + 2, 1, 3, '33231c' if x % 11 else K)
    return t

def onda(R, w, meio, amp, passo=(18, 46)):
    """linha de terreno: sobe e desce em trechos desiguais, com degrau de pixel"""
    X, Y = [-20], [meio + R.uniform(-amp, amp)]
    while X[-1] < w + 40: X.append(X[-1] + R.randint(*passo)); Y.append(meio + R.uniform(-amp, amp))
    L, i, treme = [], 0, 0
    for x in range(w):
        while X[i + 1] <= x: i += 1
        k = (x - X[i]) / (X[i + 1] - X[i]); k = k * k * (3 - 2 * k)
        if R.random() < .3: treme = R.choice((-1, 0, 0, 1))
        L.append(int(Y[i] * (1 - k) + Y[i + 1] * k + treme))
    return L

def tufos(t, borda, faixas, R, fecha=1.0, corta=None):
    """grama em massa: de cima para baixo cada faixa e mais clara e nasce atras da seguinte, em tufos de altura desigual.
    faixas: (distancia acima da borda, altura do tufo, tons)"""
    w = len(borda)
    for dist, alt, tons in faixas:
        x = -2
        while x < w:                                        # um tufo: 3 a 9 laminas largas que saem do mesmo pe
            n = R.randint(3, 9); c = R.choice(tons); forca = R.uniform(.5, 1.25)
            for i in range(n):
                X = x + i
                if not 0 <= X < w or R.random() > fecha or corta and corta(X): continue
                k = 1 - abs(i - n / 2) / (n / 2 + .5) * .6
                a = max(1, int(alt * k * forca * R.uniform(.6, 1.1))); y = borda[X] - dist
                t.bloco(X, y - a, 1, a + max(3, dist // 2), c)
                if a > 4 and R.random() < .35: t.bloco(X + R.choice((-1, 1)), y - a - 1, 1, 2, c)
            x += R.randint(max(2, n - 3), n)

def areia(t, cima, baixo, R):
    w = len(cima)
    for x in range(w): t.bloco(x, cima[x], 1, max(1, baixo[x] - cima[x] + 8), 'd3b48a')
    for _ in range(w // 9):                                 # placas claras, compridas e baixas
        x, a = R.randint(-20, w - 5), R.randint(14, 58); X = min(w - 1, max(0, x + a // 2)); y = R.randint(cima[X] + 2, baixo[X])
        for j in range(R.randint(1, 4)): t.bloco(x + R.randint(0, 9), y + j, a - R.randint(4, 14), 1, 'e5d0a9', ('d3b48a',))
    for _ in range(w // 12):                                # riscos e sulcos finos, falhados
        x = R.randint(0, w - 5); y = R.randint(cima[x] + 2, baixo[x] + 1); a = R.randint(4, 18); c = R.choice(('8c6b4a', 'a47254', '9b8b83'))
        for i in range(a):
            if R.random() < .82: t.bloco(x + i, y + (i > a * .6), 1, 1, c, ('d3b48a', 'e5d0a9'))
    for _ in range(w // 26):                                # pedrinhas com sombra
        x = R.randint(2, w - 6); y = R.randint(cima[x] + 3, baixo[x]); a = R.randint(2, 4)
        t.bloco(x, y, a, 1, '9b8b83'); t.bloco(x, y + 1, a + 1, 1, '736452')
    for _ in range(w // 16):                                # capim ralo dentro do caminho
        x = R.randint(0, w - 3); y = R.choice((cima[x] + R.randint(1, 4), baixo[x] - R.randint(0, 4)))
        for i in range(R.randint(2, 7)): t.bloco(x + i, y - R.randint(0, 2), 1, R.randint(1, 3), R.choice(('8ea193', 'a4b4a2')))

def planta(t, x, y, a, R, c=K2):
    """mato seco escuro: caule grosso que quebra de lado, galhos em cotovelo com folha na ponta"""
    X, lado = x, R.choice((-1, 1))
    for j in range(a):
        if j and j % R.randint(5, 8) == 0: X += lado; lado = -lado if R.random() < .5 else lado
        t.bloco(X, y - j, 2 if j < a * .65 else 1, 1, c)
        if j > 4 and R.random() < .24:
            l, n = R.choice((-1, 1)), R.randint(2, 5)
            for i in range(1, n + 1): t.bloco(X + l * i, y - j - i // 2, 1, 2 if i < n else 1, c)
            t.bloco(X + l * n - (l < 0), y - j - n // 2 - 2, 2, 3, c)

def frente(t, w, y0, h, R, longe=()):
    """beira escura da frente: montes, pedras e mato alto. longe: trechos onde o mato fica baixo para nao cobrir gente"""
    P = onda(R, w, y0, 4, (14, 40))
    for x in range(w): t.bloco(x, P[x] - R.choice((0, 0, 1, 2)), 1, h, '22242b')
    for _ in range(w // 62):                                # monte de pedra e folha
        x, a = R.randint(0, w - 30), R.randint(16, 34); b = R.randint(5, 10); y = P[min(w - 1, x + a // 2)]
        for i in range(a): m = int(b * (1 - abs(i - a / 2) / (a / 2)) ** .6 + R.choice((-1, 0, 0, 1))); t.bloco(x + i, y - m, 1, m + 6, '22242b')
        for _ in range(a // 3):
            i = R.randint(3, a - 5); X, Y = x + i, y - R.randint(0, max(1, int(b * (1 - abs(i - a / 2) / (a / 2)) ** .6) - 2)); c = R.choice(('3b3332', '33231c', '333a3c', '534343', '544233'))
            t.bloco(X, Y, R.randint(2, 4), R.randint(1, 3), c); t.bloco(X, Y, 2, 1, '534343' if c != '534343' else '636463')
    x = 0
    while x < w:                                            # touceiras curtas
        n = R.randint(4, 14)
        for i in range(0, n, R.choice((1, 2))):
            if x + i < w: a = R.randint(2, 9); t.bloco(x + i, P[x + i] - a, R.choice((1, 1, 2)), a + 3, '22242b')
        x += n + R.randint(3, 16)
    x = R.randint(2, 10)
    while x < w - 3:
        perto = any(a < x < b for a, b in longe); planta(t, x, P[x] + 2, R.randint(7, 11) if perto else R.randint(12, 27), R); x += R.randint(9, 34)
