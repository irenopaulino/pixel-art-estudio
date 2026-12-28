"""O mapa aberto: onde fica cada coisa, por onde passa a estrada e as folhas do cenario em varias distancias. Uso: python3 mapa.py
Mundo em pontos (49 = 1 metro): X de lado, F para dentro da mata. O jogo le godot/arte/mapa.json, chao.png e c_*.png"""
import os, math, random, json
import numpy as np
from PIL import Image, ImageOps
import cena, grade, limpeza, mata
from cena import Tela
from materiais import neblina
G = os.path.join(cena.D, 'godot', 'arte'); L, D = 3600, 2000
PALN = np.array([cena.o.rgb(c) for c in sorted(cena.PAL)], int)

ESTRADA = [[(-80, 330), (420, 318), (900, 300), (1300, 340), (1750, 385), (2250, 350), (2700, 330), (3150, 400), (3700, 430)],
           [(1300, 340), (1330, 560), (1300, 760), (1480, 960), (1760, 1090), (1850, 1290)],
           [(1850, 1290), (1600, 1440), (1200, 1500), (820, 1470), (560, 1560)],
           [(1850, 1290), (2200, 1210), (2560, 1010), (2830, 880), (3080, 700), (3150, 400)],
           [(2830, 880), (2980, 1180), (2900, 1500), (2760, 1740), (2700, 2080)]]
# base de cada coisa no chao: (x, f) em volta do pe do desenho. A primeira linha e a frente
PE = {'cabana': [(-46, 40), (0, 0), (200, 0), (200, 44)], 'carro': [(2, 0), (244, 0), (238, 52), (10, 52)], 'carroca': [(-28, 0), (186, 0), (180, 40), (-22, 40)], 'poco': [(-40, 22), (-26, 4), (0, 0), (26, 4), (40, 22), (26, 44), (-26, 44)],
      'silo': [(-106, 66), (-76, 16), (0, 0), (76, 16), (106, 66), (76, 116), (-76, 116)], 'covas': [(4, 0), (132, 0), (132, 7), (4, 7)], 'seca': [(-15, 5), (0, 0), (15, 5), (12, 14), (-12, 14)], 'pinheiro': [(-8, 4), (0, 0), (8, 4), (6, 11), (-6, 11)]}
LUGARES = [('covas', 250, 404, 0), ('seca', 470, 392, 0), ('carroca', 590, 356, 0), ('cabana', 850, 366, 0), ('carro', 1124, 352, 0), ('poco', 1470, 420, 0),                 # a cabana, onde comeca
           ('carro', 2330, 392, 1), ('seca', 2140, 430, 1), ('covas', 1990, 440, 1),                                                                                             # carro largado na estrada
           ('silo', 2960, 960, 0), ('carroca', 2620, 1062, 1), ('poco', 2740, 900, 0), ('silo', 3230, 1010, 1), ('carro', 3010, 770, 0),                                        # os silos
           ('covas', 420, 1500, 0), ('covas', 640, 1470, 1), ('covas', 380, 1600, 1), ('covas', 600, 1640, 0), ('covas', 780, 1560, 0), ('seca', 520, 1690, 0), ('seca', 300, 1560, 1), ('carroca', 900, 1530, 1),      # o cemiterio
           ('seca', 1850, 1350, 0), ('poco', 2010, 1300, 0), ('covas', 1660, 1330, 0), ('carroca', 1960, 1400, 0)]                                                              # a encruzilhada
CLAREIRA = [(760, 400, 520, 130), (2230, 400, 330, 100), (2940, 930, 420, 230), (580, 1560, 420, 200), (1850, 1320, 300, 150), (1300, 620, 120, 160)]

def dist_estrada(x, y):
    m = np.full(np.shape(x), 1e9)
    for l in ESTRADA:
        for (a, b), (c, d) in zip(l, l[1:]): k = np.clip(((x - a) * (c - a) + (y - b) * (d - b)) / ((c - a) ** 2 + (d - b) ** 2), 0, 1); m = np.minimum(m, np.hypot(x - a - (c - a) * k, y - b - (d - b) * k))
    return m
