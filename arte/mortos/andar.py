"""Os dois de lado, andando: mesmas medidas e cores de gente.py. A perna e resolvida pelo pe: quem pisa nao escorrega."""
import math, random
from gente import UMERO as UM, ANTEBRACO as AN, JAQUETA, couro, veste, poe_cabeca, calca, sobe as subida, membro, pano, parte, mapa, PC, PELE, K, MAO_D
PASSO = 26                                                  # pontos por passo; o ciclo inteiro anda 52
QUADROS = 32

H_LADO = '''
....hhKh.....
..hhcchhhhh..
.hhcchhcchhh.
HhchhHhhcchhh
HhchHHhHhhlbH
HchhHhHmhllbK
HhhHhHssKKKK.
HhhHmmsmddlK.
.HhHlsmmmllbK
.HHHmsmmmlbbK
..KHHHsmsmsK.
..hKHHHHHHHK.
...KsHHHHdmK.
...KsHHHhHHK.
...KsmKHHHK..
...KsmmKKK...'''
M_LADO = '''
...KKKKKK...
..KhhjjjhKK.
.KhhjjhhhhhK
.KhhhhhhhlbK
KhhhhhhhllbK
KhhHhhhmlKKK
KhhHhhHmldlK
KhhHhhHmllbbK
KhhHhhHmmlbbK
KhhHhhHsmmlK
KhhHhhHsmddK
KhhHhhHssmlK
KhhHhhHKKKK.
KhhHhhHsmK..
KhhHhhHsmK..
KhhHhhHKK...
.KhHhhHK....
.KhHhhK.....
..KhHhK.....
..KKhK......
....K.......'''

def longe(d, k, s, luz, dentro, fim):
    """manga do braco de tras: o mesmo couro, um pouco mais escuro, para nao parecer peca solta"""
    c = couro(d, k, s, luz, dentro, fim); return {'8c6b4a': '5b3c24', '5b3c24': '33231c'}.get(c, c) if luz < .35 else c
longe.luz = True

def osso(a, b, la, lb):
    """membro: do ponto a ao b, com largura la no comeco e lb no fim"""
    dx, dy = b[0] - a[0], b[1] - a[1]; n = math.hypot(dx, dy) or 1; px, py = -dy / n, dx / n
    return [(a[0] + px * la / 2, a[1] + py * la / 2), (a[0] - px * la / 2, a[1] - py * la / 2), (b[0] - px * lb / 2, b[1] - py * lb / 2), (b[0] + px * lb / 2, b[1] + py * lb / 2)]

def joelho(q, p, c, d):
    """posicao do joelho para o pe chegar em p; dobra para a frente"""
    x, y = p[0] - q[0], p[1] - q[1]; D = min(math.hypot(x, y), c + d - .05)
    a = math.acos(max(-1, min(1, (c * c + D * D - d * d) / (2 * c * D)))); g = math.atan2(y, x) - a
    return q[0] + c * math.cos(g), q[1] + c * math.sin(g)

# pistola ja na mao: ferrolho em cima, armacao, guarda-mato, dedo ao longo do gatilho, mao fechada no cabo e o pe do cabo aparecendo embaixo
PUNHO = '''
.KKKKKKKKKKK
KcccccccccaK
KgKgKggggggK
.mlppppppKK.
.smlllKpK...
.KsmlmKK....
.KsmmsK.....
KsmmsK......
KpppK.......
KKKK........'''
# com a outra mao apoiando por baixo e pela frente
PUNHO_2 = PUNHO.replace('.KsmlmKK....', '.KsmlmsmK...').replace('.KsmmsK.....', '.KsmmssK....').replace('KsmmsK......', 'KsmmssK.....')
CP = dict(PC, a='a3a395', c='847c73', g='636463', p='3b3332', K='17141f')

