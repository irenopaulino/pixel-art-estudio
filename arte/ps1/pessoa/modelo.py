"""Junta corpo e roupa, reduz para poucos polígonos e pinta uma folha só. Saída: nome.json (malha com ossos) e nome.png.
Uso: modelo.py homem|zumbi PASTA"""
import sys, json, numpy as np, bpy, corpo, pano, cabeca, veste
from mathutils.bvhtree import BVHTree
from mathutils import Vector
from scipy.spatial import cKDTree
from scipy.ndimage import distance_transform_edt
from PIL import Image
QUEM, PASTA = sys.argv[1:3]; ZUMBI = QUEM == 'zumbi'; LADO = 256
V, F, G, O, W = corpo.carrega(corpo.MORTO if ZUMBI else corpo.HOMEM); J = corpo.juntas(O); P = corpo.pesos(W, len(V)); I = {n: k for k, n in enumerate(corpo.OSSOS)}; FC = [F[i] for i in G['body']]; y = V[:, 1]
passo = lambda x, a, b: np.clip((x - a) / (b - a), 0, 1) ** 2 * (3 - 2 * np.clip((x - a) / (b - a), 0, 1))
def recorta(quero, X=None):
    X = V if X is None else X; f = [q for q in FC if all(quero[v] for v in q)]; u = sorted({v for q in f for v in q}); k = {v: i for i, v in enumerate(u)}; return np.array(u), X[u].copy(), [[k[v] for v in q] for q in f]
def tri(F): return np.array([t for q in F for q in [list(dict.fromkeys(list(q)))] for t in [[q[0], q[i], q[i + 1]] for i in range(1, len(q) - 1)]])
def normais(X, T):
    N = np.zeros_like(X); n = np.cross(X[T[:, 1]] - X[T[:, 0]], X[T[:, 2]] - X[T[:, 0]]); [np.add.at(N, T[:, k], n) for k in range(3)]; return N / np.maximum(np.linalg.norm(N, axis=1, keepdims=True), 1e-12)
def alisa(X, T, n, k=.5):
    E = np.concatenate([T[:, [0, 1]], T[:, [1, 2]], T[:, [2, 0]]]); E = np.concatenate([E, E[:, ::-1]]); g = np.bincount(E[:, 0], minlength=len(X)).clip(1)[:, None]
    for _ in range(n): S = np.zeros_like(X); np.add.at(S, E[:, 0], X[E[:, 1]]); X = X * (1 - k) + S / g * k
    return X
def gira(X, c, eixo, a, w):
    eixo = eixo / np.linalg.norm(eixo); R = X - c; a = (a * w)[:, None]; return c + R * np.cos(a) + np.cross(np.broadcast_to(eixo, R.shape), R) * np.sin(a) + eixo * (R @ eixo)[:, None] * (1 - np.cos(a))
