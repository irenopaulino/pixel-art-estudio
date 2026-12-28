"""As cameras fixas do jogo, cada uma com o cenario ja pintado, como nos Resident Evil antigos. Uso: python3 camera.py [nome]
Cada tela sai em duas pecas: f_nome.png (ceu, mata, chao, tudo que esta longe) e p_nome.png (o que emoldura a frente). O que o heroi pode dar a volta continua sendo peca solta, desenhada no mesmo lugar."""
import math, random, sys, os
import numpy as np
from PIL import Image, ImageOps
import cena, grade, mata, limpeza
from cena import Tela
from materiais import neblina
W, H, ALTO, HOR, CHAO, PROF, OLHO = 900, 420, 90, 175, 287, 300, 112
RAIA = 205                                                  # quanto se anda para o fundo dentro de uma tela
# nome: (x do meio, onde comeca o fundo, moldura da frente: [(pinheiro, x na tela a partir do meio, quanto desce)])
CAMERAS = {
    'oeste': (300, 286, [(4, 372, 60)]), 'cabana': (900, 282, [(2, -386, 40)]), 'bifurcacao': (1490, 300, [(1, 380, 50)]), 'mata_sul': (2080, 338, [(4, -366, 60), (2, 392, 30)]), 'carro': (2560, 300, [(3, 372, 10)]), 'leste': (3190, 352, [(2, -384, 40)]),
    'subida1': (1325, 480, [(4, -340, 60), (2, 352, 50)]), 'subida2': (1320, 650, [(1, -350, 40)]), 'subida3': (1440, 830, [(4, 350, 70)]), 'subida4': (1700, 985, [(2, -360, 50)]),
    'encruza': (1870, 1190, [(4, -384, 70)]), 'trilha_m': (1620, 1300, [(3, 376, 10)]), 'trilha_o': (1290, 1400, [(2, 366, 40), (1, -372, 30)]), 'cemiterio': (690, 1410, [(4, 384, 60)]), 'covas_fundo': (520, 1590, [(2, -372, 30)]),
    'trilha_l': (2300, 1120, [(1, 366, 40)]), 'pasto': (2620, 960, [(4, -380, 60)]), 'silos': (2970, 800, [(2, 390, 40)]), 'descida': (3080, 640, [(4, -352, 60), (1, 372, 30)]), 'descida2': (3130, 500, [(2, -356, 50)]),
    'norte1': (2960, 985, [(3, -372, 10)]), 'norte2': (2940, 1170, [(4, 350, 60)]), 'norte3': (2880, 1360, [(2, -352, 50), (3, 366, 0)]), 'norte4': (2800, 1550, [(4, -350, 60)]), 'norte5': (2745, 1735, [(1, 352, 40)])}
proj = lambda d: PROF / (PROF + d)

def ruido(x, y, s=0):
    """ruido liso, igual em qualquer tela para o mesmo lugar do mapa"""
    i, j = np.floor(x).astype(np.int64), np.floor(y).astype(np.int64); u, v = x - i, y - j; u, v = u * u * (3 - 2 * u), v * v * (3 - 2 * v)
    h = lambda a, b: ((((a * 73856093) ^ (b * 19349663) ^ (s * 83492791)) * 2654435761) >> 7 & 0xffff) / 65535.
    return (h(i, j) * (1 - u) + h(i + 1, j) * u) * (1 - v) + (h(i, j + 1) * (1 - u) + h(i + 1, j + 1) * u) * v
def cor_chao():
    import mapa; return np.array(Image.open(f'{mapa.G}/tons.png').convert('RGB'))

