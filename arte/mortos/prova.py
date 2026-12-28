"""Cena de prova: todo o cenario desenhado junto com os personagens. Uso: python3 prova.py SAIDA.png"""
import sys, random
from PIL import Image, ImageOps
import cena, grade, mata
from cena import Tela
W, H, CH = 1420, 372, 306; o = Image.new('RGBA', (W, H)); R = random.Random(4)
t = Tela(W, H); t.bloco(0, 0, W, H, 'b5c6b3')
for y, c, a in ((44, 'a4b4a2', 5), (118, '8ea193', 7)):
    b = y
    for x in range(0, W, 7): b = max(y - a, min(y + a, b + R.randint(-2, 2))); t.bloco(x, b, 7, H, c); R.random() < .4 and t.bloco(x, b - 3, R.randint(1, 5), 1, c)
o.alpha_composite(t.img())
def poe(d, x, y, vira=False):
    i, ax, ay = d
    if vira: i = ImageOps.mirror(i); ax = i.width - 1 - ax
    q = Image.new('RGBA', o.size); q.paste(i, (x - ax, y - ay), i); o.alpha_composite(q)
def fila(y, xs, mods):
    M = [grade.le(m) for m in mods]
    for n, x in enumerate(xs): poe(M[(n * 3 + n // 4) % len(M)], x + R.randint(-9, 9), y, n % 3 == 1)
def chao(y, tons): g = Tela(W, H); b = mata.onda(R, W, y, 3); mata.tufos(g, b, ((0, 9, tons), (-6, 7, tons[1:])), R); [g.bloco(x, b[x] + 5, 1, H, tons[-1]) for x in range(W)]; o.alpha_composite(g.img())
fila(252, range(-10, W, 58), ('pinheiro_longe1', 'pinheiro_longe2', 'pinheiro_longe3')); chao(246, ('70857d', '70857d'))
fila(262, range(-20, W, 104), ('pinheiro_meio1', 'pinheiro_meio2', 'pinheiro_meio3')); chao(256, ('425359', '4c5b5c', '4c5b5c'))
fila(274, (18, 236, 470, 800, 1060, 1390), ('pinheiro_perto1', 'pinheiro_perto2', 'pinheiro_perto3', 'pinheiro_perto4')); chao(268, ('333a3c', '425359', '425359'))
C = random.Random(21); t = Tela(W, H); cima, baixo = mata.onda(C, W, 288, 4), mata.onda(C, W, 332, 5)
mata.tufos(t, cima, ((18, 14, ('425359', '4c5b5c')), (12, 11, ('4c5b5c', '647571'))), C); [t.bloco(x, cima[x] - 14, 1, 16, '647571') for x in range(W)]; o.alpha_composite(t.img())
for d, x, y, v in (('silo', 1290, 288, 0), ('seca', 206, 284, 0), ('covas', 30, 292, 0), ('cabana', 560, 290, 0), ('carroca', 296, 302, 0), ('carro', 812, 300, 0), ('poco', 1120, 302, 0)): poe(grade.le(d), x, y, v)
t = Tela(W, H); mata.areia(t, [c + 10 for c in cima], baixo, C); mata.tufos(t, [c + 10 for c in cima], ((6, 9, ('647571', '70857d', '70857d')), (3, 7, ('70857d', '8ea193')), (0, 5, ('8ea193', '8ea193', 'a4b4a2'))), C, .86, lambda x: 674 < x < 732); o.alpha_composite(t.img())
def gente(arq, cel, w, h, col, px, py, x, y): i = Image.open(arq).convert('RGBA').crop((cel % col * w, cel // col * h, cel % col * w + w, cel // col * h + h)); q = Image.new('RGBA', o.size); q.paste(i, (x - px, y - py), i); o.alpha_composite(q)
A = 'godot/arte/'; gente(A + 'homem0.png', 16, 96, 140, 32, 40, 118, 782, 318); gente(A + 'zumbi0.png', 3, 130, 104, 22, 60, 100, 640, 318); gente(A + 'zumbi0.png', 9, 130, 104, 22, 60, 100, 130, 320)
t = Tela(W, H); mata.frente(t, W, 340, H, random.Random(9)); o.alpha_composite(t.img())
o.convert('RGB').resize((W * 2, H * 2), 0).save(sys.argv[1])
