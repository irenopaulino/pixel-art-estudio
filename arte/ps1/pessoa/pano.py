"""Ossos de pano: a barra da jaqueta vira oito tiras presas na cintura e a boca da calça vira uma tira por perna. No jogo, cada ponta tem peso, vento e bate na coxa."""
import numpy as np
passo = lambda x, a, b: np.clip((x - a) / (b - a), 0, 1) ** 2 * (3 - 2 * np.clip((x - a) / (b - a), 0, 1))
CENTROS = np.radians([-160, -115, -70, -25, 25, 70, 115, 160]); ALTO = 1.10
def tiras_jaqueta(X, bracos):
    ok = bracos < .3; a = np.arctan2(X[:, 0], X[:, 2] - .0); T = []
    for c in CENTROS:
        d = np.abs((a - c + np.pi) % (2 * np.pi) - np.pi) < .45; r = lambda y0, y1: X[ok & d & (X[:, 1] > y0) & (X[:, 1] < y1)]; cima = r(1.03, 1.22); baixo = X[ok & d]; baixo = baixo[baixo[:, 1] < np.percentile(baixo[:, 1], 2) + .05]; cima = cima if len(cima) else X[ok & d]
        rc = np.hypot(cima[:, 0], cima[:, 2]).mean(); rb = np.hypot(baixo[:, 0], baixo[:, 2]).mean(); T.append(dict(pai=1, a=[rc * np.sin(c), ALTO, rc * np.cos(c)], p=[rb * np.sin(c), float(baixo[:, 1].min()), rb * np.cos(c)], tipo=0))
    return T
def tiras_calca(J): return [dict(pai=k, a=(np.array(J[k]) + [0, -.02, -.03]).tolist(), p=(np.array(J[k + 1]) + [0, .02, -.05]).tolist(), tipo=1) for k in (12, 15)]
def prende_jaqueta(X, o, w, bracos, fim):
    """devolve ossos e pesos novos (4 por ponto): dois do corpo, duas tiras vizinhas"""
    t = passo(ALTO - X[:, 1], 0, ALTO - fim) * (bracos < .3); a = np.arctan2(X[:, 0], X[:, 2]); a = np.where(a < CENTROS[0], a + 2 * np.pi, a); L = np.append(CENTROS, CENTROS[0] + 2 * np.pi); k = np.clip(np.searchsorted(L, a) - 1, 0, 7); f = (a - L[k]) / (L[k + 1] - L[k]); f = np.where(k == 3, (a > 0).astype(float), f)
    b = np.stack([o[:, 0], o[:, 1], 17 + k, 17 + (k + 1) % 8], 1); c = w[:, :2] / w[:, :2].sum(1, keepdims=True); q = np.concatenate([c * (1 - t)[:, None], (t * (1 - f))[:, None], (t * f)[:, None]], 1); fica = t < 1e-3; b[fica] = o[fica]; q[fica] = w[fica]; return b, q
def prende_calca(X, o, w, primeiro):
    t = passo(.50 - X[:, 1], 0, .34) * .75; b = o.copy(); q = w.copy(); m = t > 0; b[:, 3] = np.where(m, primeiro + (X[:, 0] > 0), b[:, 3]); r = q[:, :3] / np.maximum(q[:, :3].sum(1, keepdims=True), 1e-9); q[m] = np.c_[r * (1 - t)[:, None], t][m]; return b, q
