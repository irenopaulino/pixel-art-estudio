#!/usr/bin/env python3
"""Oficina de pixel art em linha de comando. So precisa de Pillow. Faz o mesmo que oficina.html.

  novo       TIPO nome                    cria arte/nome.txt pronto para mudar. TIPO: pessoa, medieval, fofo, bicho, item, cena
  fazer      arte/nome.txt                FAZ TUDO: confere, desenha, anima e exporta para arte/nome/. Com estilo travado: --trava arte/trava.txt
  lista                                   corpos, poses, roupas, pecas, cores e pontos que existem
  laudo      a.txt [b.txt ...]            erros, avisos, nota e mapa de cada sprite
  ver        a.txt [...] -o saida.png     desenha tudo grande, e no tamanho 2x no escuro e no claro
  animar     a.txt [...] -o pasta         um GIF e uma tira de quadros para cada animacao
  exportar   a.txt [...] -o folha.png     folha transparente + .json para o jogo
  referencia imagem.png -o arte/ref       le a imagem: vira desenho em texto (ref.txt) e estilo (ref_estilo.txt)
  travar     a.png b.png c.png -o arte/estilo   le de 1 a 5 referencias e trava o estilo (estilo.txt). --manda 2 usa as cores da segunda

Varios arquivos sao lidos em ordem, como se fossem um so: o segundo pode copiar sprites do primeiro."""
import argparse, json, math, os, re, sys, unicodedata

PADRAO = '''K 1f1430 contorno
A c4705c pele sombra
B f0a878 pele meio
C ffd8a8 pele luz
D 4a2838 cabelo sombra
E 7c4238 cabelo meio
F b87048 cabelo luz
G 28508c roupa sombra
H 3c84c4 roupa meio
J 74c4ec roupa luz
L 3c3460 calca sombra
M 5c5488 calca meio
N 8c84b4 calca luz
P 5c6880 metal sombra
Q 98a8bc metal meio
R e4f0f4 metal luz
S 5c3428 couro sombra
T 945834 couro meio
U d09850 couro luz
X 1f1430 olho
W ffffff brilho'''
TONS = ('contorno', 'sombra', 'meio', 'luz', 'brilho', 'olho')
V4 = ((0, -1), (-1, 0), (1, 0), (0, 1))
V8 = tuple((i, j) for j in (-1, 0, 1) for i in (-1, 0, 1) if i or j)


def limpo(t):
    return ''.join(c for c in unicodedata.normalize('NFD', t) if unicodedata.category(c) != 'Mn')


def cor(l):
    m = re.match(r'^([A-Za-z])\s*[:=\-]?\s*#?([0-9a-fA-F]{6})\b\s*(.*)$', l)
    if not m:
        return None
    nome = re.sub(r'[^a-z0-9 ]', ' ', limpo(m[3]).lower()).split() or ['cor']
    tom = nome[-1] if nome[-1] in TONS else 'meio'
    mat = ' '.join(nome[:-1] if nome[-1] in TONS else nome) or tom
    return m[1], dict(hex=m[2].lower(), mat=mat, tom=tom)


def cores_padrao():
    return dict(cor(l) for l in PADRAO.split('\n'))


def fileira(t):
    """'3. 2K 4A = 9' ou '...KKAAAA' -> texto com uma letra por pixel, ou None"""
    t = re.sub(r'=\s*\d+\s*$', '', t).replace(',', ' ').replace('+', ' ').strip()
    t = re.sub(r'(\d)\s*[x*]\s*(?=[A-Z.])', r'\1', t)
    if re.match(r'^(\d+\s*[A-Za-z.]\s*)+$', t):
        return ''.join(l * min(int(n), 200) for n, l in re.findall(r'(\d+)\s*([A-Za-z.])', t))
    if re.match(r'^[A-Za-z. ]+$', t):
        return t.replace(' ', '')
    return None


def faixa(t):
    r = []
    for p in re.findall(r'(\d+)(?:\s*(?:-|a)\s*(\d+))?', t):
        a, b = int(p[0]), int(p[1] or p[0])
        r += range(min(a, b), max(a, b) + 1)
    return sorted(set(r))


def copia(s, nome):
    return dict(s, nome=nome, L=list(s['L']), cores=dict(s['cores']), pontos=dict(s['pontos']), erros=[], nova=True)


NOMES = dict(vermelho='c83c3c', azul='3c78c8', verde='4ca854', amarelo='e4b83c', laranja='dc7c34', roxo='7c4cb4', rosa='dc74a4',
             marrom='8c5434', preto='3c3c50', cinza='8890a4', branco='c4ccd8', dourado='d8a038', ciano='44b4d0', vinho='8c2c48',
             bege='c8a47c', prata='98a8bc')