pecas = {}                                                       # nome: [verts finos, tri finos, triangulos no jogo, tamanho na folha]
# cabeça com pescoço, olho dentro
olho = [F[i] for g in ('helper-l-eye', 'helper-r-eye') for i in G[g]]; OL = np.array([V[[v for i in G[g] for v in F[i]]].mean(0) for g in ('helper-l-eye', 'helper-r-eye')]); OY, OX, OZ = OL[0, 1], abs(OL[0, 0]), OL[:, 2].max()
c = sorted({v for i in G['body'] for v in F[i]}); QUEIXO = V[[v for v in c if P[v, 4] > .8 and V[v, 2] > .10]][:, 1].min(); BOCA = O['jaw'][1][1]; frente = V[c][np.abs(V[c, 0]) < .03]; NARIZ = frente[(frente[:, 1] > QUEIXO + .05) & (frente[:, 1] < OY)]; NARIZ = NARIZ[NARIZ[:, 2].argmax()]
lab = [v for v in O if v.startswith('oris')]; BOCA = np.mean([O[n][0][1] for n in lab if n.startswith(('oris05', 'oris01'))]); print('queixo', QUEIXO, 'boca', BOCA, 'nariz', NARIZ.round(3), 'olho', OL.round(3), 'topo', V[c, 1].max())
u, X, f = recorta((P[:, 3:5].sum(1) > .3) & (y > 1.47)); T = tri(f); N = normais(X, T)
def barba(X):                                                   # barba aparada: costeleta estreita, linha da bochecha caindo até o canto da boca, bigode, maxilar; pescoço limpo
    h = X[:, 1]; z = X[:, 2]; ax = np.abs(X[:, 0]); alto = np.interp(z, [.080, .091, .098, .110, .124, .140], [OY + .02, OY - .012, BOCA + .044, BOCA + .027, BOCA + .015, BOCA + .012]); alto = np.where(ax < .036, np.maximum(alto, NARIZ[1] - .0085 - np.clip(ax - .010, 0, 1) * .50), alto)
    baixo = np.interp(z, [.045, .070, .095, .122, .150], [BOCA + .016, BOCA - .010, QUEIXO + .008, QUEIXO - .006, QUEIXO - .010]); k = passo(alto - h, -.001, .005) * passo(h - baixo, -.003, .010) * passo(z + np.clip(BOCA + .02 - h, 0, .022), .070, .077)
    labio = np.hypot(ax / .027, np.where(h > BOCA, (h - BOCA) / .0078, (h - BOCA) / .0115)); k *= passo(labio, .92, 1.10); falha = np.exp(-((ax - .019) / .007) ** 2 - ((h - BOCA + .017) / .006) ** 2); return k * (1 - .5 * falha)
if not ZUMBI: X = X + N * (barba(X) * .0025)[:, None]
k = {v: i for i, v in enumerate(sorted({v for q in olho for v in q}))}; Xo = V[sorted(k)]; To = tri([[k[v] for v in q] for q in olho]) + len(X); pecas['cabeca'] = [np.concatenate([X, Xo]), np.concatenate([T, To]), 560, 3.5]
# cabelo de verdade, com ponta desfiada (o que é transparente na folha some no jogo)
HX, FIOS = cabeca.cabelo(V, 'short04' if ZUMBI else 'short02'); TH = FIOS.t[:, :3]; PELE = cabeca.pele(V, F, cabeca.FT, G['body'], 'old_lightskinned_male_diffuse2.png' if ZUMBI else 'middleage_lightskinned_male_diffuse2.png'); OLHO = BVHTree.FromPolygons(V.tolist(), tri(olho).tolist())
NC = normais(HX, TH); tufo = lambda X: np.sin(X[:, 0] * 88 + X[:, 2] * 52 + np.sin(X[:, 1] * 60)) * .5 + np.sin(X[:, 0] * 47 - X[:, 2] * 96 + X[:, 1] * 40 + 1) * .5; HX = HX + NC * (np.clip(tufo(HX), -.4, 1) * .0085 * passo(HX[:, 1], OY + .02, OY + .075))[:, None] * (.6 if ZUMBI else 1)
pecas['cabelo'] = [HX, TH, 360, 2.2]
# mãos: a direita fecha no cabo da pistola, a esquerda fica solta
for l, S in (('d', 'R'), ('e', 'L')):
    X = V.copy(); dd = lambda n: np.array([sum(w for o, k in W.items() if o == n for q, w in k if q == v) for v in []]); w = {}
    for o, k in W.items():
        if o.startswith('finger') and o.endswith(S): w[o] = np.zeros(len(V)); w[o][[q for q, _ in k]] = [z for _, z in k]
    pul = O['wrist.' + S][0]; palma = np.cross(O[f'finger2-1.{S}'][0] - pul, O[f'finger5-1.{S}'][0] - pul); palma *= -1 if l == 'd' else 1; palma /= np.linalg.norm(palma)
    if palma @ (O[f'finger3-3.{S}'][1] - O[f'finger3-1.{S}'][0]) < 0: palma = -palma
    for d in (2, 3, 4, 5):
        A = [O[f'finger{d}-{j}.{S}'][0] for j in (1, 2, 3)]; dr = O[f'finger{d}-3.{S}'][1] - A[0]; ex = np.cross(dr, palma); g = ((.35, .5, .35) if d == 2 else (1.05, 1.25, .8)) if l == 'd' else (.55, .65, .45) if ZUMBI else (.35 + d * .04, .45, .3)
        for j in (2, 1, 0): X = gira(X, A[j], ex, g[j], sum(w[f'finger{d}-{q}.{S}'] for q in range(j + 1, 4)))
    q = P[:, I['mao_' + l]] > .35; u, X, f = recorta(q, X); pecas['mao_' + l] = [X, tri(f), 84, 1.2]
