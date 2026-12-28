"""Roupa de verdade: peças do MakeHuman (domínio público, CC0) vestidas no corpo do jogo. Lê a costura, a sombra e o relevo das dobras das imagens originais."""
import bpy, numpy as np
from PIL import Image
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components
import cabeca
LADO = 768
class Roupa:
    def __init__(s, V, nome):
        D = f'{cabeca.PELE}/clothes/{nome}/{nome}'; z = np.load(D + '.npz'); s.X = cabeca.encaixa(V, D + '.mhclo', len(z['coord'])); s.U = z['texco']; s.t = np.array(cabeca.tri_uv(z['fvert'].tolist(), z['fuvs'].tolist())); im = lambda f, m: np.asarray(Image.open(D + f).convert(m).resize((LADO, LADO), Image.BOX), float)
        s.cor = im('_diffuse.png', 'RGB'); s.som = im('_ao.png', 'L') / 255; s.rel = im('_normal.png', 'RGB') / 127.5 - 1; T = s.t[:, :3]; n = len(s.X); e = np.concatenate([T[:, [0, 1]], T[:, [1, 2]]]); s.peca = connected_components(coo_matrix((np.ones(len(e)), e.T), (n, n)))[1][T[:, 0]]
        c = s.le(s.cor, s.U[s.t[:, 3:]].mean(1)); s.media = np.array([np.median(c[s.peca == k], 0) for k in range(s.peca.max() + 1)]); s.lim = [(int((s.peca == k).sum()), s.X[T[s.peca == k]].reshape(-1, 3).min(0).round(2).tolist(), s.X[T[s.peca == k]].reshape(-1, 3).max(0).round(2).tolist()) for k in range(s.peca.max() + 1)]
        s.apaga = set()
        ls = open(D + '.mhclo').read().split('delete_verts'); p = ls[1].split() if len(ls) > 1 else []; k = 0
        while k < len(p):
            if k + 2 < len(p) and p[k + 1] == '-': s.apaga |= set(range(int(p[k]), int(p[k + 2]) + 1)); k += 3
            elif p[k].isdigit(): s.apaga.add(int(p[k])); k += 1
            else: break
    def le(s, im, u): return im[np.clip(((1 - u[:, 1]) * LADO).astype(int), 0, LADO - 1), np.clip((u[:, 0] * LADO).astype(int), 0, LADO - 1)]
    def parte(s, quais):
        q = np.isin(s.peca, quais); t = s.t[q]; u = np.unique(t[:, :3]); k = np.zeros(len(s.X), int); k[u] = range(len(u)); return s.X[u].copy(), k[t[:, :3]], t
    def pano(s, X, T, t, N, H):
        """cor original, sombra e direção da dobra em cada ponto H da peça (X, T = malha já ajustada; t = triângulos originais)"""
        a = BVHTree.FromPolygons(X.tolist(), T.tolist()); u = np.zeros((len(H), 2)); f = np.zeros(len(H), int)
        for k, p in enumerate(H):
            h, _, f[k], _ = a.find_nearest(Vector(p)); A, B, C = X[T[f[k]]]; w = np.linalg.lstsq(np.array([B - A, C - A]).T, np.array(h) - A, rcond=None)[0]; u[k] = s.U[t[f[k], 3]] * (1 - w.sum()) + s.U[t[f[k], 4]] * w[0] + s.U[t[f[k], 5]] * w[1]
        P = X[T[f]]; Q = s.U[t[f, 3:]]; e1 = P[:, 1] - P[:, 0]; e2 = P[:, 2] - P[:, 0]; d1 = Q[:, 1] - Q[:, 0]; d2 = Q[:, 2] - Q[:, 0]; r = d1[:, 0] * d2[:, 1] - d1[:, 1] * d2[:, 0]; r = np.where(np.abs(r) < 1e-12, 1e-12, r)[:, None]
        un = lambda v: v / np.maximum(np.linalg.norm(v, axis=1, keepdims=True), 1e-9); tx = un((e1 * d2[:, 1:] - e2 * d1[:, 1:]) / r); ty = un((e2 * d1[:, :1] - e1 * d2[:, :1]) / r); m = s.le(s.rel, u); return s.le(s.cor, u), s.le(s.som, u), un(tx * m[:, :1] + ty * m[:, 1:2] + N * np.maximum(m[:, 2:], .2))