# giro dos bracos em cada vista, no molde 64x92 (centro 30): ombro de tras, ombro da frente, alcance ate o punho
GIRO = {'lado': ((33, 20), (29, 21), 26.5), 'costas': ((23, 20), (38, 19), 17), 'frente': ((38, 20), (22, 20), 17)}
EIXO = {'lado': (31, 22), 'costas': (37, 18), 'frente': (30, 22)}
FORA = 6.0                                                  # distancia da linha do cano ate a linha que passa pelo eixo

QUADRIL = {'lado': (30, 41), 'costas': (30, 42), 'frente': (30, 42)}
def coluna(inc, h):
    """o corpo curva como coluna: a barra fica no quadril e o giro cresce ate o peito. Devolve as contas de ida e de volta"""
    S = [(h[0], h[1], 0)]
    for n in range(1, 61): x, y, _ = S[-1]; a = math.radians(inc) * min(1, n / 15); S.append((x + math.sin(a), y - math.cos(a), a))
    def vai(x, y):
        n = h[1] - y
        if n <= 0: return x, y
        i = min(59, int(n)); q = n - i; a = S[i][2] + (S[i + 1][2] - S[i][2]) * q; u = x - h[0]
        return S[i][0] + (S[i + 1][0] - S[i][0]) * q + u * math.cos(a), S[i][1] + (S[i + 1][1] - S[i][1]) * q + u * math.sin(a)
    def volta(X, Y):
        x, y = X, Y
        for _ in range(12): a, b = vai(x, y); x += X - a; y += Y - b
        return x, y
    return vai, volta

def tronco(Tela, graus, vista, inclina=None):
    """tronco comandado pela mira, no molde 64x92, e a cabeca (sempre a mesma) no lugar novo do pescoco. Devolve pontos, conta da coluna e cabeca"""
    import gente
    if vista == 'lado':
        inc = max(-22, min(22, -graus * .3)) if inclina is None else inclina; p = passo(Tela, 'homem', None, 'pistola', False, 'tronco', inc).p; pescoco, cab = (31, 13), (25, -1)
    else:
        guarda, gente.SEPARA = gente.SEPARA, True; q = gente.topo(Tela, vista, True); gente.SEPARA = guarda
        p = {(x + 1, y - 10): c for (x, y), c in q.p.items()}; inc = 9 * math.cos(math.radians(graus)); pescoco, cab = (30, 13), (24, 0)
    vai, volta = coluna(inc, QUADRIL[vista]); o = {}
    for x in range(2, 62):
        for y in range(-4, 47):
            q = volta(x, y); c = p.get((round(q[0]), round(q[1])))
            if c: o[x, y] = c
    q = vai(*pescoco); return o, vai, (vista, cab[0] + round(q[0]) - pescoco[0], cab[1] + round(q[1]) - pescoco[1], 'frente' if graus < -24 else 'tras' if graus > 24 else '', 1 if graus > 24 else -1 if graus < -24 else 0)

