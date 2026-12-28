"""Traz um personagem pronto (FBX com ossos e uma textura) para o mesmo esqueleto e a mesma captura de movimento do jogo.
Uso: de_fora.py homem.fbx textura.png NOME PASTA. O arquivo de fora fica fora do repositório até a licença estar clara."""
import sys, json, numpy as np, bpy, pano
from PIL import Image, ImageFilter, ImageEnhance
FBX, TEX, NOME, PASTA = sys.argv[1:5]
PAI = [-1, 0, 1, 2, 3, 2, 5, 6, 2, 8, 9, 0, 11, 12, 0, 14, 15]
bpy.ops.wm.read_factory_settings(use_empty=True); bpy.ops.import_scene.fbx(filepath=FBX); UE = any(b.name == 'upperarm_r' for o in bpy.data.objects if o.type == 'ARMATURE' for b in o.data.bones)
if UE:                                                           # ossos com nomes de Unreal
    OSSOS = ['pelvis', 'spine_01', 'spine_03', 'neck_01', 'head', 'upperarm_r', 'lowerarm_r', 'hand_r', 'upperarm_l', 'lowerarm_l', 'hand_l', 'thigh_r', 'calf_r', 'foot_r', 'thigh_l', 'calf_l', 'foot_l']; DEDO, POL = 'fingers_01_', 'thumb_01_'; LS = ('r', 'l')
    OUTRO = {'root': 0, 'spine_02': 1, 'clavicle_r': 2, 'clavicle_l': 2, 'ball_r': 13, 'ball_l': 16, **{f'{d}_{s}': k for s, k in (('r', 7), ('l', 10)) for d in ('thumb_01', 'thumb_02', 'fingers_01', 'fingers_02', 'weapon')}}
else:
    OSSOS = ['pelvis', 'spine', 'chest', 'neck', 'head', 'upper_arm_right', 'forearm_right', 'hand_right', 'upper_arm_left', 'forearm_left', 'hand_left', 'thigh_right', 'shin.R', 'foot_right', 'thigh_left', 'shin.L', 'foot_left']; DEDO, POL = 'f_middle.01.', 'thumb.01.'; LS = ('R', 'L')
    OUTRO = {'shoulder_right': 2, 'shoulder_left': 2, 'thumb.01.R': 7, 'thumb.02.R': 7, 'f_middle.01.R': 7, 'thumb.01.L': 10, 'thumb.02.L': 10, 'f_middle.01.L': 10}
IDX = {**{n: k for k, n in enumerate(OSSOS)}, **OUTRO}
A = next(o for o in bpy.data.objects if o.type == 'ARMATURE'); M = next(o for o in bpy.data.objects if o.type == 'MESH'); me = M.data
vira = lambda p: np.array([p[0], p[2], -p[1]]); X = np.array([vira(M.matrix_world @ v.co) for v in me.vertices]); B = {b.name: (vira(A.matrix_world @ b.head_local), vira(A.matrix_world @ b.tail_local)) for b in A.data.bones}
chao = X[:, 1].min(); e = 1.78 / np.ptp(X[:, 1]); arr = lambda p: (p - [0, chao, 0]) * e; X = arr(X); B = {n: (arr(a), arr(b)) for n, (a, b) in B.items()}
G = {g.index: g.name for g in M.vertex_groups}; W = np.zeros((len(X), 17)); D = {}
for v in me.vertices:
    for g in v.groups: n = G[g.group]; W[v.index, IDX[n]] += g.weight; D.setdefault(n, np.zeros(len(X)))[v.index] = g.weight