def clareira(x, y): m = np.full(np.shape(x), 9.); [m := np.minimum(m, np.hypot((x - a) / c, (y - b) / d)) for a, b, c, d in CLAREIRA]; return m
def plano(tipo, x, f, v): return [((x - a if v else x + a), f + b) for a, b in PE['pinheiro' if 'pinheiro' in tipo else tipo]]

def planta(longe=False):
    """pinheiros: mata fechada longe da estrada, rala perto, e um muro na borda do mapa. longe: junta a mata que so se ve ao fundo, fora do mapa"""
    if longe:
        R = random.Random(77); T = planta()
        for f in range(30, D + 1200, 74):
            for x in range(-1500, L + 1500, 104):
                X, F = x + R.randint(-44, 44), f + R.randint(-30, 30)
                if (X < -110 or X > L + 90 or F > D + 70) and R.random() < .8 and float(dist_estrada(X, F)) > 60: T.append([f'pinheiro_perto{R.randint(1, 4)}', X, F, R.randint(0, 1)])
        return T
    R = random.Random(12); T = [list(q) for q in LUGARES]; n = 0
    for f in range(24, D + 60, 62):
        for x in range(-60, L + 80, 92):
            X, F = x + R.randint(-40, 40) + (46 if f // 62 % 2 else 0), f + R.randint(-24, 24); e, c = float(dist_estrada(X, F)), float(clareira(X, F)); borda = min(X, L - X, D - F) < 130
            if e < 62 or c < 1 or not borda and R.random() > (.42 if e < 150 or c < 1.3 else .78) - (.2 if F < 260 else 0): continue
            if any(abs(X - a[1]) < 34 and abs(F - a[2]) < 22 for a in T[len(LUGARES):][-90:]): continue
            T.append([f'pinheiro_perto{1 + n % 4}', X, F, R.randint(0, 1)]); n += 1 + (R.random() < .3)
    return T

def chao(T):
    """mapa do chao, 1 ponto a cada 8: vermelho = distancia da estrada, verde = mata fechada, azul = terra batida e sombra no pe das coisas"""
    x, y = np.meshgrid(np.arange(L // 8) * 8 + 4., np.arange(D // 8) * 8 + 4.); r = np.clip(dist_estrada(x, y), 0, 127) * 2; g = np.zeros_like(x); b = np.zeros_like(x)
    for t, a, f, v in T:
        if 'pinheiro' in t: g += np.exp(-(((x - a) / 90) ** 2 + ((y - f) / 62) ** 2)) * 105; b = np.maximum(b, 200 * np.exp(-(((x - a) / 34) ** 2 + ((y - f - 4) / 16) ** 2)))
        else:
            P = plano(t, a, f, v); X0, X1, F0, F1 = min(p[0] for p in P), max(p[0] for p in P), min(p[1] for p in P), max(p[1] for p in P)
            d = np.hypot(np.maximum(np.maximum(X0 - x, x - X1), 0), 1.6 * np.maximum(np.maximum(F0 - y, y - F1), 0)); b = np.maximum(b, 255 * np.clip(1 - d / 26, 0, 1))
    i = np.stack([r, np.clip(g, 0, 255), b], -1).astype(np.uint8); Image.fromarray(i, 'RGB').save(f'{G}/chao.png', optimize=True)

FRIA = np.array([cena.o.rgb(c) for c in ('17141f', '22242b', '333a3c', '425359', '4c5b5c', '647571', '70857d', '8ea193', 'a4b4a2', 'b5c6b3')], int)      # planta na neblina nunca puxa para o roxo
def perto_pal(a, PALN=PALN):
    """cada ponto vira a cor mais parecida da paleta"""
    s = a.reshape(-1, 3).astype(int); u, i = np.unique(s, axis=0, return_inverse=True); return PALN[((u[:, None] - PALN[None]) ** 2 * (3, 4, 2)).sum(-1).argmin(1)][i.ravel()].reshape(a.shape).astype(np.uint8)
ESC = [round(.965 ** i, 4) for i in range(47)]              # do tamanho cheio ate um quinto, em passos que o olho nao percebe
LONGE = np.vstack([FRIA, [cena.o.rgb(c) for c in ('544233', '736452', '8c6b4a', '9b8b83', 'a3a395', '847c73', '33231c')]])      # de longe nada fica rosa
def reduz(im, e, pal=PALN):
    """desenho visto de longe: encolhe por area, volta para a paleta, entra na neblina e passa pela mesma limpeza"""
    if e < 1:
        w, h = max(1, round(im.width * e)), max(1, round(im.height * e)); m = im.convert('RGBa').resize((w, h), Image.BOX).convert('RGBA'); a = np.array(m); a[..., 3] = np.where(a[..., 3] > 112, 255, 0)
    else: a = np.array(im)
    cor, q = neblina(e); a[..., :3] = perto_pal(a[..., :3] * (1 - q) + np.array(cor) * q, LONGE if pal is PALN and e < .6 else pal); a[a[..., 3] == 0] = 0; r = Image.fromarray(a, 'RGBA')
    return limpeza.limpa(r, None, 2) if .3 < e < 1 else r
def folha(nome):
    im, px, py = grade.le(nome); Q = [reduz(im, e, FRIA if 'pinheiro' in nome else PALN) for e in ESC]; x = y = alto = 0; W = max(im.width * 3, 512); R = []
    for i in Q:
        if x + i.width > W: x, y, alto = 0, y + alto + 1, 0
        R.append([x, y, i.width, i.height]); x += i.width + 1; alto = max(alto, i.height)
    o = Image.new('RGBA', (W, y + alto)); [o.paste(i, tuple(r[:2])) for i, r in zip(Q, R)]; o.save(f'{G}/c_{nome}.png', optimize=True)
    return nome, {'pe': [px, py], 'tam': list(im.size), 'q': R}

_FL = {}
def folha_lida(nome):
    """devolve a funcao que da o desenho no passo n e o pe dele"""
    if nome not in _FL:
        im, px, py = grade.le(nome); _FL[nome] = (im.size, px, py, {})
    t, px, py, q = _FL[nome]
    def le(n):
        if n not in q: import json as j; F = _FL.setdefault('json', j.load(open(f'{G}/folhas.json'))); r = F[nome]['q'][n]; a = _FL.setdefault('i' + nome, Image.open(f'{G}/c_{nome}.png').convert('RGBA')); q[n] = a.crop((r[0], r[1], r[0] + r[2], r[1] + r[3]))
        return q[n], round(px * ESC[n]), round(py * ESC[n])
    return le

GRAMA = [1, .88, .77, .67, .58, .5, .43, .37]
def grama():
    """touceiras de capim em 8 distancias, 8 modelos e 4 tons; celula de 20 x 16, pe na ultima linha"""
    R = random.Random(8); t = Tela(20 * 32, 16 * 8); TONS = (('647571', '70857d'), ('70857d', '8ea193'), ('8ea193', 'a4b4a2'), ('4c5b5c', '647571'))
    M = []
    for _ in range(8):
        n = R.randint(7, 14); m = []; topo = R.uniform(.35, .65)
        for i in range(n): k = 1 - abs(i / (n - 1) - topo) * 1.5; m.append((i - n // 2, max(1.5, 10 * k * R.uniform(.55, 1.1)), R.random() < .4))
        M.append(m)
    for j, e in enumerate(GRAMA):
        cor, q = neblina(e)
        for k, T in enumerate(TONS):
            c = ['%02x%02x%02x' % tuple(perto_pal(np.array([[[a * (1 - q) + b * q for a, b in zip(cena.o.rgb(h), cor)]]]), FRIA)[0, 0]) for h in T]
            for n, m in enumerate(M):
                for x, a, claro in m: h = max(1, round(a * e)); X = (k * 8 + n) * 20 + 10 + round(x * e); t.bloco(X, j * 16 + 16 - h, 1, h, c[0]); claro and t.bloco(X, j * 16 + 16 - h, 1, max(1, h // 2), c[1])
    t.img().save(f'{G}/grama.png', optimize=True)

TONS_CHAO = ['e5d0a9', 'd3b48a', 'a47254', '8c6b4a', 'a4b4a2', '8ea193', '70857d', '647571', '4c5b5c', '425359', '333a3c', '544233', '7b3c3c', '4a1a1c']
def tons():
    """tabela do chao: uma coluna por tom, uma linha por distancia, ja com a neblina e so com cor da paleta"""
    a = np.zeros((64, len(TONS_CHAO), 3))
    for y in range(64):
        cor, q = neblina(max(.02, (y + .5) / 64))
        for x, c in enumerate(TONS_CHAO): a[y, x] = np.array(cena.o.rgb(c)) * (1 - q) + np.array(cor) * q
    b = perto_pal(a); b[:39] = perto_pal(a[:39], LONGE); b[:, 4:11] = perto_pal(a[:, 4:11], FRIA); Image.fromarray(b, 'RGB').save(f'{G}/tons.png')

def fundos():
    """ceu com morros, a linha de mata la no fundo e a beira escura da frente"""
    H, W = 420, 1500; t = Tela(W, H); R = random.Random(11); t.bloco(0, 0, W, H, 'b5c6b3'); t.bloco(0, 0, W, 106, 'a4b4a2'); x = 0
    while x < W: d = R.randint(4, 14); t.bloco(x, 106, d, R.randint(0, 8), 'a4b4a2'); x += d
    for y, c, amp in ((74, 'a4b4a2', 5), (120, '8ea193', 7)):
        x, b = 0, y
        while x < W:
            d = R.randint(3, 11); b = max(y - amp, min(y + amp, b + R.randint(-2, 2))); t.bloco(x, b + 90, d, H, c)
            if R.random() < .4: t.bloco(x + R.randint(-3, 3), b + 90 - R.randint(2, 4), R.randint(1, 5), 1, c)
            x += d
    t.img().save(f'{G}/ceu.png', optimize=True)
    for nome, W, passo, e, tom in (('mata_a', 1300, (15, 34), .5, '8ea193'), ('mata_b', 1500, (20, 58), .66, '70857d')):
        o = Image.new('RGBA', (W, 130)); x = 0; R = random.Random(e)
        while x < W:
            i, px, py = grade.le(f'pinheiro_longe{R.randint(1, 3)}'); k = e * R.uniform(.75, 1.1); i = i.resize((round(i.width * k), round(i.height * k)), Image.BOX); a = np.array(i); m = a[..., 3] > 112; a[...] = 0; a[m] = (*cena.o.rgb(tom), 255); i = Image.fromarray(a, 'RGBA')
            o.alpha_composite(ImageOps.mirror(i) if R.random() < .5 else i, (min(W - i.width, x), 128 - i.height)); x += R.randint(*passo)
        limpeza.limpa(o, None, 2).save(f'{G}/{nome}.png', optimize=True)
    t = Tela(2048, H); mata.frente(t, t.w, 401, H, random.Random(9)); t.img().save(f'{G}/beira.png', optimize=True)

def _faz(q): return globals()[q[0]](*q[1:])
if __name__ == '__main__':
    import multiprocessing as mp
    T = planta(); N = ['silo', 'cabana', 'pinheiro_perto2', 'pinheiro_perto4', 'pinheiro_perto1', 'pinheiro_perto3', 'carro', 'seca', 'carroca', 'poco', 'covas']
    with mp.get_context('fork').Pool(4) as p: r = p.map(_faz, [('folha', n) for n in N] + [('fundos',), ('grama',), ('chao', T), ('tons',)], 1)
    import camera; C = camera.CAMERAS; F = dict(r[:len(N)]); json.dump(F, open(f'{G}/folhas.json', 'w'))
    perto = lambda q: 'pinheiro' not in q[0] or any(-20 < q[2] - f0 < camera.RAIA + 40 and abs(q[1] - cx) < 1100 for cx, f0, _ in C.values())
    json.dump({'larg': L, 'fundo': D, 'esc': ESC, 'grama': GRAMA, 'inicio': [1075, 312], 'raia': camera.RAIA, 'cameras': [[n, x, f] for n, (x, f, _) in C.items()], 'pe': PE, 'folhas': F, 'coisas': [q for q in T if perto(q)]}, open(f'{G}/mapa.json', 'w'), separators=(',', ':'))
    with mp.get_context('fork').Pool(4) as p: p.map(camera.pinta, C, 1)
    os.remove(f'{G}/folhas.json'); os.system(f'{sys.executable} carta.py'); print(sum(map(perto, T)), 'coisas', len(C), 'cameras', sum(os.path.getsize(f'{G}/{f}') for f in os.listdir(G)) // 1024, 'KB')
