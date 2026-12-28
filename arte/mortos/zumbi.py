"""Zumbi da referencia: alto e curvado, cabelo ralo, tronco podre com pele e sangue, bracos pendurados, calca vinho.
A textura fica presa na peca (coordenada local), por isso nao pisca quando o corpo se mexe."""
import math
from andar import joelho, osso
from gente import K, membro
ANDA, ATAQUE, FERIDO = 32, 14, 7                            # quadros de cada movimento
PASSO, LX, LY = 15, 130, 104                                # ciclo inteiro anda 30; quadril fica em x=60, chao na linha 100
CHAO = 100
TRONCO = (K, '33231c', '5b3c24', '8c6b4a'); PELE = ('322324', '4a1a1c', '7b3c3c', 'a47254')
CALCA = (K, '17141f', '322324', '4a1a1c'); BOTA = (K, '322324', '33231c')
CARA = {'K': K, 'H': '544233', 'h': '534343', 'j': '847c73', 's': '4a1a1c', 'm': '7b3c3c', 'l': 'ab7d79', 'b': 'd4a3a9', 'd': '4a1a1c'}
CABECA = '''
....KHHHHK....
..KHHhjjhHHK..
.KHhhjjjhhhHK.
.KHhjjhhhhllK.
KHhjhhhHhmlbK.
KHhhHhhHsKKsK.
KHhHhjHsmKdmbK
KHhHhHHsmlslbK
.KhHjhHHmsdsmK
KHhHhHsHmdKKK.
.KHhHhHHsddbK.
KHhHhHKHHsmmK.
.KHhHK.KKKKK..
KHhHK.........
.KhHK.........
..KHK.........
...K..........'''
ruido = lambda a, b, s: ((a * 73856093 ^ b * 19349663 ^ s * 83492791) & 0xffff) % 997 / 997
dirg = lambda a: (math.sin(math.radians(a)), math.cos(math.radians(a)))      # 0 = para baixo, positivo = para a frente

def tira(t, a, b, perfil, cor, lado=1, borda=.55, s=1):
    """pinta de a ate b; perfil(u) = largura atras e na frente; cor(u, k, w) com u de 0 a 1 e k de 0 (costas) a 1 (frente)"""
    dx, dy = b[0] - a[0], b[1] - a[1]; n = math.hypot(dx, dy) or 1; ex, ey = dx / n, dy / n; px, py = -ey * lado, ex * lado; M = 14
    for y in range(int(min(a[1], b[1])) - M, int(max(a[1], b[1])) + M):
        for x in range(int(min(a[0], b[0])) - M, int(max(a[0], b[0])) + M):
            u = ((x - a[0]) * ex + (y - a[1]) * ey) / n; v = (x - a[0]) * px + (y - a[1]) * py
            if not -.03 <= u <= 1.03: continue
            e, d = perfil(max(0, min(1, u)))
            if not -e <= v <= d: continue
            k = (v + e) / (e + d); w = (int((u * n + int(v + 20) * 3 % 5) / 4), int(v + 20))
            if (v - .95 < -e or v + .95 > d) and ruido(int(u * n / 3), v > 0, s) < borda: t.px(x, y, K)
            else: t.px(x, y, cor(u, k, w))

def carimbo(t, m, cx, cy, ang, C, ox, oy):
    """cola um mapa girado, ponto a ponto, sem borrar; (ox, oy) do mapa cai em (cx, cy)"""
    L = m.strip('\n').split('\n'); c, s = math.cos(math.radians(ang)), math.sin(math.radians(ang)); r = 24
    for y in range(-r, r):
        for x in range(-r, r):
            i, j = round(x * c + y * s + ox), round(-x * s + y * c + oy)
            if 0 <= j < len(L) and 0 <= i < len(L[j]) and L[j][i] != '.': t.px(round(cx) + x, round(cy) + y, C[L[j][i]])

def roupa(T, s, sujo=.16, rasga=0):
    def cor(u, k, w):
        q = ruido(*w, s); i = 0 if k < .16 else 1 if k < .4 else 2 if k < .78 else 1
        if q < sujo: return '4a1a1c' if q < sujo * .6 else '7b3c3c' if k > .3 else '322324'
        if q > 1 - rasga: return 'ab7d79' if q > 1 - rasga * .3 else 'a47254'
        return T[max(0, min(len(T) - 1, i + (q > .74) - (q < sujo + .16)))]
    return cor

def dupla(A, B, onde):
    """A ate a distancia onde, B depois, com barra rasgada; sem risco na junta"""
    def cor(d, k, s):
        w = (int((d + int(k * 7) * 3 % 5) / 4), int(k * 7)); return (A if d < onde + (int(k * 7) * 5 % 4) - 2 else B)(0, k, w)
    return cor

