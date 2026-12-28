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
    if n.startswith('braco'): c = rampa(luz * 1.12 + .04, *PT); return sangue(c, passo(np.sin(h * 50 + x * 30) * .5 + np.sin(z * 90 + h * 24) * .5, .45, 1.1) * .7 + passo(ax, .40, .50) * .8)
    X_, T_, *_ = pecas[n]; cr, som, nn = VESTE.pano(X_, T_, PANO[n], N, H); g = cr.mean(1); m = np.median(g); det = np.clip(g / m - 1, -.8, .8); som = som if n != 'calca' else np.maximum(som, .75 * (1 - passo(h, .40, .60))); L_ = np.array([.30, .80, .52]); luz = np.clip(.40 + .30 * N[:, 1] + .10 * np.abs(N[:, 2]) + (1.05 if n != 'calca' else 1.05 * (.30 + .70 * passo(h, .42, .62))) * ((nn - N) @ L_), 0, 1) * (.35 + .65 * ao) * (.25 + .75 * som)      # dobra e costura vêm do relevo da peça original
    if n == 'jaqueta':
        c = rampa(luz * 1.50 + det * 1.1 - .06, '1d130d', '3a2517', '5f3f26', '86603c', 'a98255'); pun = np.linalg.norm(H - np.where(x[:, None] < 0, J[7], J[10]), axis=1); cot = np.minimum(np.linalg.norm(H - J[6], axis=1), np.linalg.norm(H - J[9], axis=1))
        c = mistura(c, 'a98255', .30 * passo(.10 - cot, 0, .05) * (nn[:, 2] < .2)); c = mistura(c, 'a98255', .28 * passo(h, 1.40, 1.50) * passo(N[:, 1], .5, .9)); return mistura(c, '1d130d', .6 * risco(pun - .055, .006) * (ax > .3))
    if n == 'camisa':
        if not ZUMBI: c = rampa(luz * 1.45 + .06, '4c443a', '857a68', 'b5a88f', 'd0c4a8'); c = mistura(c, '6e6455', .6 * risco(x - .008, .004)); return mistura(c, '4c443a', .8 * (np.hypot(x - .002, (h * 100 % 9 - 4.5) / 100) < .004))
        c = rampa(luz * 1.45, '2b2822', '504b3f', '7a7362', '9c947e'); c = mistura(c, '504b3f', .5 * np.round(passo(np.sin(x * 23 + h * 17) + np.sin(z * 31 - h * 22 + 2), .7, 1.5) * 2) / 2)
        return sangue(c, passo(.15 - np.hypot(x - .03, (h - 1.40) * .8) + .025 * np.sin(x * 110) + .015 * np.sin(h * 60), 0, .07) * (z > 0))
    if n == 'calca':
        if not ZUMBI: c = rampa(luz * 1.25 + det * .55 + .02, '26282b', '44484b', '686c6d', '8a8c89', 'a3a39b'); return mistura(c, '4a3a2c', .5 * np.round(passo(.28 - h + .02 * np.sin(x * 90), 0, .22) * 2) / 2)
        c = rampa(luz * 1.45 + det * .8, '191a22', '2c3039', '434a53', '5f676c'); c = mistura(c, '3a3026', .55 * np.round(passo(.45 - h + .05 * np.sin(x * 40 + z * 30), 0, .35) * 2) / 2)
        on = np.sin(x * 57 + 1) * .035 + np.sin(x * 23 + h * 14) * .03 + np.sin(h * 41 + x * 30) * .015; bab = passo(.10 - np.abs(x - .01) + on, 0, .05) * passo(h - 1.17 + on * 2.2, 0, .06) * (z > 0); coxa = passo(.055 - np.hypot(x + .13, (h - .60) * .55) + on * .6, 0, .04) * (z > .02); return sangue(c, np.maximum(bab, coxa * .7))
