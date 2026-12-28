"""Gera a arte do jogo de teste em arte/mortos/jogo/arte. Uso: python3 arte/mortos/jogo.py
Mundo largo em camadas; os pinheiros sao poucos modelos repetidos e espelhados."""
import os, random, json, math
from PIL import Image, ImageOps
import cena, mata, andar, zumbi
from cena import Tela, D
S = D + '/jogo/arte'; os.makedirs(S, exist_ok=True)
MUNDO, VISTA, ALTO, H = 1240, 760, 90, 420                  # ALTO = folga em cima para tela em pe
larg = lambda f: int(max(VISTA + (MUNDO - VISTA) * f, MUNDO * f)) + 2
info = {'mundo': MUNDO, 'alto': ALTO, 'camadas': []}
def salva(im, nome, f): im.save(f'{S}/{nome}.png', optimize=True); info['camadas'].append([nome, f])

R = random.Random(11); L = larg(.06); t = Tela(L, H)
t.bloco(0, 0, L, H, 'b5c6b3'); t.bloco(0, 0, L, ALTO + 16, 'a4b4a2')
x = 0
while x < L: d = R.randint(4, 14); t.bloco(x, ALTO + 16, d, R.randint(0, 8), 'a4b4a2'); x += d
for y, c, amp in ((74, 'a4b4a2', 5), (120, '8ea193', 7)):
    x, b = 0, y
    while x < L:
        d = R.randint(3, 11); b = max(y - amp, min(y + amp, b + R.randint(-2, 2))); t.bloco(x, b + ALTO, d, H, c)
        if R.random() < .4: t.bloco(x + R.randint(-3, 3), b + ALTO - R.randint(2, 4), R.randint(1, 5), 1, c)
        x += d
salva(t.img(), 'ceu', .06)

def mata_camada(nome, f, modelos, y, lugares, *k):
    M = [mata.pinheiro2(Tela, w, h, *k[:3], k[3] + i, *k[4:]).img() for i, (w, h) in enumerate(modelos)]
    im = Image.new('RGBA', (larg(f), H))
    for n, x in enumerate(lugares):
        m = M[(n * 3 + n // 4) % len(M)]; m = ImageOps.mirror(m) if n % 5 in (1, 2) else m
        q = Image.new('RGBA', im.size); q.paste(m, (x - m.width // 2, y + ALTO - m.height), m); im = Image.alpha_composite(im, q)
    im.paste(cena.o.rgb(k[0]) + (255,), (0, y + ALTO - 2, im.width, H)); salva(im, nome, f)
def espalha(w, a, b, s):
    r, x, l = random.Random(s), 8, []
    while x < w: l.append(x); x += r.randint(a, b)
    return l
mata_camada('longe', .18, [(52, 128), (46, 104), (56, 142), (60, 166)], 262, espalha(larg(.18), 22, 54, 1), '8ea193', '8ea193', [], 20)
mata_camada('meio', .34, [(70, 152), (62, 118), (74, 176), (84, 196)], 264, espalha(larg(.34), 30, 92, 2), '70857d', '647571', [], 40, '8ea193')
F = larg(.55); mata_camada('perto', .55, [(100, 206), (110, 236), (98, 214), (120, 250)], 266, [x for x in espalha(F, 46, 130, 7)], '425359', '333a3c', [], 60, '647571')
F = larg(.8); mata_camada('frente', .8, [(130, 262), (104, 196), (190, 322), (190, 334)], 268, [4, 74, 130, 330, 392, 640, 700, 960, 1022, 1080, F - 10], '22242b', '17141f', ['333a3c', '4c5b5c', '425359', '647571'], 80, '425359')

C, t, CX = random.Random(21), Tela(MUNDO, H), 420
Y = lambda l: [v + ALTO for v in l]
cima, baixo = Y(mata.onda(C, MUNDO, 275, 5)), Y(mata.onda(C, MUNDO, 296, 5)); m = CX + 189
trilha = [c - int(9 * max(0, 1 - abs(x - m) / 36) ** .5) for x, c in enumerate(cima)]
for x in range(CX + 14, CX + 240): trilha[x] = max(trilha[x], 266 + ALTO) if abs(x - m) < 36 else trilha[x]
mata.tufos(t, trilha, ((22, 16, ('333a3c', '425359')), (17, 13, ('425359', '4c5b5c')), (12, 11, ('4c5b5c', '647571'))), C)
for x in range(MUNDO): t.bloco(x, trilha[x] - 20, 1, 9, '4c5b5c'); t.bloco(x, trilha[x] - 12, 1, 14, '647571')
t.cola(mata.cabana2(Tela), CX, 80 + ALTO)
mata.areia(t, trilha, baixo, C)
mata.tufos(t, trilha, ((6, 9, ('647571', '70857d', '70857d')), (3, 7, ('70857d', '8ea193')), (0, 5, ('8ea193', '8ea193', 'a4b4a2')), (-2, 3, ('a4b4a2', 'b5c6b3'))), C, .93, lambda x: abs(x - m) < 31)
ilha = [y + 8 + int(5 * abs((x % 97) / 48 - 1)) for x, y in enumerate(baixo)]
mata.tufos(t, ilha, ((3, 7, ('a4b4a2', '8ea193')), (0, 6, ('8ea193', '70857d', 'a4b4a2')), (-3, 5, ('70857d', '647571'))), C, .9)
for x in range(MUNDO): t.bloco(x, ilha[x] + 5, 1, H, '647571')
salva(t.img(), 'chao', 1)
t = Tela(larg(1.15), H); mata.frente(t, t.w, 311 + ALTO, H, random.Random(9)); salva(t.img(), 'beira', 1.15)

# homem.png: 0-7 andando com a pistola baixa, 8 parado; segunda linha igual sem bracos, para a mira ir por cima. Pe na linha 90
im = Image.new('RGBA', (576, 184))
for i in range(9):
    for l, b in enumerate((True, False)): q = andar.passo(Tela, 'homem', i if i < 8 else None, 'pistola', b).img(); im.paste(q, (i * 64 + 2, l * 92 + 2), q)
im.save(S + '/homem.png', optimize=True)
info['sobe'] = [round(1.4 * abs(math.sin(2 * math.pi * i / 8))) for i in range(8)] + [1]
G = list(range(-55, 61, 5)); im = Image.new('RGBA', (96 * len(G), 140)); info['mira'] = {'de': -55, 'passo': 5, 'cano': []}
for i, a in enumerate(G): t, b = andar.mira(Tela, a); q = t.img(); im.paste(q, (i * 96, 0), q); info['mira']['cano'].append([b[0] - 30, b[1] - 88])
im.save(S + '/mira.png', optimize=True)
Q = zumbi.quadros(); im = Image.new('RGBA', (zumbi.LX * len(Q), zumbi.LY)); info['zumbi'] = []
for i, p in enumerate(Q): t, c = zumbi.desenha(Tela, p); q = t.img(); im.paste(q, (i * zumbi.LX, 0), q); info['zumbi'].append([v - (60, 100)[n % 2] for n, v in enumerate(c)])
im.save(S + '/zumbi.png', optimize=True)
json.dump(info, open(S + '/mundo.json', 'w')); print(sum(os.path.getsize(S + '/' + f) for f in os.listdir(S)) // 1024, 'KB')
