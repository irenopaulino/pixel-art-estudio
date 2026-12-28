# Tinta do modelo: H = lugar no corpo (metros), N = para onde a superfície olha, ao = quanto de céu aquele ponto vê. Formas grandes e limpas, sem ruído.
def sangue(c, k): k = np.round(np.clip(k, 0, 1) * 3) / 3; return mistura(mistura(c, '6a2a2a', np.minimum(k * 2, 1)), '4a1a1c', np.maximum(k * 2 - 1, 0))      # sangue em três tons chapados
def pinta(n, H, N, ao):
    x, h, z = H.T; ax = np.abs(x); luz = np.clip(.5 + .42 * N[:, 1] + .10 * N[:, 2], 0, 1) * (.35 + .65 * ao); b = 'mao' in n
    PT = ('23231e', '45432f', '6b6a50', '8d8f70', 'aeb092') if ZUMBI else ('43261f', '74473a', 'a36c53', 'c6927a', 'deb399'); FI = ('1a1916', '2e2c25', '454237', '5c584a') if ZUMBI else ('1a120e', '2e2018', '4a3325', '69493a')
    if b:
        c = rampa(luz * 1.12 + .08, *PT); return sangue(c, .9 * passo(z + .02 * np.sin(x * 300), .17, .28)) if ZUMBI else c
    if n == 'cabelo':
        global FIO_A; f, _ = FIOS(H); g = f[:, :3].mean(1); g = (g - np.percentile(g, 5)) / np.ptp(np.percentile(g, [5, 97])); FIO_A = f[:, 3] > (115 if not ZUMBI else 150); return rampa(np.clip((g - .5) * .50 + .10 + luz * .58 + .20 * tufo(H), 0, 1), *FI)
    if n == 'cabeca':
        f, _ = PELE(H); g = f @ [.35, .5, .15]; m = np.median(g); t = .70 + (g - m) / m * 1.55; ver = np.clip((f[:, 0] - f[:, 1] * 1.32) / 70, 0, 1)      # a foto dá as formas: pálpebra, nariz, lábio, ruga; a paleta é a do jogo
        c = rampa(np.clip(t * (.55 + .45 * luz / .75), 0, 1), *PT); c = mistura(c, '8f4a42' if not ZUMBI else '4a2a2c', .55 * ver * (np.hypot(ax / .032, (h - BOCA) / .013) < 1)); c = mistura(c, '3a1c18', .8 * risco(h - BOCA, .0028) * (ax < .023) * (z > .08))
        ox = ax - OX; oy = h - OY; c = mistura(c, '3a2320' if not ZUMBI else '33201f', (.35 if not ZUMBI else .75) * (z > .05) * np.exp(-(ox / .019) ** 2 - ((oy - .001) / (.011 if not ZUMBI else .017)) ** 2))
        so = .0165 - .16 * np.clip(-ox - .004, 0, 1) - .22 * np.clip(ox - .008, 0, 1); c = mistura(c, FI[1], .9 * (z > .04) * passo(.0042 - np.abs(oy - so - .0008) - .06 * np.clip(ox, 0, 1), 0, .0022) * passo(.0215 - np.abs(ox - .0015), 0, .004))      # sobrancelha rente ao osso, afinando para fora
        for k_ in np.where((np.abs(ox) < .021) & (np.abs(oy) < .012) & (z > .05))[0]:
            g_ = OLHO.find_nearest(Vector(H[k_])); d = np.linalg.norm(H[k_] - np.array(PELE.a.find_nearest(Vector(H[k_]))[0]))
            if g_[3] < min(d, .0012): r = np.hypot(ox[k_], oy[k_]); c[k_] = (cor('1b1511') if r < .0052 else cor('a08f80')) if not ZUMBI else (cor('c4c6a8') if r < .0058 else cor('77755a')); c[k_] = cor('1f1512') if oy[k_] > .0032 else c[k_]
        if ZUMBI: c = sangue(c, passo(np.sin(x * 60 + 1) * .012 + QUEIXO + .035 - h, 0, .02) * passo(z, .05, .09)); c = sangue(c, passo(1.05 - np.hypot((x - .047) / .024, (h - OY + .040) / .026) + .25 * np.sin(h * 420) * np.sin(x * 350 + 1), 0, .5) * (z > .05))
        else: k = barba(H); p = np.clip(k * 1.25, 0, 1); p = np.round(p * 3) / 3 * .86; c = c * (1 - p[:, None]) + rampa(np.clip(.30 + .55 * (t - .5) + .22 * (luz - .6) + .10 * np.sin(x * 420) * np.sin(h * 160), 0, 1), *FI) * p[:, None]
        f, d = FIOS(H); k = (d < .016) & (f[:, 3] > 90) & (h > OY - .02); c[k] = rampa(luz[k] * .55, *FI[:3]); return c
    if n.startswith('bota'):
        c = rampa(luz * 1.05, '150f0c', '2c1e16', '4a3425', '6b4e38'); c = mistura(c, '120e0d', passo(.024 - h, 0, .005)); cx = ax - .19; return mistura(c, '150f0c', .6 * passo(z, .02, .04) * passo(.13 - z, 0, .02) * passo(h, .06, .07) * (np.sin(h * 380) > .55))
    if n == 'calca':
        c = rampa(luz * 1.12 - .02, *(('15131a', '262430', '3a3a44', '4e4e56') if ZUMBI else ('26282b', '44484b', '686c6d', '8a8c89', 'a3a39b'))); perna = J[11 + 3]; k_ = np.interp(h, [0, .53, .97], [.189, .15, .111])
        c = mistura(c, 'a9a89f' if not ZUMBI else '55555c', .30 * passo(z, .02, .08) * np.exp(-((h - .70) / .17) ** 2)); c = mistura(c, '1f2022', .55 * risco(z - .012, .006) * (np.abs(ax - k_) > .03))      # coxa gasta, costura do lado
        c = mistura(c, '1f2022', .6 * risco(h - 1.0 + (ax - .06) * .55, .006) * passo(ax, .07, .08) * (z > .03)); c = mistura(c, '1f2022', .6 * risco(x, .005) * (h > .84) * (z > .05))
        for l in (-1, 1): d = np.maximum(np.abs(x - l * .085) - .052, np.abs(h - .92) - .06); c = mistura(c, '1f2022', .6 * risco(d, .005) * (z < -.03))
        k = np.round(passo(.30 - h + .02 * np.sin(x * 90), 0, .22) * 2) / 2; return sangue(c, k * .7) if ZUMBI else mistura(c, '4a3a2c', .5 * k)
    if n == 'camisa': c = rampa(luz * 1.05, *(('33201c', '5c3a32', '7a5a4a', '8d705c') if ZUMBI else ('4c443a', '857a68', 'b5a88f', 'd0c4a8'))); return sangue(c, passo(.13 - np.hypot(x - .02, (h - 1.22) * .6) + .02 * np.sin(x * 130), 0, .07)) if ZUMBI else mistura(c, '6e6455', .5 * risco(x, .005))
    # jaqueta de couro
    h = np.where((h < 1.02) & (ax < .3), 1.02 - (1.02 - h) / 1.75, h)
    c = rampa(luz * 1.18 - .05, *(('17120e', '2c2119', '45352a', '5e4a3a', '786350') if ZUMBI else ('1d130d', '3a2517', '5f3f26', '86603c', 'a98255'))); braco = passo(ax, .215, .235) * (h < 1.47); e = '1d130d'
    c = mistura(c, e, .5 * risco(ax - .205 + (h - 1.30) * -.10, .006) * (h > 1.24)); c = mistura(c, e, .45 * risco(h - 1.40 - (z < 0) * .02, .006) * (ax < .20))                         # costura do ombro e da pala
    c = mistura(c, e, .75 * risco(h - .985, .007) * (ax < .25)); c = mistura(c, e, .5 * risco(h - .938, .006) * (ax < .27))                                       # barra canelada
    for l in (-1, 1): d = np.maximum(np.abs(x - l * .115) - .038, np.abs(h - 1.10) - .042); c = mistura(c, e, .7 * risco(d, .006) * (z > .04)); d = np.maximum(np.abs(x - l * .10) - .034, np.abs(h - 1.335) - .012); c = mistura(c, e, .6 * passo(-d, -.003, .001) * (z > .04))
    c = mistura(c, '8d8a80', .75 * risco(ax - .046 - .02 * passo(h, 1.2, 1.4), .007) * (z > .06) * (h < 1.45)); pun = np.linalg.norm(H - np.where(x[:, None] < 0, J[7], J[10]), axis=1); c = mistura(c, e, .7 * risco(pun - .075, .007) * (ax > .3))
    c = mistura(c, 'a98255' if not ZUMBI else '6e5a48', .28 * passo(h, 1.42, 1.50) * passo(N[:, 1], .5, .9)); cot = np.minimum(np.linalg.norm(H - J[6], axis=1), np.linalg.norm(H - J[9], axis=1)); c = mistura(c, 'a98255' if not ZUMBI else '6e5a48', .30 * passo(.09 - cot, 0, .05) * (z < .02))
    if ZUMBI: c = sangue(c, passo(.16 - np.hypot(x - .06, (h - 1.22) * .7) + .02 * np.sin(h * 70), 0, .05) * (z > 0)); c = sangue(c, passo(ax + .015 * np.sin(h * 90), .43, .50))
    return c
