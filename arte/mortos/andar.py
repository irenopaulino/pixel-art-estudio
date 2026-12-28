"""Os dois de lado, andando: mesmas medidas e cores de gente.py. A perna e resolvida pelo pe: quem pisa nao escorrega."""
import math, random
from gente import parte, mapa, PC, PELE, K, MAO_D
PASSO = 26                                                  # pontos por passo; o ciclo inteiro anda 52
QUADROS = 8

H_LADO = '''
...KKKKKK...
..KHHHHHHKK.
.KHHhhHHHHHK
.KHHHHHHllbK
.KHHHHHmllbK
.KHHHHsmKKKK
.KHHHsmmddlK
.KHHssmmllbbK
.KHHHsmmmlbbK
..KHHsmmsmmK
..KHHHHHHKKK
...KHHHHHdmK
...KsHHHHHHK
...KsmKKKKK.
...KsmmK....
...KsmmK....'''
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

def osso(a, b, la, lb):
    """membro: do ponto a ao b, com largura la no comeco e lb no fim"""
    dx, dy = b[0] - a[0], b[1] - a[1]; n = math.hypot(dx, dy) or 1; px, py = -dy / n, dx / n
    return [(a[0] + px * la / 2, a[1] + py * la / 2), (a[0] - px * la / 2, a[1] - py * la / 2), (b[0] - px * lb / 2, b[1] - py * lb / 2), (b[0] + px * lb / 2, b[1] + py * lb / 2)]

def joelho(q, p, c, d):
    """posicao do joelho para o pe chegar em p; dobra para a frente"""
    x, y = p[0] - q[0], p[1] - q[1]; D = min(math.hypot(x, y), c + d - .05)
    a = math.acos(max(-1, min(1, (c * c + D * D - d * d) / (2 * c * D)))); g = math.atan2(y, x) - a
    return q[0] + c * math.cos(g), q[1] + c * math.sin(g)

PISTOLA = '''
KKKKKKKKKKK
KcccccccccK
KgggggggggK
.KKKKKKKrrK
.KpKK......
.KppK......
KppK.......
KKKK.......'''
CP = {'K': '17141f', 'c': '847c73', 'g': '636463', 'p': '3b3332', 'r': '7b3c3c'}

# giro dos bracos em cada vista, no molde 64x92 (centro 30): ombro de tras, ombro da frente, alcance ate o punho
GIRO = {'lado': ((33, 20), (29, 21), 19), 'costas': ((23, 20), (38, 19), 13), 'frente': ((38, 20), (22, 20), 13)}
EIXO = {'lado': (31, 19), 'costas': (37, 18), 'frente': (30, 22)}
FORA = 6.5                                                  # distancia da linha do cano ate a linha que passa pelo eixo

def mira(Tela, graus, vista='lado'):
    """bracos e pistola num angulo qualquer (positivo = para cima). Tudo gira junto em volta do eixo: cano, bracos e laser sao paralelos.
    Tela 96x140, deslocada (10, 30) do corpo. Devolve o desenho e a boca do cano"""
    from zumbi import carimbo
    t, a = Tela(96, 140), math.radians(-graus); X, Y = 10, 30
    tras, perto, alcance = GIRO[vista]; ex, ey = EIXO[vista]
    JAQ = (K, '33231c', '5b3c24', '8c6b4a'); R = lambda s: random.Random(s)
    g = lambda u, v, o: (o[0] + u * math.cos(a) - v * math.sin(a), o[1] + u * math.sin(a) + v * math.cos(a))
    punho = g(alcance, -2.5, (X + ex, Y + ey))
    def braco(o, T, s, desce):
        alvo = g(-3, 1, punho); x, y = alvo[0] - o[0], alvo[1] - o[1]; D = max(2, min(math.hypot(x, y), 21.4)); q = math.atan2(y, x)
        c = math.acos(max(-1, min(1, (11.5 ** 2 + D * D - 10.5 ** 2) / (23 * D)))) * desce; e = (o[0] + 11.5 * math.cos(q + c), o[1] + 11.5 * math.sin(q + c))
        parte(t, osso(e, alvo, 5.4, 4.6), T, '01210', R(s), .05); parte(t, osso(o, e, 6.4, 5.6), T, '01210', R(s + 1), .05)
    braco((X + tras[0], Y + tras[1]), (K, K, '33231c', '33231c') if vista != 'frente' else JAQ, 18, .5 if vista == 'lado' else -1 if vista == 'frente' else 1)
    if vista != 'frente': carimbo(t, PISTOLA, *punho, -graus, CP, 2, 5)
    braco((X + perto[0], Y + perto[1]), JAQ, 28, 1)
    if vista == 'frente': carimbo(t, PISTOLA, *punho, -graus, CP, 2, 5)
    carimbo(t, 'KmlK\nmlbl\nsmlK\n.KK.', *punho, -graus, PC, 2, 1)
    b = g(9, -4, punho); return t, (round(b[0] - X - 30, 1), round(b[1] - Y - 88, 1))

