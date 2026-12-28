"""Limpeza de pixel, na grade nativa: tira pixel orfao, farpa, dente e pedaco solto. So troca um ponto por uma cor que ja encosta nele: nao mistura cor, nao borra, nao cria tom novo.
python3 limpeza.py     mede toda a arte"""
import numpy as np
from PIL import Image
from scipy import ndimage as N
V4 = ((0, 1), (0, -1), (1, 0), (-1, 0)); V8 = V4 + ((1, 1), (1, -1), (-1, 1), (-1, -1)); TUDO = np.ones((3, 3), int)

def _abre(im): a = np.array(im.convert('RGBA')).astype(np.int64); return np.pad(np.where(a[..., 3] > 0, a[..., 0] << 16 | a[..., 1] << 8 | a[..., 2], -1), 1, constant_values=-1)
def _viz(c, L): return np.stack([np.roll(c, d, (0, 1)) for d in L])
def _maioria(c):
    v = _viz(c, V4); n = np.stack([(v == k).sum(0) * (k >= 0) for k in v]); return np.take_along_axis(v, n.argmax(0)[None], 0)[0]
def _pontos(c):
    """mascaras: orfao de cor, farpa e dente na silhueta, pedaco solto no ar"""
    ha = c >= 0; igual = (_viz(c, V8) == c).sum(0); v4 = _viz(ha, V4).sum(0); v8 = _viz(ha, V8).sum(0)
    massa = (_viz(ha & (v8 >= 6), V4)).any(0); r, n = N.label(ha, TUDO); t = np.bincount(r.ravel()); solto = ha & (t[r] < 5)
    return {'orfao': ha & (igual == 0) & ~solto, 'farpa': ha & (v4 == 1) & (v8 <= 3) & massa, 'dente': ~ha & (v4 >= 3), 'solto': solto}
def mede(im): c = _abre(im); return {k: int(v.sum()) for k, v in _pontos(c).items()} | {'pontos': int((c >= 0).sum())}
def limpa(im, fixo=None, vezes=4, silhueta=True):
    """fixo: pontos postos de proposito (olho, prego, dente do cranio), que nao mudam. silhueta=False: nao mexe na borda (dedo e unha tambem tem 1 ponto)"""
    c = _abre(im); f = np.zeros(c.shape, bool) if fixo is None else np.pad(fixo, 1)
    for _ in range(vezes):
        m = _pontos(c); c = np.where((m['farpa'] & silhueta | m['solto']) & ~f, -1, c); m = _pontos(c); k = _maioria(c); c = np.where((m['orfao'] | m['dente'] & silhueta) & ~f & (k >= 0), k, c)
        v = _viz(c, V8) == c; n = v.sum(0)                  # par de pontos perdido no meio de outra cor tambem nao diz nada
        p = (c >= 0) & ((n == 0) | (n == 1) & (v & (_viz(n, V8) == 1)).any(0)) & ~f; k = _maioria(np.where(p, -2, c)); c = np.where(p & (k >= 0), k, c)
    c = c[1:-1, 1:-1]; a = np.zeros(c.shape + (4,), np.uint8); a[..., 0], a[..., 1], a[..., 2], a[..., 3] = c >> 16 & 255, c >> 8 & 255, c & 255, 255; a[c < 0] = 0; return Image.fromarray(a, 'RGBA')

def economiza(im, fixo=None):
    """a mesma regra do preto do cenario, para folha de personagem: contorno do lado da luz e risco de dentro usam o tom escuro do proprio material"""
    from materiais import K, ESCURO
    n = lambda h: int(h, 16); c = _abre(im); ha = c >= 0; f = np.zeros(c.shape, bool) if fixo is None else np.pad(fixo, 1); d = lambda a, y, x: np.roll(a, (y, x), (0, 1))
    alvo = (c == n(K)) & ~f & d(ha, -1, 0) & d(ha, 0, 1); V = np.stack([d(c, y, x) for y in range(-2, 3) for x in range(-2, 3)]); m = np.full(c.shape, -1, np.int64); q = np.zeros(c.shape, int)
    for k, v in ESCURO.items(): t = (V == n(k)).sum(0); m = np.where(t > q, n(v), m); q = np.maximum(q, t)
    c = np.where(alvo & (m >= 0), m, c)[1:-1, 1:-1]; a = np.zeros(c.shape + (4,), np.uint8); a[..., 0], a[..., 1], a[..., 2], a[..., 3] = c >> 16 & 255, c >> 8 & 255, c & 255, 255; a[c < 0] = 0; return Image.fromarray(a, 'RGBA')

if __name__ == '__main__':
    import glob, os
    D = os.path.dirname(os.path.abspath(__file__)); T = {}
    import grade
    for n in sorted(glob.glob(D + '/desenhos/*.txt')): n = os.path.basename(n)[:-4]; print(f'{n:18}', mede(grade.le(n)[0]))
    for g in ('homem', 'braco', 'zumbi', 'homem_peca', 'zumbi_peca'): L = [mede(Image.open(a)) for a in glob.glob(f'{D}/godot/arte/{g}[0-9]*.png')]; print(f'{g:18}', {k: sum(l[k] for l in L) for k in L[0]})
