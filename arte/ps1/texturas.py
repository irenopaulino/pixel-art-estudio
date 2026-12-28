"""Texturas da cena PS1: tudo recortado da arte ja aprovada em ../mortos, sem inventar traco novo. python3 texturas.py"""
import json, math, os, sys
sys.dont_write_bytecode = True; AQUI = os.path.dirname(os.path.abspath(__file__)); MORTOS = os.path.join(AQUI, '..', 'mortos'); os.chdir(MORTOS); sys.path.insert(0, MORTOS)
import numpy as np
from PIL import Image
import gente, andar, zumbi
from cena import Tela
from camera import ruido
S = os.path.join(AQUI, 'godot', 'arte'); gente.SEPARA = True
cor = lambda h: tuple(bytes.fromhex(h)) + (255,)
def imagem(t):
    im = t.img(); k = getattr(t, 'cab', None)
    if k:
        v, x, y, m, i = k; hw, hh, cw, ch = gente.caixa(v, 1); px, py = round(x + hw / 2 - cw / 2), round(y + hh - ch)
        for (u, z), c in gente.cabeca(v, m, i, 1).items():
            if 0 <= py + z < im.height and 0 <= px + u < im.width: im.putpixel((px + u, py + z), cor(c))
    return np.array(im.crop(im.getbbox()))
def faixa(a, y0, y1, x0, x1, larg, h, tira=0):
    """pedaco do corpo esticado linha por linha ate encher a largura: a textura nao depende da silhueta"""
    o = np.zeros((h, larg, 4), np.uint8); antes = None
    for j in range(h):
        y = min(a.shape[0] - 1, int(y0 + (j + .5) * (y1 - y0) / h)); l = a[y, x0:x1]; l = l[l[:, 3] > 0]
        if len(l) > 2 * tira + 2: l = l[tira:len(l) - tira]
        if len(l) == 0: l = antes if antes is not None else np.array([cor('33231c')], np.uint8)
        antes = l; o[j] = l[np.clip(((np.arange(larg) + .5) * len(l) / larg).astype(int), 0, len(l) - 1)]
    return o
def pele(nome, frente, costas, lado, partes):
    """folha 128x128: cada parte tem 4 paineis de 16: frente, lado, costas, lado"""
    o = np.zeros((128, 128, 4), np.uint8); o[:] = cor('33231c')
    for (X, Y, h, F, C, L) in partes:
        for n, (a, r, t) in enumerate(((frente, F, 2 if X and not Y else 1), (lado, L, 2), (costas, C, 2 if X and not Y else 1), (lado, L, 2))): o[Y:Y + h, X + n * 16:X + n * 16 + 16] = faixa(r[4] if len(r) > 4 else a, *r[:4], 16, h, t)
    return o
