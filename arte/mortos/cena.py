"""Monta cena no estilo travado (trava.txt). Uso: python3 arte/mortos/cena.py
Pessoas vem do Pixel Art Estudio (gente.txt); aqui entram contorno, pele e tecido do estilo, e o cenario."""
import os, random, re, sys
from PIL import Image
D = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(D, '../../.claude/skills/pixel-art-estudio/scripts'))
import oficina as o
PAL = set(re.findall(r'\b[0-9a-f]{6}\b', open(D + '/trava.txt').read()))
W, H = 440, 330

class Tela:
    def __init__(s, w, h): s.w, s.h, s.p = w, h, {}
    def px(s, x, y, c):
        if 0 <= x < s.w and 0 <= y < s.h: s.p[int(x), int(y)] = c
    def bloco(s, x, y, w, h, c, so=None):
        for j in range(int(y), int(y + h)):
            for i in range(int(x), int(x + w)):
                if so is None or s.p.get((i, j)) in so: s.px(i, j, c)
    def mancha(s, x, y, w, h, c, R, so=None):
        for j in range(h):
            a, b = R.randint(0, max(1, w // 4)), R.randint(0, max(1, w // 4))
            s.bloco(x + a, y + j, w - a - b, 1, c, so)
    def cola(s, t, x, y):
        for (i, j), c in t.p.items(): s.px(i + x, j + y, c)
    def img(s):
        im = Image.new('RGBA', (s.w, s.h))
        for q, c in s.p.items():
            assert c in PAL, c
            im.putpixel(q, o.rgb(c) + (255,))
        return im

def pinheiro(w, h, base, ponta, claros, semente, cheio=.5):
    """galhos em degrau que caem e viram a ponta para cima; claros = tons das manchas de folha"""
    R, t = random.Random(semente), Tela(w, h)
    cx, y, G = w / 2, 0, []
    while y < h:                                            # tronco
        e = 1 + int(w * .09 * (y / h) ** .8)
        t.bloco(cx - e + R.choice((0, 0, 0, 1)), y, 2 * e, 2, base); y += 2
    y = h * .05
    while y < h:                                            # corpo cheio e irregular, estreito: os galhos saem dele
        f, d = y / h, R.randint(2, 4)
        for l in (-1, 1):
            m = int(w / 2 * f ** .9 * R.uniform(.34, .56)) + 1
            t.bloco(cx if l > 0 else cx - m, y, m, d, base)
        y += d
    y = h * .06
    while y < h:
        f = y / h
        passo = R.randint(5, 8) + int(8 * f)
        for l in (-1, 1):
            r = int(w / 2 * min(1, f ** .75 * 1.15) * R.choice((.55, .75, .9, 1, 1.05)) * R.uniform(.9, 1.05)) + 3
            G.append((l, int(y + R.randint(-3, 3)), r, passo))
        y += passo
    for l, y, r, passo in G:
        i, cai, vira = 0, R.uniform(.14, .34), R.uniform(.62, .8)
        curva = lambda k: int(r * cai * (k if k < vira else vira - (k - vira) * R.choice((1.2, 1.5))))
        while i < r:
            d, k = R.randint(2, 4), i / r
            yy = y + curva(k)
            g = 1 if k > .86 else 2 if k > .74 else max(2, int((passo + 5) * (1 - k) ** .8) + R.randint(0, 2))
            t.bloco(cx + i if l > 0 else cx - i - d, yy, d, g, ponta if k > .7 else base)
            if k < .85 and R.random() < .35: t.bloco(cx + l * i, yy + g, R.randint(2, 3), R.randint(1, 4), base)
            i += d
        for _ in range(int(r * cheio / 5)):
            k = R.betavariate(2.6, 1.8)
            c = claros[min(len(claros) - 1, int(R.random() ** 1.7 * len(claros)))]
            x, yy = int(cx + l * int(k * r)), y + int(r * cai * min(k, vira)) + R.randint(0, 3)
            for _ in range(R.randint(2, 5)):                # folha = cacho de quadradinhos 4x3
                t.bloco(x + R.randint(-5, 5), yy + R.randint(-2, 2), R.randint(2, 5), R.randint(2, 3), c, (base, ponta))
    return t

def pessoa(S, nome, tons, semente):
    R, s = random.Random(semente), S[nome]
    C, h, w = s['cores'], len(s['L']), s['w']
    m = {(x, y): (C[c]['mat'], C[c]['tom']) for y, l in enumerate(s['L']) for x, c in enumerate(l) if c in C}
    t = Tela(w + 2, h + 2)
    ordem = ['sombra', 'meio', 'luz']
    for q, (a, b) in list(m.items()):                       # fio de pano: risco vertical que desce um tom
        if a in ('roupa', 'calca', 'cabelo', 'mochila') and b in ordem[1:] and R.random() < .055:
            for j in range(R.randint(3, 9)):
                k = (q[0], q[1] + j)
                if m.get(k, ('',))[0] == a and m[k][1] in ordem[1:]: m[k] = (a, ordem[ordem.index(m[k][1]) - 1])
    for (x, y), (a, b) in m.items():
        T = tons.get(a)
        c = T[ordem.index(b)] if T and b in ordem else '17141f'
        viz = [(x + 1, y), (x - 1, y), (x, y + 1), (x, y - 1)]
        if a != 'pele' and any(v not in m for v in viz) and R.random() < .9: c = '1b140f'
        elif a != 'pele' and any(m.get(v, (a,))[0] not in (a, 'pele') for v in viz[1:3:1]): c = '1b140f'
        t.px(x + 1, y + 1, c)
    for (x, y), (a, b) in m.items():                        # so a pele ganha contorno por fora, aberto do lado da luz
        if a == 'pele':
            for v in ((x - 1, y), (x, y + 1), (x + 1, y), (x, y - 1)):
                if v not in m: t.p.setdefault((v[0] + 1, v[1] + 1), '1b140f')
    ex, ey = s['pontos']['olho'][:2]
    ex, ey = ex - s['ox'], ey - s['oy']
    for x in range(ex, ex + 2): 
        if (x, ey) in t.p: t.px(x, ey, '1b140f')             # olho = faixa de sombra
    return t

def cabana(R):
    t, w, h = Tela(168, 118), 168, 118
    M = ['33231c', '3b3332', '544233', '5b3c24', '736452', '8c6b4a']
    y = 44
    while y < h:                                            # tabuas deitadas, tortas
        a = R.randint(6, 8); c = R.choice(M[1:4])
        for x in range(16, 150):
            d = 1 if x > 60 + y % 40 else 0
            t.bloco(x, y + d, 1, a, c)
            t.px(x, y + d + a - 1, '1b140f')
            if R.random() < .75: t.px(x, y + d, M[4] if x > 90 else M[2])
        for _ in range(16):
            x = R.randint(17, 140); t.bloco(x, y + R.randint(2, a - 2), R.randint(4, 14), 1, R.choice(M))
        y += a
    for x in (15, 16, 17, 146, 147, 148, 149): t.bloco(x, 42 + x % 2, 1, 80, '1b140f' if x in (15, 149) else M[2] if x > 100 else M[0])
    JUNTAS = (31, 43, 52, 66, 75, 89, 97, 112, 119, 133, 148)
    for y in range(0, 50):                                  # telhado de folha velha, cedendo no meio
        a, b = 24 - y * 24 // 50 + R.randint(-1, 1), 138 + y * 28 // 50 + R.randint(-1, 1)
        for x in range(a, b):
            cede = int(5 * (1 - ((x - 84) / 84) ** 2))
            c = '1b140f' if x in (a, b - 1) or y < 1 or y > 47 else '33231c' if x + y // 9 in JUNTAS or y in (24, 25) and x % 5 else '3b3332' if x < 70 + y // 3 else '534343'
            t.px(x, y + cede, c)
    for i in range(46):
        x, y = R.randint(12, 146), R.randint(6, 46); t.mancha(x, y, R.randint(2, 6), R.randint(4, 11), '5b3c24' if i % 4 == 0 and 60 < x < 120 else '636463' if x > 80 else '33231c' if i % 2 else '534343', R, ('3b3332', '534343', '636463'))
    for x in range(8, 160): t.bloco(x, 53 + R.randint(0, 1), 1, R.randint(2, 5), '1b140f')
    t.bloco(98, 66, 28, 52, '1b140f')                       # porta entreaberta
    for x in range(100, 118):
        for y in range(68 + (x - 100) // 7, 118): t.px(x, y, ('4a1a1c', '7b3c3c', '7b3c3c', '4a1a1c', '934a4c')[(x + (y // 13)) % 5])
    for _ in range(22): t.bloco(R.randint(100, 116), R.randint(70, 112), 1, R.randint(3, 8), R.choice(['322324', '934a4c', '4a1a1c']), ('4a1a1c', '7b3c3c', '934a4c'))
    t.bloco(114, 94, 2, 3, '8c6b4a')
    t.bloco(38, 70, 34, 24, '1b140f'); t.bloco(40, 72, 30, 20, '22242b')     # janela pregada
    for (y, inc, c) in ((74, 3, '736452'), (84, -4, '8c6b4a')):
        for x in range(34, 76):
            k = y + (x - 34) * inc // 42; t.bloco(x, k, 1, 5, c); t.px(x, k + 5, '1b140f'); t.px(x, k, '9b8b83' if x % 7 else c)
        t.px(37, y + 2, '1b140f'); t.px(73, y + 2 + inc, '1b140f')
    return t

def capim(t, y, x0, x1, cores, R, alt=(3, 9), dens=.8):
    x, q = x0, 1
    while x < x1:
        q = max(.5, min(1.7, q + R.uniform(-.22, .22)))
        a = max(1, int(R.randint(*alt) * q))
        if R.random() < dens:
            c, l = R.choice(cores), R.choice((-1, 1))
            for j in range(a): t.bloco(x + (l * (j - a // 2) // 3 if j > a // 2 else 0), y - j, 2 if j < a // 2 else 1, 1, c)
        x += R.randint(1, 3)

def cena(S):
    R, t = random.Random(11), Tela(W, H)
    t.bloco(0, 0, W, H, 'b5c6b3')
    def serra(y, c, amp, q=0):
        x = 0; b = y
        while x < W:
            d = R.randint(3, 11); b = max(y - amp, min(y + amp, b + R.randint(-2, 2))); t.bloco(x, b, d, H, c)
            if R.random() < .4: t.bloco(x + R.randint(-3, 3), b - R.randint(2, 4), R.randint(1, 5), 1, c)
            x += d
    t.bloco(0, 0, W, 20, 'a4b4a2')
    x = 0
    while x < W: d = R.randint(4, 14); t.bloco(x, 20, d, R.randint(0, 6), 'a4b4a2'); x += d
    serra(74, 'a4b4a2', 5); serra(120, '8ea193', 7)
    def bosque(L, y, *k):
        for i, (x, w, h) in enumerate(L): t.cola(pinheiro(w, h, *k[:3], semente=k[3] + i, cheio=k[4]), x - w // 2, y - h)
    bosque([(196, 44, 120), (238, 40, 104), (262, 50, 140), (300, 44, 112), (150, 46, 130), (338, 50, 150)], 262, '8ea193', '8ea193', ['a4b4a2'], 40, .05)
    bosque([(176, 66, 165), (222, 54, 122), (286, 62, 142), (322, 74, 190), (120, 70, 196), (204, 70, 176), (250, 60, 128), (268, 56, 112), (304, 66, 160)], 264, '70857d', '647571', ['70857d', '8ea193'], 60, .1)
    bosque([(60, 100, 262), (98, 112, 246), (150, 96, 204), (196, 70, 142), (318, 80, 156), (350, 104, 226), (392, 120, 262)], 266, '425359', '333a3c', ['4c5b5c', '4c5b5c', '647571'], 81, .22)
    bosque([(66, 116, 236), (380, 112, 226), (10, 176, 318), (426, 184, 334)], 270, '22242b', '22242b', ['333a3c', '333a3c', '425359', '4c5b5c', '647571'], 95, 1.0)
    for _ in range(46): t.bloco(R.randint(60, 380), R.randint(90, 240), R.randint(1, 2), 1, R.choice(['d3dcc0', 'b5c6b3']))
    for x in range(0, W): t.bloco(x, 250 + R.randint(-3, 3), 1, 20, '4c5b5c')
    capim(t, 256, 0, W, ['425359', '4c5b5c', '647571'], R, (7, 17))
    t.cola(cabana(random.Random(5)), 62, 150)
    for x in range(W): t.bloco(x, 264 + R.randint(-1, 2), 1, 14, '70857d')
    capim(t, 268, 0, W, ['647571', '70857d', '70857d'], R, (4, 11))
    capim(t, 271, 0, W, ['8ea193', '70857d', 'a4b4a2'], R, (2, 7))
    for x in range(W): t.bloco(x, 274 + R.randint(0, 3), 1, H, 'd3b48a')  # caminho
    for _ in range(26): t.mancha(R.randint(-20, W), R.randint(279, 296), R.randint(14, 60), R.randint(1, 3), 'e5d0a9', R, ('d3b48a',))
    for _ in range(34): t.bloco(R.randint(0, W), R.randint(280, 300), R.randint(3, 13), 1, R.choice(['8c6b4a', '736452', 'a47254']), ('d3b48a', 'e5d0a9'))
    capim(t, 278, 0, W, ['70857d', '8ea193', '8ea193', 'a4b4a2'], R, (3, 9), .9)
    homem = dict(pele=('7b3c3c', 'd4a3a9', 'fcccc5'), roupa=('1b140f', '5b3c24', '8c6b4a'), calca=('636463', '847c73', 'a3a395'), cabelo=('17141f', '17141f', '33231c'), bota=('17141f', '33231c', '3b3332'))
    mulher = dict(homem, roupa=('322324', '7b3c3c', '934a4c'), calca=('22242b', '333a3c', '425359'), cabelo=('33231c', '5b3c24', 'a47254'), mochila=('33231c', '544233', '736452'), couro=('1b140f', '33231c', '544233'))
    for n, T, x, k in (('mulher', mulher, 246, 3), ('homem', homem, 296, 4)):
        q = pessoa(S, n, T, k)
        pe = max(y for _, y in q.p); ex = min(x for x, _ in q.p)
        t.bloco(x + 2, 285, 34, 2, '8c6b4a'); t.cola(q, x - ex, 286 - pe)
        q.img().save(f'{D}/{n}.png')
    capim(t, 302, 0, W, ['8ea193', '70857d', 'a4b4a2'], R, (3, 10))
    for x in range(W): t.bloco(x, 303 + R.randint(0, 5), 1, H, '22242b')
    t.bloco(0, 309, W, H, '22242b')
    capim(t, 309, 0, W, ['22242b'], R, (4, 13), .55)
    for _ in range(15):                                     # mato alto com folhas em cotovelo
        x, a = R.randint(4, W - 4), R.randint(14, 30)
        for j in range(a):
            t.bloco(x + (j % 9 == 8), 309 - j, 1 if j > a // 2 else 2, 1, '17141f')
            if j > 5 and j % 5 == 0: l = R.choice((-1, 1)); n = R.randint(2, 5); [t.bloco(x + l * i, 309 - j - i // 2, 1, 2, '17141f') for i in range(n)]
    return t

if __name__ == '__main__':
    r = o.le('\n'.join(open(f'{D}/{f}', encoding='utf-8').read() + '\nFIM' for f in ('trava.txt', 'gente.txt')), o.bases())
    im = cena(r['S']).img()
    im.save(D + '/cena.png'); im.resize((W * 3, H * 3), 0).save(D + '/cena_3x.png')
    print('cores usadas:', len(im.getcolors()), 'todas da paleta')