def passo(Tela, quem, i, arma='', bracos=True):
    """i de 0 a 7 = andando; i None = parado de lado"""
    from zumbi import carimbo
    para = i is None
    t, f = Tela(64, 92), (i or 0) / QUADROS; M = quem == 'mulher'
    JAQ = (K, '4a1a1c', '7b3c3c', '934a4c') if M else (K, '33231c', '5b3c24', '8c6b4a')
    CAL = ('17141f', '22242b', '333a3c', '425359') if M else ('3b3332', '636463', '847c73', '9b8b83')
    BOTA = (K, '33231c', '544233'); esc = lambda T: (T[0], T[0], T[1], T[1])
    R = lambda s: random.Random(s)
    sobe = 1 if para else round(1.4 * abs(math.sin(2 * math.pi * f)))      # corpo mais alto quando uma perna passa pela outra
    cy = 47 - sobe; q0 = (30, cy)
    def perna(g, C, tras):
        g %= 1
        if g < .5: k = g / .5; x, y = PASSO / 2 - PASSO * k, 84; ang = -14 * max(0, 1 - k * 5) + 30 * max(0, (k - .72) / .28); y -= 3.2 * max(0, (k - .72) / .28)
        else: k = (g - .5) / .5; x = -PASSO / 2 + PASSO * (k * k * (3 - 2 * k)); y = 84 - 3.2 * (1 - k) - 3.6 * math.sin(math.pi * k) ; ang = 30 * (1 - k) ** 1.5 - 14 * k ** 3
        if para: x, y, ang = 4 if tras else -1, 84, 0
        p = (30 + x, y); j = joelho(q0, p, 19.6, 19.6)
        a = math.radians(ang); g = lambda u, v: (p[0] + u * math.cos(a) - v * math.sin(a), p[1] + u * math.sin(a) + v * math.cos(a))
        parte(t, [g(-3, -1), g(2, -1), g(4, 1), g(7, 2), g(7, 3), g(-3, 3)], esc(BOTA) if tras else BOTA, '0121', R(3), 0)
        parte(t, osso(j, p, 6.2 if M else 6.8, 4.8 if M else 5.6), C, '012321', R(5), .03)
        parte(t, osso((q0[0], cy - 2), j, 8.6 if M else 9, 6.6 if M else 7), C, '012321', R(6), .03)
        for d in range(3): t.px(round(j[0]) - 1 + d, round(j[1]) + d // 2, C[0])
    def braco(s, C, tras):
        if not bracos: return
        if arma and not tras: s *= .45
        a = math.radians(24 * s + 4); o = (29 + (1 if tras else 0), 20 - sobe)
        c = (o[0] + 11.5 * math.sin(a), o[1] + 11.5 * math.cos(a)); b = a + math.radians(14 + 12 * max(0, s)); m = (c[0] + 10.5 * math.sin(b), c[1] + 10.5 * math.cos(b))
        mx, my = round(m[0]) - 1, round(m[1])
        for y, l in enumerate(('KmlK', 'KmlK', 'KslK', '.KK.')):
            for x, z in enumerate(l):
                if z != '.': t.px(mx + x - 1, my + y, dict(PC, m='7b3c3c', l='ab7d79')[z] if tras else PC[z])
        if arma and not tras: carimbo(t, PISTOLA, m[0], m[1] + 3, 74 - math.degrees(b), CP, 2, 5); mapa(t, 'KmlK\nsmlK\n.sK.', mx - 1, my + 1, PC)
        parte(t, osso(c, m, 5.4, 4.8), C, '01210', R(8), .05); parte(t, osso(o, c, 6.2, 5.6), C, '01210', R(9), .05)
    s = -.25 if para else math.cos(2 * math.pi * f)                           # braco vai ao contrario da perna do mesmo lado
    braco(s, esc(JAQ), True); perna(f + .5, esc(CAL), True); perna(f, CAL, False)
    u = sobe
    if M: T = [(26, 15), (33, 15), (36, 20), (37, 26), (35, 32), (35, 37), (36, 45), (24, 45), (23, 40), (25, 33), (24, 26), (24, 19)]
    else: T = [(26, 15), (33, 15), (36, 20), (37, 28), (36, 44), (24, 44), (23, 30), (24, 19)]
    parte(t, [(x, y - u) for x, y in T], JAQ, '01122132', R(12), .05)
    for y in range(18, 43):                                 # camiseta aparece na beira da jaqueta aberta
        l = [x for x, Y in t.p if Y == y - u and 30 < x < 40 and t.p[x, Y] in JAQ]
        if l and (y < 30 or y % 7): x = max(l); t.px(x - 1, y - u, 'e5d0a9'); t.px(x - 2, y - u, 'd3b48a' if y < 28 else K)
    for x in range(28, 33):
        for y in range(13, 17): t.px(x, y - u, PELE['s'] if x < 30 else PELE['m'])
    braco(-s, JAQ, False)
    C = dict(PC, H='33231c', h='5b3c24', j='8c6b4a') if M else dict(PC, H='17141f', h='33231c')
    mapa(t, M_LADO if M else H_LADO, 24, 0 - u + 1, C)
    fora = lambda x, y: (x, y) not in t.p                   # contorno falha sempre no mesmo lugar, para nao piscar
    for (x, y), c in list(t.p.items()):
        l = 1 if fora(x + 1, y) else -1 if fora(x - 1, y) else 0
        if l and c == K and 20 < y < 82 and (y // 4 * 7 + l * 3) % 5 < 2:
            v = t.p.get((x - l, y), K)
            if v not in (K, '17141f', '22242b'): t.p[x, y] = v
    return t