# botas
def bpymalha(X, T): m = bpy.data.meshes.new('m'); m.from_pydata(X.tolist(), [], T.tolist()); m.update(); o = bpy.data.objects.new('o', m); bpy.context.scene.collection.objects.link(o); return o
def sai(o): d = o.evaluated_get(bpy.context.evaluated_depsgraph_get()).to_mesh(); return np.array([v.co[:] for v in d.vertices]), tri([list(p.vertices) for p in d.polygons])
bpy.ops.wm.read_factory_settings(use_empty=True)
for l, S in (('d', 'R'), ('e', 'L')):
    u, X, f = recorta((P[:, I['pe_' + l]] + P[:, I['canela_' + l]] > .6) & (y < .21)); T = tri(f); X = alisa(X, T, 4); N = normais(X, T); X = X + N * .013; z = X[:, 2]; X[:, 1] = np.where((z > .09) & (N[:, 1] > .1), np.maximum(X[:, 1], .062 - (z - .09) * .12), X[:, 1]); X[:, 1] = np.where(X[:, 1] < .025, 0, X[:, 1])
    b = [e for e in range(len(X))]; o = bpymalha(X, T); s = o.modifiers.new('s', 'SOLIDIFY'); s.thickness = .012; s.offset = -1; r = o.modifiers.new('r', 'REMESH'); r.mode = 'VOXEL'; r.voxel_size = .008; a = o.modifiers.new('a', 'SMOOTH'); a.iterations = 6; X, T = sai(o); X[:, 1] = np.where(X[:, 1] < .012, 0, X[:, 1]); pecas['bota_' + l] = [X, T, 90, 1.0]
VESTE = veste.Roupa(V, 'male_worksuit01' if ZUMBI else 'male_casualsuit05'); PANO = {}
for n, partes, q, g in ((('camisa', [0], 330, 1.05), ('calca', [2], 420, 1.0)) if ZUMBI else (('jaqueta', [1], 760, 1.4), ('camisa', [0, 2], 130, 1.0), ('calca', [3], 340, 1.05))):
    X, T, t = VESTE.parte(partes)
    if n == 'camisa' and not ZUMBI: X = X - normais(X, T) * .004
    pecas[n] = [X, T, q, g]; PANO[n] = t
if ZUMBI:                                                        # braço de fora
    for l in 'de': u, X, f = recorta(P[:, [I['braco_' + l], I['ante_' + l], I['mao_' + l]]].sum(1) > .8); m = [k for k, q in enumerate(f) if not all(P[u[v], I['mao_' + l]] > .5 for v in q)]; f = [f[k] for k in m]; pecas['braco_' + l] = [X, tri(f), 90, 1.1]
# pistola, no punho direito: cano sai pela frente da mão (eixo do antebraço)
pul = O['wrist.R'][0]; eixo = O['finger3-1.R'][0] - pul; eixo /= np.linalg.norm(eixo)
# ---------- reduz e recorta na folha
baixo = {}
for n, (X, T, q, g) in pecas.items():
    o = bpymalha(X, T); w = o.modifiers.new('w', 'WELD'); w.merge_threshold = 1e-5; d = o.modifiers.new('d', 'DECIMATE'); d.ratio = min(1, q / len(T))
    if n in ('cabeca',): d.use_symmetry = True; d.symmetry_axis = 'X'
    x, t = sai(o); print(n, len(T), '->', len(t)); baixo[n] = [x, t]