def desenha(Tela, p):
    """p: quadril, tronco (graus para a frente), cabeca, braco perto/longe (ombro, cotovelo), pe perto/longe (x, y, giro)"""
    t = Tela(LX, LY); q = p['q']; l = p['tronco']; e = lambda T: (T[0], T[0], T[1], T[1])
    cima = lambda a, n, o: (o[0] + n * math.sin(math.radians(a)), o[1] - n * math.cos(math.radians(a)))
    R = p.get('reto', 0); f = lambda v: v + (1 - v) * R
    meio = cima(l * f(.55), 15, q); ombro = cima(l * f(1.25), 15, meio); nuca = cima(l * f(1.5), 5, ombro)
    def perna(f, C, s, tras):
        P = f[:2]; j = joelho(q, P, 21, 21); a = math.radians(f[2]); g = lambda u, v: (P[0] + u * math.cos(a) - v * math.sin(a), P[1] + u * math.sin(a) + v * math.cos(a))
        tira(t, g(-3, 1), g(7, 1), lambda u: (2.4 - u, 1.7), lambda u, k, w: BOTA[0 if tras or k > .8 else 1 + (k < .35)], 1, .8, s)
        membro(t, [(q[0], q[1] - 1), j, P], [8.4, 6.6, 5.2], dupla(roupa(C, s + 1, .1), roupa(C, s, .1), 21), s, -1, .4); return j, P
    def braco(b, o, C, S, s):
        d = dirg(b[0]); c = (o[0] + 13 * d[0], o[1] + 13 * d[1]); d = dirg(b[1]); m = (c[0] + 13 * d[0], c[1] + 13 * d[1])
        membro(t, [o, c, m], [5.9, 5, 3.3], dupla(roupa(C, s + 2, .14, .1), roupa(S, s, .26), 13), s, -1, .5)
        for i, g in enumerate((-16, 6, 28)):               # tres dedos tortos
            D = dirg(b[1] + g)
            for r in range(1, 6 - (i == 0)): t.px(round(m[0] + r * D[0]), round(m[1] + r * D[1]), S[2] if r < 4 else S[1])
        return c, m
    bl = braco(p['bl'], (ombro[0] + 2, ombro[1] + 3), e(TRONCO), ('4a1a1c', '4a1a1c', '7b3c3c', '8c6b4a'), 5)
    pl = perna(p['pl'], e(CALCA), 11, True); pp = perna(p['pp'], CALCA, 21, False)
    tira(t, (q[0] - .5, q[1] + 2), meio, lambda u: (5.5 - u * .3, 4.6 - u * .6), roupa(TRONCO, 31, .21, .06), 1, .55, 31)
    tira(t, meio, ombro, lambda u: (5.4 + 1.6 * math.sin(u * 2.6), 4.2 + .8 * u), roupa(TRONCO, 32, .2, .09), 1, .55, 32)
    tira(t, ombro, nuca, lambda u: (4.6 - 2 * u, 3.2 - u), roupa(PELE, 33, .3), 1, .5, 33)
    cab = cima(p['cabeca'] if R else l * 1.3 + p['cabeca'], 6, nuca)
    carimbo(t, CABECA, cab[0], cab[1], p['cabeca'], CARA, 7, 7)
    bp = braco(p['bp'], (ombro[0] - 1, ombro[1] + 3), TRONCO, PELE, 6)
    t.ossos = [round(v - (60, 100)[n % 2], 1) for n, v in enumerate(v for P in (ombro, q, nuca, *bl, *pl, *pp, *bp) for v in P)] + [p['cabeca']]
    return t, [round(v) for v in (*cab, *ombro, *q)]

def entre(P, n):
    """n quadros passando liso pelas poses P"""
    def m(a, b, u): return tuple(m(x, y, u) for x, y in zip(a, b)) if isinstance(a, tuple) else a + (b - a) * u
    o = []
    for i in range(n): k = i / (n - 1) * (len(P) - 1); j = min(len(P) - 2, int(k)); u = k - j; u = u * u * (3 - 2 * u); o.append({c: m(P[j][c], P[j + 1][c], u) for c in P[j]})
    return o

