# Tinta do modelo: H = lugar no corpo (metros), N = para onde a superfície olha, ao = quanto de céu aquele ponto vê. Formas grandes e limpas, sem ruído.
def sangue(c, k): k = np.round(np.clip(k, 0, 1) * 3) / 3; return mistura(mistura(c, '6a2a2a', np.minimum(k * 2, 1)), '4a1a1c', np.maximum(k * 2 - 1, 0))      # sangue em três tons chapados
def pinta(n, H, N, ao):
    x, h, z = H.T; ax = np.abs(x); luz = np.clip(.5 + .42 * N[:, 1] + .10 * N[:, 2], 0, 1) * (.35 + .65 * ao); b = 'mao' in n
    if n == 'cabeca' or b:
        P_ = ('2a2a22', '4c4a3a', '6b6a54', '8a876c', 'a8a384') if ZUMBI else ('4a2a22', '7d4c3c', 'ab7459', 'c9967a', 'dfb497')
        c = rampa(luz * 1.12 + .08, *P_)
        if b:
            if ZUMBI: c = sangue(c, .9 * passo(z + .02 * np.sin(x * 300), .17, .28))
            return c
        frente_ = passo(z, .06, .09); ox = ax - OX; oy = h - OY
        c = mistura(c, '5a2a26', .55 * frente_ * np.exp(-(ox / .017) ** 2 - ((oy + .003) / .013) ** 2))                      # fundo do olho
        c = mistura(c, 'c8c0b0' if not ZUMBI else 'b8b48c', frente_ * passo(1 - np.hypot(ox / .0125, (oy) / .0055), .0, .25)); c = mistura(c, '17141f' if not ZUMBI else '7b7a58', frente_ * passo(1 - np.hypot((ox + .001) / .0055, oy / .006), .0, .3))
        c = mistura(c, '17100e', .9 * frente_ * risco(oy - .0065 + (ox / .02) ** 2 * .003, .004) * (np.abs(ox) < .016))        # pálpebra
        c = mistura(c, '2b1a14' if not ZUMBI else '3a3528', .92 * frente_ * passo(.0055 - np.abs(oy - .0215 + np.clip(ox, 0, 1) * .22 + np.clip(-ox, 0, 1) * .12), 0, .003) * passo(.021 - np.abs(ox - .001), 0, .005))      # sobrancelha
        c = mistura(c, '7b3c3c' if not ZUMBI else '4a1a1c', .7 * frente_ * passo(1 - np.hypot(ax / .026, (h - BOCA) / .008), 0, .5)); c = mistura(c, '2b1210', .85 * frente_ * risco(h - BOCA, .0035) * (ax < .024))
        c = mistura(c, '6b3a30', .35 * passo(.006 - np.abs(ax - .008 - (NARIZ[1] - h) * .0), 0, .004) * passo(.006 - np.abs(h - NARIZ[1] + .009), 0, .004) * frente_)
        if ZUMBI:
            c = sangue(c, passo(np.sin(x * 60 + 1) * .012 + QUEIXO + .035 - h, 0, .02) * passo(z, .05, .09)); c = sangue(c, passo(1.05 - np.hypot((x - .047) / .024, (h - OY + .040) / .026) + .25 * np.sin(h * 420) * np.sin(x * 350 + 1), 0, .5) * frente_)
        else:
            k = passo(barba(H), .35, .75); c = c * (1 - k[:, None]) + rampa(luz * 1.0 + .10 * np.sin(x * 260 + h * 90), '2b1c14', '3a261a', '543a28', '6e4d33') * k[:, None]
        k = passo(linha_cabelo(H), -.006, .004) * (~((ax > .078) & (z > -.02) & (h < OY + .02))); c = c * (1 - k[:, None]) + rampa(luz * .8, *(('1d1c18', '34322a', '4d4a3e') if ZUMBI else ('17100d', '2b1c14', '4a3222'))) * k[:, None]
        return c
    if n == 'cabelo': return rampa(luz * .95 + .13 * np.sin(x * 190 + z * 120), *(('1d1c18', '34322a', '4d4a3e', '66614f') if ZUMBI else ('17100d', '2b1c14', '4a3222', '6e4d33')))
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
    c = rampa(luz * 1.18 - .05, *(('17120e', '2c2119', '45352a', '5e4a3a', '786350') if ZUMBI else ('1d130d', '3a2517', '5f3f26', '86603c', 'a98255'))); braco = passo(ax, .215, .235) * (h < 1.47); e = '1d130d'
    c = mistura(c, e, .5 * risco(ax - .205 + (h - 1.30) * -.10, .006) * (h > 1.24)); c = mistura(c, e, .45 * risco(h - 1.40 - (z < 0) * .02, .006) * (ax < .20))                         # costura do ombro e da pala
    c = mistura(c, e, .75 * risco(h - .985, .007) * (ax < .25)); c = mistura(c, e, .30 * (h < .985) * (ax < .25) * (np.sin(x * 420 + z * 420) > .3))                                       # barra canelada
    for l in (-1, 1): d = np.maximum(np.abs(x - l * .115) - .038, np.abs(h - 1.10) - .042); c = mistura(c, e, .7 * risco(d, .006) * (z > .04)); d = np.maximum(np.abs(x - l * .10) - .034, np.abs(h - 1.335) - .012); c = mistura(c, e, .6 * passo(-d, -.003, .001) * (z > .04))
    c = mistura(c, '8d8a80', .75 * risco(ax - .046 - .02 * passo(h, 1.2, 1.4), .007) * (z > .06) * (h < 1.45)); pun = np.linalg.norm(H - np.where(x[:, None] < 0, J[7], J[10]), axis=1); c = mistura(c, e, .7 * risco(pun - .075, .007) * (ax > .3))
    c = mistura(c, 'a98255' if not ZUMBI else '6e5a48', .28 * passo(h, 1.42, 1.50) * passo(N[:, 1], .5, .9)); cot = np.minimum(np.linalg.norm(H - J[6], axis=1), np.linalg.norm(H - J[9], axis=1)); c = mistura(c, 'a98255' if not ZUMBI else '6e5a48', .30 * passo(.09 - cot, 0, .05) * (z < .02))
    if ZUMBI: c = sangue(c, passo(.16 - np.hypot(x - .06, (h - 1.22) * .7) + .02 * np.sin(h * 70), 0, .05) * (z > 0)); c = sangue(c, passo(ax + .015 * np.sin(h * 90), .43, .50))
    return c
