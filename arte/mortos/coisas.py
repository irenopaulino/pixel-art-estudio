"""Cenario desenhado em 2D, ponto a ponto, igual aos personagens. Sem 3D e sem filtro.
Toda coisa tem o pe em y = 0 e sobe para o negativo. Gente tem 88 pontos. O olho da camera fica a 112 pontos do chao: o que esta acima curva para cima, o que esta abaixo curva para baixo.
Medida real: 88 pontos = 1,78 m, ou seja, 49 pontos por metro. Toda peca sai da medida do objeto de verdade.
A luz e uma so: ceu nublado, de cima e um pouco da direita. Nada de brilho branco; o claro vem em mancha, nunca em fio tracejado."""
import math, random
from cena import Tela
from materiais import K, K2, MADEIRA as MAD, METAL, TELHA, PEDRA, LATA, FERRUGEM as FERR, OSSO, SANGUE as SANG, ESCURO
OLHO = 112; V4 = ((1, 0), (-1, 0), (0, 1), (0, -1))

def sorte(a, b, s=0): h = (int(a) * 73856093 ^ int(b) * 19349663 ^ int(s) * 83492791) & 0xffffff; h = (h ^ (h >> 13)) * 1274126177 & 0xffffff; return ((h ^ (h >> 9)) & 1023) / 1023
def ruido(x, y, s=0):
    """manchas macias, de 0 a 1"""
    a, b = math.floor(x), math.floor(y); u, v = x - a, y - b; u, v = u * u * (3 - 2 * u), v * v * (3 - 2 * v)
    return (sorte(a, b, s) * (1 - u) + sorte(a + 1, b, s) * u) * (1 - v) + (sorte(a, b + 1, s) * (1 - u) + sorte(a + 1, b + 1, s) * u) * v
def veio(longo, largo, s):
    """veio da madeira: risco comprido no sentido da tabua. -1 escuro, 0, +1 claro"""
    n = ruido(longo / 17, largo * .8, s); return -1 if n < .22 else 1 if n > .84 else 0
def bez(*P, n=40):
    """curva de Bezier (2, 3 ou 4 pontos de controle) so como guia: devolve pontos exatos, que cada desenho arredonda para a grade"""
    L = []
    for i in range(n + 1):
        t = i / n; Q = list(P)
        while len(Q) > 1: Q = [(a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t) for a, b in zip(Q, Q[1:])]
        L.append(Q[0])
    return L
def fio(P):
    """linha de 1 ponto, limpa: sem ponto dobrado na quina, degraus na ordem da curva"""
    L = []
    for (xa, ya), (xb, yb) in zip(P, P[1:]):
        n = max(1, math.ceil(max(abs(xb - xa), abs(yb - ya)) * 4))
        for i in range(n + 1):
            q = (round(xa + (xb - xa) * i / n), round(ya + (yb - ya) * i / n))
            if not L or L[-1] != q: L.append(q)
    i = 1
    while i < len(L) - 1:
        a, b, c = L[i - 1:i + 2]
        if abs(a[0] - c[0]) == 1 and abs(a[1] - c[1]) == 1 and (a[0] == b[0]) != (a[1] == b[1]): L.pop(i)
        else: i += 1
    return L
def curva(alto, x, r, fundo): q = 1 - math.sqrt(max(0, 1 - (x / r) ** 2)); return -alto - fundo * (1 - alto / OLHO) * q
def altura(x, y, r, fundo): q = fundo * (1 - math.sqrt(max(0, 1 - (x / r) ** 2))); return -(y + q) / (1 - q / OLHO)