def quadros():
    """andando de lado (ANDA), ataque (ATAQUE), ferido (FERIDO)"""
    Q = []
    for i in range(ANDA):                                   # a perna de perto arrasta, a outra pisa
        f = i / ANDA; s = math.sin(2 * math.pi * f)
        def pe(g, arrasta):
            g %= 1
            if g < .5: return 62 + PASSO * (.5 - g / .5), CHAO - 3, 0
            k = (g - .5) / .5; return 62 + PASSO * (k - .5), CHAO - 3 - (0 if arrasta else 4 * math.sin(math.pi * k)), 16 * (1 - k) if arrasta else -8 * k
        Q.append(dict(q=(60, 58 + .9 * math.cos(4 * math.pi * f)), tronco=25 + 4 * s, cabeca=16 - 6 * math.sin(2 * math.pi * f - .9), bp=(14 + 9 * s, 26 + 14 * s), bl=(34 - 7 * s, 62 - 9 * s), pp=pe(f, True), pl=pe(f + .5, False)))
    P, L = (57, CHAO - 3, 0), (69, CHAO - 3, 0); para = dict(q=(60, 58.5), tronco=25, cabeca=12, bp=(14, 26), bl=(34, 62), pp=P, pl=L)
    Q += entre([para] + [dict(q=(60, 58.5), tronco=tr, cabeca=cb, bp=a, bl=b, pp=P, pl=L) for tr, cb, a, b in ((14, -4, (60, 118), (74, 128)), (22, 4, (84, 104), (92, 112)), (33, 8, (72, 80), (82, 88)), (28, 14, (40, 60), (52, 74)))] + [para], ATAQUE)
    return Q + entre([dict(q=(59, 58.5), tronco=2, cabeca=-22, bp=(-24, 14), bl=(40, 84), pp=P, pl=L), dict(q=(59, 59), tronco=11, cabeca=-6, bp=(-8, 14), bl=(34, 66), pp=P, pl=L), para], FERIDO)

CARA_F = '''
...KHHHHK....
..KHhjjhHHK..
.KHhjjhhhhHK.
.KHhllhhhbHK.
KHhmlblHlbmHK
KHhKKslsKKmHK
KHhKdmlmdKsHK
KHhsmlblmsHhK
KhHHmsdsmlHhK
KhHKmddddmHhK
KHhKsdKKdsKHK
KhHKKsddsKHhK
.KHK.KKKK.KHK
.KhK......KhK
..K.......KK.'''

NUCA_F = '''
...KHHHHK....
..KHhjjhHHK..
.KHhjjhhhhHK.
.KHhjhhhhhHK.
KHhjhhHhhhhHK
KHhjhHhhHhhHK
KHhhhHhhHjhHK
KHhHhHhhHjhhK
KhHHhHjhHhHhK
KHhHhhjhHhHhK
KHhKhhjhhKhHK
KhHKHhhHhKHhK
.KHK.KHhK.KHK
.KhK..KK..KhK
..K.......KK.'''

def frente(Tela, i, vai=False):
    """vindo para a camera, 8 quadros: o pe que avanca desce na tela, o que fica sobe; ombros caem de lado a cada passo"""
    t = Tela(LX, LY); f = (-i if vai else i) / ANDA; s = math.sin(2 * math.pi * f); q = (60 + 1.6 * s, 58 + .8 * math.cos(4 * math.pi * f))
    e = lambda T: (T[0], T[0], T[1], T[1])
    def perna(l, g, C, sd):
        g %= 1
        y = CHAO - 1 - 5 * (g / .5) if g < .5 else CHAO - 6 + 5 * ((g - .5) / .5); ar = 0 if g < .5 else 4 * math.sin(math.pi * (g - .5) / .5)
        P = (60 + l * 5.5, y - 2 - ar); j = (60 + l * 5.8 + .8 * s, (q[1] + P[1]) / 2 - 1 - ar * .6)
        tira(t, (P[0], P[1] - 1), (P[0] + l * 1.5, P[1] + 3), lambda u: (2.6 + u * .6, 2.6 + u * .6), lambda u, k, w: BOTA[1 + (k > .5 and u < .6)], -1, .8, sd)
        membro(t, [(q[0] + l * 3.2, q[1] - 1), j, P], [7.8, 6.4, 5.4], dupla(roupa(C, sd + 1, .1), roupa(C, sd, .1), 20), sd, -1, .4)
    perna(-1, f + .5, e(CALCA) if .25 < f < .75 else CALCA, 11); perna(1, f, CALCA, 21)
    omb = (60 + 3.4 * s, 31 + .8 * math.cos(4 * math.pi * f))
    def braco(l, a, b, s2):
        o = (omb[0] + l * 8, omb[1] + 3 + l * 1.6 * s); c = (o[0] + l * 13 * math.sin(math.radians(a)), o[1] + 12 * math.cos(math.radians(a))); m = (c[0] + l * 12 * math.sin(math.radians(b)), c[1] + 11 * math.cos(math.radians(b)))
        membro(t, [o, c, m], [5.9, 5.1, 3.6], dupla(roupa(TRONCO, s2 + 2, .16, .1), roupa(PELE, s2, .26), 12), s2, -1, .5)
        for n, g in enumerate((-22, 2, 26)):
            for r in range(1, 5): t.px(round(m[0] + l * r * math.sin(math.radians(b + g))), round(m[1] + r * math.cos(math.radians(b + g))), PELE[2] if r < 4 else PELE[1])
    braco(-1, 16 + 6 * s, -4 + 8 * s, 6)
    tira(t, (q[0], q[1] + 2), (omb[0], omb[1] - 1), lambda u: (5.6 + 3.6 * u ** .8 - 2.5 * max(0, u - .85) / .15, 5.6 + 3.6 * u ** .8 - 2.5 * max(0, u - .85) / .15), roupa(TRONCO, 31, .24, .12), 1, .55, 31)
    braco(1, 20 - 6 * s, 30 - 14 * s, 5)
    cab = (omb[0] + 2.4 * math.sin(2 * math.pi * f - .8), omb[1] - 5)
    carimbo(t, NUCA_F if vai else CARA_F, cab[0], cab[1], 11 * math.sin(2 * math.pi * f - .8) + 6, CARA, 6, 7)
    return t, [round(v) for v in (*cab, *omb, *q)]

