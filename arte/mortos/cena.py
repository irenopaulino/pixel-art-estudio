"""Monta cena no estilo travado (trava.txt). Uso: python3 arte/mortos/cena.py
As pessoas estao em gente.py; aqui fica o cenario."""
import os, random, re, sys
from PIL import Image
D = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(D, '../../.claude/skills/pixel-art-estudio/scripts'))
import oficina as o
import gente
import mata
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

def floresta(t):
    """mata nova em quatro planos, do claro ao escuro"""
    P = lambda x, w, h, y, *k: t.cola(mata.pinheiro2(Tela, w, h, *k), x - w // 2, y - h)
    for i, (x, w, h) in enumerate(((262, 52, 128), (292, 46, 104), (318, 56, 142), (232, 56, 146), (346, 60, 166))): P(x, w, h, 262, '8ea193', '8ea193', [], 20 + i)
    for i, (x, w, h) in enumerate(((246, 70, 152), (276, 62, 118), (330, 74, 176), (210, 84, 196), (302, 58, 112))): P(x, w, h, 264, '70857d', '647571', [], 40 + i, '8ea193')
    for i, (x, w, h) in enumerate(((186, 100, 206), (140, 110, 236), (350, 98, 214), (96, 110, 226), (388, 120, 250))): P(x, w, h, 266, '425359', '333a3c', [], 60 + i, '647571')
    for i, (x, w, h) in enumerate(((44, 130, 262), (376, 104, 196), (6, 190, 322), (430, 190, 334))): P(x, w, h, 272, '22242b', '17141f', ['333a3c', '4c5b5c', '425359', '647571'], 80 + i, '425359')

def cena():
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
    floresta(t)
    for _ in range(46): t.bloco(R.randint(60, 380), R.randint(90, 240), R.randint(1, 2), 1, R.choice(['d3dcc0', 'b5c6b3']))
    C = random.Random(21)
    cima, baixo = mata.onda(C, W, 275, 5), mata.onda(C, W, 296, 5)
    porta = lambda x: 132 < x < 192                         # trilha que sai da porta e encontra o caminho
    trilha = [c - int(9 * max(0, 1 - abs(x - 163) / 36) ** .5) if 127 < x < 199 else c for x, c in enumerate(cima)]
    mata.tufos(t, trilha, ((22, 16, ('333a3c', '425359')), (17, 13, ('425359', '4c5b5c')), (12, 11, ('4c5b5c', '647571'))), C)
    for x in range(W): t.bloco(x, trilha[x] - 12, 1, 14, '647571')
    t.cola(mata.cabana2(Tela), -26, 80)
    mata.areia(t, trilha, baixo, C)
    mata.tufos(t, trilha, ((6, 9, ('647571', '70857d', '70857d')), (3, 7, ('70857d', '8ea193')), (0, 5, ('8ea193', '8ea193', 'a4b4a2')), (-2, 3, ('a4b4a2', 'b5c6b3'))), C, .93, porta)
    for q, x in ((gente.mulher(Tela), 248), (gente.homem(Tela), 300)):
        for i, (d, n) in enumerate(((2, 46), (6, 40), (12, 30))): t.bloco(x + d, 286 + i, n, 1, '8c6b4a')
        t.cola(q, x, 200)
    ilha = [y + 8 + int(5 * abs((x % 97) / 48 - 1)) for x, y in enumerate(baixo)]          # grama da frente entra na areia em linguas
    mata.tufos(t, ilha, ((3, 7, ('a4b4a2', '8ea193')), (0, 6, ('8ea193', '70857d', 'a4b4a2')), (-3, 5, ('70857d', '647571'))), C, .9)
    mata.frente(t, W, 311, H, C, ((246, 345),))
    return t

if __name__ == '__main__':
    for n in ('homem', 'mulher'): getattr(gente, n)(Tela).img().save(f'{D}/{n}.png')
    im = cena().img()
    im.save(D + '/cena.png'); im.resize((W * 3, H * 3), 0).save(D + '/cena_3x.png')
    print('cores usadas:', len(im.getcolors()), 'todas da paleta')