def pinta(nome):
    import mapa
    cx, f0, frente = CAMERAS[nome]; R = random.Random(nome); G = mapa.G; T = mapa.planta(True)
    o = Image.new('RGBA', (W, H)); o.paste(Image.open(f'{G}/ceu.png').crop((R.randint(0, 200), 0, 1100, H)).crop((0, 0, W, H)), (0, 0))
    for n, y in (('mata_a', 68), ('mata_b', 70)): i = Image.open(f'{G}/{n}.png'); o.alpha_composite(i.crop((R.randint(0, i.width - W), 0, i.width, 130)).crop((0, 0, W, 130)), (0, y + ALTO))
    # chao: cada linha e uma distancia
    topo = HOR + 17; y, px = np.mgrid[topo:H - ALTO, 0:W].astype(float); s = (y + .5 - HOR) / OLHO; f = PROF / s - PROF + f0; x = (px - W / 2) / s + cx
    m = np.array(Image.open(f'{G}/chao.png').convert('RGB')).astype(float); u = np.clip(x / 8 - .5, 0, m.shape[1] - 1.001); v = np.clip(f / 8 - .5, 0, m.shape[0] - 1.001); i, j = u.astype(int), v.astype(int); a, b = (u - i)[..., None], (v - j)[..., None]
    m = (m[j, i] * (1 - a) + m[j, i + 1] * a) * (1 - b) + (m[j + 1, i] * (1 - a) + m[j + 1, i + 1] * a) * b; d, mt, pe = np.maximum(m[..., 0] / 2, mapa.dist_estrada(x, f) * .999), m[..., 1] / 255, m[..., 2] / 255
    k = np.exp2(np.floor(np.log2(np.maximum(1, 1 / s)) + .5)); g = ruido(x / 58, f / 30, 1); c = ruido(x / (13 * k), f / (6 * k * k), 2); r = ruido(np.floor(x / (4 * k)) + .0, np.floor(f / (3 * k * k)), 3); fio = ruido(x / (22 * k), f / (1.6 * k * k), 4)
    beira = d + (g - .5) * 15 + (c - .5) * 11; est = beira < 35
    t = np.where((fio > .68) & (c > .4) | (g > .76), 0, 1); roda = np.abs(np.abs(d - 1) - 14); t = np.where((roda < 4) & (fio < .5), np.where(fio < .3, 3, 2), t); t = np.where((beira > 29) & (c < .55), np.where(fio > .5, 2, 3), t); t = np.where((r > .982), 3, t)
    mata_ = np.clip(mt * 1.35 - .12 + (g - .5) * .5, 0, 1); q = mata_ * 3.4 + (c - .5) * 1.9 + (fio - .5) * .8 + np.where(beira < 50, -1.2, 0); e = 5 + np.clip(np.floor(q + .75), -1, 4); e = np.where((mata_ > .5) & (r > .94), 11, e); e = np.where(pe > .34 + (c - .5) * .3, np.minimum(10, e + np.where(pe > .7, 2, 1)), e)
    t = np.where(est & (pe < .9), t, e).astype(int); C = cor_chao(); solo = C[np.clip((np.clip(s, .005, .995) * 64).astype(int), 0, 63), t].astype(np.uint8); o.paste(Image.fromarray(solo, 'RGB'), (0, topo + ALTO))
    # coisa miuda do chao: pedra, graveto, folha caida, rastro de sangue
    tl = Tela(W, H); X = lambda x, f: round(W / 2 + (x - cx) * proj(f - f0)); Y = lambda f: round(HOR + OLHO * proj(f - f0)) + ALTO
    def cor(h, s): z, q = neblina(min(1, s)); return '%02x%02x%02x' % tuple(mapa.perto_pal(np.array([[[a * (1 - q) + b * q for a, b in zip(cena.o.rgb(h), z)]]]))[0, 0])
    def pedra(x, f, l):
        s = proj(f - f0); a = max(2, round(l * s)); h = max(1, round(l * .5 * s)); x0, y0 = X(x, f), Y(f)
        for i in range(a):
            b = max(1, round(h * (1 - abs((i + .5) / a * 2 - .85) ** 2.2))); luz = i > a * .35
            for j in range(b): tl.px(x0 + i, y0 - j, cor('847c73' if j == b - 1 and luz else '636463' if j >= b / 2 and luz else '534343' if j else '3b3332', s))
        tl.bloco(x0 - 1, y0 + 1, a, 1, cor('8c6b4a' if float(mapa.dist_estrada(x, f)) < 36 else '425359', s))
    Rm = random.Random(int(cx) * 7 + int(f0))
    for _ in range(150):
        f = f0 - 38 + 420 * Rm.random() ** 1.4; s = proj(f - f0); x = cx + Rm.uniform(-1, 1) * W / 2 / s; D = float(mapa.dist_estrada(x, f)); z = Rm.random()
        if z < .3 and D > 26: pedra(x, f, Rm.choice((4, 5, 6, 9, 13)) if D > 40 else 4)
        elif z < .52 and D > 42:                            # galho caido, com sombra embaixo
            n = round(Rm.randint(14, 40) * s); inc = Rm.uniform(-.16, .16); x0, y0 = X(x, f), Y(f)
            for i in range(n):
                yy = y0 + round(i * inc); tl.px(x0 + i, yy, cor('736452' if i % 9 < 6 else '544233', s)); tl.px(x0 + i, yy + 1, cor('33231c', s))
                if i in (n // 3, n * 2 // 3) and s > .6: [tl.px(x0 + i + w, yy - w, cor('544233', s)) for w in range(1, 4)]
        else:
            for _ in range(Rm.randint(3, 9)): tl.bloco(X(x + Rm.uniform(-16, 16), f), Y(f + Rm.uniform(-7, 7)), 2 if s > .7 else 1, 1, cor(Rm.choice(('8c6b4a', '5b3c24', 'a47254')), s))
    for tipo, a, b, vira in mapa.LUGARES:                   # arrastaram alguem ate ali
        if tipo not in ('cabana', 'carro', 'silo', 'poco') or not -60 < b - f0 < 330: continue
        ex = {'cabana': 150, 'carro': 150, 'silo': -42, 'poco': -8}[tipo] * (-1 if vira else 1); w = Rm.choice((-1, 1)) * Rm.uniform(40, 110)
        for n in range(150):
            q = n / 150; f = b - 4 - q * 74; x = a + ex + w * q ** 1.6 + 5 * math.sin(q * 9)
            if Rm.random() < .86 - q * .5: s = proj(f - f0); l = max(2, round((9 - 3 * q) * s * Rm.uniform(.5, 1.2))); tl.bloco(X(x, f) + Rm.randint(-2, 2), Y(f), l, 1, cor('7b3c3c' if Rm.random() < .7 else '4a1a1c', s))
    o.alpha_composite(tl.img())
    # tudo que esta depois do ponto onde o heroi alcanca, do fundo para a frente
    fileira = {}; gr = Image.open(f'{G}/grama.png').convert('RGBA')
    for f in range(int(f0 + RAIA + 12), int(f0 + 460), 17): fileira[f] = 1
    L = sorted([(q[2], q) for q in T if RAIA + 30 < q[2] - f0 < 1150] + [(f, None) for f in fileira], key=lambda q: -q[0])
    for f, q in L:
        s = proj(f - f0)
        if q is None:
            n = min(range(8), key=lambda n: abs(mapa.GRAMA[n] - s)); l = W / 2 / s; Rg = random.Random(f)
            for j in range(int((cx - l) / 13), int((cx + l) / 13) + 1):
                x = j * 13 + Rg.randint(-5, 5); D = float(mapa.dist_estrada(x, f)); z = Rg.random()
                if D > 38 and z < (.75 if D < 58 else .45): o.alpha_composite(gr.crop(((k := (2 if D < 58 else Rg.randint(0, 1)) * 8 + Rg.randint(0, 7)) * 20, n * 16, k * 20 + 20, n * 16 + 16)), (min(W - 20, max(0, X(x, f) - 10)), Y(f) - 15))
            continue
        fl = mapa.folha_lida(q[0]); n = max(0, min(len(mapa.ESC) - 1, round(math.log(s) / math.log(.965)))); i, px_, py_ = fl(n); x = X(q[1], f)
        if q[3]: i = ImageOps.mirror(i); px_ = i.width - 1 - px_
        if x - px_ < W and x - px_ + i.width > 0: b = Image.new('RGBA', (W, H)); b.paste(i, (x - px_, Y(f) - py_), i); o.alpha_composite(b)
    o.convert('RGB').quantize(33, dither=0).save(f'{G}/f_{nome}.png', optimize=True)
    # frente: beira escura e pinheiros em silhueta que emolduram a tela
    p = Image.new('RGBA', (W, H)); E = np.array([cena.o.rgb(c) for c in ('17141f', '17141f', '22242b', '22242b')])
    for n, dx, desce in frente:
        i, ax, ay = grade.le(f'pinheiro_perto{n}'); a = np.array(i); luz = a[..., :3].astype(int).sum(-1); a[..., :3] = np.where((luz > 190)[..., None], (51, 58, 60), np.where((luz > 150)[..., None], (34, 36, 43), (23, 20, 31))); a[a[..., 3] == 0] = 0; i = Image.fromarray(a, 'RGBA'); i = ImageOps.mirror(i) if dx < 0 else i; b = Image.new('RGBA', (W, H)); b.paste(i, (W // 2 + dx - i.width // 2, H - ALTO + ALTO + desce - ay), i); p.alpha_composite(b)
    t = Tela(W, H); mata.frente(t, W, 401, H, random.Random(nome)); p.alpha_composite(t.img()); p.quantize(16, dither=0).save(f'{G}/p_{nome}.png', optimize=True)
    return nome
