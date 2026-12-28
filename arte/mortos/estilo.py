"""Mede se uma peca pertence ao mesmo desenho das outras. Regras em ESTILO.md.
python3 estilo.py            todas as pecas, os personagens e, se existir aqui, a referencia aprovada
Colunas: preto e claro (% dos pontos), luz (escuro/meio/claro), cor (saturacao media), mancha (tamanho medio, em pontos, do grupo de mesma cor), risco (comprimento medio do grupo deitado e de pe), borda (% do contorno que e escuro)"""
import os, sys
import numpy as np
from PIL import Image
from scipy import ndimage as N
D = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, D)
PAL = np.array([[int(c[i:i + 2], 16) for i in (0, 2, 4)] for c in open(D + '/trava.txt').read().split() if len(c) == 6 and all(k in '0123456789abcdef' for k in c)])
def mede(im):
    a = np.array(im.convert('RGBA')).astype(int); ha = np.pad(a[..., 3] > 0, 1); q = np.pad(((a[..., None, :3] - PAL) ** 2).sum(-1).argmin(-1), 1); rgb = PAL[q]; q = np.where(ha, q, -1)
    l = (rgb @ [.299, .587, .114]); L = l[ha]; mx, mn = rgb.max(-1), rgb.min(-1); g = sum(N.label(q == c, np.ones((3, 3)))[1] for c in np.unique(q[ha])); n = ha.sum()
    borda = ha & ~(np.roll(ha, 1, 0) & np.roll(ha, -1, 0) & np.roll(ha, 1, 1) & np.roll(ha, -1, 1)); r = lambda e: n / (ha & (np.roll(q, 1, e) != q)).sum()
    return {'preto': 100 * (L < 34).mean(), 'claro': 100 * (L > 120).mean(), 'p10': np.percentile(L, 10), 'p50': np.percentile(L, 50), 'p90': np.percentile(L, 90), 'cor': 100 * ((mx - mn) / np.maximum(mx, 1))[ha].mean(), 'mancha': n / g, 'deitado': r(1), 'pe': r(0), 'borda': 100 * (l[borda] < 48).mean()}
def pecas():
    import grade
    if os.path.exists(D + '/referencia.jpg'):
        r = Image.open(D + '/referencia.jpg'); yield from ((f'REF {n}', r.crop(b)) for n, b in (('barril', (165, 542, 206, 592)), ('poste', (118, 300, 131, 580)), ('transformador', (139, 264, 174, 318)), ('homem', (342, 510, 366, 556)), ('casaco', (268, 505, 288, 560)), ('lenha', (236, 542, 266, 580)), ('pinheiro', (560, 160, 680, 400))))
    for n, w, h, col, L in (('homem', 96, 140, 32, (2, 33, 50)), ('zumbi', 130, 104, 22, (3, 30))):
        i = Image.open(f'{D}/godot/arte/{n}0.png').convert('RGBA'); yield from ((f'{n} {c}', i.crop((c % col * w, c // col * h, c % col * w + w, c // col * h + h))) for c in L)
    for f in sorted(os.listdir(D + '/desenhos')): yield f[:-4], grade.le(f[:-4])[0]
if __name__ == '__main__':
    print(f"{'peca':18}preto claro    luz        cor mancha risco     borda")
    for n, i in pecas(): m = mede(i); print(f"{n:18}{m['preto']:4.0f}{m['claro']:6.0f}  {m['p10']:3.0f}/{m['p50']:3.0f}/{m['p90']:3.0f} {m['cor']:5.0f}{m['mancha']:7.1f} {m['deitado']:4.1f} {m['pe']:4.1f} {m['borda']:6.0f}")