def rasteja():
    """8 quadros de arrasto e 1 morto; um braco puxa enquanto o outro alcanca. O ciclo anda 24"""
    Q = []
    for i in range(ANDA):
        s = math.sin(2 * math.pi * i / ANDA)
        Q.append(dict(reto=1, q=(56, 95 - .6 * s), tronco=70 + 3 * s, cabeca=26 + 7 * s, bp=(66 + 34 * s, 78 + 24 * s), bl=(66 - 34 * s, 78 - 24 * s), pp=(18 + 3 * s, CHAO - 4, 80), pl=(20 - 3 * s, CHAO - 4, 80)))
    return Q + [dict(reto=1, q=(56, 96), tronco=86, cabeca=84, bp=(100, 88), bl=(60, 84), pp=(18, CHAO - 4, 80), pl=(20, CHAO - 4, 80))]


def pecas(Tela):
    """o zumbi desmontado para a fisica: cada peca pendurada para baixo, presa em (22, 22). Ordem de tras para a frente"""
    e = lambda T: (T[0], T[0], T[1], T[1]); O = (22, 22); Q = []
    def nova(): Q.append(Tela(44, 64)); return Q[-1]
    def limb(n, a, b, cor, s, solta=2): t = nova(); membro(t, [O, (22, 22 + n)], [a, b], dupla(cor, cor, 99), s, -1, .4, solta); return t
    def braco(C, S, s):
        limb(13, 5.9, 5, roupa(C, s + 2, .14, .1), s); t = limb(13, 5, 3.3, roupa(S, s, .26), s)
        for i, g in enumerate((-16, 6, 28)):
            for r in range(1, 6 - (i == 0)): t.px(round(22 + r * dirg(g)[0]), round(35 + r * dirg(g)[1]), S[2] if r < 4 else S[1])
    def perna(C, s, tras):
        limb(21, 8.4, 6.6, roupa(C, s + 1, .1), s, 6); t = nova()
        tira(t, (19, 44), (29, 44), lambda u: (2.4 - u, 1.7), lambda u, k, w: BOTA[0 if tras or k > .8 else 1 + (k < .35)], 1, .8, s); membro(t, [O, (22, 43)], [6.6, 5.2], dupla(roupa(C, s, .1), roupa(C, s, .1), 99), s, -1, .4, 2)
    braco(e(TRONCO), ('4a1a1c', '4a1a1c', '7b3c3c', '8c6b4a'), 5); perna(e(CALCA), 11, True); perna(CALCA, 21, False)
    t = nova(); tira(t, (22, 53), (22, 37), lambda u: (5.5 - u * .3, 4.6 - u * .6), roupa(TRONCO, 31, .21, .06), 1, .55, 31); tira(t, (22, 38), (22, 22), lambda u: (5.4 + 1.6 * math.sin(u * 2.6), 4.2 + .8 * u), roupa(TRONCO, 32, .2, .09), 1, .55, 32); tira(t, (22, 23), (22, 17), lambda u: (4.6 - 2 * u, 3.2 - u), roupa(PELE, 33, .3), 1, .5, 33)
    t = nova(); carimbo(t, CABECA, 22, 16, 0, CARA, 7, 7)
    braco(TRONCO, PELE, 6); return Q