W /= np.maximum(W.sum(1, keepdims=True), 1e-9)
if UE:                                                           # mais seco: encolhe cada parte em volta do próprio osso
    P0 = np.array([B[n][0] for n in OSSOS]); Y = np.zeros_like(X); fim = {5: 6, 6: 7, 8: 9, 9: 10, 11: 12, 12: 13, 14: 15, 15: 16}
    for k in range(17):
        if k in fim: a = P0[k]; d = P0[fim[k]] - a; t = np.clip(((X - a) @ d) / (d @ d), 0, 1)[:, None]; c = a + t * d; Q = c + (X - c) * .86
        elif k < 3: Q = X * [.90, 1, .86]
        elif k < 5: Q = X * [.95, 1, 1]
        else: Q = X
        Y += W[:, k:k + 1] * Q
    X = Y
def mao(s, l):
    p = B[OSSOS[7 if l == 'right' else 10]][0]; z = B[DEDO + s][0] - p; z /= np.linalg.norm(z); c = B[POL + s][1] - p; c -= z * (c @ z); return p, z, c / np.linalg.norm(c)
def gira(X, c, ex, a, w): R = X - c; a = (a * w)[:, None]; return c + R * np.cos(a) + np.cross(np.broadcast_to(ex, R.shape), R) * np.sin(a) + ex * (R @ ex)[:, None] * (1 - np.cos(a))
S = dict(v=[], n=[], uv=[], b=[], w=[], i=[])
for s, l, a in ((LS[0], 'right', 1.5), (LS[1], 'left', .5)):                     # fecha os dedos no cabo
    p, z, c = mao(s, l); palma = np.array([1. if l == 'right' else -1., 0, 0]); ex = np.cross(z, palma); ex /= np.linalg.norm(ex); w = D.get(DEDO + s, np.zeros(len(X))); X = gira(X, B[DEDO + s][0], ex, a, w)
    if l == 'right': lado = palma - z * (palma @ z); lado -= c * (lado @ c); lado /= np.linalg.norm(lado); S['arma'] = [(p + z * .085 + lado * .026).round(4).tolist(), z.round(4).tolist(), c.round(4).tolist()]; S['mao'] = [p.tolist(), z.tolist()]
    else: S['esquerda'] = [z.round(4).tolist(), c.round(4).tolist()]
me.calc_loop_triangles(); uv = me.uv_layers[0].data; N = np.zeros_like(X); T = np.array([t.vertices[:] for t in me.loop_triangles]); n = np.cross(X[T[:, 1]] - X[T[:, 0]], X[T[:, 2]] - X[T[:, 0]]); [np.add.at(N, T[:, k], n) for k in range(3)]; N /= np.linalg.norm(N, axis=1, keepdims=True) + 1e-12
o = np.argsort(-W, 1)[:, :4]; w = np.take_along_axis(W, o, 1); w /= w.sum(1, keepdims=True); JJ = [B[n][0] for n in OSSOS]; o, w = pano.prende_calca(X, o, w, 17); w[X[:, 1] < .1] = [1, 0, 0, 0]; S['pano'] = pano.tiras_calca(JJ)
for t in me.loop_triangles:
    for v, k in zip(t.vertices, t.loops): S['i'].append(len(S['v']) // 3); S['v'] += X[v].round(4).tolist(); S['n'] += N[v].round(3).tolist(); S['uv'] += [round(uv[k].uv[0], 5), round(1 - uv[k].uv[1], 5)]; S['b'] += o[v].tolist(); S['w'] += w[v].round(3).tolist()
S.update(juntas=[B[n][0].round(4).tolist() for n in OSSOS], pai=PAI, tri=len(T)); json.dump(S, open(f'{PASTA}/{NOME}.json', 'w'), separators=(',', ':'))
i = Image.open(TEX).convert('RGB').resize((256, 256), 0); i = ImageEnhance.Color(i).enhance(.8).filter(ImageFilter.MedianFilter(3)); i = i.point(lambda v: 20 + v * .92) if UE else i; i = i.quantize(48, dither=0).convert('RGB'); i.save(f'{PASTA}/{NOME}.png'); print(NOME, len(T), 'triangulos', {n: B[n][0].round(2).tolist() for n in OSSOS[:9] + OSSOS[11:14]})
