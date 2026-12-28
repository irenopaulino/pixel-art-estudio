"""Correr e bater. Mesmo tronco, cabeca, couro e calca de andar.py; aqui so muda a pose. Tela 96x140, pe em (40, 118)."""
import math, random
from andar import tronco, joelho, longe, CP, PUNHO, UM, AN
from gente import K, PC, calca, couro, membro, parte, poe_cabeca
X, Y = 10, 31
CORRE, SOCO = 24, 12                                        # quadros de um ciclo correndo e de um golpe
CAL, BOTA = ('3b3332', '636463', '847c73', '9b8b83'), (K, '33231c', '544233')
esc = lambda T: (T[0], T[0], T[1], T[1])
PUNHO_FECHADO = '''
.KKKKK.
KmlllbK
KmlmlbK
KsmlmlK
KssmsmK
.KKKKK.'''

def curva(P, k):
    """passa liso por todos os pontos: P = [(quando, valores...)]"""
    n = max(i for i in range(len(P) - 1) if P[i][0] <= k or i == 0); a, b = P[n], P[n + 1]; u = (k - a[0]) / (b[0] - a[0]); p, q = P[max(0, n - 1)], P[min(len(P) - 1, n + 2)]; o = []
    for i in range(1, len(a)):
        m0 = (b[i] - p[i]) / ((b[0] - p[0]) or 1) * (b[0] - a[0]); m1 = (q[i] - a[i]) / ((q[0] - a[0]) or 1) * (b[0] - a[0])
        o.append((2 * u ** 3 - 3 * u * u + 1) * a[i] + (u ** 3 - 2 * u * u + u) * m0 + (3 * u * u - 2 * u ** 3) * b[i] + (u ** 3 - u * u) * m1)
    return o

def perna(t, q, x, y, ang, tras):
    p = (q[0] + x, y); d = math.hypot(x, y - q[1])
    if d > 43: p = (q[0] + x * 43 / d, q[1] + (y - q[1]) * 43 / d)
    j = joelho(q, p, 20.4, 22.8); a = math.radians(ang); g = lambda u, v: (p[0] + u * math.cos(a) - v * math.sin(a), p[1] + u * math.sin(a) + v * math.cos(a))
    parte(t, [g(-3.2, -3), g(3.2, -3), g(4, 0), g(8, 1.4), g(8, 3), g(-3.6, 3)], esc(BOTA) if tras else BOTA, '0121', random.Random(3), 0)
    membro(t, [(q[0], q[1] - 1), j, p], [11.6, 8.8, 7], calca(tras), 5, -1, solta=11)
def quadril(t, q):
    x, y = q[0] - 30, q[1]
    parte(t, [(24 + x, y - 4), (36 + x, y - 4), (36.6 + x, y + 1), (35.4 + x, y + 5), (31 + x, y + 7), (25.4 + x, y + 6), (24.2 + x, y + 3)], CAL, '0122221', random.Random(6), .03, 'cb')
def punho(t, m, ang, tras):
    from zumbi import carimbo
    carimbo(t, PUNHO_FECHADO, m[0], m[1], ang, dict(PC, l='7b3c3c', b='ab7d79') if tras else PC, 3, 3)
def pistola(t, m, ang):
    from zumbi import carimbo
    carimbo(t, PUNHO, m[0], m[1], ang, CP, 3, 5)
def corpo(t, C, cab, dx, dy):
    for (x, y), c in C.items(): t.px(x + dx, y + dy, c)
    t.cab = None; poe_cabeca(t, cab[0], cab[1] + dx, cab[2] + dy, *cab[3:])

