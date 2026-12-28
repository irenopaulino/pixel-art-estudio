# nome no jogo, arquivo da CMU, trecho. Números de quadro na conta de 120 por segundo
guarda('parado', *clipe('139/139_02', 100, 1500, laco=(70, 150), no_lugar=True, alisa=1.5), abre=7)
if not SO:                                                       # base para atirar: perna aberta e joelho dobrado (gravação de alguém sacando a arma), meio do caminho com o corpo parado
    L, H, _ = clipe('139/139_05', 400, 508, alisa=2.5); m = clipe('139/139_02', 100, 1500, laco=(70, 150), no_lugar=True)[0].mean(0); m /= np.linalg.norm(m, axis=-1, keepdims=True); m = np.where((m * L[0]).sum(-1, keepdims=True) < 0, -m, m); L = L * .62 + m * .38; L /= np.linalg.norm(L, axis=-1, keepdims=True); guarda('mira', np.concatenate([L, L[-2:0:-1]]), np.concatenate([H, H[-2:0:-1]]), 0)
guarda('anda', *clipe('007/07_01', 20, 317, laco=(28, 42)), abre=9)
guarda('devagar', *clipe('007/07_04', 20, 500, laco=(30, 55)), abre=9)
guarda('corre', *clipe('016/16_45', 0, 600, laco=(14, 30), alisa=.4), voa=True, abre=13, bal=1.15)
guarda('zumbi0', *clipe('120/120_22', 40, 2400, laco=(70, 240)), abre=5)
guarda('zumbi1', *clipe('139/139_19', 40, 2400, laco=(70, 240)), abre=5)
guarda('zumbi2', *clipe('136/136_05', 40, 2400, laco=(70, 240)), abre=5)
guarda('soco0', *clipe('143/143_23', 46 * 4, 70 * 4, alvo=(10, 10)))
guarda('soco1', *clipe('143/143_23', 69 * 4, 93 * 4, alvo=(10, 7)))