def rampa(h, tom, t=58):
    """uma cor -> sombra mais fria e escura, luz mais quente e clara"""
    r, g, b = rgb(h)
    if tom == 'sombra':
        r, g, b = r * t // 100, g * (t - 4) // 100, min(255, b * (t + 6) // 100 + 14)
    elif tom == 'luz':
        k = 100 - t
        r, g, b = r + (255 - r) * (k * 46 // 42) // 100, g + (255 - g) * k // 100, b + (255 - b) * (k * 28 // 42) // 100
    return f'{r:02x}{g:02x}{b:02x}'


PONTOS = ('topo', 'olho', 'queixo', 'ombro_frente', 'ombro_tras', 'cotovelo_frente', 'cotovelo_tras', 'mao_frente', 'mao_tras', 'cintura', 'quadril',
          'joelho_frente', 'joelho_tras', 'pe_frente', 'pe_tras', 'nariz', 'pescoco', 'costas', 'barriga', 'ancas', 'rabo', 'pata_frente', 'pata_tras')
PONTO = re.compile(r'\b(' + '|'.join(PONTOS) + r')\b(?:\s?([+-]\d+))?(?:\s?,\s?([+-]?\d+))?', re.I)


def troca_pontos(l):
    """mao_frente+3,-5 vira um par de numeros: 10000 vezes o numero do ponto, mais o desvio"""
    return PONTO.sub(lambda m: f'{10000 * (PONTOS.index(m[1].lower()) + 1) + max(-400, min(400, int(m[2] or 0)))},{int(m[3] or 0)}', l)


def acha_pontos(s, pts, dx, dy):
    """desfaz troca_pontos com o corpo que esta no desenho; None = falta o corpo"""
    r = []
    for x, y in pts:
        if x > 5000:
            q = s['pontos'].get(PONTOS[min(len(PONTOS), (x + 5000) // 10000) - 1])
            if not q:
                return None
            x, y = q[0] - dx + (x + 5000) % 10000 - 5000, q[1] - dy + y
        r.append((x, y))
    return r


def move(s, linhas, lado, n):
    L, w = s['L'], s['w']
    linhas = [y for y in linhas if 0 <= y < len(L)]
    if not linhas:
        return
    if lado in ('direita', 'esquerda'):
        for y in linhas:
            L[y] = ('.' * n + L[y])[:w] if lado == 'direita' else (L[y] + '.' * n)[n:n + w]
        return
    a, b = linhas[0], linhas[-1]
    for _ in range(n):
        P = L[a:b + 1]
        if lado == 'baixo':
            if b + 1 < len(L):
                L[b + 1] = ''.join(p if p != '.' else q for p, q in zip(P[-1], L[b + 1]))
            L[a:b + 1] = ['.' * w] + P[:-1]
            a, b = a + 1, min(b + 1, len(L) - 1)
        else:                                               # a ultima linha fica duplicada, para nao abrir buraco
            if a == 0:
                L.insert(0, '.' * w)
                s['oy'] += 1
                a, b = 1, b + 1
            L[a - 1:b] = P
            a, b = a - 1, b - 1


def junta(s, p, col, lin, atras):
    """poe a peca p no sprite s; a folha cresce se a peca passar da borda"""
    pw, ph, w = p['w'], len(p['L']), s['w']
    lado, topo = max(0, 1 - col, col + pw - 1 - w), max(0, 1 - lin)
    L = ['.' * (w + 2 * lado)] * topo + ['.' * lado + l + '.' * lado for l in s['L']]
    s['w'], s['ox'], s['oy'] = w + 2 * lado, s['ox'] + lado, s['oy'] + topo
    s['pontos'] = {k: (x + lado, y + topo) for k, (x, y) in s['pontos'].items()}
    if p['pontos']:                                         # corpo: marca onde ficam ombro, mao, cintura... e traz as proprias cores
        s['pontos'] = {k: (x + col - 1 + lado, y + lin - 1 + topo) for k, (x, y) in p['pontos'].items()}
        casa, dele = cores_padrao(), {(q['mat'], q['tom']): q['hex'] for q in p['cores'].values()}
        for c, q in list(s['cores'].items()):
            if casa.get(c) == q and (q['mat'], q['tom']) in dele:
                s['cores'][c] = dict(q, hex=dele[q['mat'], q['tom']])
    troca = {}
    for c in sorted(set(''.join(p['L'])) - {'.'}):
        if c not in p['cores']:
            continue
        n = c
        if c in s['cores'] and s['cores'][c]['mat'] != p['cores'][c]['mat']:
            n = next((k for k in 'IOVYZabcdefghijklmnopqrstuvwxyz' if k not in s['cores'] and k not in p['cores']), c)
        troca[c] = n
        if n not in s['cores']:
            s['cores'][n] = p['cores'][c]
    for j, l in enumerate(p['L']):
        y = lin - 1 + topo + j
        if y >= len(L):
            break
        t = list(L[y])
        for i, c in enumerate(l):
            x = col - 1 + lado + i
            if c in troca and (not atras or t[x] == '.'):
                t[x] = troca[c]
        L[y] = ''.join(t)
    s['L'] = L


DE_CASA = {'ar1': '2c3454', 'ar2': '46547c', 'ar3': '6c82a8', 'ar4': '9cb4cc', 'aceso': 'f8d070', 'frente': '14121f'}


# + sobe um tom, - desce um tom. Feitas a mao, com falhas, para nao virar papel de parede
TEXTURAS = {
    'tijolo': '''
........--......
................
...---......--..
................
..........-.....
.--.............
................
......---.......
.............--.
................
.--.....--......
................
....-.........--
................
''',
    'telha': '''
..--......--
............
......--....
............
--......--..
............
....--......
............
''',
    'rocha': '''
...-........--..
....--.....-....
......-...-.....
........--......
.+..............
..++.....-......
....-.....-.....
.....-.....--...
-.....-......--.
.--.............
...-....++......
..........-.....
.....-.....-....
....-...........
''',
    'madeira': '''
..-....-..
..-....-..
..-.......
.......-..
..-....-..
.....+....
..-....-..
..-....-..
.......-..
..-....-..
..-.......
''',
}
TEXTURAS = {k: v.strip().split('\n') for k, v in TEXTURAS.items()}


def sapato(s):
    """cano da bota vira calca comprida; so o pe continua calcado"""
    Z, C, G = s['pontos'], s['cores'], []
    k = {q['tom']: c for c, q in sorted(C.items(), reverse=True) if q['mat'] == 'calca'}
    for a in ('frente', 'tras'):
        if 'joelho_' + a in Z and 'pe_' + a in Z:
            (x, y), (p, q) = Z['joelho_' + a], Z['pe_' + a]
            if (p, q) != (x, y):
                G.append((x - s['ox'], y - s['oy'], p - x, q - y, (p - x) ** 2 + (q - y) ** 2))
    if not G or 'meio' not in k:
        return
    for y, t in enumerate(s['L']):
        l = list(t)
        for x, c in enumerate(t):
            if c in C and C[c]['mat'] == 'bota':
                v = [(((x + 1 - a) * n - (y + 1 - b) * m) ** 2 / d, ((x + 1 - a) * m + (y + 1 - b) * n) / d) for a, b, m, n, d in G]
                e = min(v, key=lambda q: q[0])
                if e[1] < .8:
                    l[x] = k.get(C[c]['tom'], k['meio'])
        s['L'][y] = ''.join(l)


def textura(s, mat, tipo):
    """marca de tijolo, telha, rocha ou madeira, so onde a luz pega"""
    if tipo == 'sapato':
        return sapato(s) or ''
    C, T, w = s['cores'], TEXTURAS.get(tipo), s['w']
    if not T:
        return f'TEXTURA: nao existe "{tipo}". Use ' + ', '.join(TEXTURAS) + '.'
    k = {q['tom']: c for c, q in sorted(C.items(), reverse=True) if q['mat'] == mat}
    if not all(t in k for t in ('sombra', 'meio', 'luz')):
        return f'TEXTURA: pinte "{mat}" antes, com FORMA ou CAIXA.'
    sobe, desce = {k['sombra']: k['sombra'], k['meio']: k['luz'], k['luz']: k['luz']}, {k['sombra']: k['sombra'], k['meio']: k['sombra'], k['luz']: k['meio']}
    for y, t in enumerate(s['L']):
        m = T[y % len(T)]
        s['L'][y] = ''.join(sobe.get(c, c) if m[x % len(m)] == '+' else desce.get(c, c) if m[x % len(m)] == '-' else c for x, c in enumerate(t))
    return ''


def risca(a, b):
    """pontos de uma linha de 1 pixel"""
    (x, y), (X, Y), r = a, b, []
    dx, dy = abs(X - x), -abs(Y - y)
    e = dx + dy
    while len(r) < 600:
        r.append((x, y))
        if (x, y) == (X, Y):
            break
        d = 2 * e
        if d >= dy:
            e += dy
            x += 1 if x < X else -1
        if d <= dx:
            e += dx
            y += 1 if y < Y else -1
    return r


def pinta(s, tipo, nome, pts, chata, dx, dy):
    """FORMA (muitos cantos), CAIXA (2 cantos), BOLA (centro e raios), RISCO (linha). Nome pinta com volume; letra pinta chapado"""
    C, w, h = s['cores'], s['w'], len(s['L'])
    if tipo == 'bola' and len(pts) > 1:
        (cx, cy), (rx, ry) = pts[0], pts[1]
        A, B = (2 * abs(rx) + 1) ** 2, (2 * abs(ry) + 1) ** 2
        Q = {(x, y) for y in range(cy - abs(ry), cy + abs(ry) + 1) for x in range(cx - abs(rx), cx + abs(rx) + 1)
             if 4 * (x - cx) ** 2 * B + 4 * (y - cy) ** 2 * A <= A * B}
    elif tipo == 'caixa' and len(pts) > 1:
        (a, b), (c, d) = pts[0], pts[1]
        Q = {(x, y) for y in range(max(-200, min(b, d)), min(400, max(b, d)) + 1) for x in range(max(-200, min(a, c)), min(400, max(a, c)) + 1)}
    elif len(pts) > 1 or tipo == 'risco':
        Q = {p for a, b in zip(pts, pts[1:] or pts) for p in risca(a, b)}
        if tipo == 'forma':
            Z = list(zip(pts, pts[1:] + pts[:1]))
            Q |= {p for a, b in Z for p in risca(a, b)}
            for y in range(max(-200, min(p[1] for p in pts)), min(400, max(p[1] for p in pts)) + 1):
                X = []
                for (xa, ya), (xb, yb) in Z:
                    if ya > yb:
                        xa, ya, xb, yb = xb, yb, xa, ya
                    if ya <= y < yb:
                        X.append(xa + (2 * (y - ya) * (xb - xa) + yb - ya) // (2 * (yb - ya)))
                X.sort()
                for a, b in zip(X[::2], X[1::2]):
                    Q |= {(x, y) for x in range(a, b + 1)}
    else:
        return f'{tipo.upper()}: faltam pontos. Exemplo: {tipo.upper()} pedra 10,20 30,40'
    so = ''
    if nome in C:
        chata = True

        def letra(t):
            return nome
    else:
        mat, so = nome.lower(), ''
        if ' ' in mat and mat.split()[-1] in ('sombra', 'meio', 'luz'):
            mat, so = mat.rsplit(' ', 1)
        k = {q['tom']: c for c, q in sorted(C.items(), reverse=True) if q['mat'] == mat}
        if not k and mat not in DE_CASA:
            return f'{tipo.upper()}: nao existe a cor "{nome}". Crie antes em CORES. Existem: ' + ', '.join(sorted({q['mat'] for q in C.values()})) + '.'
        base = C[k.get('meio') or k[sorted(k)[0]]]['hex'] if k else DE_CASA[mat]

        def letra(t):
            if t not in k:
                n = next((c for c in 'IOVYZabcdefghijklmnopqrstuvwxyz' if c not in C), 'Z')
                C[n], k[t] = dict(hex=rampa(base, t), mat=mat, tom=t), n
            return k[t]
        if so or tipo == 'risco' or mat.startswith('ar') and mat in DE_CASA or mat in ('aceso', 'frente'):
            chata = True
    linhas = {}
    for x, y in Q:
        linhas.setdefault(y, []).append(x)
    for y in sorted(linhas):
        j = y - 1 + dy
        if not 0 <= j < h:
            continue
        X, t = sorted(linhas[y]), list(s['L'][j])
        n = len(X)
        for i, x in enumerate(X):
            q = i if s['luz'] != 'esquerda' else n - 1 - i
            tom = so or 'meio' if chata or n < 3 else 'sombra' if q * 100 < 38 * n else 'luz' if q >= n - max(1, n * 18 // 100) else 'meio'
            if 0 <= x - 1 + dx < w:
                t[x - 1 + dx] = letra(tom)
        s['L'][j] = ''.join(t)
    return ''


def pronta(tipo, s, c, nome, S):
    """movimentos prontos; c = ultima linha que se mexe"""
    c = max(2, min(c, len(s['L']) - 2))

    def q(suf):
        n = S[f'{nome}_{suf}'] = dict(copia(s, f'{nome}_{suf}'), pronta=True, nova=s['nova'])
        return n, n['nome']
    if tipo == 'respirar':
        _, a = q('1')
        m, b = q('2')
        move(m, range(c), 'baixo', 1)
        return [(a, 420, 0, 0), (b, 420, 0, 0)]
    if tipo == 'flutuar':
        _, a = q('1')
        return [(a, 160, 0, d) for d in (0, 1, 2, 3, 2, 1)]
    if tipo == 'pular':
        _, n = q('1')
        m, ach = q('2')
        m['L'] = ['.' * s['w']] * 2 + m['L'][:c] + m['L'][c + 2:]
        m, est = q('3')
        m['L'] = m['L'][:c] + [m['L'][c - 1]] * 2 + m['L'][c:]
        return [(n, 260, 0, 0), (ach, 120, 0, 0), (est, 60, 0, 6), (est, 60, 0, 14), (n, 70, 0, 20), (n, 90, 0, 23), (n, 70, 0, 21),
                (n, 60, 0, 15), (est, 60, 0, 6), (ach, 110, 0, 0), (n, 260, 0, 0)]
    _, n = q('1')                                           # dano
    m, cl = q('2')
    m['L'] = [re.sub(r'[^.]', 'W', l) for l in m['L']]
    m['cores']['W'] = dict(hex='ffffff', mat='brilho', tom='brilho')
    m, inc = q('3')
    if not s['ox']:                                         # com arma ou cajado na mao, nao entorta: cortaria a peca
        move(m, range(c), 'esquerda', 1)
    return [(n, 260, 0, 0), (cl, 70, 0, 0), (inc, 70, -3, 2), (inc, 80, -5, 3), (inc, 70, -6, 1), (n, 300, -6, 0)]


def na_paleta(s, pal):
    """troca cada cor pela mais parecida da paleta do jogo, sem juntar dois tons do mesmo material"""
    usou = {}
    for c in sorted(s['cores'], key=lambda c: (TONS.index(s['cores'][c]['tom']), c)):
        k = s['cores'][c]
        if k['tom'] == 'brilho':
            continue
        u, x = usou.setdefault(k['mat'], []), rgb(k['hex'])
        L = [h for h in pal if h not in u]
        if not L:
            continue
        h = min(L, key=lambda h: brilho(h)) if k['tom'] in ('contorno', 'olho') else min(L, key=lambda h: dist(rgb(h), x))
        if k['tom'] in ('contorno', 'olho') or dist(rgb(h), x) < (26000 if familia_cor(rgb(h)) == familia_cor(x) else 6000):
            s['cores'][c] = dict(k, hex=h)
            u.append(h)


CAB = ('TAMANHO', 'ESPELHO', 'LUZ', 'CONTORNO', 'FUNDO', 'CINTURA', 'CORPO', 'DESCE', 'ENCAIXE')


GRUDADO = re.compile(r'(?<![\w,])(?:(?:SPRITE|TAMANHO|ESPELHO|CORES|DESENHO|JUNTA|VESTE|TINTA|FORMA|CAIXA|BOLA|RISCO|TEXTURA|MOVE|PERSONAGEM|BASE|MUDA|COPIA|PRONTA|ANIMA|ANIMACAO|ENCAIXE|CLIMA|PALETA|ESTILO|FUNDO|ROUPA|COR|FIM)(?=[\s:]|$)|LUZ(?=\s*:?\s*(?:direita|esquerda|cima))|CONTORNO(?=\s*:?\s*(?:sim|n[aã]o)))')


def desgruda(texto):
    """copiar de um chat pode juntar tudo numa linha so: volta um comando por linha"""
    r = []
    for l in texto.split('\n'):
        n = GRUDADO.findall(l)
        if len(n) > 2 or len(n) == 2 and 'FIM' in n:
            l = GRUDADO.sub(lambda m: '\n' + m[0], l)
            l = re.sub(r'\s(?=\d{1,3}\s?[:|]\s*\d+[A-Za-z.](?:\s|$))', '\n', l)
            l = re.sub(r'\s(?=[A-Za-z]\s[0-9A-Fa-f]{6}\s)', '\n', l)
            l = re.sub(r'(ANIMA(?:CAO)?\s*:?\s*\w+)\s+([^\n]*)', lambda m: m[1] + '\n' + re.sub(r'(\s\d+(?:\s(?:SOBE|DESCE|FRENTE|TRAS)\s\d+)*)\s+(?=\w)', r'\1\n', m[2], flags=re.I), l)
        r.append(l)
    return '\n'.join(r)


CORPO = re.compile(r'^\W*JUNTA\s*:?\s*(homem|magro|forte|mulher|cao|lobo|felino)_(parado|andar1|andar2|guarda|arco|sentado|andando|correndo)\b', re.I)


ANTIGA = re.compile(r'^\W*VESTE\b.*\b(capa|capuz|tunica|casaco|aljava|chapeu|arco|espada|cajado|sapato)\b', re.I)


def expande(texto):
    """todo corpo pronto sai animado: respira parado, e anda (bicho tambem corre)"""
    r, L, i = [], texto.split('\n'), 0
    novo = re.compile(r'^\W*(SPRITE|PERSONAGEM|MUDA|COPIA|PRONTA|ANIMA|ANIMACAO|PALETA|ESTILO|CLIMA|ROUPA|FIM)\b', re.I)
    while i < len(L):
        m = re.match(r'^\W*SPRITE\s*:?\s*(\w+)(.*)$', L[i], re.I)
        if not m:
            r.append(L[i])
            i += 1
            continue
        j = i + 1
        while j < len(L) and not novo.match(L[j]):
            j += 1
        B, i = L[i + 1:j], j + 1 if j < len(L) and re.match(r'^\W*FIM\b', L[j], re.I) else j
        n, a = m[1], next((q for q in (CORPO.match(l) for l in B) if q), None)
        if a and a[1].lower() in ('homem', 'magro', 'forte', 'mulher') and not any(ANTIGA.match(l) for l in B):      # sem roupa antiga: calca comprida e sapato
            k = next(x for x, l in enumerate(B) if CORPO.match(l)) + 1
            B = B[:k] + ['VESTE sapato'] + B[k:]
        r += [f'SPRITE {n}{m[2]}'] + [re.sub(r'_(anda|corre)ndo\b', r'_\g<1>1', l, flags=re.I) if CORPO.match(l) else l for l in B] + ['FIM']
        if not a:
            continue
        # detalhe preso em ponto do corpo acompanha o passo; em numero solto, ou com cenario, nao
        solto = any(re.match(r'^\W*\d+\s*[:|]', l) or re.match(r'^\W*(FORMA|CAIXA|BOLA|RISCO)\b', l, re.I)
                    and len(re.findall(r'-?\d+\s*,\s*-?\d+', PONTO.sub(' ', l))) > (1 if re.match(r'^\W*BOLA', l, re.I) else 0) for l in B)
        pose, bicho = a[2].lower(), a[1].lower() in ('cao', 'lobo', 'felino')
        faz = [pose] if solto and pose in ('andando', 'correndo') else [] if solto or pose in ('arco', 'sentado') else ['andando', 'correndo'] if bicho else ['andando']

        def quadro(nome, p):
            return [f'SPRITE {nome}{m[2]}', f'FAMILIA {n}'] + [re.sub(r'(_)' + pose + r'\b', '_' + p, l, flags=re.I) if CORPO.match(l) else l for l in B] + ['FIM']
        if not solto:
            if pose in ('andando', 'correndo'):
                r += quadro(f'{n}_base', 'parado') + [f'PRONTA respirar {n}_base COMO {n}_parado']
            else:
                r.append(f'PRONTA respirar {n} COMO {n}_parado')
        for t in faz:
            for k in range(1, 7):
                r += quadro(f'{n}_{t}{k}', ('corre' if t == 'correndo' else 'mira' if pose == 'guarda' else 'anda') + str(k))
            r += [f'ANIMA {n}_{t}'] + [f'{n}_{t}{k} {120 if t == "andando" else 75}' for k in range(1, 7)] + ['FIM']
    return '\n'.join(r)


def le(texto, antes=None):
    """texto (pode ter conversa no meio) -> dict S sprites, A animacoes, P prontas, E erros"""
    antes = antes or dict(S={}, A={}, P={})
    S = {n: dict(s, nova=False) for n, s in antes['S'].items() if not s['pronta']}
    A = {n: dict(a, nova=False) for n, a in antes['A'].items() if n not in antes['P']}
    P, E = {n: dict(p, nova=False) for n, p in antes['P'].items()}, []
    s, modo, an, alvo, ops, pal, linha, tons, clima = None, '', None, None, [], [], '', 58, None
    U, veste = {n: list(v) for n, v in antes.get('U', {}).items()}, ''     # roupas prontas

    def familia(n):
        return [n] + [k for k, v in S.items() if v['fam'] == S[n]['fam'] and k != n and S[n]['fam'] == n]

    def monta():                                            # fecha um SPRITE: junta as linhas escritas
        w, meia = s['w'], (s['w'] + 1) // 2
        certo = meia if s['espelho'] else w
        for y in range(1, s['h'] + 1):
            t = s['lin'].get(y)
            if t is None and any(o[0] == 'forma' or o[0] == 'junta' and not s['lin'] for o in ops):
                t = '.' * certo
            if t is None:
                s['erros'].append(f'Falta a linha {y:02d}.')
                t = ''
            elif len(t) != certo and not (s['espelho'] and len(t) == w):
                d = len(t) - certo
                s['erros'].append(f'Linha {y:02d} soma {len(t)}, precisa somar {certo}. ' + (f'Sobrou {d}.' if d > 0 else f'Faltou {-d}.'))
            if s['espelho'] and len(t) != w:
                t = (t + '.' * meia)[:meia]
                t += t[::-1][w % 2:]
            s['L'].append((t + '.' * w)[:w])
        for y in sorted(s['lin']):
            if y > s['h']:
                s['erros'].append(f'Linha {y:02d} passa da altura {s["h"]}.')
        S[s['nome']] = s

    def fecha():
        nonlocal s, alvo, ops
        if s:
            if s['w'] < 1 or s['h'] < 1:
                E.append(f'SPRITE {s["nome"]}: falta a linha TAMANHO, por exemplo TAMANHO 20x24.')
            else:
                monta()
                alvo = s['nome']
        if alvo:
            aplica(alvo, ops)
        s, alvo, ops = None, None, []

    def aplica(nome, ops):
        F, dono = familia(nome), S[nome]
        base = dono['oy']
        for n in F:
            S[n].update(pal=pal, linha=linha, clima=clima)
        for v in (S[n] for n in F):
            var = v is not dono
            for o in ops:
                if o[0] == 'linha':
                    y, t = o[1], o[2]
                    if var and y - base > v['corpo']:
                        continue
                    i, w = y - 1 - base + v['oy'] + (v['desce'] if var else 0), v['w']
                    if v['espelho'] and len(t) == (w + 1) // 2 and w > 1:
                        t += t[::-1][w % 2:]
                    if not 1 <= y <= len(dono['L']):
                        if not var:
                            v['erros'].append(f'Linha {y:02d} passa da altura {len(v["L"])}.')
                    elif len(t) != w:
                        if not var:
                            d = len(t) - w
                            v['erros'].append(f'Linha {y:02d} soma {len(t)}, precisa somar {w}. ' + (f'Sobrou {d}.' if d > 0 else f'Faltou {-d}.') + ' Deixei a linha antiga.')
                    elif i < len(v['L']):
                        v['L'][i] = t
                elif o[0] == 'move':
                    move(v, [y - 1 - base + v['oy'] + (v['desce'] if var else 0) for y in o[1] if not var or y - base <= v['corpo']], o[2], o[3])
                elif o[0] == 'cab':
                    v[o[1]] = o[2]
                elif o[0] == 'erro' and not var:
                    v['erros'].append(o[1])
            for o in ops:                                   # os pontos do primeiro corpo ja valem para o que vem antes dele
                if o[0] == 'junta' and not v['pontos'] and S.get(o[1]) and S[o[1]]['pontos']:
                    e = S[o[1]]['encaixe'] or (1, 1)
                    x, y = (o[2] + v['ox'] - v['ox0'], o[3] + v['oy'] - base) if o[2] else (e[0] + v['ox'], e[1] + v['oy'])
                    v['pontos'] = {k: (a + x - 1, b + y + v['desce'] - 1) for k, (a, b) in S[o[1]]['pontos'].items()}
            for o in ops:
                if o[0] == 'tinta' and not any(q['mat'] == o[1] for q in v['cores'].values()):
                    c = next((c for c in 'IOVYZabcdefghijklmnopqrstuvwxyz' if c not in v['cores']), 'Z')
                    v['cores'][c] = dict(hex=o[2], mat=o[1], tom='meio')
                if o[0] == 'forma':
                    dx, dy = v['ox'] - v['ox0'], v['oy'] - base + v['desce']
                    pts = acha_pontos(v, o[3], dx, dy)
                    e = pinta(v, o[1], o[2], pts, o[4], dx, dy) if pts is not None else f'{o[1].upper()} {o[2]}: ombro, mao e cintura so existem com um corpo. Escreva antes JUNTA homem_parado, por exemplo.'
                    if e and not var:
                        v['erros'].append(e)
                if o[0] == 'textura':
                    e = textura(v, o[1], o[2])
                    if e and not var:
                        v['erros'].append(e)
                if o[0] == 'junta':
                    dono_ = next((q[1] for q in ops if q[0] == 'junta' and S.get(q[1]) and S[q[1]]['pontos']), '')
                    p = S.get(o[1]) or S.get(dono_.split('_')[0] + '_' + o[1])      # cabeca_alta vira cao_cabeca_alta
                    if not p:
                        if not var:
                            v['erros'].append(f'JUNTA: nao existe peca chamada "{o[1]}". Pecas: ' + ', '.join(k for k, q in S.items() if q['encaixe']) + '.')
                        continue
                    e = p['encaixe'] or (1, 1, False)
                    if o[5]:
                        q = acha_pontos(v, [o[5]], 0, 0)
                        if not q:
                            if not var:
                                v['erros'].append(f'JUNTA {o[1]}: esse ponto so existe com um corpo. Escreva antes JUNTA cao_parado, por exemplo.')
                            continue
                        a = p.get('ancora') or (1, 1)
                        junta(v, p, q[0][0] - a[0] + 1, q[0][1] - a[1] + 1, o[4])
                        continue
                    x, y = (o[2] + v['ox'] - v['ox0'], o[3] + v['oy'] - base) if o[2] else (e[0] + v['ox'], e[1] + v['oy'])
                    junta(v, p, x, y + v['desce'], o[4] or e[2])
            for o in ops:
                if o[0] == 'cor':
                    v['cores'][o[1]] = o[2]
                elif o[0] == 'mat':
                    achou = False
                    for c, k in list(v['cores'].items()):
                        if k['mat'] == o[1]:
                            v['cores'][c] = dict(k, hex=rampa(o[2], k['tom'], tons))
                            achou = True
                    if not achou and not var:
                        v['erros'].append(f'COR: nao existe "{o[1]}" neste desenho. Existem: ' + ', '.join(sorted({k["mat"] for k in v['cores'].values()})) + '.')
            v['ox0'] = v['ox']

    fila = expande(desgruda(texto.replace('\r', ''))).split('\n')[::-1]
    while fila:
        bruta = fila.pop()
        if bruta == '\x02':
            k = len(ops)
            continue
        if bruta == '\x01':                                 # fim de uma roupa que fica atras: passa para antes do corpo
            i = next((i for i, o in enumerate(ops[:k]) if o[0] == 'junta' and S.get(o[1]) and S[o[1]]['pontos']), k)
            ops = ops[:i] + ops[k:] + ops[i:k]
            continue
        l = bruta.strip()
        if not re.match(r'^[A-Za-z]\s*[:=\-]?\s*#', l):
            l = re.sub(r'[`*#>]+', ' ', l).strip()
        l = re.sub(r'^[-\u2022]\s+', '', l)
        if not l:
            continue
        if re.match(r'^(FORMA|CAIXA|BOLA|RISCO|JUNTA)\b', l, re.I):
            l = troca_pontos(l)
        up = limpo(l).upper()
        if veste:                                           # dentro de ROUPA: guarda as linhas
            if up == 'FIM':
                veste = ''
            else:
                U[veste].append(l)
            continue
        m = re.match(r'^ROUPA\s*:?\s*(\w+)\s*(ATRAS)?$', up)
        if m:
            fecha()
            modo, veste = '', m[1].lower()
            U[veste] = [m[2] or '']
            continue
        m = re.match(r'^PALETA\s*:?\s+(.*)$', limpo(bruta).upper().replace('#', ' ').strip())
        if m:
            fecha()
            modo = ''
            pal = [x.lower() for x in re.findall(r'\b[0-9A-F]{6}\b', m[1])]
            continue
        if re.match(r'^ESTILO\s*:?\s+(CONTORNO|TONS)', up):
            fecha()
            modo = ''
            linha = 'colorido' if 'COLORID' in up else ''
            m = re.search(r'TONS\s+(\d+)', up)
            tons = max(40, min(int(m[1]), 85)) if m else 58
            continue
        if re.match(r'^CLIMA\s+\w', up):
            fecha()
            modo = ''
            clima = de_clima(up)
            continue
        m = re.match(r'^SPRITE\s*:?\s*(\w+)', up)
        if m:
            fecha()
            n = m[1].lower()
            s = dict(nome=n, fam=n, w=0, h=0, espelho=False, luz='direita', contorno=True, fundo='191d30', cores=cores_padrao(), pontos={}, lin={}, L=[], erros=[],
                     nova=True, pronta=False, cintura=0, corpo=0, desce=0, encaixe=None, ox=0, oy=0, ox0=0)
            modo, an = 'cab', None
            m = re.search(r'(\d+)\s*X\s*(\d+)', up)
            if m:
                s['w'], s['h'] = min(int(m[1]), 128), min(int(m[2]), 128)
            continue
        m = re.match(r'^COPIA\s*:?\s*(\w+)\s*(?:COMO|->|=>|PARA)\s*(\w+)', up)
        if m:
            fecha()
            b, n, an, modo = m[1].lower(), m[2].lower(), None, 'cab'
            if b not in S:
                E.append(f'COPIA: nao existe sprite chamado "{b}". Cole antes o bloco dele.')
                continue
            f = S[b]['fam']
            S[n] = copia(S[b], n)
            S[n].update(fam=f if n.startswith(f + '_') else n, encaixe=None if n != b else S[b]['encaixe'], ox0=S[b]['ox'])
            alvo = n
            continue
        m = re.match(r'^PERSONAGEM\s*:?\s*(\w+)(?:\s*,?\s*BASE\s*:?\s*(\w+))?', up)
        if m:
            fecha()
            modo, an = 'pers', None
            quem = m[1].lower()
            if not m[2]:
                continue
            up = 'BASE ' + m[2]
        m = re.match(r'^BASE\s*:?\s*(\w+)', up)
        if m and modo == 'pers':
            b, n, modo = m[1].lower(), quem, 'cab'
            if b not in S:
                E.append(f'PERSONAGEM {n}: nao existe base "{b}". Bases: ' + ', '.join(k for k, v in S.items() if v['corpo'] and v['fam'] == k and not v['nova']) + '.')
                continue
            if n == b:
                n += '_novo'
            de = {k: n + k[len(b):] for k in familia(b)}
            for k, q in de.items():
                S[q] = copia(S[k], q)
                S[q].update(fam=n, ox0=S[k]['ox'])
            for k in [k for k, v in A.items() if v['fam'] == b]:
                A[n + k[len(b):]] = dict(fam=n, nova=True, q=[(de.get(q[0], q[0]),) + tuple(q[1:]) for q in A[k]['q']])
            for k in [k for k, v in P.items() if v['base'] == b]:
                P[n + k[len(b):]] = dict(P[k], base=n, nova=True)
            alvo = n
            continue
        m = re.match(r'^MUDA\s*:?\s*(\w+)', up)
        if m:
            fecha()
            n, an, modo = m[1].lower(), None, 'cab'
            if n not in S:
                E.append(f'MUDA: nao existe desenho chamado "{n}". Existem: ' + (', '.join(k for k, v in S.items() if v['nova']) or 'nenhum') + '.')
                continue
            for k in familia(n):
                S[k].update(nova=True, erros=[], ox0=S[k]['ox'])
            for v in list(A.values()) + list(P.values()):
                v['nova'] = v['nova'] or v.get('fam', v.get('base')) == n
            alvo = n
            continue
        m = re.match(r'^PRONTA\s*:?\s*(\w+)\s+(\w+)(?:\s+CINTURA\s+(\d+))?\s*(?:COMO|->)\s*(\w+)', up)
        if m:
            fecha()
            t, b, n, an, modo = m[1].lower(), m[2].lower(), m[4].lower(), None, ''
            if b not in S:
                E.append(f'PRONTA: nao existe sprite chamado "{b}".')
            elif t not in ('respirar', 'flutuar', 'pular', 'dano'):
                E.append(f'PRONTA: movimento "{t}" nao existe. Use respirar, flutuar, pular ou dano.')
            else:
                A.pop(n, None)
                P[n] = dict(tipo=t, base=b, c=int(m[3] or 0), nova=True)
            continue
        m = re.match(r'^ANIMA(?:CAO)?\s*:?\s*(\w+)', up)
        if m:
            fecha()
            an, modo = m[1].lower(), 'anima'
            P.pop(an, None)
            A[an] = dict(fam=next((v['fam'] for v in S.values() if an.startswith(v['fam'] + '_')), ''), nova=True, q=[])
            continue
        if up == 'FIM':
            fecha()
            modo, an = '', None
            continue
        if modo == 'anima':
            m = re.match(r'^(\w+)\s+(\d+)\b(.*)$', up)
            if m:
                dx = dy = 0
                for p, n in re.findall(r'(SOBE|DESCE|FRENTE|TRAS)\s+(\d+)', m[3]):
                    n = int(n)
                    dy += n if p == 'SOBE' else -n if p == 'DESCE' else 0
                    dx += n if p == 'FRENTE' else -n if p == 'TRAS' else 0
                A[an]['q'].append((m[1].lower(), max(20, int(m[2])), dx, dy))
            continue
        if not s and not alvo:
            continue
        m = re.match(r'^FAMILIA\s+(\w+)$', up)
        if m:
            if s:
                s['fam'], s['corpo'] = m[1].lower(), 999
            continue
        m = re.match(r'^ANCORA\s+(-?\d+)\s+(-?\d+)$', up)
        if m:
            if s:
                s['ancora'] = (int(m[1]), int(m[2]))
            continue
        m = re.match(r'^PONTOS\s+(.*)$', up)
        if m:
            if s:
                s['pontos'] = {k.lower(): (int(a), int(b)) for k, a, b in re.findall(r'(\w+)\s+(\d+),(\d+)', m[1]) if k.lower() in PONTOS}
            continue
        m = re.match(r'^VESTE\s*:?\s+(.*)$', up)
        if m:
            for n in reversed(re.findall(r'\w+', m[1].lower())):
                if n in U:
                    fila += (['\x01'] if U[n][0] else []) + U[n][:0:-1] + (['\x02'] if U[n][0] else [])
                elif n not in ('e', 'nada'):
                    ops.append(('erro', f'VESTE: nao existe roupa chamada "{n}". Roupas: ' + ', '.join(U) + '.'))
            continue
        m = re.match(r'^TINTA\s*:?\s+(\w+)\s*[:=]?\s+([0-9A-F]{6}|[A-Z]+)$', up)
        if m:
            h = m[2].lower()
            h = h if re.match(r'^[0-9a-f]{6}$', h) else NOMES.get(h)
            ops.append(('tinta', m[1].lower(), h) if h else ('erro', f'TINTA: nao conheco a cor "{m[2].lower()}". Use 6 letras e numeros, por exemplo c83c3c.'))
            continue
        m = re.match(r'^(' + '|'.join(CAB) + r')\s*:?\s+(\S.*)$', up)
        if m:
            v, k = m[2].lower(), m[1].lower()
            n = [int(x) for x in re.findall(r'-?\d+', v)]
            if k == 'tamanho':
                if len(n) > 1 and s:
                    s['w'], s['h'] = min(abs(n[0]), 128), min(abs(n[1]), 128)
                continue
            if k == 'luz':
                x = next((d for d in ('direita', 'esquerda', 'cima') if d in v), 'direita')
            elif k == 'fundo':
                f = re.search(r'[0-9a-f]{6}', v)
                x = f[0] if f else '191d30'
            elif k == 'encaixe':
                x = (n[0], n[1], 'atras' in v) if len(n) > 1 else None
            elif k in ('cintura', 'corpo', 'desce'):
                x = n[0] if n else 0
            else:
                x = v.startswith('s')
            if s:
                s[k] = x
            else:
                ops.append(('cab', k, x))
            continue
        m = re.match(r'^COR\s*:?\s+([A-Z ]+?)\s*[:=]?\s+#?([0-9A-F]{6}|[A-Z]+)\b', limpo(bruta).upper().replace('#', ' ').strip())
        if m:
            h = m[2].lower()
            h = h if re.match(r'^[0-9a-f]{6}$', h) else NOMES.get(h)
            ops.append(('mat', m[1].lower().strip(), h) if h else ('erro', f'COR: nao conheco a cor "{m[2].lower()}". Use 6 letras e numeros, por exemplo c83c3c.'))
            continue
        m = re.match(r'^TEXTURA\s*:?\s+([A-Z0-9 ]+?)\s+(?:COMO\s+|DE\s+)?([A-Z]+)$', up)
        if m:
            ops.append(('textura', m[1].lower(), m[2].lower()))
            continue
        m = re.match(r'^(FORMA|CAIXA|BOLA|RISCO)\s*:?\s+(.*?)\s*((?:-?\d+\s*[,X]\s*-?\d+[\s;]*)+)(.*)$', up)
        if m:
            pts = [(int(a), int(b)) for a, b in re.findall(r'(-?\d+)\s*[,X]\s*(-?\d+)', m[3])]
            nome = re.match(r'^(?:FORMA|CAIXA|BOLA|RISCO)\s*:?\s+(\w+(?: [A-Za-z]+)*)', limpo(l), re.I)
            ops.append(('forma', m[1].lower(), nome[1] if nome else '', pts[:60], 'CHAT' in m[4] or 'LIS' in m[4]))
            modo = 'desenho' if s else modo
            continue
        m = re.match(r'^JUNTA\s*:?\s*(\w+)(?:.*?COLUNA\s+(-?\d+).*?LINHA\s+(-?\d+))?(.*)$', up)
        if m:
            if m[1].lower() not in ('nada', 'nenhuma'):
                q = re.search(r'(\d{5,}),(-?\d+)', m[4])      # preso num ponto do corpo
                ops.append(('junta', m[1].lower(), int(m[2] or 0), int(m[3] or 0), 'ATRAS' in up, (int(q[1]), int(q[2])) if q else None))
            continue
        if up.startswith('CORES'):
            modo = 'cores'
            if s and 'SO ESTAS' in up:
                s['cores'] = {}
            continue
        if up.startswith('DESENHO') or up.startswith('LINHAS:'):
            modo = 'desenho'
            continue
        m = re.match(r'^MOVE\s+(?:LINHAS?\s+)?([\d\s,A\-]+?)\s+(BAIXO|CIMA|DIREITA|ESQUERDA)(?:\s+(\d+))?$', up)
        if m:
            ops.append(('move', faixa(m[1].lower()), m[2].lower(), min(int(m[3] or 1), 40)))
            continue
        m = re.match(r'^(?:LINHA\s+)?(\d+)\s*[:|)]\s*(.+)$', l, re.I)
        if m:
            y, t = int(m[1]), fileira(m[2])
            if t is None:
                e = f'Linha {y:02d} ilegivel: "{m[2][:40]}". Escreva assim: {y:02d}: 3. 2K 5H'
                if s:
                    s['erros'].append(e)
                    s['lin'].setdefault(y, '')
                else:
                    ops.append(('erro', e))
            elif s:
                s['lin'][y] = t
            else:
                ops.append(('linha', y, t))
            continue
        if modo != 'desenho':
            c = cor(l)
            if c and s:
                s['cores'][c[0]] = c[1]
            elif c:
                ops.append(('cor', c[0], c[1]))
    fecha()
    for v in S.values():
        ruins = {}
        for y, t in enumerate(v['L']):
            for c in t:
                if c != '.' and c not in v['cores']:
                    ruins.setdefault(c, []).append(y + 1)
        for c, ys in ruins.items():
            if c.upper() in v['cores']:
                v['L'] = [t.replace(c, c.upper()) for t in v['L']]
            else:
                v['erros'].append(f'Letra {c} nao tem cor. Aparece na linha {ys[0]:02d}. Crie a cor ou troque a letra.')
    for v in S.values():
        if v['nova']:
            if v.get('pal') and not v.get('clima'):
                na_paleta(v, v['pal'])
    T = dict(S)
    R = {}
    for n, p in P.items():
        b = S[p['base']]
        z = b['pontos'].get('cintura') or b['pontos'].get('barriga')
        R[n] = dict(fam=b['fam'], nova=p['nova'], q=pronta(p['tipo'], b, p['c'] or (z[1] if z else (b['cintura'] or len(b['L']) * 6 // 10) + b['oy']), n, T))
    for n, a in A.items():
        q = [k for k in a['q'] if k[0] in T]
        for k in a['q']:
            if k[0] not in T:
                E.append(f'ANIMA {n}: nao existe sprite chamado "{k[0]}".')
        R[n] = dict(a, q=q)
    return dict(S=T, A=R, P=P, U=U, E=E)


def rgb(h):
    return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))


def brilho(h):
    r, g, b = rgb(h)
    return (2126 * r + 7152 * g + 722 * b) // 10000


def grupos(P, V):
    P, R = set(P), []
    for p in sorted(P, key=lambda p: (p[1], p[0])):
        if p not in P:
            continue
        P.discard(p)
        f, g = [p], []
        while f:
            a = f.pop()
            g.append(a)
            for i, j in V:
                b = (a[0] + i, a[1] + j)
                if b in P:
                    P.discard(b)
                    f.append(b)
        R.append(sorted(g, key=lambda p: (p[1], p[0])))
    return R


def lista(ys, n=10):
    ys = sorted(set(ys))
    r, i = [], 0
    while i < len(ys):
        j = i
        while j + 1 < len(ys) and ys[j + 1] == ys[j] + 1:
            j += 1
        r.append(f'{ys[i]:02d}' if i == j else f'{ys[i]:02d} a {ys[j]:02d}')
        i = j + 1
    return ', '.join(r[:n]) + (' e outras' if len(r) > n else '')


def laudo(s):
    """-> nota, erros, avisos"""
    w, h, C = s['w'], len(s['L']), s['cores']
    E, W, perde = list(s['erros']), [], 0
    g = {(x, y): c for y, t in enumerate(s['L']) for x, c in enumerate(t) if c != '.' and c in C}
    if not g:
        return 0, E + ['O desenho esta vazio.'], W
    cheio = len(g) == w * h
    if len(set(g.values())) == 1:                           # silhueta ou clarao de um tom so
        return max(0, 100 - 15 * len(E)), E, W
    tom = {c: C[c]['tom'] for c in C}

    def avisa(peso, t):
        nonlocal perde
        perde += peso
        W.append(t)
    G = sorted(grupos(g, V8), key=lambda k: -len(k))
    p1 = [k for k in G[1:] if len(k) < 3]
    p2 = [k for k in G[1:] if len(k) >= 3]
    if p1:
        avisa(4, f'Pixel perdido, longe do desenho: linha {lista([k[0][1] + 1 for k in p1])}. Apague ou encoste.')
    if p2:
        avisa(4, f'Parte solta do corpo: linhas {lista([p[1] + 1 for k in p2 for p in k])}. Se nao for de proposito, encoste.')
    vazio = [(x, y) for y in range(h) for x in range(w) if (x, y) not in g]
    B = [k for k in grupos(vazio, V4) if len(k) <= 6 and not s['pontos'] and not any(x in (0, w - 1) or y in (0, h - 1) for x, y in k)]
    if B:
        avisa(4, 'Buraco no meio do desenho: ' + '; '.join(f'linha {k[0][1] + 1:02d} coluna {k[0][0] + 1}' for k in B[:5]) + '. Feche, se nao for de proposito.')
    borda = [p for p in g if any((p[0] + i, p[1] + j) not in g for i, j in V4)]
    clima = s.get('clima')
    if s['contorno'] and not cheio and not clima:
        ab = [p for p in borda if tom[g[p]] != 'contorno']
        if len(ab) * 100 > len(borda) * 6:
            avisa(8, f'Contorno aberto: {len(ab)} pixels da borda sem contorno, nas linhas {lista([p[1] + 1 for p in ab])}. Comece e termine cada trecho com K.')
    gr = [p for p in g if all(g.get((p[0] + i, p[1] + j)) and tom[g[(p[0] + i, p[1] + j)]] == 'contorno' for i, j in V8 + ((0, 0),))]
    if gr and not cheio and not clima:
        avisa(4, f'Contorno grosso demais perto da linha {lista([p[1] + 1 for p in gr])}. Use 1 pixel, ou 2 onde duas partes se encontram.')
    M = {}
    for p, c in g.items():
        M.setdefault(C[c]['mat'], {}).setdefault(tom[c], []).append(p)
    for m in sorted(M):
        T = {t: M[m][t] for t in ('sombra', 'meio', 'luz') if t in M[m]}
        n = sum(len(v) for v in T.values())
        if n >= 24 and n * 10 >= len(g) and len(T) < 2 and not re.match(r'^(ar ?\d*|aceso|frente)$', m):
            avisa(5, f'"{m}" esta chapado, com um tom so. Ponha sombra do lado contrario da luz e um pouco de luz.')
        a, b = T.get('luz', []), T.get('sombra', [])
        if len(a) >= 4 and len(b) >= 4 and not cheio and not (s['pontos'] and m in ('pele', 'cabelo', 'calca', 'bota', 'lamina', 'pata', 'capa')):
            e = 1 if s['luz'] == 'cima' else 0
            v = sum(p[e] for p in a) * len(b) - sum(p[e] for p in b) * len(a)
            if (v <= 0) if s['luz'] == 'direita' else (v >= 0):
                avisa(6, f'Luz trocada em "{m}": a luz do sprite vem da {s["luz"]}, mas a parte clara esta do outro lado.' if e == 0 else f'Luz trocada em "{m}": a luz vem de cima, mas a parte clara esta embaixo.')
    ys = sorted({y for _, y in g})
    if not cheio:
        larg = max(x for x, _ in g) - min(x for x, _ in g) + 1
        for nome, f in (('esquerdo', min), ('direito', max)) if larg > 12 else ():
            e = [f(x for x, yy in g if yy == y) for y in ys]
            i = 0
            while i < len(e):
                j = i
                while j + 1 < len(e) and e[j + 1] == e[i]:
                    j += 1
                if (j - i + 1) >= 9 and (j - i + 1) * 100 > len(ys) * 50:
                    avisa(4, f'Lado {nome} reto demais, da linha {ys[i] + 1:02d} a {ys[j] + 1:02d}. Parece caixa. Entre ou saia 1 pixel em alguma linha.')
                i = j + 1
        if len(ys) * 100 < h * 70 and not s['pontos']:
            avisa(3, f'O desenho usa so {len(ys)} das {h} linhas. Aumente a figura ou diminua o TAMANHO.')
    conta = {}
    for c in g.values():
        conta[c] = conta.get(c, 0) + 1
    f = brilho(s['fundo'])
    some = [c for c in sorted(conta) if conta[c] >= 12 and tom[c] not in ('contorno', 'olho') and abs(brilho(C[c]['hex']) - f) < 16]
    if s['pontos'] and not cheio and not clima and sum(conta[c] for c in some) * 100 > 45 * len(g):
        avisa(6, 'Some no fundo do jogo: roupa escura em fundo escuro. Clareie a roupa, a calca ou a bota com COR.')
    if some and not cheio and not clima and not s['pontos']:
        avisa(4, 'Some no fundo do jogo: ' + ', '.join(f'{c} ({C[c]["mat"]} {tom[c]})' for c in some) + '. Clareie essa cor.')
    if len(conta) > 32:
        avisa(4, f'Cores demais: {len(conta)}. Fique com 32 ou menos.')
    so = []
    for p, c in g.items():
        if tom[c] in ('contorno', 'olho', 'brilho') or len(g) < 60:
            continue
        v = [g.get((p[0] + i, p[1] + j), '.') for i, j in V8]
        if c not in v and (all(k == '.' or C[k]['mat'] != C[c]['mat'] for k in v) or max([v.count(k) for k in v if k != '.' and tom[k] != 'contorno'] + [0]) > 4):
            so.append(p)
    so.sort(key=lambda p: (p[1], p[0]))
    if clima:
        R = [k for l in pixels(s) for k in l if k and k not in clima['ar']]
        q = R.count(clima['massa']) * 100 // max(1, len(R))
        if q < clima['sombra'] - 15:
            avisa(6, f'Claro demais para o estilo travado: {q}% de sombra, a referencia tem {clima["sombra"]}%. Pinte mais partes com sombra.')
        elif q > min(97, clima['sombra'] + 15):
            avisa(6, f'Escuro demais para o estilo travado: {q}% de sombra, a referencia tem {clima["sombra"]}%. Ponha luz em mais beiradas.')
    if s['pontos']:
        Z = s['pontos']

        def perto(k, r, mat):
            return sum(1 for (x, y), c in g.items() if abs(x + 1 - Z[k][0]) <= r and abs(y + 1 - Z[k][1]) <= r and C[c]['mat'] == mat)
        if 'olho' in Z and 'cintura' in Z and perto('olho', 4, 'pele') < 5:
            avisa(8, f'O rosto sumiu. Deixe pele aparecendo perto da linha {Z["olho"][1]:02d} coluna {Z["olho"][0]}, ou escreva VESTE rosto no fim.')
        if 'mao_frente' in Z and 'mao_tras' in Z and not perto('mao_frente', 4, 'pele') and not perto('mao_tras', 4, 'pele'):
            avisa(5, f'As maos sumiram. A da frente fica na linha {Z["mao_frente"][1]:02d} coluna {Z["mao_frente"][0]}. Se nao for luva, escreva VESTE maos no fim.')
        reta, telha = [], {}
        for y in range(h) if 'cintura' in Z else ():
            x = 0
            while x < w:
                m, i = C[g[x, y]]['mat'] if (x, y) in g else '', x
                while x < w and (C[g[x, y]]['mat'] if (x, y) in g else '') == m:
                    x += 1
                if not m or re.match(r'^(ar ?\d*|aceso|frente|pele)$', m):
                    continue
                n = 0
                for q in range(i, x + 1):
                    if q < x and y + 1 < h and Z['cintura'][1] + 4 < y + 1 < Z['pe_frente'][1] - 3 and ((q, y + 1) not in g or C[g[q, y + 1]]['mat'] != m):
                        n += 1
                    else:
                        if n >= 9:
                            reta.append(y + 1)
                        n = 0
                if sum(1 for q in range(i + 1, x) if g[q, y] != g[q - 1, y]) >= 10:
                    telha.setdefault(m, []).append(y + 1)
        if reta:
            avisa(4, f'Barra da roupa reta como regua, linha {lista(reta)}. Pano cai em pontas: suba e desca 1 ou 2 pixels.')
        for m in sorted(telha):
            if len(telha[m]) >= 6:
                avisa(6, f'Dobras demais em "{m}", linhas {lista(telha[m])}. Parece telha. Deixe 2 ou 3 dobras largas e desiguais, saindo do ombro ou do cinto.')
    if len(so) > 5 and not (clima and len(so) * 100 < 2 * len(g)):
        avisa(4, f'{len(so)} pixels sozinhos parecem sujeira: ' + '; '.join(f'linha {y + 1:02d} coluna {x + 1}' for x, y in so[:8]) + '. Troque pela cor do vizinho.')
    return max(0, 100 - 15 * len(E) - perde), E, W


def mapa(s):
    w = s['w']
    r = ['    ' + ''.join(str((x + 1) // 10 % 10) if (x + 1) % 10 == 0 else ' ' for x in range(w)), '    ' + ''.join(str((x + 1) % 10) for x in range(w))]
    return '\n'.join(r + [f'{y + 1:02d}: {t}' for y, t in enumerate(s['L'])])


def texto_laudo(s):
    n, E, W = laudo(s)
    r = [f'LAUDO DE {s["nome"]} ({s["w"]}x{len(s["L"])}) - NOTA {n}/100']
    r += ['ERRO: ' + e for e in E] + ['AVISO: ' + a for a in W]
    if E:
        r.append(f'O QUE FAZER: conserte os ERROS primeiro. Responda so com um bloco MUDA {s["nome"]} e as linhas corrigidas, cada uma somando {s["w"]}.')
    elif W:
        r.append(f'O QUE FAZER: responda so com um bloco MUDA {s["nome"]} e as linhas que mudam, cada uma somando {s["w"]}. Aviso que for de proposito pode ficar.')
    else:
        r.append('O QUE FAZER: tecnica em ordem. Agora veja se da para reconhecer a figura e melhore a silhueta.')
    if s['pontos']:
        r.append('PONTOS DO CORPO (coluna,linha): ' + ' '.join(f'{k} {s["pontos"][k][0]},{s["pontos"][k][1]}' for k in PONTOS if k in s['pontos']))
    return '\n'.join(r + ['COMO ESTA AGORA (cada letra e um pixel):', mapa(s)])


# ---------------- imagens ----------------
def pixels(s):
    """linhas de cores prontas para pintar ('' = vazio); aqui o contorno vira colorido, se o estilo pedir"""
    if s.get('clima'):
        return acende(s)
    C, L, w, h = s['cores'], s['L'], s['w'], len(s['L'])
    R = [[C[c]['hex'] if c in C else '' for c in t] for t in L]
    if s.get('linha') != 'colorido':
        return R

    def em(x, y):
        return C.get(L[y][x]) if 0 <= x < w and 0 <= y < h else None
    memo = {}
    for y in range(h):
        for x in range(w):
            k = em(x, y)
            if not k or k['tom'] != 'contorno' or all(em(x + a, y + b) for a, b in V4):
                continue
            v = next((q for q in (em(x + a, y + b) for a, b in V4 + V8) if q and q['tom'] in ('sombra', 'meio', 'luz')), None)
            if not v:
                continue
            m = v['mat']
            if m not in memo:
                e = min((q['hex'] for q in C.values() if q['mat'] == m), key=lambda q: (brilho(q), q))
                e = rampa(e, 'sombra')
                P = [q for q in s['pal'] if brilho(q) < 75]
                memo[m] = min(P, key=lambda q: dist(rgb(q), rgb(e))) if P else e
            R[y][x] = memo[m]
    return R


def imagem(s):
    from PIL import Image
    im = Image.new('RGBA', (s['w'], len(s['L'])))
    for y, t in enumerate(pixels(s)):
        for x, c in enumerate(t):
            if c:
                im.putpixel((x, y), rgb(c) + (255,))
    return im


def bases():
    d = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'bases')
    return le('\n'.join(open(os.path.join(d, f), encoding='utf-8').read() for f in sorted(os.listdir(d)) if f.endswith('.txt')))


def carrega(fs):
    r = le('\n'.join(open(f, encoding='utf-8').read() + '\nFIM' for f in fs), bases())
    for e in r['E']:
        print('ERRO:', e)
    S = {n: s for n, s in r['S'].items() if s['nova']}
    if not S:
        sys.exit('nenhum desenho encontrado')
    return S, {n: a['q'] for n, a in r['A'].items() if a['nova'] and a['q']}


def ver(a):
    from PIL import Image
    S, _ = carrega(a.arq)
    I = [(imagem(s), rgb(s['fundo'])) for s in S.values() if not a.so or s['nome'] in a.so.split(',')]
    k = a.zoom or max(4, min(16, 1500 // sum(i.width + 2 for i, _ in I)))
    co = max(1, 1600 // (max(i.width for i, _ in I) * k + 8))
    lin = [I[i:i + co] for i in range(0, len(I), co)]
    W = max(sum(i.width * k + 8 for i, _ in l) for l in lin)
    o = Image.new('RGB', (max(W, 200), sum(max(i.height for i, _ in l) * (k + 4) + 16 for l in lin)))
    y = 0
    for l in lin:
        x, h = 0, max(i.height for i, _ in l)
        for i, f in l:
            for fundo, z, dx, dy in ((f, k, 0, 0), (f, 2, 0, h * k + 4), ((198, 186, 200), 2, i.width * 2 + 4, h * k + 4)):
                c = Image.new('RGB', i.size, fundo)
                c.paste(i, (0, 0), i)
                o.paste(c.resize((i.width * z, i.height * z), 0), (x + dx, y + dy))
            x += i.width * k + 8
        y += h * (k + 4) + 16
    o.save(a.o)
    print(a.o, o.size, '- ABRA a imagem e olhe')


def quadros(S, Q):
    from PIL import Image
    I = [(imagem(S[n]), ms, dx, dy) for n, ms, dx, dy in Q if n in S]
    x0 = min(dx - i.width // 2 for i, _, dx, _ in I)
    x1 = max(dx - i.width // 2 + i.width for i, _, dx, _ in I)
    y0 = min(-dy - i.height for i, _, _, dy in I)
    y1 = max(-dy for _, _, _, dy in I)
    f = rgb(S[Q[0][0]]['fundo'])
    r = []
    for i, ms, dx, dy in I:
        c = Image.new('RGB', (x1 - x0 + 4, y1 - y0 + 4), f)
        c.paste(i, (dx - i.width // 2 - x0 + 2, -dy - i.height - y0 + 2), i)
        r.append((c, ms))
    return r


def animar(a):
    from PIL import Image
    S, A = carrega(a.arq)
    os.makedirs(a.o, exist_ok=True)
    k = a.zoom or 8
    for n, Q in A.items():
        if not Q:
            continue
        R = quadros(S, Q)
        w, h = R[0][0].size
        o = Image.new('RGB', ((w * 4 + 4) * len(R), h * 4))
        for i, (c, _) in enumerate(R):
            o.paste(c.resize((w * 4, h * 4), 0), (i * (w * 4 + 4), 0))
        o.save(os.path.join(a.o, n + '_tira.png'))
        p = o.quantize(255, dither=0)
        G = [c.resize((w * k, h * k), 0).quantize(palette=p, dither=0) for c, _ in R]
        G[0].save(os.path.join(a.o, n + '.gif'), save_all=True, append_images=G[1:], duration=[m for _, m in R], loop=0, disposal=1)
        print(n, len(R), 'quadros')


def exportar(a):
    from PIL import Image
    S, A = carrega(a.arq)
    I = {n: imagem(s) for n, s in S.items()}
    w, h, co = max(i.width for i in I.values()), max(i.height for i in I.values()), min(8, len(I))
    o = Image.new('RGBA', (w * co, h * ((len(I) + co - 1) // co)))
    M = {}
    for k, (n, i) in enumerate(I.items()):
        x, y = k % co * w, k // co * h
        o.paste(i, (x, y))
        M[n] = dict(x=x, y=y, w=i.width, h=i.height, pe=[i.width // 2, i.height])
    o.save(a.o)
    json.dump(dict(sprites=M, animacoes={n: [dict(sprite=q, ms=ms, dx=dx, sobe=dy) for q, ms, dx, dy in Q] for n, Q in A.items()}),
              open(os.path.splitext(a.o)[0] + '.json', 'w'), indent=1)
    print(a.o, o.size)


def fazer(a):
    """um comando so: laudo, imagem, gifs, folha e json. Sai com codigo 1 se tiver ERRO"""
    fs = ([a.trava] if a.trava else []) + a.arq
    pasta = a.o or os.path.splitext(a.arq[-1])[0]
    r = le('\n'.join(open(f, encoding='utf-8').read() + '\nFIM' for f in fs), bases())
    S = {n: s for n, s in r['S'].items() if s['nova']}
    ruim = len(r['E']) + (0 if S else 1)
    for e in r['E']:
        print('ERRO:', e)
    if not S:
        print('ERRO: nenhum desenho no arquivo. Ele precisa de um bloco SPRITE ou PERSONAGEM. Modelo pronto: novo pessoa NOME')
    for s in S.values():
        if s['fam'] == s['nome'] and not s['pronta']:
            n, E, W = laudo(s)
            ruim += len(E)
            print(texto_laudo(s) if E else '\n'.join([f'{s["nome"]}: nota {n}/100'] + ['AVISO: ' + w for w in W]))
    if ruim:
        print('\nPAROU: conserte cada ERRO no arquivo de texto e rode o mesmo comando de novo.')
        sys.exit(1)
    os.makedirs(pasta, exist_ok=True)
    j = lambda x: os.path.join(pasta, x)
    b = argparse.Namespace(arq=fs, so=None, zoom=None)
    mudos = [n for n, s in S.items() if s['fam'] == s['nome'] and not s['pronta']]
    for f, o, so in ((ver, 'ver.png', ','.join(mudos)), (animar, '', None), (exportar, 'folha.png', None)):
        b.o, b.so = j(o) if o else pasta, so
        f(b)
    print(f'\nPRONTO em {pasta}/\n  ver.png     abra e olhe antes de dizer que ficou bom\n  *.gif       animacoes\n  *_tira.png  quadros lado a lado\n  folha.png + folha.json   para o jogo')


MODELOS = dict(
    pessoa='SPRITE {n}\nTAMANHO 84x96\nCONTORNO nao\nJUNTA homem_parado COLUNA 16 LINHA 16\nVESTE jaqueta cabelo_curto\nCOR roupa 4c6450\nCOR calca 505868\nCOR cabelo 5c4438\nFIM\n',
    medieval='SPRITE {n}\nTAMANHO 84x96\nCONTORNO nao\nJUNTA homem_parado COLUNA 16 LINHA 16\nVESTE capa tunica cinto cabelo_curto\nCOR roupa 7c7058\nCOR capa vinho\nFIM\n',
    fofo='PERSONAGEM {n}\nBASE heroi\nCOR roupa 7c2840\nCOR calca azul\nCOR cabelo 5c4438\nFIM\n',
    bicho='SPRITE {n}\nTAMANHO 128x88\nCONTORNO nao\nJUNTA lobo_parado COLUNA 6 LINHA 24\nCOR pelo 6c6474\nFIM\n',
    cena='SPRITE {n}\nTAMANHO 96x96\nCONTORNO nao\nTINTA pedra 6c6c7c\nCAIXA ar1 1,1 96,96\nFORMA ar2 1,60 30,30 70,24 96,40 96,96 1,96\nBOLA ar4 70,30 9,9\nFORMA pedra 30,84 30,44 34,44 34,40 38,40 38,44 44,44 44,40 48,40 48,44 52,44 52,84\nTEXTURA pedra tijolo\nCAIXA aceso 40,56 42,60\nFORMA frente 1,96 1,86 30,82 60,85 96,81 96,96\nFIM\n')


def novo(a):
    n = re.sub(r'\W+', '_', limpo(a.nome).lower()).strip('_') or 'desenho'
    t = MODELOS[a.tipo].replace('{n}', n) if a.tipo in MODELOS else re.sub(r'(?m)^SPRITE\s+\w+', 'SPRITE ' + n, open(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'bases', 'pocao.txt'), encoding='utf-8').read().strip()) + f'\nPRONTA flutuar {n} COMO {n}_flutuando\n'
    f = os.path.join('arte', n + '.txt')
    if os.path.exists(f):
        sys.exit(f'{f} ja existe. Mude esse arquivo ou escolha outro nome.')
    os.makedirs('arte', exist_ok=True)
    open(f, 'w', encoding='utf-8').write(t)
    print(f'Criei {f}:\n\n{t}\nAgora mude o texto conforme o pedido e rode: fazer {f}')


def catalogo(a):
    B = bases()
    C = [k for k, s in B['S'].items() if s['pontos']]
    tem = lambda *q: sorted({re.sub(r'\d$', '', k.split('_')[1]) if k.split('_')[1][:-1] in ('anda', 'corre', 'mira') else k.split('_')[1] for k in C if k.split('_')[0] in q})
    fim = lambda L: ', '.join(x for x in L if x not in ('anda', 'corre', 'mira'))
    print('CORPOS DE GENTE: homem, magro, forte, mulher\n  poses:', fim(tem('homem')) + ', andando')
    print('CORPOS DE BICHO: cao, lobo, felino\n  poses:', fim(tem('cao')) + ', andando, correndo')
    print('  uso: JUNTA homem_parado COLUNA 16 LINHA 16')
    print('ROUPAS E ACESSORIOS (VESTE):', ', '.join(B['U']))
    print('BASES FOFAS (PERSONAGEM + BASE): heroi, frente, alto, gosma, morcego')
    print('PECAS DA BASE HEROI (JUNTA):', ', '.join(k for k, s in B['S'].items() if s['encaixe'] and not s['pontos'] and not s.get('ancora')))
    print('CORES POR NOME:', ', '.join(NOMES), '(ou codigo de 6 letras, como 7c2840)')
    print('PONTOS DO CORPO:', ', '.join(PONTOS))


def main():
    for x in (sys.stdout, sys.stderr):
        if hasattr(x, 'reconfigure'):
            x.reconfigure(encoding='utf-8', errors='replace')
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    s = p.add_subparsers(dest='cmd', required=True)
    for n in ('laudo', 'ver', 'animar', 'exportar', 'referencia', 'travar'):
        q = s.add_parser(n)
        q.add_argument('arq', nargs=1 if n == 'referencia' else '+')
        if n != 'laudo':
            q.add_argument('-o', required=True)
        q.add_argument('--so', help='nomes separados por virgula')
        q.add_argument('--zoom', type=int)
        if n == 'travar':
            q.add_argument('--manda', type=int, default=1, help='qual imagem manda na cor e na luz (padrao: 1)')
        if n == 'referencia':
            q.add_argument('--cores', type=int, default=0, help='quantas cores (padrao: 32 em pixel art, 16 em foto)')
            q.add_argument('--altura', type=int, default=0, help='altura em pixels (padrao: a real em pixel art, 48 em foto)')
            q.add_argument('--recorte', type=int, nargs=4, metavar=('X', 'Y', 'LARGURA', 'ALTURA'), help='so um pedaco da imagem')
            q.add_argument('--nome', help='nome do desenho')
            q.add_argument('--com-fundo', action='store_true', help='nao tirar o fundo')
            q.add_argument('--sem-contorno', action='store_true')
    q = s.add_parser('fazer')
    q.add_argument('arq', nargs='+')
    q.add_argument('-o', help='pasta de saida (padrao: o nome do arquivo sem .txt)')
    q.add_argument('--trava', help='arquivo do estilo travado')
    q = s.add_parser('novo')
    q.add_argument('tipo', choices=[*MODELOS, 'item'])
    q.add_argument('nome')
    s.add_parser('lista')
    a = p.parse_args()
    for f in getattr(a, 'arq', []) + ([a.trava] if getattr(a, 'trava', None) else []):
        if not os.path.isfile(f):
            sys.exit(f'ERRO: nao achei o arquivo {f}. Pasta atual: {os.getcwd()}')
    if a.cmd not in ('laudo', 'novo', 'lista'):
        try:
            import PIL
        except ImportError:
            import subprocess
            print('Falta o Pillow. Instalando...', file=sys.stderr)
            for extra in ([], ['--user'], ['--break-system-packages']):
                if not subprocess.run([sys.executable, '-m', 'pip', 'install', '-q', *extra, 'pillow'], capture_output=True).returncode:
                    break
            else:
                sys.exit('ERRO: nao consegui instalar o Pillow. Rode: python3 -m pip install pillow')
            import importlib, site
            sys.path.append(site.getusersitepackages())
            importlib.invalidate_caches()
    if a.cmd == 'laudo':
        S, _ = carrega(a.arq)
        print('\n\n'.join(texto_laudo(x) for x in S.values() if (x['nome'] in a.so.split(',') if a.so else x['fam'] == x['nome'] and not x['pronta'])))
    else:
        dict(fazer=fazer, novo=novo, lista=catalogo, ver=ver, animar=animar, exportar=exportar, referencia=referencia, travar=travar)[a.cmd](a)


# ---------------- referencia: imagem -> desenho em texto e estilo ----------------
def dist(a, b):
    r, g, z = a[0] - b[0], a[1] - b[1], a[2] - b[2]
    return 3 * r * r + 4 * g * g + 2 * z * z


def acha_grade(px, w, h):
    """tamanho do pixel numa imagem ampliada, mesmo com borrado de JPG -> (passo, inicio x, inicio y) ou None"""
    def bordas(n, m, f):
        D = [0] * (n + 1)
        for j in range(0, m, max(1, m // 200)):
            a = f(0, j)
            for i in range(1, n):
                b = f(i, j)
                d = abs(a[0] - b[0]) + abs(a[1] - b[1]) + abs(a[2] - b[2]) + abs(a[3] - b[3])
                if d > 24:
                    D[i] += min(d, 240)
                a = b
        return D
    X, Y = bordas(w, h, lambda i, j: px[j * w + i]), bordas(h, w, lambda i, j: px[i * w + j])
    tx, ty = sum(X), sum(Y)
    if not tx or not ty:
        return None
    for s in range(min(40, min(w, h) // 8), 1, -1):         # ampliada certinha
        o = [max(range(s), key=lambda k: (sum(D[k::s]), -k)) for D in (X, Y)]
        if sum(X[o[0]::s]) * 100 >= 90 * tx and sum(Y[o[1]::s]) * 100 >= 90 * ty:
            return float(s), float(o[0]), float(o[1])
    melhor, s = (0.0, None), 4.0

    def nota(D, n, t, s):
        F = [D[i] + D[i + 1] + (D[i - 1] if i else 0) for i in range(n)]
        m = (0.0, 0)
        for o in range(int(s)):
            v, p = 0, float(o)
            while p < n:
                v += F[int(p)]
                p += s
            if v > m[0]:
                m = (float(v), o)
        return (m[0] / t - 3 / s) / (1 - 3 / s), float(m[1])
    while s <= min(48, min(w, h) / 12):
        a, b = nota(X, w, tx, s), nota(Y, h, ty, s)
        v = min(a[0], b[0])
        if v > melhor[0]:
            melhor = (v, (s, a[1], b[1]))
        s += s * s / (3 * max(w, h))
    return melhor[1] if melhor[0] > .5 else grade_fina(X[:w], Y[:h])


def grade_fina(X, Y):
    """pixel pequeno, de 2 a 6: procura a batida que se repete igual nas colunas e nas linhas"""
    def liso(D):
        n = len(D)
        return [D[i] - sum(D[max(0, i - 7):i + 8]) / (min(n, i + 8) - max(0, i - 7)) for i in range(n)]

    def onda(D, p):
        a = b = 0.0
        for i, v in enumerate(D):
            t = 2 * math.pi * i / p
            a += v * math.cos(t)
            b += v * math.sin(t)
        return math.hypot(a, b), math.atan2(b, a)
    X, Y, R, p = liso(X), liso(Y), [], 2.05
    while p < 6:
        if all(abs(p - 8 / k) > .03 for k in (2, 3)):        # 8 e a batida do proprio JPG
            R.append((min(onda(X, p)[0] / len(X), onda(Y, p)[0] / len(Y)), p))
        p += p * p / (4 * max(len(X), len(Y)))
    if not R:
        return None
    v, p = max(R)
    outro = max([q for q, z in R if abs(1 / z - 1 / p) * min(len(X), len(Y)) > 3] or [0])
    if v < 3 * outro:
        return None
    m = max(((onda(X, p + k * p * p / (40 * max(len(X), len(Y))))[0], -abs(k), k) for k in range(-10, 11)))[2]
    p += m * p * p / (40 * max(len(X), len(Y)))
    return p, onda(X, p)[1] / (2 * math.pi) * p % p, onda(Y, p)[1] / (2 * math.pi) * p % p


def media(px, w, h, x0, y0, x1, y1):
    n = r = g = b = a = 0
    for y in range(max(0, y0), min(h, y1)):
        for x in range(max(0, x0), min(w, x1)):
            p = px[y * w + x]
            r, g, b, a, n = r + p[0] * p[3], g + p[1] * p[3], b + p[2] * p[3], a + p[3], n + 1
    return (r // a, g // a, b // a, a // n) if a else (0, 0, 0, 0)


def encolhe(px, w, h, lim):
    f = -(-max(w, h) // lim)
    if f < 2:
        return px, w, h
    W, H = w // f, h // f
    return [media(px, w, h, x * f, y * f, x * f + f, y * f + f) for y in range(H) for x in range(W)], W, H


def tira_fundo(I, w, h, tol):
    """-> lista de bool (e figura?) e aviso"""
    n = w * h
    if sum(1 for p in I if p[3] < 128) * 50 > n:
        return [p[3] >= 128 for p in I], ''
    B = [i for i in range(n) if i % w in (0, w - 1) or i // w in (0, h - 1)]
    T = {}
    for i in B:
        k = tuple(v >> 4 for v in I[i][:3])
        T.setdefault(k, []).append(I[i])
    k = max(sorted(T), key=lambda k: len(T[k]))
    c = tuple(sum(p[j] for p in T[k]) // len(T[k]) for j in range(3))
    if sum(1 for i in B if dist(I[i], c) < tol) * 100 < 55 * len(B):
        return [True] * n, 'O fundo dessa imagem tem muita coisa. Recorte so a figura, ou use uma imagem de fundo liso.'
    fig = [True] * n
    pilha = [i for i in B if dist(I[i], c) < tol]
    for i in pilha:
        fig[i] = False
    while pilha:
        i = pilha.pop()
        x, y = i % w, i // w
        for a, b in V4:
            if 0 <= x + a < w and 0 <= y + b < h:
                j = i + a + b * w
                if fig[j] and dist(I[j], c) < tol:
                    fig[j] = False
                    pilha.append(j)
    if max(c) - min(c) > 120:                               # fundo de cor viva: limpa tambem os vaos fechados
        fig = [f and dist(p, c) >= 14000 for f, p in zip(fig, I)]
    G = grupos([(i % w, i // w) for i in range(n) if fig[i]], V8)
    if not G:
        return [True] * n, 'A figura tem a mesma cor do fundo. Use um fundo de outra cor.'
    m = max(len(g) for g in G)
    for g in G:
        if len(g) * 50 < m:
            for x, y in g:
                fig[y * w + x] = False
    return fig, ''


def paleta(P, n):
    """as n cores que melhor resumem a lista de pixels P"""
    H = {}
    for p in P:
        k = (p[0] >> 3) * 1024 + (p[1] >> 3) * 32 + (p[2] >> 3)
        t = H.setdefault(k, [0, 0, 0, 0])
        t[0] += 1
        t[1] += p[0]
        t[2] += p[1]
        t[3] += p[2]
    C = [(H[k][0], (H[k][1] // H[k][0], H[k][2] // H[k][0], H[k][3] // H[k][0])) for k in sorted(H)]
    L = [max(C, key=lambda t: t[0])[1]]
    M = [dist(c, L[0]) for _, c in C]
    while len(L) < n:
        i = max(range(len(C)), key=lambda i: (math.sqrt(C[i][0]) * min(M[i], 12000), -i))
        if M[i] < 420:
            break
        L.append(C[i][1])
        M = [min(m, dist(c, C[i][1])) for m, (_, c) in zip(M, C)]
    for _ in range(6):
        S = [[0, 0, 0, 0] for _ in L]
        for q, c in C:
            t = S[min(range(len(L)), key=lambda i: (dist(c, L[i]), i))]
            t[0] += q
            for j in (0, 1, 2):
                t[j + 1] += c[j] * q
        L = [tuple(v // t[0] for v in t[1:]) if t[0] else c for t, c in zip(S, L)]
    R = []
    for c in L:                                             # volta para uma cor que existe mesmo na imagem
        i = max(range(len(C)), key=lambda i: (C[i][0] / (200 + dist(C[i][1], c)), -i))
        if C[i][1] not in R:
            R.append(C[i][1])
    return R


def familia_cor(c):
    a, b = max(c), min(c)
    if (a - b) * 100 < 16 * a or a - b < 14:
        return 'cinza'
    r, g, z = c
    m = (g - z) * 60 / (a - b) if a == r else 120 + (z - r) * 60 / (a - b) if a == g else 240 + (r - g) * 60 / (a - b)
    m = (m + 360) % 360
    for lim, n in ((14, 'vermelho'), (42, 'marrom'), (70, 'amarelo'), (165, 'verde'), (195, 'ciano'), (250, 'azul'), (292, 'roxo'), (335, 'rosa')):
        if m < lim:
            return n
    return 'vermelho'


# ---------------- estilo travado: le o clima da cena e acende qualquer desenho com ele ----------------
def quente(c):
    return c[0] > c[2] + 6


def viva(c):
    return max(c) - min(c)


def le_clima(I, W, H, nome='ref'):
    """cena no tamanho real -> dict com sombra, ar, luz quente, luz fria, brilho e escala"""
    P = [p for p in I if p[3] >= 128]
    if not P:
        return None
    L, n, conta = paleta(P, 16), len(P), {}
    for p in P:                                             # cor rara e viva (chama, magia) tambem conta
        k = (p[0] >> 4, p[1] >> 4, p[2] >> 4)
        t = conta.setdefault(k, [0, 0, 0, 0])
        for j, v in enumerate((1,) + tuple(p[:3])):
            t[j] += v
    raras = [(t[0], tuple(v // t[0] for v in t[1:])) for _, t in sorted(conta.items()) if t[0] >= max(3, n // 2500)]
    for q, c in sorted((r for r in raras if viva(r[1]) >= 60), key=lambda r: (-viva(r[1]), r[1])):
        if len(L) < 24 and min(dist(c, d) for d in L) > 9000:
            L.append(c)
    T = [min(range(len(L)), key=lambda k: (dist(p, L[k]), k)) if p[3] >= 128 else -1 for p in I]
    B, D = [brilho(hexa(c)) for c in L], {}

    def em(x, y, k):
        return T[y * W + x] if 0 <= x < W and 0 <= y < H else k
    for i, k in enumerate(T):
        if k < 0:
            continue
        x, y = i % W, i // W
        d = D.setdefault(k, dict(n=0, fino=0, sx=0, sy=0))
        d['n'] += 1
        d['sx'] += x
        d['sy'] += y
        if any(em(x - a, y - b, k) != k and (em(x + a, y + b, k) != k or em(x + 2 * a, y + 2 * b, k) != k) for a, b in ((1, 0), (0, 1))):
            d['fino'] += 1
    for k, d in D.items():
        g = grupos([(i % W, i // W) for i in range(len(T)) if T[i] == k], V8)
        d.update(mancha=d['n'] // len(g), hex=hexa(L[k]), fino=d['fino'] * 100 // d['n'], b=B[k], c=L[k])
    V = sorted(D.values(), key=lambda d: (-d['n'], d['hex']))
    escuras = [d for d in V if d['b'] < 62]
    escuro = sum(d['n'] for d in escuras) * 100 // n
    massa = escuras[0] if escuras else min(V, key=lambda d: (d['b'], d['hex']))
    resto = [d for d in V if d is not massa]
    aceso = sorted((d for d in resto if d['b'] >= 170 and viva(d['c']) >= 40 and d['n'] * 25 <= n), key=lambda d: (-viva(d['c']), d['hex']))[:1]
    if aceso:
        mais = [d for d in resto if d is not aceso[0] and d['b'] > aceso[0]['b'] - 8 and d['n'] * 25 <= n]
        aceso += sorted(mais, key=lambda d: (-d['b'], d['hex']))[:1]
    ar = [d for d in resto if d not in aceso and d['fino'] < 50 and d['mancha'] >= 12 and d['n'] * 50 >= n and d['b'] > massa['b'] + 12]
    ar = sorted(sorted(ar, key=lambda d: (-d['n'], d['hex']))[:4], key=lambda d: (d['b'], d['hex']))
    if len(ar) < 2:                                         # cena quase toda preta: o ar e a cor grande mais proxima
        ar = sorted(ar + sorted((d for d in resto if d not in ar and d not in aceso and d['b'] > massa['b'] + 12), key=lambda d: (-d['n'] * d['mancha'], d['hex']))[:2 - len(ar)], key=lambda d: (d['b'], d['hex']))
    if len(ar) < 3 and ar and ar[0]['b'] > massa['b'] + 24:
        c = tuple((a + 2 * b) // 3 for a, b in zip(ar[0]['c'], massa['c']))
        ar = [dict(hex=hexa(c), b=0, c=c)] + ar
    borda = [d for d in resto if d not in aceso and not (aceso and dist(d['c'], aceso[-1]['c']) < 4000) and d['n'] * 250 >= n and d['b'] > massa['b'] + 8 and (d['fino'] >= 27 or d['mancha'] < 12)]
    borda = borda or [d for d in resto if d not in aceso][:3] or [massa]
    borda = sorted(borda, key=lambda d: (d['b'], d['hex']))
    q, f = [d for d in borda if quente(d['c'])], [d for d in borda if not quente(d['c'])]
    luz, fria = (q, f) if (quente(aceso[0]['c']) if aceso else sum(d['n'] for d in q) >= sum(d['n'] for d in f)) else (f, q)
    if not luz or not fria or max(d['c'][0] - d['c'][2] for d in borda) < 24 or max(d['c'][2] - d['c'][0] for d in borda) < 14:
        luz, fria = borda, []                               # so existe luz quente E fria quando as duas tem cor de verdade
    nl = sum(d['n'] for d in luz + fria)
    foco = aceso or [max(V, key=lambda d: (d['b'], d['hex']))]
    m = sum(d['n'] for d in foco)
    fx, fy = sum(d['sx'] for d in foco) * 100 // (m * W), sum(d['sy'] for d in foco) * 100 // (m * H)
    return dict(nome=nome, massa=massa['hex'], ar=[d['hex'] for d in ar], luz=[d['hex'] for d in luz][-5:], fria=[d['hex'] for d in fria][-4:],
                aceso=[d['hex'] for d in aceso], sombra=max(25, min(94, massa['n'] * 100 // max(1, massa['n'] + nl))), escuro=escuro,
                lado='direita' if fx > 57 else 'esquerda' if fx < 43 else 'cima', foco=(fx, fy), w=W, h=H, cores=sum(1 for d in V if d['n'] * 250 >= n))


def e_sprite(I, W, H):
    """personagem solto em fundo liso, sem encostar na beirada? (senao e cena)"""
    fig, aviso = tira_fundo(I, W, H, 1500)
    n = sum(fig)
    if aviso or not n:
        return False
    B = [i for i in range(W * H) if i % W in (0, W - 1) or i // W in (0, H - 1)]
    return sum(1 for i in B if fig[i]) * 100 <= 8 * len(B)


def le_estilo(px, w, h, nome):
    """uma referencia -> dict com as linhas que travam o estilo e o que foi medido"""
    I, W, H, g = nativo(px, w, h)
    if not e_sprite(I, W, H):
        c = le_clima(I, W, H, nome)
        if c and c['escuro'] >= 35:
            c.update(tipo='clima', linhas=linha_clima(c), grade=g[0] if g else 0)
            return c
    r = importa(px, w, h, nome)
    if not r['texto']:
        return None
    e = r['estilo']
    t = texto_estilo(e, '', le(r['texto'])['S'][nome]).split('\n')
    return dict(tipo='sprite', nome=nome, linhas='\n'.join(t[-2:]), texto='\n'.join(t[1:-3]), massa='', ar=[], luz=e['cores'], fria=[], aceso=[], sombra=0, escuro=0,
                lado=e['luz'], w=r['w'], h=r['h'], cores=len(e['cores']), grade=r['grade'])


def faixa_de(L, u=''):
    a, b = min(L), max(L)
    return f'{a}{u}' if a == b else f'{a}{u} a {b}{u}'


def texto_trava(L, i=0):
    """varias referencias lidas -> (linhas para o programa, texto para a IA, o que combina, o que muda)"""
    c, C, igual, muda = L[i], [q for q in L if q['tipo'] == 'clima'], [], []
    if len(C) == len(L):
        igual.append(f'Sombra manda: {faixa_de([q["escuro"] for q in L], "%")} da imagem é escuro.')
        igual.append('Sem contorno: a figura aparece porque o ar atrás dela é mais claro.')
        igual.append('Só a beirada do lado da luz acende.')
    elif C:
        muda.append('Umas são cena escura, outras são personagem solto e claro.')
    (igual if max(q['cores'] for q in L) <= 16 else muda).append(f'Cores: {faixa_de([q["cores"] for q in L])}.')
    T = sorted(q['w'] for q in L)
    m = T[len(T) // 2]
    if T[-1] * 10 > T[0] * 14:
        muda.append(f'Tamanho do pixel: larguras de {", ".join(str(q["w"]) for q in L)} pixels. Fiquei com {m}.')
    if len({q['lado'] for q in L}) > 1:
        muda.append('Lado da luz: ' + ', '.join(q['lado'] for q in L) + f'. Fiquei com {c["lado"]}.')
    if len(L) > 1:
        muda.append(f'Cor: cada uma tem a sua. Fiquei com a da imagem {i + 1}.')
    r = ['ESTILO TRAVADO (vale para tudo: gente, bicho, item, predio, cenario)']
    if c['tipo'] == 'clima':
        r += ['- O programa pinta as cores, a sombra e a luz sozinho. Voce cuida da FORMA e diz o que e sombra, meio e luz.',
              f'- Escreva LUZ {c["lado"]} e CONTORNO nao.',
              f'- Sombra ocupa uns {c["sombra"]}% de cada figura. Pinte de sombra tudo que esta de costas para a luz. Use luz so na beirada e em poucos riscos por dentro.',
              '- A silhueta precisa ser reconhecida toda preta. Faca pontas, vaos e beiradas irregulares.',
              f'- Cena inteira: ate {min(128, m)} de largura. Pessoa de pe numa cena assim: uns {min(128, m) * 3 // 4} de altura; sprite de jogo: metade disso.',
              '- Cenario leva ar atras: ar1 longe e escuro, ar2, ar3, ar4 claro, perto da luz. Janela, fogo e magia: aceso. O que esta bem na frente: frente.']
    else:
        r += [c['texto']]
    r += ['- Comece a resposta com estas linhas, sem mudar nada:', c['linhas']]
    return c['linhas'], '\n'.join(r), igual, muda


def linha_clima(c):
    return (f'CLIMA {c["nome"]} MASSA {c["massa"]} AR {" ".join(c["ar"])} LUZ {" ".join(c["luz"])} FRIA {" ".join(c["fria"]) or "nao"}'
            f' ACESO {" ".join(c["aceso"]) or "nao"} SOMBRA {c["sombra"]}')


def de_clima(up):
    """linha CLIMA -> dict, ou None quando desliga"""
    c, k = dict(nome=up.split()[1].lower(), massa='', ar=[], luz=[], fria=[], aceso=[], sombra=70), ''
    for p in up.split()[2:]:
        if p in ('MASSA', 'AR', 'LUZ', 'FRIA', 'ACESO', 'SOMBRA'):
            k = p.lower()
        elif k == 'sombra':
            c[k] = max(10, min(int(p), 97)) if p.isdigit() else 70
        elif re.match(r'^[0-9A-F]{6}$', p):
            if k == 'massa':
                c[k] = p.lower()
            elif k:
                c[k].append(p.lower())
    return c if c['massa'] and (c['luz'] or c['ar']) else None


def forca(c):
    """quanto da cor propria do material sobrevive nessa luz: referencia apagada deixa pouco"""
    t = [rgb(h) for h in c['luz'] + c['fria']] or [rgb(c['massa'])]
    return max(22, min(62, 14 + sum(viva(v) * 100 // max(1, max(v)) for v in t) // len(t)))


def tinge(h, m, f):
    """a cor h da luz, puxada para a cor m do material, com a mesma claridade"""
    a, b = rgb(h), rgb(m)
    if viva(b) * 100 < 34 * max(b):
        return h
    k = max(1, brilho(m))
    v = [min(255, z * max(brilho(h), 24) // k) for z in b]
    return hexa([(x * (100 - f) + y * f) // 100 for x, y in zip(a, v)])


def acende(s):
    """pinta o desenho com a luz do estilo travado: sombra manda, borda acende, ar fica atras"""
    C, L, w, h, c = s['cores'], s['L'], s['w'], len(s['L']), s['clima']
    lado = -1 if s['luz'] == 'esquerda' else 1

    def em(x, y):
        return C.get(L[y][x]) if 0 <= x < w and 0 <= y < h else None

    def ar(k):
        return k['mat'][2:].strip() if k and re.match(r'^ar ?\d*$', k['mat']) else None

    def solido(k):
        return bool(k) and ar(k) is None and k['mat'] != 'aceso'

    def aberto(x, y, a, b):                                 # acaba aqui, contando com 1 pixel de contorno por fora
        k = em(x + a, y + b)
        return not solido(k) or k['tom'] == 'contorno' and not solido(em(x + 2 * a, y + 2 * b))
    nar = max([int(ar(k) or 1) for k in C.values() if ar(k) is not None] or [1])
    R, N = [[''] * w for _ in range(h)], {}
    for y in range(h):
        for x in range(w):
            k = em(x, y)
            if not k:
                continue
            a = ar(k)
            if a is not None:                               # ar 1 e o mais longe da luz; o ultimo e o mais claro
                i = int(a or 1)
                R[y][x] = c['ar'][(i - 1) * (len(c['ar']) - 1) // max(1, nar - 1)] if c['ar'] else c['massa']
            elif k['mat'] == 'aceso':
                f = c['aceso'] or c['ar'][-1:] or c['luz'][-1:]
                R[y][x] = f[-1] if k['tom'] in ('luz', 'brilho') else f[0]
            elif k['mat'] == 'frente' or k['tom'] in ('contorno', 'olho'):
                R[y][x] = c['massa']
                if k['mat'] == 'frente' and k['tom'] == 'luz':
                    R[y][x] = c['luz'][0]
            else:
                v = {'sombra': 0, 'meio': 20, 'luz': 60, 'brilho': 100}[k['tom']]
                if k['tom'] != 'sombra':
                    v += 40 if aberto(x, y, lado, 0) else 15 if aberto(x + lado, y, lado, 0) else 0
                    v += (25 if aberto(x, y, 0, -1) else 0) + (45 if k['mat'] == 'pele' else 0)
                N[(x, y)] = v
                if k['tom'] == 'sombra' and c['fria'] and aberto(x, y, -lado, 0):
                    N[(x, y)] = -1
    if not N:
        return R
    quanto, frio = {}, set(p for p, v in N.items() if v < 0)
    for v in N.values():
        quanto[max(0, v)] = quanto.get(max(0, v), 0) + 1
    # quantos por cento ficam na sombra: o corte que chega mais perto do estilo, sem partir mancha no meio
    corte, soma, melhor = 0, 0, 999
    for v in sorted(quanto):
        soma += quanto[v]
        d = abs(soma * 100 // len(N) - c['sombra'])
        if d <= melhor:
            corte, melhor = v, d
    acima = [v for v in sorted(quanto) if v > corte]
    tot, passo, ac = sum(quanto[v] for v in acima), {}, 0
    for v in acima:
        passo[v] = ac * 100 // max(1, tot)
        ac += quanto[v]
    memo, fc = {}, forca(c)
    for (x, y), v in N.items():
        k = em(x, y)
        if (x, y) in frio:
            R[y][x] = c['fria'][min(1, len(c['fria']) - 1)] if (y * 7 + x * 3) % 11 else c['massa']
            continue
        if v <= corte:
            R[y][x] = c['massa']
            continue
        meio = next((q['hex'] for q in C.values() if q['mat'] == k['mat'] and q['tom'] == 'meio'), k['hex'])
        t = (meio, passo[v])
        if t not in memo:
            m = rgb(meio)
            f = c['fria'] if c['fria'] and viva(m) * 100 >= 20 * max(m) and quente(m) != quente(rgb(c['luz'][-1])) else c['luz']
            memo[t] = tinge(f[min(len(f) - 1, passo[v] * len(f) // 100)], meio, fc)
        R[y][x] = memo[t]
    return R


def nativo(px, w, h):
    """um valor por pixel de verdade -> (pixels, largura, altura, grade)"""
    g = acha_grade(px, w, h)
    if not g and w <= 128 and h <= 128:
        g = (1.0, 0.0, 0.0)                                 # sprite ja no tamanho real
    if g:
        s, ox, oy = g
        ox, oy = ox - s if ox >= s * .4 else ox, oy - s if oy >= s * .4 else oy
        W, H, f = int((w - ox) / s + .5), int((h - oy) / s + .5), s * .26

        def centro(k, o):
            m = o + (k + .5) * s
            return int(m - f), max(int(m + f), int(m - f) + 1)
        if W * H > 90000:
            g = None
    if g:
        I = []
        for y in range(H):
            a, b = centro(y, oy)
            for x in range(W):
                c, d = centro(x, ox)
                I.append(px[y * w + x] if s == 1 else media(px, w, h, c, a, d, b))
    else:
        I, W, H = encolhe(px, w, h, 420)
    return I, W, H, g


def importa(px, w, h, nome='ref', altura=0, cores=0, fundo=True, contorno=True):
    """px = lista de (r, g, b, a). -> dict texto, estilo, grade, aviso, w, h"""
    I, W, H, g = nativo(px, w, h)
    fig, aviso = tira_fundo(I, W, H, 1500 if g else 7000) if fundo else ([p[3] >= 128 for p in I], '')
    P = [i for i in range(W * H) if fig[i]]
    if not P:
        return dict(texto='', estilo=None, grade=0, aviso='Nao achei nenhuma figura nessa imagem.', w=0, h=0)
    x0, x1, y0, y1 = min(i % W for i in P), max(i % W for i in P) + 1, P[0] // W, P[-1] // W + 1
    bw, bh = x1 - x0, y1 - y0
    if g and not altura and max(bw, bh) <= 126:
        N, M = bw, bh
        L = paleta([I[i] for i in P], cores or 32)
        T = [[min(range(len(L)), key=lambda k: (dist(I[y * W + x], L[k]), k)) if fig[y * W + x] else -1 for x in range(x0, x1)] for y in range(y0, y1)]
    else:
        M = altura or 48
        N = max(1, (bw * M * 2 + bh) // (bh * 2))
        if max(N, M) > 126:
            N, M = max(1, N * 126 // max(N, M)), max(1, M * 126 // max(N, M))
        dentro = [i for i in P if not (0 < i % W < W - 1 and 0 < i // W < H - 1) or all(fig[i + a + b * W] for a, b in V4)] or P
        L = paleta([I[i] for i in dentro], cores or 16)
        bom, Q, memo = set(dentro), {}, {}
        for i in P:
            c = I[i][:3]
            if c not in memo:
                memo[c] = min(range(len(L)), key=lambda k: (dist(c, L[k]), k))
            Q[i] = memo[c]
        escura = [brilho(hexa(c)) < 60 for c in L]
        T = []
        for y in range(M):
            a, b = y0 + y * bh // M, max(y0 + y * bh // M + 1, y0 + (y + 1) * bh // M)
            t = []
            for x in range(N):
                c, d = x0 + x * bw // N, max(x0 + x * bw // N + 1, x0 + (x + 1) * bw // N)
                V, n, cheio = {}, 0, 0
                for j in range(a, b):
                    for i in range(j * W + c, j * W + d):
                        n += 1
                        if fig[i]:
                            cheio += 1
                            k = Q[i]
                            V[k] = V.get(k, 0) + (3 if escura[k] else 2) * (4 if i in bom else 1)
                t.append(max(sorted(V), key=lambda k: V[k]) if cheio * 2 >= n else -1)
            T.append(t)

    def em(x, y):
        return T[y][x] if 0 <= x < N and 0 <= y < M else -1
    for _ in (1, 2) if not g or altura else ():             # tira a sujeira da reducao
        for y in range(M):
            for x in range(N):
                v = [em(x + a, y + b) for a, b in V8]
                k = max(sorted(set(v)), key=lambda k: v.count(k))
                c = T[y][x]
                if c not in v and v.count(k) > 4 and (c < 0 or k < 0 or dist(L[c], L[k]) < 30000):
                    T[y][x] = k
    borda = [(x, y) for y in range(M) for x in range(N) if T[y][x] >= 0 and any(em(x + a, y + b) < 0 for a, b in V4)]
    esc = [p for p in borda if brilho(hexa(L[T[p[1]][p[0]]])) < 62]
    tem = 'colorido' if len(esc) * 100 >= 60 * len(borda) else ''
    uso = {}
    for l in T:
        for k in l:
            if k >= 0:
                uso[k] = uso.get(k, 0) + 1
    if not uso:
        return dict(texto='', estilo=None, grade=0, aviso='Nao achei nenhuma figura nessa imagem.', w=0, h=0)
    cont = max(sorted(uso), key=lambda k: sum(1 for x, y in esc if T[y][x] == k)) if tem else -1
    if tem and sum(1 for x, y in borda if T[y][x] == cont) * 100 >= 90 * len(borda):
        tem = 'sim'
    if not tem and contorno and not g:                      # desenho sem linha: ganha 1 pixel de contorno por fora
        T = [[-1] * (N + 2)] + [[-1] + l + [-1] for l in T] + [[-1] * (N + 2)]
        N, M = N + 2, M + 2
        F = [(x, y) for y in range(M) for x in range(N) if T[y][x] < 0 and any(em(x + a, y + b) >= 0 for a, b in V4)]
        e = min(sorted(uso), key=lambda k: brilho(hexa(L[k])))
        L.append(tuple(v * 45 // 100 + q for v, q in zip(L[e], (8, 5, 16))))
        cont, uso[len(L) - 1], tem = len(L) - 1, len(F), 'sim'
        for x, y in F:
            T[y][x] = cont
    # cores em familias de ate 3 tons, para dar para pintar pelo nome
    fam = {}
    for k in uso:
        if k != cont:
            fam.setdefault(familia_cor(L[k]), []).append(k)
    ordem = 'ABCDEFGHIJLMNOPQRSTUVXYZabcdefghijklmnopqrstuvwyz'
    letra, linhas, n = {}, [], 0
    if cont >= 0:
        letra[cont] = 'K'
        linhas.append(f'K {hexa(L[cont])} contorno')
    for f in sorted(fam):
        ks = sorted(fam[f], key=lambda k: (brilho(hexa(L[k])), k))
        p = [ks[i:i + 3] for i in range(0, len(ks), 3)]
        for i, t in enumerate(p):
            suf = '' if len(p) == 1 else 'escuro' if i == 0 else 'claro' if i == len(p) - 1 else 'medio' + 'abcdefgh'[i - 1] * (len(p) > 3)
            for j, k in enumerate(t):
                letra[k] = ordem[n % len(ordem)]
                n += 1
                linhas.append(f'{letra[k]} {hexa(L[k])} {f}{suf} ' + (('meio',), ('sombra', 'meio'), ('sombra', 'meio', 'luz'))[len(t) - 1][j])
    # de que lado vem a luz
    cl = sorted(((x, y, brilho(hexa(L[T[y][x]]))) for y in range(M) for x in range(N) if T[y][x] >= 0 and T[y][x] != cont), key=lambda t: (t[2], t[1], t[0])) or [(0, 0, 0)]
    q = max(1, len(cl) // 4)
    dx = (sum(t[0] for t in cl[-q:]) - sum(t[0] for t in cl[:q])) * 100 // (q * N)
    luz = 'direita' if dx > 7 else 'esquerda' if dx < -7 else 'cima'
    total = sum(uso.values())
    ini = [f'SPRITE {nome}', f'TAMANHO {N}x{M}', f'LUZ {luz}', f'CONTORNO {"sim" if tem == "sim" else "nao"}', 'CORES SO ESTAS']
    corpo = [f'{y + 1:02d}: ' + rle(''.join(letra.get(k, '.') for k in l)) + f' = {N}' for y, l in enumerate(T)]
    lar = [sum(1 for k in l if k >= 0) for l in T]
    est = dict(w=N, h=M, luz=luz, contorno=tem, linha=hexa(L[cont]) if tem else '', cores=[hexa(L[k]) for k in sorted(uso, key=lambda k: (brilho(hexa(L[k])), k))],
               larguras=lar, tons=max(len(v) for v in fam.values()) if fam else 1, mancha=total * 10 // max(1, len(grupos_cor(T, N, M))))
    return dict(texto='\n'.join(ini + linhas + ['DESENHO'] + corpo + ['FIM']), estilo=est, grade=g[0] if g else 0, aviso=aviso, w=N, h=M)


def grupos_cor(T, N, M):
    C = {}
    for y in range(M):
        for x in range(N):
            if T[y][x] >= 0:
                C.setdefault(T[y][x], []).append((x, y))
    return [g for k in sorted(C) for g in grupos(C[k], V8)]


def hexa(c):
    return '%02x%02x%02x' % tuple(c[:3])


def rle(l):
    return ' '.join(f'{len(m[0])}{m[1]}' for m in re.finditer(r'(.)\1*', l))


def padrao(s):
    """le o padrao dos pixels: contorno por lado, filete, tons, olhos, tamanho dos trechos -> (linhas de texto, degrau entre tons)"""
    C, L, w, h, r = s['cores'], s['L'], s['w'], len(s['L']), []

    def em(x, y):
        c = L[y][x] if 0 <= x < w and 0 <= y < h else '.'
        return C[c]['hex'] if c in C else ''

    def mais(q):
        return max(sorted(q), key=lambda k: q[k]) if q else ''
    P = [(x, y) for y in range(h) for x in range(w) if em(x, y)]
    lados = []
    for nome, a, b in (('esquerda', -1, 0), ('direita', 1, 0), ('cima', 0, -1), ('baixo', 0, 1)):
        q = {}
        for x, y in P:
            if not em(x + a, y + b):
                q[em(x, y)] = q.get(em(x, y), 0) + 1
        lados.append(f'{nome} {mais(q)}')
    r.append('- Cor mais comum na borda: ' + ', '.join(lados) + '.')
    for nome, d in (('esquerdo', 1), ('direito', -1)):
        q, n = {}, 0
        for y in range(h):
            X = [x for x in range(w) if em(x, y)][::d]
            if len(X) < 6:
                continue
            n += 1
            a, b = em(X[1], y), em(X[2], y)
            if b and brilho(a) - brilho(b) >= 12:
                q[a] = q.get(a, 0) + 1
        if sum(q.values()) * 4 >= n > 0:
            r.append(f'- Filete de luz: 1 pixel mais claro colado no contorno do lado {nome}. Cores: ' + ', '.join(sorted(q, key=lambda k: (-q[k], k))[:3]) + '.')
    conta = {}
    for x, y in P:
        conta[em(x, y)] = conta.get(em(x, y), 0) + 1
    fam = {}
    for k in conta:
        fam.setdefault(familia_cor(rgb(k)), []).append(k)
    r.append('- Tons de cada cor, do escuro para o claro, com quanto ocupam:')
    for f in sorted(fam, key=lambda f: (-sum(conta[k] for k in fam[f]), f)):
        r.append(f'  {f}: ' + ' > '.join(f'{k} ({conta[k] * 100 // len(P)}%)' for k in sorted(fam[f], key=lambda k: (brilho(k), k))))
    deg = n = trechos = 0
    for y in range(h):
        for x in range(w):
            a, b = em(x, y), em(x + 1, y)
            if a and a != b:
                trechos += 1
            if a and b and a != b and min(brilho(a), brilho(b)) >= 40 and familia_cor(rgb(a)) == familia_cor(rgb(b)):
                deg += min(brilho(a), brilho(b)) * 100 // max(brilho(a), brilho(b))
                n += 1
    deg = max(45, min(80, deg // n)) if n > 7 else 58
    r.append(f'- Degrau entre tons vizinhos: o mais escuro tem {deg}% da claridade do outro.')
    r.append(f'- Trecho medio de uma cor na linha: {len(P) * 10 // max(1, trechos) // 10} pixels.')
    olhos = []
    for g in grupos([p for p in P if brilho(em(*p)) < 50], V4):
        xs, ys = [p[0] for p in g], [p[1] for p in g]
        lx, ly = max(xs) - min(xs) + 1, max(ys) - min(ys) + 1
        if len(g) > 9 or lx > 3 or ly > 5 or len(g) < lx * ly or max(ys) * 100 > h * 65:
            continue
        v = [em(x + a, y + b) for x, y in g for a, b in V4 if (x + a, y + b) not in g]
        if all(v) and sum(brilho(c) for c in v) > 110 * len(v):
            olhos.append(f'{lx} de largura por {ly} de altura na linha {min(ys) + 1}, coluna {min(xs) + 1}')
    if olhos:
        r.append('- Olho: ' + '; '.join(olhos[:3]) + '.')
    return r, deg


def texto_estilo(e, mapa='', s=None):
    """o que uma IA precisa saber para desenhar outra coisa no mesmo jeito"""
    pad, deg = padrao(s) if s else ([], 58)
    r = ['ESTILO DA REFERENCIA (siga em tudo que desenhar)',
         f'- Tamanho da figura: {e["w"]} de largura por {e["h"]} de altura. Personagem novo tem altura parecida.',
         '- Contorno: ' + {'sim': f'1 pixel, cor {e["linha"]}.', 'colorido': 'colorido: 1 pixel, mais escuro que a parte que ele cerca. A Oficina faz sozinha; escreva K.', '': 'nao tem. Escreva CONTORNO nao no desenho.'}[e['contorno']],
         f'- Luz: vem da {e["luz"]}.' if e['luz'] != 'cima' else '- Luz: vem de cima.',
         f'- Ate {e["tons"]} tons na mesma familia de cor.',
         f'- Detalhe: cada mancha de cor tem em media {e["mancha"] // 10} pixels. ' + ('Manchas grandes e limpas.' if e['mancha'] >= 90 else 'Manchas medias.' if e['mancha'] >= 50 else 'Bastante detalhe miudo.'),
         '- Largura de cada linha da figura, de cima para baixo: ' + ' '.join(map(str, e['larguras'])),
         ] + pad + ['- Comece a resposta com estas linhas, sem mudar nada:', 'PALETA ' + ' '.join(e['cores']), f'ESTILO contorno {e["contorno"] if e["contorno"] == "colorido" else "normal"} tons {deg}']
    if mapa:
        r += ['', 'MAPA DA REFERENCIA (cada letra e um pixel; ponto e vazio). Estude proporcao, sombra e detalhe.',
              'Crie um personagem NOVO com esse jeito. Nao repita o mesmo personagem.', mapa]
    return '\n'.join(r)


def referencia(a):
    from PIL import Image
    im = Image.open(a.arq[0]).convert('RGBA')
    b = im.tobytes()
    px = [tuple(b[i:i + 4]) for i in range(0, len(b), 4)]
    if a.recorte:
        x, y, w, h = a.recorte
        im = im.crop((x, y, x + w, y + h))
        b = im.tobytes()
        px = [tuple(b[i:i + 4]) for i in range(0, len(b), 4)]
    nome = re.sub(r'\W+', '_', limpo(a.nome or 'ref')).lower()
    r = importa(*encolhe(px, im.width, im.height, 1400), nome, a.altura, a.cores, not a.com_fundo, not a.sem_contorno)
    if r['aviso']:
        print('AVISO:', r['aviso'])
    if not r['texto']:
        sys.exit(1)
    print(f'Pixel art ampliada {r["grade"]:.2f}x: li no tamanho real, {r["w"]}x{r["h"]}.' if r['grade'] else f'Imagem comum: traduzi para pixel art em {r["w"]}x{r["h"]}. E um comeco: confira rosto, maos e contorno e conserte.')
    s = le(r['texto'])['S'][nome]
    base = os.path.splitext(a.o)[0]
    with open(base + '.txt', 'w', encoding='utf-8') as f:
        f.write(r['texto'] + ''.join(f'\nPRONTA {t} {nome} COMO {nome}_{n}' for t, n in (('respirar', 'parado'), ('pular', 'pulo'), ('dano', 'dano'))) + '\n')
    with open(base + '_estilo.txt', 'w', encoding='utf-8') as f:
        f.write(texto_estilo(r['estilo'], mapa(s) if s['w'] <= 80 else '', s) + '\n')
    k = max(2, min(14, 900 // max(s['w'], len(s['L']))))
    d, f = imagem(s), rgb(s['fundo'])
    c = Image.new('RGB', d.size, f)
    c.paste(d, (0, 0), d)
    c = c.resize((d.width * k, d.height * k), 0)
    v = Image.new('RGB', im.size, f)
    v.paste(im, (0, 0), im)
    v = v.resize((max(1, v.width * c.height // v.height), c.height))
    o = Image.new('RGB', (v.width + 8 + c.width, c.height))
    o.paste(v, (0, 0))
    o.paste(c, (v.width + 8, 0))
    o.save(base + '.png')
    print(f'{base}.txt         desenho em texto, para editar\n{base}_estilo.txt  estilo, para desenhar outra coisa do mesmo jeito\n{base}.png         original ao lado do resultado: ABRA e compare')


def travar(a):
    from PIL import Image
    L = []
    for f in a.arq[:5]:
        im = Image.open(f).convert('RGBA')
        b = im.tobytes()
        e = le_estilo(*encolhe([tuple(b[i:i + 4]) for i in range(0, len(b), 4)], im.width, im.height, 1400), f'ref{len(L) + 1}')
        if e:
            L.append(e)
            print(f'{f}: ' + (f'pixel art, {e["w"]}x{e["h"]} no tamanho real' if e['grade'] else 'imagem comum') + f', {e["cores"]} cores, ' + ('cena escura' if e['tipo'] == 'clima' else 'personagem solto'))
        else:
            print(f'{f}: nao consegui ler')
    if not L:
        sys.exit(1)
    linhas, texto, igual, muda = texto_trava(L, max(0, min(a.manda, len(L)) - 1))
    print('\n'.join(['EM COMUM:'] + ['  ' + t for t in igual] + ['DIFERENTE:'] + ['  ' + t for t in muda]))
    base = os.path.splitext(a.o)[0]
    with open(base + '.txt', 'w', encoding='utf-8') as f:
        f.write(linhas + '\n')
    with open(base + '_para_ia.txt', 'w', encoding='utf-8') as f:
        f.write(texto + '\n')
    print(f'{base}.txt  trava: passe antes do desenho, por exemplo: ver {base}.txt castelo.txt -o castelo.png\n{base}_para_ia.txt  regras do estilo para quem for desenhar')


if __name__ == '__main__':
    main()