def corre(Tela, i):
    """passada comprida, com os dois pes no ar entre um apoio e outro; joelho sobe na frente e calcanhar sobe atras"""
    t = Tela(96, 140); f = i / CORRE; alto = .3 + 2.2 * math.cos(4 * math.pi * (f - .42)); u = round(alto); C, com, cab = tronco(Tela, 0, 'lado', 9 + 1.5 * math.cos(4 * math.pi * (f - .1)))
    q = (X + 30, Y + 43 - alto)
    def pe(g):
        g %= 1
        if g < .34: k = g / .34; return 15 - 34 * k, 84 - 6.5 * max(0, (k - .6) / .4) ** 1.5, -10 * max(0, 1 - k * 4) + 42 * max(0, (k - .6) / .4)
        return curva([(0, -19, 77.5, 42), (.2, -23, 66, 74), (.42, -11, 60, 52), (.64, 8, 63, 16), (.84, 18, 74, -8), (1, 15, 84, -10)], (g - .34) / .66)
    def braco(o, s, T, tras):
        a = math.radians(6 + 46 * s); c = (o[0] + UM * math.sin(a), o[1] + UM * math.cos(a)); b = a + math.radians(78 + 20 * s); m = (c[0] + AN * math.sin(b), c[1] + AN * math.cos(b)); w = (m[0] + 3 * math.sin(b), m[1] + 3 * math.cos(b))
        if tras: punho(t, w, 90 - math.degrees(b), True)
        else: pistola(t, w, 90 - math.degrees(b))
        membro(t, [o, c, m], [7.2, 6.4, 5.4], T, 8, -1)
    s = math.cos(2 * math.pi * (f - .04)); P = lambda x, y: (x + X, y + Y - u)
    braco(P(*com(32, 20)), s, longe, True)
    x, y, a = pe(f + .5); perna(t, q, x, Y + y, a, True); quadril(t, q); x, y, a = pe(f); perna(t, q, x, Y + y, a, False)
    corpo(t, C, cab, X, Y - u); braco(P(*com(29, 20)), -s, couro, False); return t

def soco(Tela, i, qual):
    """qual 0: direto com a mao livre. qual 1: coronhada com a mao da pistola. O peso vai para tras e depois entra no golpe"""
    t = Tela(96, 140); k = i / (SOCO - 1)
    vai, inc, dx = curva([(0, 0, 3, 0), (.2, -.3, -5, -2), (.42, 1, 12, 4), (.58, 1, 13, 5), (.8, .4, 7, 2), (1, 0, 3, 0)], k); vai = max(-.35, min(1, vai)); C, com, cab = tronco(Tela, 0, 'lado', inc); D = round(dx); P = lambda x, y: (x + X + D, y + Y + 1)
    q = (X + 30 + dx, Y + 44); mistura = lambda a, b, u: (a[0] + (b[0] - a[0]) * u, a[1] + (b[1] - a[1]) * u)
    def braco(o, m, T, cor_lado):
        x, y = m[0] - o[0], m[1] - o[1]; d = max(3, min(math.hypot(x, y), UM + AN - .4)); g = math.atan2(y, x); m = (o[0] + d * math.cos(g), o[1] + d * math.sin(g)); c = math.acos(max(-1, min(1, (UM ** 2 + d * d - AN ** 2) / (2 * UM * d))))
        e = (o[0] + UM * math.cos(g + c), o[1] + UM * math.sin(g + c)); return e, m, math.degrees(math.atan2(m[1] - e[1], m[0] - e[0]))
    ot, op = P(*com(33, 20)), P(*com(29, 20)); guarda = (ot[0] + 11, ot[1] - 1)
    alvo = mistura(guarda, (ot[0] + 26, ot[1] - 1), vai) if qual == 0 else guarda
    e, m, a = braco(ot, alvo, longe, True); w = (m[0] + 3.6 * math.cos(math.radians(a)), m[1] + 3.6 * math.sin(math.radians(a)))
    punho(t, w, a * .4, qual == 1 or vai < .3); membro(t, [ot, e, m], [7.4, 6.5, 5.4], longe, 18, -1)
    perna(t, q, 11 - dx, Y + 84, 0, True); quadril(t, q); perna(t, q, -11 - dx, Y + 84 - 2 * max(0, vai), 16 * max(0, vai), False)
    corpo(t, C, cab, X + D, Y + 1)
    if qual == 0: alvo = (op[0] + 5 - 4 * vai, op[1] + 14); giro = 12
    else:                                                   # a mao sobe por tras da cabeca e desce na frente
        x, y, giro = curva([(0, 5, 14, 12), (.2, -8, -9, -118), (.32, 8, -20, -100), (.44, 23, -6, -62), (.58, 24, 3, -40), (.8, 13, 12, -6), (1, 5, 14, 12)], k); alvo = (op[0] + x, op[1] + y)
    e, m, a = braco(op, alvo, couro, False); w = (m[0] + 2 * math.cos(math.radians(a)), m[1] + 2 * math.sin(math.radians(a)))
    pistola(t, w, giro); membro(t, [op, e, m], [7.4, 6.5, 5.4], couro, 28, -1); return t
