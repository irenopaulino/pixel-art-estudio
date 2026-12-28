"""O mapa que o heroi carrega: papel velho dobrado, tudo desenhado a caneta nas cores da paleta. python3 carta.py
carta.png = 1 ponto a cada 8 do mundo. cartinha.png = 1 a cada 36, para o canto da tela. Para cima no papel = para o fundo da mata."""
import math, random
import numpy as np
from PIL import Image
import mapa
from camera import ruido
G = mapa.G; L, D = 3600, 2000; M = 14                       # M = beirada do papel
cor = lambda h: tuple(int(h[i:i + 2], 16) for i in (0, 2, 4)) + (255,)
PAPEL, MANCHA, DOBRA, TINTA, TINTA2, SANGUE = map(cor, ('e5d0a9', 'd3b48a', 'a47254', '33231c', '5b3c24', '7b3c3c'))
DESENHO = {
'cabana': '''
.......KK....
...KKKKKKKK..
..K........K.
.K..K.K.K...K
KKKKKKKKKKKKK
.K.........K.
.K.KKK.KKK.K.
.K.KKK.K.K.K.
.K.....K.K.K.
.KKKKKKKKKKK.''',
'silo': '''
....K....
..KK.KK..
.K.....K.
KKKKKKKKK
K...K...K
KKKKKKKKK
K...K...K
KKKKKKKKK
K..KKK..K
K..KKK..K
KKKKKKKKK''',
'poco': '''
...K...
..K.K..
.KKKKK.
.K...K.
.K...K.
KKKKKKK
K.K.K.K
KKKKKKK''',
'carro': '''
...KKKK....
..K..K.K...
KKKKKKKKKKK
K.........K
KKKKKKKKKKK
.KK.....KK.''',
'covas': '''
..K....K.
.KKK..KKK
..K....K.
..K....K.
.KKK..KKK''',
'carroca': '''
K.......
KKKKKKKK
K.K.K.KK
KKKKKKKK
.KK.....
K..K....
.KK.....''',
'seca': '''
K..K..K
.K.K.K.
..KKK.K
K..K.K.
.KKKK..
...K...
...K...
..KKK..'''}