bpy.ops.wm.read_factory_settings(use_empty=True); L = []
for n, (x, t) in baixo.items():
    nt = np.cross(x[t[:, 1]] - x[t[:, 0]], x[t[:, 2]] - x[t[:, 0]]); nt /= np.linalg.norm(nt, axis=1, keepdims=True) + 1e-12; g = np.abs(nt * ((1, .5, 1.25) if n == 'cabeca' else (.8, .4, 1.2) if n == 'jaqueta' else (1, .7, 1))).argmax(1) * 2; g += nt[np.arange(len(t)), g // 2] > 0; viz = {}
    for q in range(len(t)):
        for j in range(3): viz.setdefault(tuple(sorted((t[q, j], t[q, (j + 1) % 3]))), []).append(q)
    amigos = [[] for _ in t]; [(amigos[p[0]].append(p[1]), amigos[p[1]].append(p[0])) for p in viz.values() if len(p) == 2]
    for _ in range(6):
        for q in range(len(t)):
            c = [g[k] for k in amigos[q]]; m = max(c, key=c.count) if c else g[q]
            if c.count(m) > 1 and m != g[q] and (nt[q, m // 2] * (1 if m % 2 else -1)) > .15: g[q] = m
    grupo = -np.ones(len(t), int); ng = 0
    for q in range(len(t)):
        if grupo[q] < 0:
            fila = [q]; grupo[q] = ng
            while fila:
                c = fila.pop(); [(fila.append(k), grupo.__setitem__(k, ng)) for k in amigos[c] if grupo[k] < 0 and g[k] == g[c]]
            ng += 1
    o = bpy.data.meshes.new(n); o.from_pydata(x.tolist(), [], t.tolist()); o = bpy.data.objects.new(n, o); bpy.context.scene.collection.objects.link(o); o.data.uv_layers.new(); ex = {0: (2, 1), 1: (0, 2), 2: (0, 1)}
    uv = np.stack([np.stack([x[t[q]][:, ex[g[q] // 2][0]] * (1 if (g[q] in (5, 0, 2, 3)) else -1), x[t[q]][:, ex[g[q] // 2][1]]], 1) + [grupo[q] * 3, len(L) * 5] for q in range(len(t))]); print(n, 'ilhas', ng)
    A3 = np.linalg.norm(np.cross(x[t[:, 1]] - x[t[:, 0]], x[t[:, 2]] - x[t[:, 0]]), axis=1).sum(); a = uv[:, 1] - uv[:, 0]; b = uv[:, 2] - uv[:, 0]; A2 = np.abs(a[:, 0] * b[:, 1] - a[:, 1] * b[:, 0]).sum(); k = pecas[n][3]
    for a, v in zip(o.data.uv_layers[0].data, (uv * k).reshape(-1, 2)): a.uv = v
    L.append(o)
bpy.ops.object.select_all(action='DESELECT'); [o.select_set(True) for o in L]; bpy.context.view_layer.objects.active = L[0]; bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.uv.select_all(action='SELECT'); bpy.ops.uv.pack_islands(rotate=False, scale=True, margin_method='ADD', margin=.007); bpy.ops.object.mode_set(mode='OBJECT')
UV = {o.name: np.array([a.uv[:] for a in o.data.uv_layers[0].data]).reshape(-1, 3, 2) for o in L}
# ---------- pinta: cada ponto da folha sabe em que lugar do corpo está
XX = np.concatenate([p[0] for p in pecas.values()]); of = np.cumsum([0] + [len(p[0]) for p in pecas.values()]); TT = np.concatenate([p[1] + o for p, o in zip(pecas.values(), of)]); tudo = BVHTree.FromPolygons(XX.tolist(), TT.tolist())
rng = np.random.default_rng(3); raios = rng.normal(size=(40, 3)); raios /= np.linalg.norm(raios, axis=1, keepdims=True); folha = np.zeros((LADO, LADO, 3)); alfa = np.full((LADO, LADO), 255, 'uint8'); cheio = np.zeros((LADO, LADO), bool); cor = lambda h: np.array([int(h[i:i + 2], 16) for i in (0, 2, 4)], float)
def rampa(t, *hs): C = np.array([cor(h) for h in hs]); t = np.round(np.clip(t, 0, 1) * (len(hs) - 1) * 2) / 2; i = np.minimum(t.astype(int), len(hs) - 2); f = (t - i)[:, None]; return C[i] * (1 - f) + C[i + 1] * f
def mistura(c, h, k): return c * (1 - k[:, None]) + cor(h) * k[:, None]
risco = lambda d, g: 1 - passo(np.abs(d), g * .5, g)
exec(open(__file__.replace('modelo.py', 'tinta.py')).read())
for n, (x, t) in baixo.items():
    X, T, *_ = pecas[n]; Nf = normais(X, T); arv = BVHTree.FromPolygons(X.tolist(), T.tolist()); uv = UV[n] * LADO; pts = []; onde = []
    for q in range(len(t)):
        a, b, c = uv[q]; lo = np.floor(np.minimum(np.minimum(a, b), c)).astype(int); hi = np.ceil(np.maximum(np.maximum(a, b), c)).astype(int); gx, gy = np.meshgrid(np.arange(lo[0], hi[0] + 1), np.arange(lo[1], hi[1] + 1)); p = np.stack([gx.ravel() + .5, gy.ravel() + .5], 1); M = np.array([b - a, c - a]).T
        if abs(np.linalg.det(M)) < 1e-9: continue
        w = np.linalg.solve(M, (p - a).T).T; w = np.c_[1 - w.sum(1), w]; ok = (w > -.12).all(1) & (p[:, 0] < LADO) & (p[:, 1] < LADO) & (p > 0).all(1); w = np.clip(w[ok], 0, 1); w /= w.sum(1, keepdims=True); pts.append(w @ x[t[q]]); onde.append(p[ok].astype(int))
    p = np.concatenate(pts); onde = np.concatenate(onde); H = np.zeros_like(p); NH = np.zeros_like(p); ao = np.zeros(len(p))
    for i, s in enumerate(p):
        h, nn, fi, _ = arv.find_nearest(Vector(s)); H[i] = h; a, b, c = X[T[fi]]; M = np.array([a, b, c]).T; w = np.clip(np.linalg.lstsq(np.vstack([M, [1, 1, 1]]), np.r_[H[i], 1], rcond=None)[0], 0, 1); v = w @ Nf[T[fi]]; NH[i] = v / max(np.linalg.norm(v), 1e-9); R = raios * np.sign(raios @ NH[i])[:, None]; bate = 0.
        for r in R[:24]:
            g = tudo.ray_cast(Vector(H[i] + NH[i] * .003), Vector(r), .22)
            if g[0] is not None: bate += 1 - g[3] / .22
        ao[i] = 1 - bate / 24
    C = pinta(n, H, NH, ao)
    if n == 'cabelo': alfa[LADO - 1 - onde[:, 1], onde[:, 0]] = np.where(FIO_A, 255, 0)
    folha[LADO - 1 - onde[:, 1], onde[:, 0]] = C; cheio[LADO - 1 - onde[:, 1], onde[:, 0]] = True

for _ in range(2):                                               # ponto sozinho some: cada mancha tem de ter vizinho igual
    G_ = np.round(folha / 10).astype(int); G_ = G_[..., 0] * 10000 + G_[..., 1] * 100 + G_[..., 2]; so_ = np.ones(cheio.shape, bool); v = [(np.roll(G_, d, (0, 1)), np.roll(folha, d, (0, 1)), np.roll(cheio, d, (0, 1))) for d in ((0, 1), (0, -1), (1, 0), (-1, 0))]
    for g, f, c in v: so_ &= g != G_
    folha = np.where((so_ & cheio & v[0][2] & v[1][2])[..., None], np.where((np.abs(v[0][1] - folha).sum(-1) < np.abs(v[1][1] - folha).sum(-1))[..., None], v[0][1], v[1][1]), folha)
i = distance_transform_edt(~cheio, return_indices=True)[1]; folha = folha[i[0], i[1]]; alfa = alfa[i[0], i[1]]; Image.fromarray(np.dstack([np.clip(folha, 0, 255).astype('uint8'), alfa])).save(f'{PASTA}/{QUEM}.png'); print('folha usada', round(cheio.mean(), 2))
# ---------- pesos e saída
Pc = P[c_ := np.array(sorted({v for q in FC for v in q}))]; arv = cKDTree(V[c_]); TIRAS = []; S = dict(v=[], n=[], uv=[], b=[], w=[], i=[])
fora = {'jaqueta': (4, 7, 10, 11, 12, 13, 14, 15, 16), 'camisa': (4, 7, 10, 11, 12, 13, 14, 15, 16) if ZUMBI else tuple(range(4, 17)), 'calca': (3, 4, 5, 6, 7, 8, 9, 10, 13, 16) if ZUMBI else (2, 3, 4, 5, 6, 7, 8, 9, 10, 13, 16)}
for n, (x, t) in baixo.items():
    d, k = arv.query(x, 12); w = 1 / (d + .01) ** 2; p = (Pc[k] * w[..., None]).sum(1) / w.sum(1, keepdims=True); so = {'cabelo': 4, 'mao_d': 7, 'mao_e': 10, 'bota_d': 13, 'bota_e': 16}.get(n)
    if so is not None: p[:] = 0; p[:, so] = 1
    for q in fora.get(n, ()): p[:, {13: 12, 16: 15}.get(q, 2 if ZUMBI else 0) if n == 'calca' else 0 if q > 10 else {4: 3, 7: 6, 10: 9}.get(q, 2)] += p[:, q]; p[:, q] = 0
    if n.startswith('bota'):                                     # cano da bota acompanha a canela, só o pé gira com o pé: assim não abre fresta no tornozelo
        c_b, c_p = (12, 13) if n == 'bota_d' else (15, 16); sobe = passo(x[:, 1], .065, .15); p[:] = 0; p[:, c_p] = 1 - sobe; p[:, c_b] = sobe
    bracos = p[:, 5:11].sum(1); N = normais(x, t); o = np.argsort(-p, 1)[:, :4]; w = np.take_along_axis(p, o, 1); w /= w.sum(1, keepdims=True)
    if n == 'jaqueta': TIRAS = pano.tiras_jaqueta(x, bracos); o, w = pano.prende_jaqueta(x, o, w, bracos, min(q['p'][1] for q in TIRAS))
    for q in range(len(t)):
        for j in range(3): v = t[q, j]; S['i'].append(len(S['v']) // 3); S['v'] += x[v].round(4).tolist(); S['n'] += N[v].round(3).tolist(); S['uv'] += [round(UV[n][q, j, 0], 5), round(1 - UV[n][q, j, 1], 5)]; S['b'] += o[v].tolist(); S['w'] += w[v].round(3).tolist()
def mao(S_):                                                     # punho: para onde a mão aponta e para onde a palma olha
    p = O['wrist.' + S_][0]; e = O[f'finger3-1.{S_}'][0] - p; e /= np.linalg.norm(e); cima = O[f'finger2-1.{S_}'][0] - O[f'finger5-1.{S_}'][0]; cima -= e * (cima @ e); cima /= np.linalg.norm(cima); return p, e, cima
p, e, cima = mao('R'); lado = np.cross(cima, e); w = [np.linalg.norm(V[c_] - O[f'finger3-{j}.R'][0], axis=1) for j in (1,)]; c = (pecas['mao_d'][0] - p); ce = c @ e; sel = ce > .055; arma = p + e * .085 + lado * np.median(c[sel] @ lado) + cima * np.median(c[sel] @ cima); pe_, ee, ce_ = mao('L')
S.update(arma=[arma.round(4).tolist(), e.round(4).tolist(), cima.round(4).tolist()], esquerda=[ee.round(4).tolist(), ce_.round(4).tolist()]); print('arma', arma, e, cima)
S['pano'] = TIRAS; S.update(juntas=J.round(4).tolist(), pai=corpo.PAI, mao=[pul.round(4).tolist(), eixo.round(4).tolist()], tri=len(S['i']) // 3); json.dump(S, open(f'{PASTA}/{QUEM}.json', 'w'), separators=(',', ':')); print('triangulos', S['tri'])
