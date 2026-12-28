"""Gera a arte do jogo de teste em arte/mortos/jogo/arte. Uso: python3 arte/mortos/jogo.py
Mundo largo em camadas; os pinheiros sao poucos modelos repetidos e espelhados."""
import os, random, json, math
from PIL import Image, ImageOps
import numpy as np
import cena, mata, andar, zumbi, gente, limpeza
from materiais import neblina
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

def mata_camada(nome, f, modelos, y, lugares, tons, semente, piso=None):
    M = [mata.pinheiro3(Tela, w, h, tons, semente + i, nu).img() for i, (w, h, nu) in enumerate(modelos)]
    im = Image.new('RGBA', (larg(f), H))
    for n, x in enumerate(lugares):
        m = M[(n * 3 + n // 4) % len(M)]; m = ImageOps.mirror(m) if n % 5 in (1, 2) else m
        q = Image.new('RGBA', im.size); q.paste(m, (x - m.width // 2, y + ALTO - m.height), m); im = Image.alpha_composite(im, q)
    im.paste(cena.o.rgb(tons[1]) + (255,), (0, y + ALTO - 2, im.width, H))
    if piso:                                                # chao da mata subindo para o fundo: e onde os zumbis pisam
        r, g = random.Random(semente), Tela(im.width, H); b = [v + ALTO for v in mata.onda(r, im.width, piso[0], 3)]
        mata.tufos(g, b, ((0, 9, piso[1]), (-6, 7, piso[1][1:])), r)
        for x in range(im.width): g.bloco(x, b[x] + 5, 1, H, piso[1][-1])
        for _ in range(im.width // 5): x = r.randint(0, im.width - 9); g.bloco(x, b[x] + r.randint(8, 26), r.randint(4, 14), r.randint(1, 2), r.choice(piso[1]))
        im = Image.alpha_composite(im, g.img())
    salva(im, nome, f)
def espalha(w, a, b, s):
    r, x, l = random.Random(s), 8, []
    while x < w: l.append(x); x += r.randint(a, b)
    return l
# modelo: largura, altura, quanto do tronco fica nu embaixo. tons: escuro, folhagem, luz em cima do galho, tronco
mata_camada('longe', .18, [(58, 128, .05), (50, 100, .05), (64, 150, .07), (72, 172, .08)], 262, espalha(larg(.18), 24, 58, 1), ('8ea193', '8ea193', '8ea193', '8ea193'), 20)
mata_camada('meio', .34, [(82, 156, .06), (70, 118, .05), (90, 184, .08), (100, 206, .1)], 264, espalha(larg(.34), 34, 96, 2), ('647571', '70857d', '70857d', '647571'), 40, piso=(231, ('647571', '70857d', '70857d')))
F = larg(.55); mata_camada('perto', .55, [(114, 214, .1), (124, 246, .12), (94, 168, .06), (134, 262, .14)], 266, [x for x in espalha(F, 56, 138, 7)], ('333a3c', '425359', '4c5b5c', '333a3c'), 60, piso=(241, ('425359', '4c5b5c', '4c5b5c')))
F = larg(.8); mata_camada('frente', .8, [(160, 300, .16), (126, 214, .09), (200, 352, .2), (192, 344, .18)], 268, [4, 92, 330, 404, 640, 716, 960, 1050, F - 10], ('17141f', '22242b', '333a3c', '22242b'), 80, piso=(258, ('333a3c', '425359', '425359')))

C, t, CX = random.Random(21), Tela(MUNDO, H), 420
Y = lambda l: [v + ALTO for v in l]
cima, baixo = Y(mata.onda(C, MUNDO, 275, 5)), Y(mata.onda(C, MUNDO, 296, 5)); m = CX + 189
trilha = [c - int(9 * max(0, 1 - abs(x - m) / 36) ** .5) for x, c in enumerate(cima)]
for x in range(CX + 14, CX + 240): trilha[x] = max(trilha[x], 266 + ALTO) if abs(x - m) < 36 else trilha[x]
mata.tufos(t, trilha, ((22, 16, ('333a3c', '425359')), (17, 13, ('425359', '4c5b5c')), (12, 11, ('4c5b5c', '647571'))), C)
for x in range(MUNDO): t.bloco(x, trilha[x] - 20, 1, 9, '4c5b5c'); t.bloco(x, trilha[x] - 12, 1, 14, '647571')
t.cola(mata.cabana2(Tela), CX, 80 + ALTO)
salva(t.img(), 'fundo', 1); t = Tela(MUNDO, H)
mata.areia(t, trilha, baixo, C)
mata.tufos(t, trilha, ((6, 9, ('647571', '70857d', '70857d')), (3, 7, ('70857d', '8ea193')), (0, 5, ('8ea193', '8ea193', 'a4b4a2')), (-2, 3, ('a4b4a2', 'b5c6b3'))), C, .93, lambda x: abs(x - m) < 31)
ilha = [y + 8 + int(5 * abs((x % 97) / 48 - 1)) for x, y in enumerate(baixo)]
mata.tufos(t, ilha, ((3, 7, ('a4b4a2', '8ea193')), (0, 6, ('8ea193', '70857d', 'a4b4a2')), (-3, 5, ('70857d', '647571'))), C, .9)
for x in range(MUNDO): t.bloco(x, ilha[x] + 5, 1, H, '647571')
salva(t.img(), 'chao', 1)
t = Tela(larg(1.15), H); mata.frente(t, t.w, 311 + ALTO, H, random.Random(9)); salva(t.img(), 'beira', 1.15)

info['trilha'] = [v - ALTO for v in trilha[::8]]
PAL = Image.new('P', (1, 1)); q = [v for c in sorted(cena.PAL) for v in cena.o.rgb(c)]; PAL.putpalette((q * 9)[:768])
info['escalas'] = [1, .96, .92, .88, .84, .8, .76, .72, .68, .64, .58, .52, .46, .4, .35, .3, .26]

TRAB, DADOS = [], {}
def folhas(nome, quadros, w, h, colunas, ate, cabs=None, rostos=None):
    """uma folha por distancia: ja menor, com neblina e so com cores da paleta. Celula sempre do mesmo tamanho relativo"""
    info[nome] = {'w': w, 'h': h, 'col': colunas}
    TRAB.extend((nome, n, e, len(quadros)) for n, e in enumerate(info['escalas'][:ate])); DADOS[nome] = quadros, w, h, colunas, cabs, rostos
def folha(t):
    """uma folha: cada uma roda num processo, porque nenhuma depende da outra"""
    nome, n, e, _ = t; quadros, w, h, colunas, cabs, rostos = DADOS[nome]
    if 1:
        nevoa, q = neblina(e); tinta = lambda k, q: tuple(round(m + (n - m) * q) for m, n in zip(cena.o.rgb(k), nevoa))
        a, b = round(w * e), round(h * e); im = Image.new('RGBA', (a * colunas, b * -(-len(quadros) // colunas))); fixo = np.zeros(im.size[::-1], bool)
        for i, m in enumerate(quadros):
            m = m if e == 1 else m.convert('RGBa').resize((a, b), Image.BOX).convert('RGBA'); al = m.getchannel('A').point(lambda v: 255 if v > 110 else 0); c = m.convert('RGB')
            if q: c = Image.blend(c, Image.new('RGB', c.size, nevoa), q)
            if e < 1: c = c.quantize(palette=PAL, dither=0).convert('RGB')
            if cabs and cabs[i]:                            # cabeca inteira por cima, com a mesma neblina: o rosto e sempre o mesmo
                v, x, y, mec, inc = cabs[i]; hw, hh, cw, ch = gente.caixa(v, e); px, py = (x + hw / 2) * e - cw / 2, (y + hh) * e - ch
                for (u, z), k in gente.cabeca(v, mec, inc, e).items():
                    X, Y = round(px) + u, round(py) + z
                    if 0 <= X < a and 0 <= Y < b: c.putpixel((X, Y), tinta(k, q)); al.putpixel((X, Y), 255)
            im.paste(c, (i % colunas * a, i // colunas * b), al); X0, Y0 = i % colunas * a, i // colunas * b
            if cabs and cabs[i]:                            # rosto e do carimbo: nao se limpa
                for u, z in gente.cabeca(v, mec, inc, e): 0 <= round(px) + u < a and 0 <= round(py) + z < b and fixo.__setitem__((Y0 + round(py) + z, X0 + round(px) + u), True)
            for hx, hy, hr in (rostos[i] if rostos else ()):
                y0, x0 = np.ogrid[:b, :a]; fixo[Y0:Y0 + b, X0:X0 + a] |= (x0 - hx * e) ** 2 + (y0 - hy * e) ** 2 < (hr * e) ** 2
        im = limpeza.limpa(limpeza.economiza(im, fixo), fixo, 3, silhueta=not rostos)
        im.save(f'{S}/{nome}{n}.png', optimize=True)

# homem: celula 96x140, pe em (40, 118). A ordem das vistas vai no json
gente.SEPARA = True
import acao; N = gente.PASSOS                                 # quadros de um ciclo andando
def cel(t, dx, dy):
    c = Tela(96, 140); c.cola(t, dx, dy); k = getattr(t, 'cab', None); c.cab = k and (k[0], k[1] + dx, k[2] + dy, *k[3:]); return c
def lado(i, b): return cel(andar.passo(Tela, 'homem', i if i < N else None, 'pistola', b), 10, 31)
def vert(v, m, i): return cel(gente.vertical(Tela, v, m, i / N if i < N else None), 11, 21)
def pernas(v, i): return cel(andar.passo(Tela, 'homem', i if i < N else None, '', False, 'pernas'), 10, 31) if v == 'lado' else cel(gente.vertical(Tela, v, True, i / N if i < N else None, 'pernas'), 11, 21)
info['sobe'] = [gente.sobe(i / N) for i in range(N)] + [2]; info['passos'], info['corre'], info['soco'] = N, acao.CORRE, acao.SOCO
Q, V = [], {}
def poe(nome, l): V[nome] = len(Q); Q.extend(l)
poe('lado', [lado(i, True) for i in range(N + 1)])
for v in ('frente', 'costas'):
    poe(v, [vert(v, False, i) for i in range(N + 1)])
for v in ('lado', 'frente', 'costas'): poe(v + 'M', [pernas(v, i) for i in range(N + 1)])        # mirando: pernas aqui, tronco e bracos na folha do giro
poe('ladoC', [acao.corre(Tela, i) for i in range(acao.CORRE)])
for v in ('frente', 'costas'): poe(v + 'C', [cel(gente.vertical(Tela, v, False, i / acao.CORRE, corre=True), 11, 21) for i in range(acao.CORRE)])
for g in (0, 1): poe(f'soco{g}', [acao.soco(Tela, i, g) for i in range(acao.SOCO)])
info['mira'] = {}; B = []
for v, de, ate, p in (('lado', -80, 80, 2), ('costas', -40, 96, 2), ('frente', -100, 40, 2)):
    G = [andar.mira(Tela, a, v) for a in range(de, ate + 1, p)]
    info['mira'][v] = {'ini': len(B), 'de': de, 'passo': p, 'eixo': [e for _, _, e in G], 'fora': andar.FORA, 'cano': [b for _, b, _ in G]}; B += [t for t, _, _ in G]
info['vistas'] = V; folhas('braco', [t.img() for t in B], 96, 140, 32, 12, [t.cab for t in B])
folhas('homem', [t.img() for t in Q], 96, 140, 32, 12, [t.cab for t in Q])

# zumbi: o comeco de cada movimento vai em info['z']. Pe em (60, 100)
A = zumbi.ANDA; F = [zumbi.desenha(Tela, p) for p in zumbi.quadros()]; z = {'n': A, 'anda': 0, 'ataque': A, 'nataque': zumbi.ATAQUE, 'ferido': A + zumbi.ATAQUE, 'nferido': zumbi.FERIDO, 'vindo': len(F), 'indo': len(F) + A, 'rasteja': len(F) + 2 * A}; info['z'] = z
F += [zumbi.frente(Tela, i, v) for v in (False, True) for i in range(A)] + [zumbi.desenha(Tela, p) for p in zumbi.rasteja()]
info['juntas'] = [[v - (60, 100)[n % 2] for n, v in enumerate(c)] for _, c in F]
folhas('zumbi', [t.img() for t, _ in F], 130, 104, 22, 17, rostos=[[(c[0], c[1], 9)] for _, c in F])
info['ossos'] = [getattr(t, 'ossos', None) for t, _ in F]     # ombro, quadril, nuca, cotovelo e mao de tras, joelho e pe de tras, joelho e pe de perto, cotovelo e mao de perto, giro da cabeca
info['peca'] = [22, 22]
folhas('zumbi_peca', [t.img() for t in zumbi.pecas(Tela)], 44, 64, 10, 17); folhas('homem_peca', [t.img() for t in andar.pecas(Tela)], 44, 64, 11, 12)
import multiprocessing as mp
with mp.get_context('fork').Pool(max(1, (os.cpu_count() or 2) - 1)) as p: p.map(folha, sorted(TRAB, key=lambda t: -t[2] * t[3]), 1)
json.dump(info, open(S + '/mundo.json', 'w')); print(sum(os.path.getsize(S + '/' + f) for f in os.listdir(S)) // 1024, 'KB')

import shutil                                                # o projeto da Godot usa as mesmas folhas
G = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'godot', 'arte'); os.makedirs(G, exist_ok=True)
for f in os.listdir(S):
    if f[:-4] not in [c[0] for c in info['camadas']]: shutil.copy(os.path.join(S, f), G)

import aperta; aperta.aperta(G)