def mira(Tela, graus, vista='lado'):
    """bracos e pistola num angulo qualquer (positivo = para cima). Tudo gira junto em volta do eixo: cano, bracos e laser sao paralelos.
    Tela 96x140, deslocada (10, 30) do corpo. Devolve o desenho e a boca do cano"""
    from zumbi import carimbo
    t, a = Tela(96, 140), math.radians(-graus); X, Y = 10, 30
    corpo, com, cab = tronco(Tela, graus, vista)
    tras, perto, alcance = GIRO[vista]; tras, perto = com(*tras), com(*perto); ex, ey = com(*EIXO[vista])                # ombros vao com o tronco
    def poe_corpo():
        for (x, y), c in corpo.items(): t.px(x + X, y + Y + 1, c)
        poe_cabeca(t, cab[0], cab[1] + X, cab[2] + Y + 1, *cab[3:])
    JAQ = (K, '33231c', '5b3c24', '8c6b4a'); R = lambda s: random.Random(s)
    g = lambda u, v, o: (o[0] + u * math.cos(a) - v * math.sin(a), o[1] + u * math.sin(a) + v * math.cos(a))
    punho = g(alcance, -2.5, (X + ex, Y + ey))
    def braco(o, T, s, desce):
        alvo = g(-2.2, .3, punho); x, y = alvo[0] - o[0], alvo[1] - o[1]; D = max(2, min(math.hypot(x, y), UM + AN - .4)); q = math.atan2(y, x)
        c = math.acos(max(-1, min(1, (UM ** 2 + D * D - AN ** 2) / (2 * UM * D)))) * desce; e = (o[0] + UM * math.cos(q + c), o[1] + UM * math.sin(q + c))
        membro(t, [o, e, alvo], [7.4, 6.5, 5.4], couro if T is JAQ else longe, s, -1 if vista != 'costas' else 1)
    if vista == 'frente': poe_corpo()
    braco((X + tras[0], Y + tras[1]), (K, K, '33231c', '33231c') if vista != 'frente' else JAQ, 18, .5 if vista == 'lado' else -1 if vista == 'frente' else 1)
    if vista == 'lado': poe_corpo()
    braco((X + perto[0], Y + perto[1]), JAQ, 28, 1)
    carimbo(t, PUNHO_2, *punho, -graus, CP, 3, 5)
    if vista == 'costas': poe_corpo()
    b = g(9, -3.5, punho); return t, (round(b[0] - X - 30, 1), round(b[1] - Y - 88, 1)), (round(ex - 30, 2), round(ey - 88, 2))