class Desenho:
    def __init__(s, w, h, x, y, semente): s.t, s.x, s.y, s.R, s.fixo = Tela(w, h), x, y, random.Random(semente), set()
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
    def vao(s, x, y, w, h):
        """buraco escuro: preto so em cima, onde a luz nao entra; embaixo o chao devolve um pouco"""
        for i in range(w):
            for j in range(h): s.px(x + i, y + j, K2 if j < h * .45 + 5 * ruido(i / 6, 1, x) else '22242b')
    def oval(s, cx, cy, rx, ry): return s.area([(cx + rx * math.cos(i * math.tau / 48), cy + ry * math.sin(i * math.tau / 48)) for i in range(48)])
    def forma(s, pts, cor, falha=0, fora=K):
        """preenche e contorna. cor: tom ou funcao(x, y)"""
        P = s.area(pts) if isinstance(pts, list) else pts
        for x, y in P:
            b = any((x + i, y + j) not in P for i, j in ((1, 0), (-1, 0), (0, 1), (0, -1)))
            c = cor(x, y) if callable(cor) else cor
            if b and fora and falha < 1: c = fora              # contorno inteiro, sempre de 1 ponto
            if c: s.px(x, y, c)
        return P
    def risco(s, a, b, g, c, g2=None):
        n = int(max(abs(b[0] - a[0]), abs(b[1] - a[1]), 1)); g2 = g if g2 is None else g2
        if g == g2 == 1: L = fio([a, b]); [s.px(*q, c(i / len(L)) if callable(c) else c) for i, q in enumerate(L)]; return
        for i in range(n + 1): u = i / n; w = max(1, round(g + (g2 - g) * u)); s.bloco(a[0] + (b[0] - a[0]) * u - w // 2, a[1] + (b[1] - a[1]) * u - w // 2, w, w, c(u) if callable(c) else c)
    def pau(s, a, b, g, base=3, g2=None, sem=0, tons=MAD, topo=True):
        """pau ou tabua em qualquer angulo: contorno, veio no comprimento, lado de cima (ou da direita) mais claro, lado de baixo na sombra"""
        g2 = g if g2 is None else g2; c = math.hypot(b[0] - a[0], b[1] - a[1]) or 1; ex, ey = (b[0] - a[0]) / c, (b[1] - a[1]) / c; nx, ny = -ey, ex
        if ny > 0 or ny == 0 and nx < 0: nx, ny = -nx, -ny
        if abs(ny) < .35 and nx < 0: nx, ny = -nx, -ny      # de pe: a luz vem da direita
        M = max(g, g2) / 2 + 2; P = {}
        for y in range(math.floor(min(a[1], b[1]) - M), math.ceil(max(a[1], b[1]) + M) + 1):
            for x in range(math.floor(min(a[0], b[0]) - M), math.ceil(max(a[0], b[0]) + M) + 1):
                u = (x - a[0]) * ex + (y - a[1]) * ey; v = (x - a[0]) * nx + (y - a[1]) * ny; m = (g + (g2 - g) * max(0, min(1, u / c))) / 2
                if -.5 <= u <= c + .5 and abs(v) <= m + 1: P[x, y] = (u, v, m)
        for (x, y), (u, v, m) in P.items():
            if abs(v) > m or u < .5 or u > c - .5: s.px(x, y, K); continue
            n = base + veio(u + sem * 9, v, sem)
            if g > 3 and v > m - 1.2 and topo and ruido(u / 11, 3, sem + 2) > .38: n = base + 1
            elif v < -m + 1.2: n = base - 1 - (g > 4)
            s.px(x, y, tons[max(1, min(len(tons) - 1, n))])
    def manchas(s, P, corte, cor, esc=(9, 3), sem=0, so=None):
        """suja P em manchas de borda irregular. corte: de 0 a 1, quanto maior menos mancha"""
        for x, y in P:
            if ruido(x / esc[0], y / esc[1], sem) * .75 + ruido(x / 3, y / 1.5, sem + 1) * .25 > corte and s.le(x, y) not in (K, K2, None) and (so is None or s.le(x, y) in so): s.px(x, y, cor)
    def metal_velho(s, P, tons, sem, onde=lambda x, y: 0, e=1.):
        """a textura de todo metal do projeto, pintado ou nao. P: chapa; tons: a rampa dela; onde(x, y): de 0 a 1, quanto a ferrugem ja comeu ali; e: tamanho da mancha.
        Tres camadas, sempre em cacho de pontos: tinta queimada de sol, sujeira escorrida de cima para baixo, ferrugem rasgada com miolo claro e beira escura. A luz da forma continua mandando: cada camada muda no maximo um tom"""
        for x, y in P:
            c = s.le(x, y)
            if c not in tons: continue
            i = tons.index(c); m = ruido(x / (10 * e), y / (4.5 * e), sem) * .72 + ruido(x / 3, y / 2, sem + 1) * .28; g = ruido(x / 1.9, y / 30, sem + 2) * .6 + ruido(x / 14, y / 40, sem + 3) * .4; n = i
            if m > .69: n += 1
            elif m < .29: n -= 1
            if g > .73 and n == i: n -= 1
            c = tons[max(min(i, 1), min(max(i, len(tons) - 2), n))]
            f = ruido(x / (8 * e), y / (5 * e), sem + 5) * .62 + ruido(x / 3, y / 2.4, sem + 6) * .24 + ruido(x / 1.8, y / 16, sem + 7) * .14 + onde(x, y) * .5 - .29
            if f > .58: c = FERR[2] if f > .74 and i > 1 else FERR[1] if f > .61 else FERR[0]
            s.px(x, y, c)
    def parafuso(s, x, y, tons, desce=0):
        s.px(x, y, tons[1]); s.fixo.add((round(x) + s.x, round(y) + s.y)); [s.px(x, y + 1 + j, FERR[1] if j < desce * .6 else FERR[0]) for j in range(round(desce))]
    def amassado(s, x, y, l, a, tons):
        """batida na chapa: a aba de cima faz sombra, o fundo devolve luz embaixo"""
        def muda(px, py, k): c = s.le(px, py); c in tons and s.px(px, py, tons[max(1, min(len(tons) - 2, tons.index(c) + k))])
        for i in range(-l, l + 1):
            h = a * (1 - (i / l) ** 2) ** .5
            for j in range(round(h * (.9 if i < l * .3 else .5))): muda(x + i, y - h + j, -1)
            if -l * .3 < i < l * .8: muda(x + i, y + h * .55, 1); muda(x + i, y + h * .55 - 1, 1)
    def escorre(s, x, y, c, n=6, larg=12):
        """sangue: mancha de borda curva; os fios descem em passo e grossura desiguais e acabam em gota"""
        for i in range(larg):
            for j in range(round(1.4 + 2.4 * math.sin(math.pi * (i + .5) / larg))): s.px(x + i, y + j, SANG[1])
        a = x + 1 + round(sorte(x, y, 1) * 2); k = 0
        while a < x + larg - 1:
            g = 2 if sorte(k, x, 2) > .6 else 1; h = round(c * (.3 + .7 * sorte(k, x, 3)))
            for j in range(h): s.bloco(a, y + 2 + j, g, 1, SANG[1] if j < h * .6 else SANG[0])
            s.bloco(a, y + 2 + h, max(2, g), 2, SANG[0]); a += g + 2 + round(sorte(k, x, 4) * 4); k += 1
    def tabuado(s, P, linha, alt, n, tons, sem, comp=58, clara=3, podre=0, risca=1):
        """tabuas deitadas. linha(x, y) -> altura na parede, em pontos: e ela que faz a tabua convergir na perspectiva"""
        for x, y in P:
            h = linha(x, y); i = math.floor(h / alt); d = h - i * alt; e = x / comp + sorte(i, 1, sem); j = math.floor(e); t = clara + (-1 if sorte(i, j, sem) < .3 else 1 if sorte(i, j, sem) > .86 else 0) + (veio(x + i * 31, d, sem + i) if ruido(x / 12, i * 3, sem + 8) < risca else 0)
            if d < 1: t = 0                                             # fresta continua
            elif d < 2: t -= 1
            elif d >= alt - 1 and ruido(x / 14, i, sem + 4) > .5: t += 1              # quina de cima pega luz em pedacos
            if (e - j) * comp < 1 and d >= 1: t = 0 if d < alt * .7 else 1
            if podre and h < podre * (.35 + ruido(x / 8, 0, sem + 6)): t = min(t, 2) - 1
            s.px(x, y, tons[max(0, min(len(tons) - 1, t))])
    CARIMBO = {'K': K, 'd': '322324', 'e': '4a1a1c', 'm': '7b3c3c', 'l': 'ab7d79', 'O': 'd3b48a', 'o': 'a3a395', 'n': '847c73', 'k': K2}
    def carimbo(s, m, x, y, C=None):
        for j, l in enumerate(m):
            for i, c in enumerate(l):
                if c != '.': s.px(x + i, y + j, s.CARIMBO[c]); s.fixo.add((round(x + i) + s.x, round(y + j) + s.y))
    BRACO = ('.KKKK...', 'KemlK...', 'KemlK...', 'KemlK...', 'KemlK...', 'KemlK...', 'KemlK...', '.KemlK..', '.KemlK..', '.KemlK..', '.KemlK..', '..KemlK.', '..KemlK.', '.KemmlK.', 'KemmmllK', 'KemmmllK', 'KemKmKlK', 'KmKKmKlK', 'KmK.KmKK', '.K..KmK.', '.....K..')
    def braco(s, x, y, jeito='baixo', corta=0):
        """braco morto: pendurado, saindo para cima ou caido no chao. x, y: onde ele nasce"""
        m = s.BRACO[corta:]
        if jeito == 'baixo': s.carimbo(m, x - 2, y)
        elif jeito == 'cima': s.carimbo(m[::-1], x - 2, y - len(m) + 1)
        else: s.carimbo([''.join(l[i] for l in m[::-1]) for i in range(8)], x - len(m) + 1, y - 7)
    def osso(s, a, b):
        """femur: haste fina e duas cabecas em cada ponta"""
        c = math.hypot(b[0] - a[0], b[1] - a[1]) or 1; nx, ny = -(b[1] - a[1]) / c, (b[0] - a[0]) / c; P = {(round(x) + i, round(y) + j) for x, y in fio([a, b]) for i, j in ((0, 0), (0, 1))}
        for p, l in ((a, -1), (b, 1)):
            for k in (-1.6, 1.6): q = (round(p[0] + nx * k), round(p[1] + ny * k)); P |= {(q[0] + i, q[1] + j) for i in (0, 1) for j in (0, 1)}
        for x, y in P: s.px(x, y, OSSO[2] if (x, y - 1) not in P else OSSO[1])
        for x, y in P: (x, y + 1) not in P and s.px(x, y + 1, OSSO[0])
    def cranio(s, x, y, lado=0):
        m = ('..KKKKK..', '.KnooooK.', 'KnoooOOoK', 'KnooooOoK', 'KnkkokkoK', 'KnkkokkoK', '.KnokooK.', '..KnnoK..', '..KnKnK..', '...KKK...')
        s.carimbo([l[::-1] for l in m] if lado else m, x, y)
    def veado(s, x, y):
        """cranio de veado pregado: focinho comprido, orbita do lado, galho que abre, sobe e volta para a frente, com pontas para cima"""
        for l in (-1, 1):
            c = OSSO[2 if l > 0 else 1]; V = bez((2, -12), (6, -17), (15, -17), (14, -29))
            for q in fio(V): s.bloco(x + q[0] * l - (l < 0), y + q[1], 2, 1, c); s.px(x + q[0] * l + (-1 if l > 0 else -2), y + q[1] + 1, OSSO[0])
            for a, b in (((6, -15), (6, -22)), ((10, -17), (10, -27)), ((13, -20), (17, -26))): [s.px(x + q[0] * l, y + q[1], c) for q in fio([a, b])]
        s.carimbo(('..KooOK..', '.KnooOoK.', 'KnnoooooK', 'KkknookkK', 'KkknookkK', '.KnnooKK.', '..KnooK..', '..KnooK..', '..KnooK..', '..KnkkK..', '...KkK...', '...KnK...', '....K....'), x - 4, y - 12)
    def corvo(s, x, y, l=1):
        """corvo de 45 cm do bico a cauda: bico grosso, testa reta, corpo inclinado, asa dobrada sobre a cauda curta. x, y: o pe. l=1 olha para a esquerda"""
        for j, m in enumerate(('....kkkk..........', '..ggkgkkk.........', '.kkkkkkkkkk.......', '....kkkkkkkkk.....', '.....kkkbbbbbkk...', '.....kkkbbbbbbkk..', '......kkkbbbbbkkk.', '.......kkkkkkkkkkk', '.........kk.k..kkk', '.........k..k.....', '........kk.kk.....')):
            for i, c in enumerate(m):
                if c != '.': s.px(x + (i - 10) * l, y - 10 + j, {'k': K2, 'b': '22242b', 'g': '534343'}[c]); s.fixo.add((x + (i - 10) * l + s.x, y - 10 + j + s.y))

def cabana():
    d = Desenho(300, 232, 70, 224, 5); vao = d.vao; W, A = 196, 118                              # vista de frente, um pouco da esquerda: deitado e deitado, de pe e de pe; so a lateral foge para o fundo
    def V(x, h, f):                                         # um ponto de fuga so, na altura do olho, para parede e telhado. f: 0 na frente, 1 no fundo da casa
        e = 1 / (1 + .1312 * f); return (-396 + (x + 396) * e, -(OLHO + (h - OLHO) * e))
    CUM, B0, B1 = 180, V(-12, 113, -.04), V(W + 12, 113, -.04); C0, C1, F0 = V(-12, CUM, .5), V(W + 12, CUM, .5), V(-12, 113, 1.04)      # cumeeira, beiral da frente, beiral do fundo
    lat = d.area([V(0, 0, 1), V(0, 0, 0), V(0, A, 0), V(0, A, 1)]); d.tabuado(lat, lambda x, y: (-y + x * 13 / 46) / (A + x * 12 / 46) * A, 9, 0, (K, MAD[1], '322324', MAD[2], MAD[3]), 3, 50, 2, 16, .35)
    [d.px(x, y, '322324') for x, y in d.area([C0, F0, V(0, A, 1), V(0, CUM - 3, .5)])]                                          # avesso do beiral do fundo
    oit = d.area([V(0, A - 2, 0), V(0, CUM - 2, .5), V(0, A - 2, 1)])
    for x, y in oit: t = 1 + (ruido(x / 1.6, y / 22, 8) > .62); d.px(x, y, K if (x + 60) % 8 == 0 else (K, '33231c', '3b3332')[t])
    for q in fio([V(0, A - 1, 0), V(0, A - 1, 1)]): d.bloco(q[0], q[1], 1, 2, K)
    d.forma([V(0, 134, .34), V(0, 134, .66), V(0, 152, .66), V(0, 152, .34)], K2)
    par = d.area([(0, 0), (W, 0), (W, -A), (0, -A)]); d.tabuado(par, lambda x, y: -y, 9, 0, MAD, 5, 62, 3, 20)
    d.manchas({(x, y) for x, y in par if y > -26 + 14 * ruido(x / 25, 1, 9)}, .62, '333a3c', (10, 3), 4)
    for x, y, w in ((20, -90, 17), (94, -27, 13), (174, -63, 15)):                  # tabua que caiu: fundo escuro, sombra em cima, ripa atras
        d.bloco(x, y, w, 8, K2); d.bloco(x, y + 5, w, 2, '33231c'); [d.px(x + e, y + j, MAD[2]) for e, j in ((0, 2), (0, 3), (1, 6), (w - 1, 1), (w - 1, 5), (w - 2, 6))]
    for x in range(W + 1):                                  # sombra do beiral: cheia em cima, borda de baixo ondulada
        for y in range(-A, -A + 9): d.px(x, y, K if y < -A + 5 else '33231c')
    for x in (0, W): d.pau((x, 0), (x, -A + 2), 5, 3, sem=x)
    # janela: moldura, vao, resto de vidro e tabua pregada
    d.forma([(27, -39), (81, -39), (81, -81), (27, -81)], lambda x, y: MAD[3 + (y > -42 or x > 77) - (y < -78 or x < 30)], 0); d.bloco(32, -77, 45, 34, K); vao(33, -76, 43, 32); d.bloco(53, -76, 3, 32, MAD[1]); d.bloco(33, -61, 43, 2, MAD[1])
    for a, b, c in (((33, -45), (33, -56), (42, -45)), ((75, -75), (75, -66), (66, -75)), ((58, -45), (62, -52), (66, -45))): d.forma([a, b, c], lambda x, y: '425359' if x + y < 0 else '333a3c', 1)
    for a, b, e in (((22, -52), (86, -50), 1), ((23, -69), (85, -72), 2)):
        [d.px(x, y, K) for x in range(28, 81) for y in range(round(a[1] + 5), round(a[1] + 8)) if d.le(x, y) != K2]      # sombra da tabua
        d.pau(a, b, 7, 4, sem=e)
        for q in (a[0] + 6, b[0] - 6): d.bloco(q, round((a[1] + b[1]) / 2) - 1, 2, 2, K); d.risco((q, round((a[1] + b[1]) / 2) + 1), (q, round((a[1] + b[1]) / 2) + 3), 1, FERR[1])
    # porta de tabua, 80 cm x 2 m, aberta uns 25 graus para dentro, com a dobradica na esquerda. Mesmo ponto de fuga da parede
    d.bloco(121, -98, 40, 98, K2); [d.px(x, y, '322324' if y > -4 else '22242b') for x in range(140, 161) for y in range(-8 - (x - 140) // 6, 1)]      # escuro de dentro e a luz da porta morrendo no assoalho
    for x, y in d.area([V(160, 0, 0), V(160, 98, 0), V(160, 98, .055), V(160, 0, .055)]): d.px(x, y, '33231c' if ruido(x, y / 14, 2) > .3 else '322324')      # grossura da parede
    FO = d.area([V(121, 0, 0), V(121, 98, 0), V(155.4, 98, .107), V(155.4, 0, .107)]); LP = 27 / 5; gasto = lambda x, y: ruido(x / 3, y / 9, 15) * .5 + ruido(x / 9, y / 16, 16) * .5
    for x, y in FO:
        u = x - 121; q = int(min(4, u // LP)); e = u - q * LP; t = 1 if sorte(q, 3, 5) > .35 else 0
        c = SANG[t]; n = ruido(x * .9 + q * 5, y / 26, 14)
        if t and n < .24: c = SANG[0]
        elif not t and n > .80: c = SANG[1]
        if gasto(x, y) > .70 - .20 * max(0, (y + 26) / 26): c = MAD[3] if t else MAD[1]        # tinta que descascou, mais no pe
        if c == SANG[1] and (y < -88 + 5 * ruido(x / 6, 1, 18) or u < 3): c = SANG[0]        # sombra da verga e do batente
        if y > -5: c = MAD[1]                              # pe encardido
        if e < 1: c = K if u < 1 else '322324'
        d.px(x, y, c)
    direita = max(x for x, y in FO); [d.px(direita, y, SANG[1] if y < -4 else MAD[1]) for y in range(-98, -1)]; [d.px(direita + 1, y, K) for y in range(-98, -1)]     # quina da folha
    for h in (16, 76):                                      # duas travessas pregadas
        for x in range(122, direita + 1): y = round(-(h + (x - 121) * .012)); [d.px(x, y + e, c) for e, c in ((-6, SANG[2]), (-5, SANG[1]), (-4, SANG[1]), (-3, SANG[1]), (-2, SANG[0]), (-1, K))]
        for q in range(5): d.bloco(round(121 + (q + .5) * LP), -h - 4, 1, 2, K)
    for k in range(4):                                      # arranhao de unha: quatro riscos paralelos, com a madeira clara no fundo
        for q in fio([(129 + k * 4, -68 + (1, 0, 1, 4)[k]), (124 + k * 4, -44 - (6, 0, 2, 7)[k])]): d.px(*q, MAD[4]); d.px(q[0] + 1, q[1], '322324')
    d.bloco(direita - 5, -50, 4, 9, K); d.bloco(direita - 4, -49, 2, 7, '3b3332'); d.bloco(direita - 4, -48, 2, 2, FERR[2]); d.px(direita - 3, -44, K)              # espelho, macaneta e buraco da chave
    for x in range(121, 161): [d.px(x, y, K if y < -95 else '322324') for y in range(-98, -94) if d.le(x, y) not in (K2, None)]        # sombra da verga
    for x in (118, 163): d.pau((x, 1), (x, -99), 5, 3, sem=x)                      # batentes de pe
    d.pau((113, -102.5), (168, -102.5), 7, 3, sem=31)                                  # verga deitada
    # telhado: fiadas que apertam para a cumeeira, telha sumindo em mancha e nao em xadrez
    y1, y0 = B0[1], C0[1]; tel = d.area([B0, B1, C1, C0])
    for x, y in tel:
        v = (y1 - y) / (y1 - y0); a, b = B0[0] + (C0[0] - B0[0]) * v, B1[0] + (C1[0] - B1[0]) * v; u = (x - a) / (b - a) * 220; h = 62 * (1 - (1 - v) ** 1.12); i = math.floor(h / 7); f = h - i * 7; e = u / 11 + (i % 2) * .5 + sorte(i, 2, 4) * .4; j = math.floor(e); q = sorte(i, j, 31); g = ruido(u / 38, h / 13, 6) * .6 + q * .4
        t = 0 if g < .25 else 1 if g < .52 else 2 if g < .74 else 3; c = TELHA[t]
        if f < 1 + (q > .82): c = K
        elif (e - j) * 11 < 1 and f < 5: c = K if q > .35 else TELHA[0]
        elif f > 6 and t > 1 and q > .55: c = TELHA[t + 1]
        elif f < 2.4: c = TELHA[max(0, t - 1)]
        d.px(x, y, c)
    for cx, cy, rx, ry in ((84, -146, 19, 11), (176, -134, 7, 5)):                  # buraco com ripa
        for x, y in d.oval(cx, cy, rx, ry):
            if (x - cx) ** 2 / rx ** 2 + (y - cy) ** 2 / ry ** 2 < .55 + .5 * sorte((x + 200) // 6, (y + 200) // 7, 3): d.px(x, y, '33231c' if (y + 200) % 10 < 2 or (x + 200) % 17 < 2 else K2)
    mus = {(x, y) for x, y in tel if y > -150}; d.manchas({(x, y) for x, y in mus if x < 70}, .60, '333a3c', (15, 7), 21); d.manchas({(x, y) for x, y in mus if x < 62}, .70, '4c5b5c', (15, 7), 21); d.manchas({(x, y) for x, y in mus if x > 108}, .68, '333a3c', (14, 5), 24)
    d.pau((B0[0] - 3, B0[1]), (B1[0] + 3, B1[1]), 4, 3, sem=4); d.pau((C0[0] - 1, C0[1] - 1), (C1[0] + 1, C1[1] - 1), 2, 2, sem=5, tons=(K,) + TELHA)
    d.pau((B1[0] + 1, B1[1]), (C1[0] + 1, C1[1] - 1), 3, 2, sem=6); d.pau((C0[0], C0[1] - 2), (F0[0] - 1, F0[1]), 5, 1, sem=7); d.pau((C0[0], C0[1] - 2), (B0[0] - 1, B0[1] + 1), 5, 3, sem=8)
    for x, y in d.area([(126, -170), (132, -156), (150, -156), (145, -151), (124, -151), (118, -164)]): (x, y) in tel and d.px(x, y, '322324')       # sombra da chamine, do lado contrario da luz
    ch = d.area([(126, -171), (132, -157), (150, -157), (150, -210), (126, -210)])                                                              # chamine: face esquerda na sombra, base cortada na inclinacao do telhado
    for x, y in ch:
        i = (y + 194) // 7; e = (x + i * 5) / 9; j = math.floor(e); q = sorte(i, j, 12); esq = x < 132
        c = PEDRA[q > .6] if esq else (PEDRA[1], PEDRA[2], PEDRA[3], PEDRA[2], PEDRA[4])[int(q * 4.99)]
        if (y + 194) % 7 == 6 or (x + i * 5) % 9 == 8: c = K if ruido(x / 5, y / 5, 2) > .25 else '322324'
        d.px(x, y, K if x in (126, 132, 150) else c)
    d.forma([(123, -210), (153, -210), (153, -215), (123, -215)], lambda x, y: '3b3332' if x < 130 or y > -212 else '534343', 0); d.veado(140, -104)
    d.forma([(111, 5), (169, 5), (169, -1), (111, -1)], lambda x, y: MAD[max(1, (4 if y < 2 else 2) + veio(x, y, 11))], 0); d.bloco(112, 2, 57, 1, K); return d

def carro():
    """seda americano de 1951, de lado. Medidas do carro de verdade: 5,02 m de ponta a ponta, 2,92 m entre eixos, 1,67 m de alto, pneu de 71 cm. Capo aberto, sem a roda da frente, apoiado em bloco"""
    d = Desenho(290, 140, 18, 132, 3); AZ = LATA; EF, ET, EY, PN = 42, 186, -17, 17
    # capo: o proprio perfil dele, girado na dobradica
    nariz = bez((7, -47), (10, -58), (26, -61), (78, -61)); baixo = bez((78, -55), (50, -54), (26, -53), (9, -46)); a = math.radians(47); g = lambda p: (78 + (p[0] - 78) * math.cos(a) - (p[1] + 60) * math.sin(a), -60 + (p[0] - 78) * math.sin(a) + (p[1] + 60) * math.cos(a))
    CP = d.area([g(p) for p in nariz + baixo]); FC = [g(p) for p in nariz]
    d.forma(CP, lambda x, y: AZ[3] if min(math.hypot(x - q[0], y - q[1]) for q in FC) < 3 else AZ[1])
    d.metal_velho({q for q in CP if d.le(*q) != K}, AZ, 57, lambda x, y: .75 if (x + y) % 90 < 30 else .3)
    d.risco((56, -52), g((36, -54)), 1, K)                                    # vareta que segura o capo
    # motor: radiador, tampa de valvula do 6 em linha, filtro de ar redondo
    d.forma([(17, -46), (22, -46), (22, -58), (17, -58)], lambda x, y: '534343' if y < -56 else '3b3332'); d.forma([(28, -46), (62, -46), (62, -54), (28, -54)], lambda x, y: '534343' if y < -52 else '3b3332'); d.forma([(38, -54), (52, -54), (52, -59), (38, -59)], lambda x, y: FERR[1] if y < -57 else FERR[0]); d.risco((22, -55), (28, -53), 1, K)
    d.forma([(68, -46), (78, -46), (78, -60), (68, -58)], '22242b')
    # carroceria
    teto = bez((78, -60), (86, -68), (91, -75), (99, -79)) + bez((99, -79), (112, -83), (132, -82), (146, -80)) + bez((146, -80), (166, -77), (179, -69), (188, -57))
    mala = bez((188, -57), (196, -51), (214, -49), (226, -42)) + bez((226, -42), (234, -36), (235, -24), (232, -13))
    lama = bez((232, -13), (222, -11), (212, -11), (206, -11)) + [(66, -11), (62, -13), (14, -15)]
    frente = bez((14, -15), (9, -24), (8, -34), (9, -44)) + bez((9, -44), (12, -51), (24, -51), (40, -51)) + bez((40, -51), (56, -51), (70, -50), (78, -51))
    corpo = d.area(teto + mala + lama + frente); arco = {(x, y) for cx in (EF, ET) for x, y in d.oval(cx, EY, 21, 20) if y > EY - 20} | {(x, y) for cx in (EF, ET) for x in range(cx - 21, cx + 22) for y in range(EY, 1)}
    [d.px(x, y, K2 if y < -30 else '22242b') for x, y in arco if y < -11 and 14 < x < 232]
    corpo -= arco
    ombro = lambda x: -50 + max(0, x - 84) * .05                              # vinco que nasce no paralama e morre na porta
    ancas = d.area(bez((157, -11), (153, -30), (160, -45), (184, -45)) + bez((184, -45), (208, -45), (228, -40), (233, -28)) + [(233, -11)]) & corpo
    def lata(x, y):                                                          # a chapa clareia onde vira para o ceu e escurece onde vira para o chao
        if y < -56: return AZ[4] if y < -74 + abs(x - 128) * .16 else AZ[3] if x > 100 else AZ[2]
        if (x, y) in ancas:
            t = -45 + ((x - 186) / 40) ** 2 * 9; return AZ[4] if y < t + 5 else AZ[3] if y < t + 9 and x > 170 else AZ[2] if y < -24 else AZ[1]
        if x < 88 and y < -45 + max(0, 16 - x) * .5 - max(0, x - 50) * .16: return AZ[4]
        if y < ombro(x) + 4: return AZ[3]
        return AZ[2] if y < -26 else AZ[1] if y < -15 else AZ[0]
    d.forma(corpo, lata)
    for x, y in corpo:                                                       # fio de luz na quina que olha o ceu: teto, paralama e anca
        if (x, y - 1) in corpo and (x, y - 2) not in corpo and (100 < x < 150 or 16 < x < 58): d.px(x, y, AZ[5])
    for x, y in ancas: (x, y - 1) not in ancas and 172 < x < 212 and d.px(x, y + 1, AZ[5])
    for x, y in ancas: (x - 1, y) not in ancas and x < 172 and (x, y) in corpo and d.px(x, y, AZ[0])                      # volume do paralama de tras
    for x, y in ancas: (x, y - 1) not in ancas and 165 < x < 226 and (x, y) in corpo and (x, y - 2) in corpo and d.px(x, y - 1, AZ[1])
    def comida(x, y):                                                        # onde carro velho apodrece: caixa de ar, beira do paralama, teto, canto da mala
        v = max(0, (y + 27) / 15) * .9; a = min(math.hypot(x - cx, y - EY) for cx in (EF, ET)); v = max(v, 1.15 - (a - 20) / 5 if a < 27 else 0, .5 * (y < -74 and 96 < x < 152), .8 * (x > 214 and y > -36), .62 * (x < 40 and y < -44), .55 * (abs(x - 200) < 12 and y < -42)); return min(1, v)
    d.metal_velho(corpo, AZ, 41, comida)
    d.amassado(112, -34, 11, 5, AZ); d.amassado(207, -33, 7, 4, AZ)
    for a, b in (((95, -40), (120, -42)), ((104, -38), (126, -40))): [d.le(*q) in AZ and d.px(*q, AZ[4]) for q in fio([a, b])]      # riscado ate a chapa
    for x, y, c in ((133, -48, 9), (91, -55, 8), (150, -55, 10), (176, -54, 7), (87, -30, 9), (142, -28, 8)): [d.px(x + (e > c * .6), y + e, FERR[1 if e < c * .5 else 0]) for e in range(c)]      # ferrugem que escorre de macaneta, vidro e dobradica
    # vidros: para-brisa em cunha, quebra-vento, porta, vidro de tras que acompanha o teto
    pb = bez((82, -60), (88, -67), (92, -73), (99, -76)) + [(100, -73), (93, -62), (90, -57), (84, -58)]
    v1 = [(94, -57)] + bez((94, -57), (99, -65), (103, -73), (112, -74)) + [(138, -74), (138, -57)]; v2 = [(144, -57), (144, -74)] + bez((144, -74), (160, -74), (172, -67), (178, -56))
    for P in (pb, v1, v2): d.forma(P, lambda x, y: K2 if y < -66 + 3 * ruido(x / 8, 1, 2) else '22242b', 0)
    vid = d.area(v1) | d.area(v2) | d.area(pb)
    for T in ([(94, -57), (106, -57), (106, -73)], [(144, -57), (156, -57), (144, -70)], [(178, -56), (164, -57), (172, -66)], [(84, -58), (90, -58), (93, -64), (86, -64)]): [d.px(x, y, AZ[2] if (x + 2 * y) % 17 > 4 else AZ[4]) for x, y in d.area(T) & vid]     # caco que ficou preso
    d.bloco(107, -73, 1, 16, AZ[4])                                           # quebra-vento
    for P in (v1, v2):                                                      # friso em volta do vidro
        A = d.area(P); [d.px(x, y - 1, '636463') for x, y in A if (x, y - 1) not in A]
    d.forma([(118, -57), (128, -57), (127, -66), (120, -66)], '322324', 0)                                           # encosto do banco
    d.escorre(112, -57, 20, 5, 13)
    for P in (bez((86, -50), (84, -36), (85, -24), (85, -12)), [(141, -56), (141, -12)], bez((190, -56), (196, -52), (200, -48), (203, -46))): [d.px(*q, AZ[0]) for q in fio(P)]      # portas e tampa da mala
    d.bloco(85, -14, 57, 1, AZ[0]); d.bloco(129, -51, 9, 3, AZ[0]); d.bloco(129, -51, 9, 1, '847c73')
    # farol, grade, para-choques, lanterna
    d.forma(d.oval(10, -41, 2.6, 5.5), lambda x, y: 'a3a395' if y < -42 and x > 9 else '847c73'); d.forma([(5, -32), (12, -32), (13, -21), (6, -21)], K2); [d.bloco(6, y, 7, 1, '636463') for y in (-30, -26, -23)]
    CR = METAL; d.pau((-2, -17), (22, -15), 5, 3, sem=3, tons=CR); d.pau((214, -16), (246, -18), 5, 3, sem=4, tons=CR); d.forma([(231, -32), (236, -31), (236, -26), (231, -26)], lambda x, y: SANG[1] if y < -29 else SANG[0])
    # roda de tras: pneu baixo, aro de aco com calota pequena
    for x, y in d.oval(ET, -PN + 1, PN + 1, PN):
        q = math.hypot(x - ET, y + PN - 1); luz = (x - ET) * .5 - (y + PN - 1); c = K if q > PN - .8 or 9.6 < q < 10.7 else ('333a3c' if luz > 9 else '22242b') if q >= 10.7 else ('847c73' if luz > 0 else '534343') if q < 3.4 else K if q < 4.5 else FERR[1] if luz > -3 else FERR[0]
        if y <= 0 and (y > -31): d.px(x, y, c)
    for i in range(5): t = i * math.tau / 5 + .3; d.bloco(ET + 7 * math.cos(t) - .5, -PN + 1 + 7 * math.sin(t) - .5, 2, 2, K)
    # frente: tambor do freio a mostra e bloco de concreto (40 x 20 cm) debaixo da longarina
    d.forma(d.oval(EF, EY, 7.5, 7.5), lambda x, y: FERR[1] if (x - EF) - (y - EY) > 2 else FERR[0]); d.forma(d.oval(EF, EY, 2.5, 2.5), '534343')
    for y0, x0 in ((-11, 64),): d.forma([(x0, 0), (x0 + 20, 0), (x0 + 20, y0), (x0, y0)], lambda x, y: '636463' if y < y0 + 3 else '534343'); [d.vao(x0 + e, y0 + 4, 6, 5) for e in (3, 12)]
    return d

def roda_madeira(d, cx, cy, rx, ry, quebra=(), cubo=1., raios=12):
    """roda em qualquer inclinacao: aro com espessura, raio com veio, cubo redondo"""
    P = lambda i, k=1: (cx + rx * k * math.cos(i * math.tau / 80), cy + ry * k * math.sin(i * math.tau / 80)); fina = 3 if min(rx, ry) > 15 else 2
    PASSO = 80 / max(1, raios)
    for i in [round(k * PASSO) for k in range(raios)]:
        if not quebra or not quebra[0] <= i <= quebra[0] + 12: d.pau(P(i, .12), P(i, .9), fina, 3 if i > 40 else 2, sem=i)
        elif i - PASSO < quebra[0]: d.pau(P(i, .12), P(i, .55), fina, 2, sem=i)
    fora, dentro = 1, 1 - 4.6 / rx
    A = d.oval(cx, cy, rx + 1, ry + 1) - d.oval(cx, cy, rx - 4.6, ry - (4.6 if ry > rx * .6 else 3.2)); L = lambda x, y: (math.atan2((y - cy) / ry, (x - cx) / rx) / math.tau * 80) % 80
    A = {(x, y) for x, y in A if not any(z + 1 < L(x, y) < z + 10 for z in quebra)}
    for x, y in A:
        v = (y - cy) / ry; n = 3 + (v < -.5) - (v > .4) + (veio(L(x, y) * rx / 9, 1, 6) if v > -.5 else 0)
        d.px(x, y, K if any((x + i, y + j) not in A for i, j in V4) else MAD[max(1, min(4, n))])
    r = 5 * cubo; [d.px(x, y, K if math.hypot(x - cx, (y - cy) * rx / ry) > r - 1 else FERR[2] if x - cx - (y - cy) > 1.5 else FERR[1] if x - cx - (y - cy) > -2 else FERR[0]) for x, y in d.oval(cx, cy, r, r * ry / rx)]

def carroca():
    """carroca de fazenda. Medidas de verdade: caixa de 3,2 m, roda de tras com 1,3 m e 14 raios, eixos a 2,1 m. Perdeu a roda da frente e caiu de bico; esta carregada de osso"""
    d = Desenho(270, 124, 40, 114, 8); RT = 32; a = math.atan2(27, 104); T = lambda x, h: (x * math.cos(a) + h * math.sin(a), -RT + x * math.sin(a) - h * math.cos(a)); I = lambda p: (round(p[0]), round(p[1]))   # x: ao longo da caixa a partir do eixo de tras; h: acima do eixo
    roda_madeira(d, 14, -RT + 1, RT - 3, RT - 3, (), .9, 0); [d.px(x, y, '33231c') for x, y in d.oval(14, -RT + 1, RT, RT) if d.le(x, y) in MAD[2:]]                                       # roda do outro lado, na sombra
    d.pau(T(-10, 1), T(122, 1), 4, 2, sem=1)                                 # viga que liga os eixos
    d.pau(T(104, -3), T(104, 11), 9, 2, sem=2); d.pau(T(0, -2), T(0, 11), 9, 2, sem=5)            # cepo de cada eixo
    d.forma([T(-28, 38), T(128, 38), T(128, 14), T(-28, 14)], lambda x, y: '33231c' if ruido(x / 14, y / 3, 3) > .3 else '322324', 0)           # lado de la
    for x, y in d.area([T(-24, 34), T(-20, 39), T(-8, 45), T(10, 49), T(30, 47), T(46, 42), T(62, 38), T(84, 28), T(122, 22), T(122, 14)]): d.px(x, y, '322324' if ruido(x / 5, y / 3, 6) > .35 else K)      # monte de osso: escuro nos vaos
    for q in ((('c', 4, 49), ('o', -14, 42, 6, 50), ('c', 19, 50), ('o', 24, 47, 44, 44), ('c', -10, 45), ('c', 34, 46), ('o', 8, 46, 30, 41), ('c', 11, 44), ('o', -22, 38, -2, 41), ('c', 46, 41), ('c', 26, 42), ('o', 44, 38, 66, 36), ('o', 80, 27, 100, 31), ('c', 92, 27), ('o', 98, 24, 118, 22), ('c', 60, 38))):
        if q[0] == 'c': p = I(T(*q[1:])); d.cranio(p[0] - 4, p[1] - 4, q[1] % 2)
        else: d.osso(I(T(*q[1:3])), I(T(*q[3:])))
    for k, (x0, x1) in enumerate(((-28, 74), (-28, 128), (-28, 128))): d.pau(T(x0, 34 - k * 8), T(x1, 34 - k * 8), 7, 3, sem=k + 3)
    q = T(74, 34); [d.px(q[0] + e, q[1] + j, MAD[3] if j < 0 else MAD[2]) for e, l in enumerate((3, 2, 2, 1, 1)) for j in range(-l, l + 1)]           # ponta lascada da tabua de cima
    d.pau(T(-31, 12), T(131, 12), 4, 2, sem=9)
    for x, h in ((-27, 40), (24, 39), (76, 32), (127, 40)): d.pau(T(x, 11), T(x, h), 4, 3, sem=x)
    q = I(T(48, 37)); d.braco(*q); d.escorre(q[0] - 5, q[1] + 3, 10, 3, 6)
    d.pau(T(106, -1), (188, -2), 5, 3, 3, sem=7)                                 # varal no chao
    roda_madeira(d, 0, -RT, RT - 1, RT - 1, (), 1.1, 14); return d

def poco():
    d = Desenho(140, 134, 65, 122, 4); r, F = 34, 11; PD = PEDRA
    def pedra(x, h, sem):
        a = math.asin(max(-1, min(1, x / r))) * r; i = math.floor(h / 8); f = h - i * 8; e = a / 13 + i % 2 * .5 + sorte(i, 1, sem) * .3; j = math.floor(e); q = sorte(i, j, sem); luz = 1 - abs(x / r - .3) ** 1.5 * 1.25
        t = luz * 3.1 + (q - .5) * 1.5 + (ruido(x / 4, h / 2, sem) - .5) * 1.1; c = PD[max(0, min(4, round(t)))]
        return K if f < 1 or (e - j) * 13 < 1.1 else PD[max(0, round(t) - 1)] if f < 2 else c
    tr, fr = curva(37, 0, r, F), 0; tras = d.oval(0, curva(37, r, r, F), r + 2, F * .67 + 2); boca = d.oval(0, curva(37, r, r, F) + 1, r - 5, F * .67 - 2)
    for x, y in tras: d.px(x, y, PD[2] if ruido(x / 7, 1, 3) > .35 else PD[1])
    for x, y in boca: d.px(x, y, K2 if y > curva(37, r, r, F) - 1 or abs(x) < 20 else '22242b')
    for x, y in tras: (any((x + i, y + j) not in tras for i, j in ((1, 0), (-1, 0), (0, -1)))) and d.px(x, y, K)
    for x in (-26, 26): d.pau((x, -33), (x, -100), 5, 3, sem=x + 40)
    d.pau((-31, -77), (33, -77), 8, 3, sem=2)                                 # rolo, com a corda enrolada e a manivela
    for x in range(-9, 12): d.bloco(x, -82, 1, 10, OSSO[0] if x % 3 == 0 else OSSO[1] if x % 3 == 1 else '736452'); d.px(x, -82, K); d.px(x, -73, K)
    d.risco((33, -77), (41, -77), 2, K); d.risco((41, -77), (41, -61), 2, K); d.pau((41, -60), (50, -60), 3, 3, sem=4)
    d.bloco(7, -72, 1, 17, OSSO[0]); d.forma([(1, -56), (14, -56), (12, -44), (3, -44)], lambda x, y: MAD[max(1, (3 if x > 6 else 2) + veio(y, x, 5))], 0); d.bloco(2, -52, 11, 1, '534343')
    d.braco(-12, -36, 'cima', 5)
    for x in range(-r, r + 1):                              # muro da frente, curvo
        a, b = round(curva(37, x, r, F)), round(curva(0, x, r, F))
        for y in range(a, b + 1): d.px(x, y, K if abs(x) == r or y == b else pedra(x, max(0, altura(x, y, r, F)), 9))
    for x in range(-r - 2, r + 3):                          # borda de pedra
        y = round(curva(37, x, r + 2, F)); t = 3 + (x > -8 and x < 26) - (x < -24); e = math.floor(x / 11 + 9.3)
        for j in range(-2, 4): d.px(x, y + j, K if j in (-2, 3) or abs(x) == r + 2 or math.floor((x + 1) / 11 + 9.3) != e else PD[max(1, t - (j == 2) - (ruido(x / 4, j, 4) < .3))])
    m = {(x, y) for x in range(-r + 1, r) for y in range(-30, 1)}; d.manchas({(x, y) for x, y in m if y > -20}, .62, '333a3c', (9, 4), 6); d.escorre(-16, round(curva(33, -10, r, F)) + 1, 20, 4, 11)
    for x in (-26, 26): d.pau((x, -90), (0, -114), 3, 2, sem=x)                                                                   # caibros: seguram o telhado
    tab = d.area([(-42, -86), (42, -86), (34, -116), (-34, -116)])
    for x, y in tab:
        h = -86 - y; i = h // 8; f = h - i * 8; e = x / 15 + sorte(i, 4, 2) * .8; j = math.floor(e); t = 3 + veio(x, f, i + 30) - (sorte(i, j, 8) < .35)
        if i == 1 and j == 0: continue                  # tabua que faltou
        if f >= 6 and ruido(x / 9, i, 5) > .4: t += 1
        if f < 2: t -= 1
        d.px(x, y, K if f == 0 or (e - j) * 15 < 1.1 or (x - 1, y) not in tab or (x + 1, y) not in tab else MAD[max(1, min(4, t))])
    d.manchas(tab, .72, '333a3c', (9, 4), 12); d.pau((-36, -117), (36, -117), 3, 3, sem=8); return d

def silo():
    """silo de grao, de chapa ondulada. Medidas de verdade: 4,3 m de largura, parede de 4,3 m em 5 aneis de 81 cm, telhado de 30 graus. Porta de dois aneis, arrombada"""
    d = Desenho(250, 318, 124, 304, 6); AN, r, F = 42, 105, 24; H = AN * 5; T = METAL
    luz = lambda u: 3.45 - 1.75 * abs(u - .3) ** 1.6                          # cilindro: clareia largo, um pouco a direita
    fase = lambda x, i: math.asin(max(-1, min(1, x / r))) * 1.75 + i % 2 * .5
    P = {(x, y) for x in range(-r, r + 1) for y in range(round(curva(H, x, r, F)), round(curva(0, x, r, F)) + 1)}
    for x, y in P:
        h = altura(x, y, r, F); i = max(0, min(4, math.floor(h / AN))); f = h - i * AN; a = fase(x, i); j = math.floor(a)
        n = round(luz(x / r) + (sorte(i, j, 4) - .55) * .7)
        if f < 1: n = 1
        elif f < 2: n += 1
        elif f > AN - 2: n -= 1
        elif (a - j) * 60 < 1: n -= 1
        elif round(f) % 4 == 0 and ruido(x / 24, i * 11 + round(f) // 4, 6) > .42: n -= 1       # onda da chapa: aparece em trechos, nao em zebra
        d.px(x, y, K if x == -r or y == round(curva(0, x, r, F)) else T[1] if x == r else T[max(1, min(4 if 1 <= f < 2 else 3, n))])
    for i in range(1, 6):                                                    # ferrugem: mancha deitada, colada na emenda de baixo dela, com poucos fios escorrendo
        for x in range(-r + 2, r - 1):
            y0 = round(curva(i * AN, x, r, F)) + 2; forte = ruido(x / 26, i, 33)
            for j in range(16):
                m = forte * .6 + ruido(x / 7, j / 3.5 + i * 9, 34) * .4 - j * .016
                if m > .54: d.px(x, y0 + j, FERR[0] if x < -44 or m < .57 else FERR[2] if m > .72 and x > -10 else FERR[1])
        for k in range(4):
            x = round((sorte(i, k, 36) - .5) * 1.8 * r); y0 = round(curva(i * AN, x, r, F)) + 2; c = 8 + round(18 * sorte(i, k, 37))
            if ruido(x / 26, i, 33) > .5: d.bloco(x, y0, 2, c * .6, FERR[0 if x < -44 else 1]); d.bloco(x, y0 + c * .6, 1, c * .4, FERR[0])
    def comida(x, y):                                                        # ferrugem de baixo para cima, debaixo das emendas, e em chapa inteira que ja foi
        h = altura(x, y, r, F); i = max(0, min(4, math.floor(h / AN))); f = (h - i * AN) / AN; j = math.floor(fase(x, i)); return min(1, max(.8 - h / 40, (f - .66) * 1.7, .66 if sorte(i, j, 90) > .86 else 0, .22))
    d.metal_velho({(x, y) for x, y in P if abs(x) < r - 1 and d.le(x, y) != K}, T, 83, comida, 1.7)
    for i in range(1, 5):                                                    # parafusos da emenda; uns choram ferrugem
        for k in range(-22, 23):
            x = r * math.sin(k / 15); y = curva(i * AN, x, r, F) + 3
            if abs(x) < r - 6: d.parafuso(round(x), round(y), T, 12 * sorte(i, k, 91) if sorte(k, i, 92) > .74 else 0)
    for i in range(5):                                                       # e os da emenda em pe
        for j in range(-3, 4):
            a = (j - i % 2 * .5) / 1.75
            if abs(a) < 1.3: x = r * math.sin(a); [d.parafuso(round(x) + 2, round(curva(i * AN + h, x, r, F)), T, 5 * sorte(h, j, 93) if sorte(h, j, 94) > .85 else 0) for h in range(8, AN - 4, 8)]
    d.amassado(28, -104, 13, 7, T); d.amassado(-74, -118, 9, 6, T)
    B = [(-52, -158), (-34, -162), (-31, -143), (-47, -140)]; d.forma(B, K2, 0); d.forma([(-52, -158), (-34, -162), (-30, -169), (-45, -167)], lambda x, y: T[2] if x < -42 else T[3])                                                     # chapa rasgada, com a aba dobrada
    topo, re = -H - 61, r + 4                                                 # telhado de gomos; a beira curva para cima porque esta acima do olho
    beira = lambda x: curva(H - 2, max(-re, min(re, x)), re + 5, F)
    cone = d.area([(-9, topo)] + [(9, topo)] + [(x, beira(x)) for x in range(re, -re - 1, -3)] + [(-re, beira(-re))])
    ang = [math.asin(k / 7.5) for k in range(-7, 8)]; G = [-math.pi / 2 + math.pi * k / 14 for k in range(15)]; pe = [(re * math.sin(g), beira(re * math.sin(g))) for g in G]; ca = [(9 * math.sin(g), topo) for g in G]
    for k in range(14):
        n = round(luz(math.sin((G[k] + G[k + 1]) / 2)) + .3 + (sorte(k, 2, 6) - .5) * .8); [d.px(x, y, T[max(1, min(5, n))]) for x, y in d.area([ca[k], ca[k + 1], pe[k + 1], pe[k]]) & cone]
    for k in range(1, 14): [d.px(*q, T[max(1, round(luz(math.sin(G[k]))) - 1)]) for q in fio([ca[k], pe[k]])]
    d.metal_velho(cone, T, 61, lambda x, y: max(.2, .8 - (-H + 8 - y) / 34), 1.5)
    for x, y in cone: ((x - 1, y) not in cone or (x, y - 1) not in cone and x < 0) and d.px(x, y, K)
    for x in range(-re, re + 1): y = round(beira(x)); d.px(x, y, T[3 if -20 < x < 70 else 2]); d.px(x, y + 1, T[1]); d.px(x, y + 2, K)
    d.forma([(-11, topo + 3), (11, topo + 3), (11, topo - 5), (-11, topo - 5)], lambda x, y: T[2 if x < -3 else 3]); d.pau((-13, topo - 6), (13, topo - 6), 3, 3, sem=3, tons=T)
    for x in (58, 74): y0, y1 = round(beira(x)) - 3, round(curva(40, x, r, F)); d.bloco(x + 1, y0, 1, y1 - y0, T[1]); d.bloco(x, y0, 1, y1 - y0, T[5])                               # escada: 33 cm de largura, degrau a cada 30 cm
    for h in range(44, H - 2, 15):
        if h not in (89, 149): [(d.px(*q, T[5]), d.px(q[0], q[1] + 1, T[1])) for q in fio([(59, curva(h, 58, r, F)), (73, curva(h, 74, r, F))])]
    por = lambda x, h: (x, curva(h, x, r, F))
    d.forma([por(-62, 0), por(-18, 0), por(-18, 90), por(-62, 90)], lambda x, y: T[2 if x < -58 else 3]); d.forma([por(-58, 2), por(-22, 2), por(-22, 86), por(-58, 86)], lambda x, y: K2 if y < -44 + 6 * ruido(x / 8, 1, 3) else '22242b', 0)
    folha = d.forma([(-18, 2), (6, 8), (6, -84), (-18, -89)], T[2])
    d.metal_velho({q for q in folha if d.le(*q) != K}, T, 71, lambda x, y: .55 + .3 * (y > -24), 1.3)                       # folha de ferro aberta para fora
    for y in (-72, -14): d.pau((-17, y), (5, y + 4), 3, 3, sem=y, tons=T)
    d.escorre(-54, -82, 30, 6, 28); d.braco(-28, 1, 'deitado', 2); d.corvo(-64, round(beira(-64)) - 1); return d

def covas():
    d = Desenho(180, 84, 22, 74, 9)
    for x, y, h, g, c in ((66, -9, 40, .05, 1), (12, 0, 48, -.06, 1), (118, -3, 42, .03, 0)):
        for i in range(-25, 26):                            # monte de terra: claro em cima, sem contorno de bola
            a = 9 * (1 - (i / 26) ** 2) ** .8 * (.8 + .4 * ruido(i / 6, 1, x)); b = 3 * (1 - (i / 26) ** 2)
            for j in range(round(-a), round(b) + 1): n = ruido((x + i) / 6, j / 2, 7); d.px(x + i, y + j, K if j == round(b) and n > .3 else '736452' if j < -a + 2 and n > .45 and i > -14 else '33231c' if j > 0 or n < .3 else '5b3c24' if n > .72 else '544233')
        t = (x + g * h, y - h); d.pau((x, y - 3), t, 5, 3, sem=x); m = (x + g * h * .7, y - h * .7); d.pau((m[0] - 14, m[1] + g * 14), (m[0] + 14, m[1] - g * 14), 4, 3, sem=x + 1)
        for e in range(-3, 4): d.px(m[0] + e, m[1] + e * .7, OSSO[1]); d.px(m[0] + e, m[1] - e * .7, OSSO[0])                      # corda em x
        if c: d.cranio(round(t[0]) - 4, round(t[1]) - 9, g > 0)
        for i in range(3): d.px(x - 5 + i * 5, y - 4, '33231c')
    d.braco(136, -4, 'cima', 2); return d

def suave(p, n=6):
    """liga os pontos numa Bezier continua: sem quina no meio do galho"""
    L = [p[0]]
    for i in range(len(p) - 1):
        a, b, c, e = p[max(0, i - 1)], p[i], p[i + 1], p[min(len(p) - 1, i + 2)]
        L += bez(b, (b[0] + (c[0] - a[0]) / 6, b[1] + (c[1] - a[1]) / 6), (c[0] - (e[0] - b[0]) / 6, c[1] - (e[1] - b[1]) / 6), c, n=n)[1:]
    return L

def seca():
    """arvore morta: tronco que torce, galho em quina, corvo e cranio pendurado"""
    d = Desenho(270, 250, 114, 242, 12); R = random.Random(23); pontas = []; ramos = []
    def ramo(x, y, a, c, g, n):
        p = [(x, y)]
        for i in range(4): a += R.uniform(-.32, .32); x += math.cos(a) * c / 4; y += math.sin(a) * c / 4; p.append((x, y))
        ramos.append((p, g))
        if n and g > 1:
            for l in (-1, 1): ramo(x, y, a + l * R.uniform(.3, .75), c * R.uniform(.6, .85), g * R.uniform(.5, .72), n - 1)
            if g > 4: e = p[2]; ramo(*e, a + R.choice((-1, 1)) * R.uniform(.7, 1.1), c * .6, g * .4, n - 2)
        else: pontas.append((x, y))
    ramo(0, -2, -1.62, 74, 17, 5); C = {}
    for q, (p, g) in enumerate(ramos):                      # tudo num corpo so: o galho nasce do tronco sem risco no meio
        q5 = suave(p); L = [(q5[i], q5[i + 1], g * (1 - i / len(q5) * .4), g * (1 - (i + 1) / len(q5) * .4)) for i in range(len(q5) - 1)]
        if q == 0: L = [(a, b, 14 - i * .7, 13.3 - i * .7) for l, e in ((-1, -31), (-.6, -16), (.6, 15), (1, 33), (0, 3)) for B in [bez(q5[7], (q5[3][0] + l * 3, -14), (e * .5, -3), (e, 1), n=17)] for i, (a, b) in enumerate(zip(B, B[1:]))] + L
        for a, b, g1, g2 in L:
            c = math.hypot(b[0] - a[0], b[1] - a[1]) or 1; ex, ey = (b[0] - a[0]) / c, (b[1] - a[1]) / c; M = g1 / 2 + 2
            for y in range(math.floor(min(a[1], b[1]) - M), math.ceil(max(a[1], b[1]) + M) + 1):
                for x in range(math.floor(min(a[0], b[0]) - M), math.ceil(max(a[0], b[0]) + M) + 1):
                    u = max(0, min(c, (x - a[0]) * ex + (y - a[1]) * ey)); dx, dy = x - a[0] - ex * u, y - a[1] - ey * u; m = max(.72, (g1 + (g2 - g1) * u / c) / 2); D = math.hypot(dx, dy) / m
                    if D <= 1 and y <= 1 and ((x, y) not in C or C[x, y][0] > D): C[x, y] = (D, (dx - dy * .55) / m, m)
    for (x, y), (D, l, m) in C.items():
        n = ruido(x / 3.5, y / 17, 9); borda = any((x + i, y + j) not in C for i, j in ((1, 0), (-1, 0), (0, 1)))
        d.px(x, y, MAD[1] if m < 1.6 and l > -.6 else K if (borda and l < .2 and n > .2) or l < -.7 and n < .7 else '33231c' if borda or l < -.4 else MAD[4] if l > .45 and n > .62 and m > 3 else MAD[3] if l > .1 and n > .35 else MAD[2] if n > .45 else MAD[1])
    alto = sorted(pontas, key=lambda p: p[1]); d.corvo(round(alto[0][0]), round(alto[0][1]) - 1); d.corvo(round(alto[5][0]), round(alto[5][1]) - 1, -1)
    q = max((p for p in pontas if -150 < p[1] < -70), key=lambda p: p[0]); q = (round(q[0]) - 5, round(q[1])); d.risco(q, (q[0], q[1] + 24), 1, OSSO[0]); d.cranio(q[0] - 4, q[1] + 25); return d

def pinheiro(w, h, tons, semente, nu=.1, cheio=1.):
    """tons: escuro (massa), folha, luz. Galho que desce e levanta a ponta, copa irregular com vao de ceu; a luz cai em cima do galho, mais na direita, e some por baixo"""
    d = Desenho(w + 24, h + 8, w // 2 + 12, h + 3, semente); R = d.R; esc, fol, luz = tons; mais = K2 if esc == '22242b' else esc; copa = h * (1 - nu); perto = esc == '22242b'
    for y in range(int(h) + 1):                             # tronco, com raiz que abre em pontas
        g = .6 + h * .026 * (y / h) ** 1.1; x0 = math.sin(y * .03 + semente) * 1.5
        for x in range(round(x0 - g), round(x0 + g) + 1): n = ruido(x / 2, y / 12, semente); d.px(x, y - h, '3b3332' if perto and (x - x0) / g > .25 and n > .5 and y > copa * .8 else mais if x < x0 - g * .3 or y < copa else esc)
    for l, e in ((-1, .056), (-1, .036), (1, .034), (1, .06)):
        B = bez((l * h * .012, -h * .07), (l * h * .02, -h * .015), (l * h * e, 0), n=10); [d.risco(B[i], B[i + 1], max(1, h * .02 * (1 - i / 10)), esc, max(1, h * .02 * (1 - (i + 1) / 10))) for i in range(10)]
    def galho(l, y, c, g):
        cai = R.uniform(.12, .32); sobe = R.uniform(.1, .6); s = R.randint(0, 9999); claro = R.random() < (.9 if l > 0 else .66)
        for x in range(round(c) + 1):
            u = x / max(1, c); m = y + cai * x - max(0, u - .55) ** 2 * sobe * c * 2.4; e = g * max(0, 1 - u) ** .8 * (.75 + .5 * ruido(x / 7, 1, s)) + .7
            cima = m - e * .4 - (ruido(x // 3, 2, s) > .72); baixo = m + e * .6 + max(0, ruido(x // 2 / 1.3, 3, s) - .45) * min(9, g * 1.5) * max(0, 1 - u) ** .6      # agulha pendurada em cacho
            X = l * x
            for yy in range(round(cima), round(baixo) + 1):
                v = (yy - cima) / max(1, baixo - cima); n = ruido(x / 7, yy / 2.6, s + 5); c_ = mais if v > .8 and u < .7 and n > .45 else esc
                if claro and u > .08:
                    if v < .52 - (n < .3) * .4: c_ = fol
                    if v < .5 and n > (.36 if l > 0 else .56): c_ = luz
                    if perto and v < .3 and n > (.58 if l > 0 else .74) and u > .3: c_ = '647571'
                d.px(X, yy, c_)
    y = h * .02; L = []
    while y < copa:
        t = y / copa; cone = w / 2 * (.015 + .985 * t ** .95)
        for l in (-1, 1):
            if R.random() < .95: L.append((l, y + R.uniform(-2, 2) * t, cone * R.choice((.48, .64, .76, .86, .95, 1.05)) * (1 if t < .93 else .72), .6 + h * .042 * t ** .75))
        y += (1.8 + h * .021 * t ** .6) * R.uniform(.7, 1.35) / cheio
    for l, y, c, g in L[::-1]: galho(l, y - h, max(1, c), g)
    for _ in range(int(h * .32)):                           # galho que vem para a frente: tufo curto que cobre o tronco
        y = R.uniform(h * .12, copa * .97); m = w / 2 * (y / copa) * .42; x = R.uniform(-m, m); b = R.randint(3, 4 + int(9 * y / copa)); s = R.randint(0, 999); cl = R.random() < .55
        for i in range(-b, b + 1):
            a = 1 - abs(i) / (b + .5); t0 = y - h + abs(i) * .3
            for j in range(round(1 + 3 * a * (.5 + ruido(i / 2, 0, s)))): d.px(x + i, t0 + j, luz if cl and perto and j < 1 and x > -m * .3 and a > .3 else fol if cl and j < 1 + (ruido(i / 2, 5, s) > .5) else esc)
    return d

# ---------- o preto
def economiza(d):
    """Preto so onde a luz nao chega: contorno do lado esquerdo e de baixo, e vao fundo. Fresta e contorno do lado da luz usam o tom escuro do proprio material (medido na referencia: 1 a 17% de preto)"""
    p = dict(d.t.p)
    for (x, y), c in p.items():
        if c != K: continue
        viz = [p.get((x + i, y + j)) for i in (-2, -1, 0, 1, 2) for j in (-2, -1, 0, 1, 2)]; mat = [v for v in viz if v in ESCURO]
        if not mat: continue
        baixo, esq = (x, y + 1) not in p, (x - 1, y) not in p; fundo = any(p.get((x + i, y + j)) == K2 for i, j in ((1, 0), (0, 1)))
        if baixo or esq or fundo: continue
        d.t.p[x, y] = ESCURO[max(sorted(set(mat)), key=mat.count)]
    return d
