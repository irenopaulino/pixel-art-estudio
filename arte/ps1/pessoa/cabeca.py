"""Rosto e cabelo de gente: pele fotografada e cabelo do MakeHuman (domínio público, CC0), lidos no lugar certo da cabeça e reduzidos a poucos tons.
PELE = pasta data do pacote makehuman-data (skins/ e hair/)."""
import os, numpy as np
from PIL import Image, ImageFilter
from mathutils.bvhtree import BVHTree
from mathutils import Vector
import corpo
PELE = os.environ.get('MH_PELE', 'makehuman-data')
def folha_da_pele():
    T = []; FT = []
    for l in open(corpo.BASE + '/3dobjs/base.obj'):
        if l.startswith('vt '): T.append([float(x) for x in l.split()[1:3]])
        elif l.startswith('f '): FT.append([int(x.split('/')[1]) - 1 for x in l.split()[1:]])
    return np.array(T), FT
def tri_uv(F, FT): return [(q[0], q[i], q[i + 1], t[0], t[i], t[i + 1]) for q, t in zip(F, FT) for i in range(1, len(q) - 1) if len({q[0], q[i], q[i + 1]}) == 3]
class Foto:
    """malha fina com imagem: diz a cor (e a transparência) do ponto mais perto"""
    def __init__(s, X, U, tr, img, lado):
        s.X, s.U, s.t = X, U, np.array(tr); s.a = BVHTree.FromPolygons(X.tolist(), s.t[:, :3].tolist()); s.i = np.asarray(img.resize((lado, lado), Image.BOX), float); s.L = lado
    def __call__(s, P):
        C = np.zeros((len(P), s.i.shape[2])); d = np.zeros(len(P))
        for k, p in enumerate(P):
            h, _, f, d[k] = s.a.find_nearest(Vector(p)); t = s.t[f]; a, b, c = s.X[t[:3]]; M = np.array([b - a, c - a]).T; w = np.linalg.lstsq(M, np.array(h) - a, rcond=None)[0]; u = s.U[t[3]] * (1 - w.sum()) + s.U[t[4]] * w[0] + s.U[t[5]] * w[1]
            C[k] = s.i[int(np.clip((1 - u[1]) * s.L, 0, s.L - 1)), int(np.clip(u[0] * s.L, 0, s.L - 1))]
        return C, d
def pele(V, F, FT, faces, nome): return Foto(V, folha, tri_uv([F[i] for i in faces], [FT[i] for i in faces]), Image.open(f'{PELE}/skins/textures/{nome}').convert('RGB'), 640)
folha, FT = folha_da_pele()
def encaixa(V, arq, total):                                      # peça do MakeHuman no tamanho deste corpo
    L = [l.split() for l in open(arq) if l[0] != '#']; e = np.ones(3); X = []; dentro = False
    for p in L:
        if not p: continue
        if p[0] in ('x_scale', 'y_scale', 'z_scale'): k = 'xyz'.index(p[0][0]); e[k] = abs(V[int(p[1]), k] - V[int(p[2]), k]) / float(p[3])
        elif p[0] == 'verts': dentro = True
        elif p[0] == 'delete_verts' or len(X) == total: break
        elif dentro and len(p) == 9: X.append(sum(V[int(p[j])] * float(p[3 + j]) for j in range(3)) + np.array([float(x) for x in p[6:]]) * e)
        elif dentro and len(p) == 1 and p[0].isdigit(): X.append(V[int(p[0])])
    assert len(X) == total, (len(X), total); return np.array(X)
def cabelo(V, nome):
    z = np.load(f'{PELE}/hair/{nome}/{nome}.npz'); X = encaixa(V, f'{PELE}/hair/{nome}/{nome}.mhclo', len(z['coord'])); g = Image.open(f'{PELE}/hair/{nome}/{nome}_diffuse.png').convert('RGBA'); return X, Foto(X, z['texco'], tri_uv(z['fvert'].tolist(), z['fuvs'].tolist()), g, 190)