def passo(Tela, quem, i, arma='', bracos=True, so='', inc=0):
    """i de 0 a 15 = andando; i None = parado de lado"""
    from zumbi import carimbo
    para = i is None
    t, f = Tela(64, 92), (i or 0) / QUADROS; M = quem == 'mulher'
    JAQ = (K, '4a1a1c', '7b3c3c', '934a4c') if M else JAQUETA
    CAL = ('17141f', '22242b', '333a3c', '425359') if M else ('3b3332', '636463', '847c73', '9b8b83')
    BOTA = (K, '33231c', '544233'); esc = lambda T: (T[0], T[0], T[1], T[1])
    R = lambda s: random.Random(s)
    sobe = 0 if so == 'tronco' else 2 if para else subida(f)      # corpo mais alto quando uma perna passa pela outra
    cy = 43 - sobe; q0 = (30, cy)
    def perna(g, C, tras):
        g %= 1; ar = (g - .5) / .5
        if g < .5: k = g / .5; x, y = PASSO / 2 - PASSO * k, 84; ang = -14 * max(0, 1 - k * 5) + 30 * max(0, (k - .72) / .28); y -= 3.2 * max(0, (k - .72) / .28)
        else: k = (g - .5) / .5; x = -PASSO / 2 + PASSO * (k * k * (3 - 2 * k)); y = 84 - 3.2 * (1 - k) - 3.6 * math.sin(math.pi * k) ; ang = 30 * (1 - k) ** 1.5 - 14 * k ** 3
        if para: x, y, ang = 5 if tras else -3, 84, 0
        p = (30 + x, y); j = joelho(q0, p, 20.4, 22.8)
        a = math.radians(ang); g = lambda u, v: (p[0] + u * math.cos(a) - v * math.sin(a), p[1] + u * math.sin(a) + v * math.cos(a))
        parte(t, [g(-3.2, -3), g(3.2, -3), g(4, 0), g(8, 1.4), g(8, 3), g(-3.6, 3)], esc(BOTA) if tras else BOTA, '0121', R(3), 0)
        if M: membro(t, [(q0[0], cy - 1), j, p], [8.8, 7.2, 5.2], pano(C, '012332', .05), 5, -1); return
        atraso = 0 if para or ar <= 0 else 1.7 * math.sin(math.pi * ar)            # no ar, a barra larga da calca fica para tras da canela
        meio = (j[0] + (p[0] - j[0]) * .6 - atraso, j[1] + (p[1] - j[1]) * .6 + atraso * .3)
        membro(t, [(q0[0], cy - 1), j, meio, p], [11.6, 8.8, 7.8 + atraso * .4, 7], calca(tras), 5, -1, solta=11)
    def braco(s, C, tras):
        if not bracos: return
        if arma and not tras: s *= .45
        a = math.radians((17 if tras else 21) * s + 4); o = (29 + (3 if tras else 0), 20 - sobe)
        c = (o[0] + UM * math.sin(a), o[1] + UM * math.cos(a)); b = a + math.radians(14 + 12 * max(0, s)); m = (c[0] + AN * math.sin(b), c[1] + AN * math.cos(b))
        mx, my = round(m[0] + .9 * math.sin(b)) - 1, round(m[1] + .4 * math.cos(b))
        if arma and not tras: carimbo(t, PUNHO, m[0] + 1.6 * math.sin(b), m[1] + 1.6 * math.cos(b), 90 - math.degrees(b), CP, 3, 5)
        else:
         for y, l in enumerate(('KmlK', 'KmlK', 'KmlK', 'KsmK', '.smK', '..K.')):
            for x, z in enumerate(l):
                if z != '.': t.px(mx + x - 1, my + y, dict(PC, l='7b3c3c')[z] if tras else PC[z])
        membro(t, [o, c, m], [7.2, 6.4, 5.4], pano(C, '01210', .05) if M else longe if tras else couro, 8, -1)
    s = -.25 if para else math.cos(2 * math.pi * f)                           # braco vai ao contrario da perna do mesmo lado
    braco(s, esc(JAQ), True)
    if so != 'tronco':
        perna(f + .5, esc(CAL), True)
        if not M:                                           # quadril: gluteo atras, coxa cheia; a calca sai da jaqueta na largura do corpo
            parte(t, [(24, cy - 4), (36, cy - 4), (36.6, cy + 1), (35.4, cy + 5), (31, cy + 7), (25.4, cy + 6), (24.2, cy + 3)], CAL, '0122221', R(6), .03, 'cb')
        perna(f, CAL, False)
    if so != 'tronco' and not M:                            # a jaqueta faz sombra na calca
        for x in range(20, 40):
            for y in (44, 45):
                c = t.p.get((x, y - sobe))
                if c in CAL: t.px(x, y - sobe, CAL[max(0, CAL.index(c) - (2 if y == 44 else 1))])
    if so == 'pernas': return t
    u = sobe
    if M: T = [(26, 15), (33, 15), (36, 20), (37, 26), (35, 32), (35, 37), (36, 45), (24, 45), (23, 40), (25, 33), (24, 26), (24, 19)]
    else: T = [(26, 14), (32, 14), (36, 18), (38, 24), (38, 30), (37, 37), (37, 43), (24, 43), (24.2, 36), (23.8, 29), (23.6, 22), (25, 17)]
    if M: parte(t, [(x, y - u) for x, y in T], JAQ, '01122132', R(12), .05)
    else:                                                   # pano: a aba da frente balanca atrasada do passo; o vinco segue o braco e o lado que a cintura aperta
        b = 0 if para else round(1.1 * math.sin(4 * math.pi * f - 1)); T = [(x + (b if (x, y) == (37, 43) else 0), y) for x, y in T]; e = 0 if para else s
        D = [(25, 23 + e, 34, 30 + e, 2.6, 1), (24, 33, 32, 38, 2.4, .8)]; ap = min(1, abs(inc) / 14)
        if inc > 2: D += [(37, 31, 28, 34, 2.2, 1.5 * ap), (37, 36, 29, 37, 2, 1.4 * ap)]
        if inc < -2: D += [(23, 32, 31, 34, 2.2, 1.5 * ap), (23, 37, 30, 37, 2, 1.4 * ap)]
        q = Tela(64, 92); veste(q, T, D, None, .34 if so == 'tronco' else 0)
        for (x, y), c in q.p.items(): t.px(x, y - u, c)
    if not M:
        for x, y, c in ((27, 14, 3), (28, 15, 3), (29, 16, 3), (30, 17, 3), (31, 17, 4), (32, 16, 4), (33, 15, 4), (27, 15, 0), (28, 16, 0), (29, 17, 0), (30, 18, 0), (31, 18, 0)): t.px(x, y - u, JAQ[c])     # gola
    for y in range(18, 43):                                 # camiseta aparece na beira da jaqueta aberta
        l = [x for x, Y in t.p if Y == y - u and 30 < x < 40 and t.p[x, Y] in JAQ]
        if l and y < 40 and (not M or y < 30 or y % 7): x = max(l); t.px(x - 1, y - u, 'a47254' if y < 25 else '736452' if y < 33 else '33231c'); t.px(x - 2, y - u, '33231c' if y < 28 else K)
    for x in range(28, 33):
        for y in range(13, 17): t.px(x, y - u, PELE['s'] if x < 30 else PELE['m'])
    braco(-s, JAQ, False)
    if M: mapa(t, M_LADO, 24, 1 - u, dict(PC, H='33231c', h='5b3c24', j='8c6b4a'))
    fora = lambda x, y: (x, y) not in t.p                   # contorno falha sempre no mesmo lugar, para nao piscar
    for (x, y), c in list(t.p.items()):
        l = 1 if fora(x + 1, y) else -1 if fora(x - 1, y) else 0
        if l and c == K and 20 < y < 82 and (y // 4 * 7 + l * 3) % 5 < 2:
            v = t.p.get((x - l, y), K)
            if v not in (K, '17141f', '22242b'): t.p[x, y] = v
    if not M and so != 'tronco': poe_cabeca(t, 'lado', 25, -1 - u, 'alto' if not para and math.sin(4 * math.pi * f - 1.2) > .5 else '')
    return t


def pecas(Tela):
    """o homem desmontado para a fisica: cada peca pendurada para baixo, presa em (22, 22). Ordem de tras para a frente; a ultima e a pistola solta"""
    from gente import cabeca, carimbo_mao
    from zumbi import carimbo
    O, Q = (22, 22), []; BOTA = (K, '33231c', '544233')
    def nova(): Q.append(Tela(44, 64)); return Q[-1]
    def dois(n1, n2, L, cor, fim):
        meio = lambda c: (lambda d, k, s, luz, dentro, f: c(d + n1, k, s, luz, dentro, n1 + n2))
        inicio = lambda c: (lambda d, k, s, luz, dentro, f: c(d, k, s, luz, dentro, n1 + n2))
        a, b = inicio(cor), meio(cor); a.luz = b.luz = True
        t = nova(); membro(t, [O, (22, 22 + n1)], L[:2], a, 8, -1, .35, 4); t = nova(); fim(t); membro(t, [O, (22, 22 + n2)], L[1:], b, 8, -1, .35, 2)
    mao = lambda t: carimbo_mao(t, 21, 34)
    def bota(t): parte(t, [(18.8, 42), (25.2, 42), (26, 44.5), (30, 46), (30, 47.4), (18.4, 47.4)], BOTA, '0121', random.Random(3), 0)
    dois(UM, AN, [7.2, 6.4, 5.4], longe, mao); dois(20.4, 22.8, [11, 8.8, 7], calca(True), bota); dois(20.4, 22.8, [11, 8.8, 7], calca(), bota)
    p = passo(Tela, 'homem', None, 'pistola', False, 'tronco').p; t = nova()
    for (x, y), c in p.items(): t.px(x - 7, y + 2, c)
    t = nova()
    for (x, y), c in cabeca('lado').items(): t.px(17 + x, 10 + y, c)
    dois(UM, AN, [7.2, 6.4, 5.4], couro, mao)
    t = nova(); carimbo(t, 'KKKKKKKKKKK\nKcccccccccaK\nKgKgKggggggK\n.KppppppppKK\n.KppKpKpK...\n.KppKKKK....\nKppK........\nKppK........\nKKKK........', 22, 22, 0, CP, 3, 4); return Q