def papel(w, h, R):
    x, y = np.meshgrid(np.arange(w), np.arange(h)); a = np.zeros((h, w, 4), np.uint8); a[:] = PAPEL; n = ruido(x / 23., y / 15., 5) * .6 + ruido(x / 6., y / 4., 6) * .4
    b = np.minimum(np.minimum(x, w - 1 - x), np.minimum(y, h - 1 - y)); a[n + np.clip(9 - b, 0, 9) * .035 > .66] = MANCHA; a[n + np.clip(5 - b, 0, 5) * .07 > .84] = DOBRA
    a[b < 3 * ruido(x / 7., y / 7., 8) + 1.2 * ruido(x / 2., y / 2., 9)] = 0
    for k in (w // 3, 2 * w // 3): a[:, k][(a[:, k, 3] > 0) & (ruido(y[:, k] / 5., y[:, k] * 0. + k, 3) > .3)] = DOBRA
    a[h // 2][(a[h // 2, :, 3] > 0) & (ruido(x[h // 2] / 5., x[h // 2] * 0., 4) > .3)] = DOBRA; return a

def risca(a, P, c, larga):
    for (x0, y0), (x1, y1) in zip(P, P[1:]):
        n = int(max(abs(x1 - x0), abs(y1 - y0)) * 2) + 1
        for i in range(n + 1):
            x, y = x0 + (x1 - x0) * i / n, y0 + (y1 - y0) * i / n; x, y = int(round(x - larga / 2 + .5)), int(round(y - larga / 2 + .5))
            for v in range(larga):
                for u in range(larga):
                    if 0 <= y + v < a.shape[0] and 0 <= x + u < a.shape[1] and a[y + v, x + u, 3]: a[y + v, x + u] = c
def curva(P):
    """a mesma estrada do chao, com as quinas arredondadas"""
    for _ in range(3): P = [P[0]] + [q for a, b in zip(P, P[1:]) for q in ((a[0] * .75 + b[0] * .25, a[1] * .75 + b[1] * .25), (a[0] * .25 + b[0] * .75, a[1] * .25 + b[1] * .75))] + [P[-1]]
    return P

def carta():
    R = random.Random(9); w, h = L // 8 + 2 * M, D // 8 + 2 * M; a = papel(w, h, R); P = lambda x, f: (M + x / 8, M + (D - f) / 8); lugar = [P(x + (100 if t == 'cabana' else 120 if t == 'carro' else 0), f) for t, x, f, _ in mapa.LUGARES]
    for y in range(M + 4, h - M, 11):                       # mata: pinheirinhos de caneta
        for x in range(M + 2, w - M, 10):
            X, Y = x + R.randint(-3, 3), y + R.randint(-3, 3); mx, mf = (X - M) * 8, D - (Y - M) * 8
            if float(mapa.dist_estrada(mx, mf)) < 95 or float(mapa.clareira(mx, mf)) < 1.05 or R.random() < .16 or any(abs(X - u) < 15 and -6 < Y - v < 16 or abs(X - u) < 12 and abs(Y - v) < 12 for u, v in lugar): continue
            c = TINTA2 if R.random() < .7 else DOBRA; t = R.randint(3, 4)
            for i in range(t + 2):
                l = 0 if i == 0 else 1 if i in (1, 2) else 2 if i < t + 1 else 0
                for u in {-l, l} | ({0} if i in (0, t + 1) else set()) | (set(range(-l, l + 1)) if i == t else set()):
                    if a[min(h - 1, Y - 6 + i), min(w - 1, X + u), 3]: a[Y - 6 + i, X + u] = c
    E = [[P(*q) for q in curva(e)] for e in mapa.ESTRADA]
    for e in E: risca(a, e, TINTA, 5)
    for e in E: risca(a, e, MANCHA, 3)
    for (t, *_), (x, y) in zip(mapa.LUGARES, lugar):
        d = DESENHO[t].strip('\n').split('\n'); x, y = round(x) - len(d[0]) // 2, round(y) - len(d) + 3
        if t in ('cabana', 'silo'): x -= 0
        for j, l in enumerate(d):
            k = [i for i, c in enumerate(l) if c == 'K']
            for i in range(k[0], k[-1] + 1): a[y + j, x + i] = TINTA if l[i] == 'K' else PAPEL
    for x, y, r in ((52, 66, 6), (366, 128, 5), (236, 92, 4)):   # pingos de sangue seco no papel
        for _ in range(r * 9):
            u, v = R.gauss(0, r * .5), R.gauss(0, r * .4); X, Y = round(x + u), round(y + v)
            if a[Y, X, 3]: a[Y, X] = SANGUE; a[Y, X + 1] = SANGUE if R.random() < .5 else a[Y, X + 1]
    Image.fromarray(a, 'RGBA').save(f'{G}/carta.png', optimize=True)

def cartinha():
    k = 36; w, h = L // k, D // k + 1; x, y = np.meshgrid(np.arange(w) * k + k / 2, D - (np.arange(h) * k + k / 2)); a = np.zeros((h, w, 4), np.uint8); a[:] = cor('333a3c'); a[ruido(x / 90, y / 60, 2) > .62] = cor('425359'); a[mapa.clareira(x, y) < 1] = cor('647571')
    a[mapa.dist_estrada(x, y) < 30] = cor('d3b48a')
    for t, X, f, _ in mapa.LUGARES:
        if t in ('cabana', 'silo'): i, j = int((X + (100 if t == 'cabana' else 0)) / k), int((D - f) / k); a[j - 2:j, i - 1:i + 2] = cor('934a4c' if t == 'cabana' else 'a3a395')
        elif t == 'covas': a[int((D - f) / k), int(X / k)] = cor('17141f')
    Image.fromarray(a, 'RGBA').save(f'{G}/cartinha.png', optimize=True)
NOMES = [('Cabana', 930, 366, -15), ('Carro na estrada', 2330, 392, -14), ('Silos', 3095, 985, -14), ('Cemitério', 580, 1560, -25), ('Encruzilhada', 1850, 1320, -28), ('Trilha norte', 2330, 1800, 0), ('Subida', 1600, 700, 0)]      # nome, x, f, quanto desce no papel
if __name__ == '__main__':
    import json; carta(); cartinha(); j = json.load(open(f'{G}/mapa.json')); j['nomes'] = NOMES; json.dump(j, open(f'{G}/mapa.json', 'w'), separators=(',', ':'))