fr, co, frb, cob = [imagem(gente.vertical(Tela, v, m, None)) for m in (True, False) for v in ('frente', 'costas')]; la = imagem(andar.passo(Tela, 'homem', None, '', False)); lab = imagem(andar.passo(Tela, 'homem', None, '', True))
def mao_arma(o, P):
    for j in range(8):
        for i in range(8): o[64 + j, 16 + i] = cor(P[(i // 2 + (j > 5)) % 3 if i % 2 else 1])
    for j, l in enumerate(('17141f' * 16, 'a3a395' * 16, '847c73' * 16, '636463' * 16, '17141f' * 16, '3b3332' * 16, '3b3332' * 16, '17141f' * 16)):
        for i in range(16): o[64 + j, 32 + i] = cor(l[i * 6:i * 6 + 6])
    for i in range(33, 40, 2): o[65:67, i] = cor('636463')
    return o
H = pele('homem', fr, co, la, [
    (0, 0, 32, (12, 44, 3, 26), (12, 44, 0, 22), (13, 44, 0, 16)),
    (64, 0, 39, (43, 82, 0, 13), (43, 82, 0, 14), (43, 82, 0, 13)),
    (0, 32, 31, (16, 45, 0, 7, frb), (16, 45, 0, 6, cob), (16, 45, 5, 12, lab)),
    (64, 40, 14, (0, 13, 0, 31), (0, 13, 0, 25), (0, 13, 0, 21))])
bota = lambda o: [o.__setitem__((64 + j, i), cor('1b140f' if j > 5 else '544233' if 3 < i < 12 and j in (1, 2) else '3b3332' if (i * 5 + j * 3) % 11 == 0 else '33231c')) for j in range(8) for i in range(16)]; bota(H); H = mao_arma(H, ('7b3c3c', 'ab7d79', '7b3c3c')); Image.fromarray(H).save(S + '/homem.png')
zf, zc, zl = imagem(zumbi.frente(Tela, 0, False)[0]), imagem(zumbi.frente(Tela, 0, True)[0]), imagem(zumbi.desenha(Tela, zumbi.quadros()[-1])[0])
Z = pele('zumbi', zf, zc, zf, [
    (0, 0, 32, (13, 41, 7, 21), (13, 41, 7, 21), (13, 41, 14, 21)),
    (64, 0, 39, (42, 74, 5, 13), (42, 74, 5, 13), (42, 74, 15, 22)),
    (0, 32, 31, (13, 41, 0, 5), (13, 41, 0, 5), (13, 41, 0, 5)),
    (64, 40, 14, (0, 13, 5, 19), (0, 13, 5, 19), (0, 13, 16, 32, zl))])
Z[64:72, :16] = cor('33231c'); Z[70:72, :16] = cor('1b140f'); Z = mao_arma(Z, ('4a1a1c', '7b3c3c', '934a4c')); Image.fromarray(Z).save(S + '/zumbi.png')

# ---------- casa, carro, poco: recortes endireitados
m = json.load(open('godot/arte/mapa.json'))['folhas']
def peca(n): q = m[n]['q'][0]; return Image.open(f'godot/arte/c_{n}.png').convert('RGBA').crop((q[0], q[1], q[0] + q[2], q[1] + q[3]))
def salva(nome, im, fundo='17141f'):
    a = np.array(im); a[a[..., 3] < 128] = cor(fundo) if fundo else 0; a[..., 3] = np.where(a[..., 3] > 0, 255, 0); Image.fromarray(a).save(f'{S}/{nome}.png')
def endireita(im, w, h, tl, bl, br, tr): return im.transform((w, h), Image.QUAD, (*tl, *bl, *br, *tr), Image.NEAREST)
c = peca('cabana'); salva('parede', c.crop((62, 106, 262, 219)), '33231c'); t = np.array(endireita(c, 224, 64, (28, 39), (52, 100), (272, 100), (236, 39))); t[40:64, 136:186] = t[40:64, 56:106]; t[0:32, 150:206] = t[0:32, 26:82]; salva('telha', Image.fromarray(t), '33231c')      # sem o chifre e a chamine, que aqui sao modelos
salva('lateral', endireita(c, 64, 100, (17, 106), (17, 200), (60, 214), (60, 106)), '33231c'); salva('pedra', c.crop((190, 6, 212, 56)), '3b3332'); salva('viga', c.crop((66, 180, 176, 187)), '5b3c24')
k = peca('carro'); salva('carro', k, '22242b')
for n in range(1, 5): salva(f'pinheiro{n}', peca(f'pinheiro_perto{n}'), None)
salva('seca', peca('seca'), None); p = peca('poco'); salva('poco_telha', endireita(p, 72, 28, (6, 9), (1, 32), (83, 32), (78, 9)), '33231c'); salva('poco_pedra', p.crop((8, 84, 80, 98)).resize((64, 32), 0) if p.height < 110 else p.crop((10, 92, 78, 118)), '3b3332')

# ---------- chao: 48 pontos por metro, manchas grandes nas mesmas cores do jogo
N, E = 1536, 48; x, y = np.meshgrid(np.arange(N) / E, np.arange(N) / E); X, Z_ = x - 14, y - 12      # 32 m; a origem fica em (14, 12)
meio = 3.5 + .5 * np.sin(X * .33 + 1); d = np.abs(Z_ - meio) + (ruido(x * 1.1, y * 1.1, 3) - .5) * 1.1 + (ruido(x * 6, y * 5, 4) - .5) * .35
n1 = ruido(x * 2.2, y * 4.5, 5) * .6 + ruido(x * 7, y * 14, 6) * .4; n2 = ruido(x * 1.7, y * 2.6, 7) * .5 + ruido(x * 8, y * 12, 8) * .5
a = np.zeros((N, N, 4), np.uint8); a[:] = cor('70857d')
for lim, c_ in ((.36, '647571'), (.22, '4c5b5c')): a[n2 < lim] = cor(c_)
for lim, c_ in ((.68, '8ea193'),): a[n2 > lim] = cor(c_)
b = d < 1.75; a[b] = cor('544233'); b = d < 1.62; a[b] = cor('d3b48a'); a[b & (n1 > .60)] = cor('e5d0a9'); g_ = np.abs(np.abs(Z_ - meio) - .72) + (ruido(x * 1.4, y * 5, 12) - .5) * .7; a[b & (g_ < .16) & (n1 < .60)] = cor('a47254'); a[b & (n1 < .24)] = cor('a47254')      # dois trilhos de roda
s = np.hypot(X - 1.9, (Z_ - 1.4) * 1.3) + (ruido(x * 5, y * 5, 9) - .5) * .7; a[s < .5] = cor('7b3c3c'); a[s < .34] = cor('4a1a1c')
for f in np.linspace(0, 1, 90): u = np.hypot(X - 1.9 - f * 2.2, Z_ - 1.4 - f * 1.6 - .2 * math.sin(f * 6)) + (ruido(x * 7, y * 7, 11) - .5) * .16; a[u < .10] = cor('7b3c3c')
Image.fromarray(a).convert('RGB').quantize(48).save(S + '/chao.png', optimize=True)
t = np.zeros((24, 32, 4), np.uint8); R = np.random.RandomState(4)
for g in range(15):
    u, h = R.randint(8, 24), R.randint(9, 23); vai = R.uniform(-.5, .5); q = cor(('425359', '4c5b5c', '70857d', '647571')[g % 4])
    for j in range(h):
        i = int(u + vai * j * (j / h)); t[23 - j, np.clip(i, 0, 31)] = q
        if j < h * .5: t[23 - j, np.clip(i + 1, 0, 31)] = q
Image.fromarray(t).save(S + '/mato.png'); print(sorted(os.listdir(S)))
