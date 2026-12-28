extends SceneTree
## godot --script teste/teste.gd -- PASTA MODO : joga sozinho e tira retratos.
var P; var M; var pasta := ""; var modo := ""; var t := 0.0; var tiros := 0; var k := 0; var fotos := 0
func _initialize() -> void:
	var a := OS.get_cmdline_user_args(); pasta = a[0]; modo = a[1]; P = load("res://Principal.tscn").instantiate(); root.add_child(P); RenderingServer.render_loop_enabled = false
# so desenha os quadros fotografados: precisa de --fixed-fps 60 e deixa de valer se o jogo ganhar particulas de GPU
func foto() -> void:
	var nome := "%s/%s%d.png" % [pasta, modo, fotos]; fotos += 1; RenderingServer.render_loop_enabled = true
	for i in 5: await process_frame
	await RenderingServer.frame_post_draw; root.get_texture().get_image().save_png(nome); RenderingServer.render_loop_enabled = false
func _physics_process(dt: float) -> bool:
	if M == null: M = P.mundo; M.comecou = modo != "fisica" and modo != "ajuste"; return false
	t += dt; k += 1; var H = M.heroi
	if modo in ["luta", "parado"]: H.mirar = true
	if modo == "solta":                                          # botoes: mirar deixa lento, soltar deixa correr
		H.vida = 4; H.dor = 1.0; M.toque = true; M.direcao = Vector2(-1, 0) if k % 240 < 120 else Vector2.RIGHT; P.fundo_alav = true; M.correr = true
		if k in [30, 90, 150]: P.clique(P.area("mirar").get_center(), 5)
		if k == 60: P.clique(P.area("atira").get_center(), 6)
		if k in [28, 58, 88, 118, 148, 175]: print("k ", k, " mirando ", H.mirar, " velocidade ", roundi(H.vel.length()), " balas ", H.tiros); foto()
		if k == 125: P.clique(P.area("atira").get_center(), 6); M.direcao = Vector2.ZERO
		return k > 180
	if modo == "luta":
		var z = null; var perto = null
		for o in M.zumbis:
			var p: Vector2 = M.pe(o)
			if perto == null or Vector2(o.x - H.x, o.f - H.f).length() < Vector2(perto.x - H.x, perto.f - H.f).length(): perto = o
			if o.visible and Vector2(o.x - H.x, o.f - H.f).length() < 420 and p.x > 8 and p.x < M.larg - 8 and not M.coberto(o) and (z == null or o.f + absf(o.x - H.x) < z.f + absf(z.x - H.x)): z = o
		if perto: var eu := Vector2(H.x, H.f); var v: Vector2 = M.caminho(eu, Vector2(perto.x, perto.f)) - eu; M.direcao = Vector2(v.x, -v.y).normalized() if eu.distance_to(Vector2(perto.x, perto.f)) > 190 else Vector2.ZERO
		if z and k % 18 == 0:
			var j: Array = M.info.juntas[z.q]; var s: float = M.persp.escala(z.f); H.alvo = M.pe(z) + Vector2(j[2] * z.d, (j[3] + j[5]) / 2.0) * s; H.atira(); tiros += 1
		if k % 360 == 0: foto()
		if k % 480 == 0: print("  ", int(t), "s homem ", int(H.x), ",", int(H.f), " zumbis ", M.zumbis.map(func(o): return [int(o.x), int(o.f), int(o.atento), o.q]).slice(0, 5))
		if t > 34 or H.morto: print("luta ", snappedf(t, .1), "s mortos ", M.mortos, " cliques ", tiros, " vida ", H.vida); return true
	elif modo == "parado":
		if k % 18 == 0: H.alvo = Vector2(M.larg * (.9 if k / 144 % 2 else .1), 220); H.atira()
		if H.morto and (k % 20 == 0): foto()
		if P.fim >= 0 or t > 60: print("so virar e atirar: mortos ", M.mortos, " vida ", H.vida, " em ", snappedf(t, .1)); return true
	elif modo == "fisica":
		if k == 5:
			for i in 3: var z = M.nasce(); z.rasteja = false; z.q = 3; z.x = H.x - 130 + i * 110; z.f = H.f + [20.0, 70.0, 140.0][i]; z.d = 1; z.dor = 9.0; z.q = 3
			H.mirar = true
		if k == 9: for i in 3: var z = M.zumbis[-3 + i]; M.derruba(z, {parte = ["cabeca", "tronco", "perna"][i], u = Vector2(-1, -.1), fim = M.pe(z) - Vector2(0, [72, 50, 20][i]) * M.persp.escala(z.f)})
		if k in [10, 22, 34, 46, 70, 130]: foto()
		if k == 420: foto()
		if k > 440:
			for c in M.corpos:
				var pior := 0.0
				for b in c.pecas: pior = maxf(pior, b.position.y)
				print("corpo f ", c.f, " afunda ", snappedf(pior, .1), " parado ", c.pecas[6].freeze, " idade ", snappedf(c.idade, .1), " coxa ", snappedf((c.pecas[3].position - c.pecas[2].position).length() / c.s, .1), " de 21, em pe ", snappedf(absf(cos(c.pecas[6].rotation)), .01))
			return true
	elif modo == "mira":
		if k % 20 == 0:
			var i := k / 20 - 1
			if i >= 16: print("maior dobra ", snappedf(get_meta("pior", 0.0), .01)); return true
			H.mirar = true; H.alvo = M.pe(H) + Vector2(0, -64) + Vector2.from_angle(-i * PI / 8) * 60
		if k % 12 == 10 and k > 12:
			var c: Dictionary = H.cano(); var g := rad_to_deg(atan2(-c.u.y, c.u.x * H.d)); set_meta("pior", maxf(get_meta("pior", 0.0), absf(wrapf(g - c.giro, -180, 180))))
			if k / 12 % 2: foto()
	elif modo == "mapa":                                         # um retrato de cada camera
		var i := k / 20
		if i >= M.mapa.cameras.size(): return true
		if k % 20 == 0:
			var c: Array = M.mapa.cameras[i]; M.filma(i); H.mira = 0.0; H.vista = "costas" if i % 3 else "lado"
			for n in 60: H.x = c[1] + (n % 9 - 4) * 40; H.f = c[2] + 24 + n; if not M.bate(H.x, H.f): break
		if k % 20 == 10: foto()
	elif modo == "peso":                                         # quanto custa cada quadro
		RenderingServer.render_loop_enabled = true; H.vida = 4
		if k % 60 == 0 and k / 60 < 12: M.filma([1, 2, 6, 7, 13, 17, 18, 20, 22, 23, 24, 5][k / 60]); H.x = M.mapa.cameras[M.atual][1]; H.f = M.mapa.cameras[M.atual][2] + 40
		if k % 60 > 20:
			for m in [["logica ms", Performance.TIME_PROCESS, 1000], ["fisica ms", Performance.TIME_PHYSICS_PROCESS, 1000], ["ordens de desenho", Performance.RENDER_TOTAL_DRAW_CALLS_IN_FRAME, 1], ["objetos", Performance.RENDER_TOTAL_OBJECTS_IN_FRAME, 1], ["textura MB", Performance.RENDER_TEXTURE_MEM_USED, 1e-6]]: set_meta(m[0].validate_node_name().replace(" ", "_"), get_meta(m[0].replace(" ", "_"), 0.0) + Performance.get_monitor(m[1]) * m[2])
			set_meta("n", get_meta("n", 0) + 1)
		if k >= 720:
			for m in ["logica_ms", "fisica_ms", "ordens_de_desenho", "objetos", "textura_MB"]: print(m, " ", snappedf(get_meta(m) / get_meta("n"), .01))
			return true
	elif modo == "tempo":                                        # quanto cada parte do codigo gasta, em milesimos de segundo por quadro
		if k == 30:
			for c in [1, 7, 20]:
				M.filma(c); H.x = M.mapa.cameras[c][1]; H.f = M.mapa.cameras[c][2] + 40; var z: Array = M.zumbis.duplicate()
				var P := {"zumbis andam": func(): for o in z: o.passo(.016), "arruma gente": func(): for o in M.zumbis + M.corpos + [H]: o.arruma(), "arruma coisas": M.arruma_coisas, "arruma nevoa": M.arruma_nevoa, "zumbis fora da tela": func(): for o in z: if not o.visible: o.passo(.016), "desenha ar": func(): pass, "mundo quadro inteiro": func(): M._process(.016), "mundo passo inteiro": func(): M._physics_process(.016)}
				for n in P:
					var a := Time.get_ticks_usec()
					for r in 60: P[n].call()
					print(M.mapa.cameras[c][0], "  ", n, "  ", snappedf((Time.get_ticks_usec() - a) / 60000.0, .001))
				print("   visiveis ", M.coisas.filter(func(o): return o.visible).size(), " de ", M.coisas.size(), " zumbis na tela ", M.zumbis.filter(func(o): return o.visible).size())
			return true
	elif modo == "tampa":                                        # zumbi inteiro atras da cabana nao se desenha; saindo de lado volta
		var z = M.zumbis[0]; H.vida = 4; z.para = 9.0; z.atento = false
		if k < 5: M.filma(1); return false
		var v := []
		for x in [850, 870, 890, 960, 1010]: z.x = x; z.f = 440; z.arruma(); v.append(z.visible)
		print("zumbi aparece em cada ponto ", v, " tampas ", M.tampas.map(func(t): return [t[2].tipo, t[0]])); return true
	elif modo == "atras":                                        # atras da cabana, do carro e do silo
		var A := [[1, 850, 420], [1, 1200, 400], [17, 0, 0]]; var i := k / 40
		if i >= 2: return true
		H.x = A[i][1]; H.f = A[i][2]; H.vida = 4
		if k % 40 == 0: M.filma(A[i][0])
		if k % 40 == 20: foto()
	elif modo == "liga":                                         # da para chegar a pe em todas as telas?
		var V := {}; var fila := [Vector2(H.x, H.f)]; var C := {}
		while fila:
			var p: Vector2 = fila.pop_back(); var q := Vector2i((p / 9).round())
			if V.has(q) or M.bate(p.x, p.y) or p != M.dentro(p): continue
			var achou := false
			for i in M.mapa.cameras.size(): if M.folga(i, p.x, p.y) > 4: C[i] = 1; achou = true
			if not achou: continue
			V[q] = 1; for d in [Vector2(9, 0), Vector2(-9, 0), Vector2(0, 9), Vector2(0, -9)]: fila.append(p + d)
		print("telas alcancadas a pe ", C.size(), " de ", M.mapa.cameras.size(), " faltam ", range(M.mapa.cameras.size()).filter(func(i): return not C.has(i)).map(func(i): return M.mapa.cameras[i][0]), " zumbis presos ", M.zumbis.filter(func(z): return M.bate(z.x, z.f) != null).size()); return true
	elif modo == "filme":                                        # partida gravada: 15 retratos por segundo
		var perto = null; M.mortos = M.mortos
		for o in M.zumbis: if perto == null or Vector2(o.x - H.x, o.f - H.f).length() < Vector2(perto.x - H.x, perto.f - H.f).length(): perto = o
		var eu := Vector2(H.x, H.f); var la := Vector2(perto.x, perto.f); var v: Vector2 = M.caminho(eu, la) - eu; M.direcao = Vector2(v.x, -v.y).normalized() if eu.distance_to(la) > 170 else Vector2.ZERO
		if perto.visible and eu.distance_to(la) < 330 and not M.coberto(perto): var j: Array = M.info.juntas[perto.q]; H.alvo = H.alvo.lerp(M.pe(perto) + Vector2(j[2] * perto.d, (j[3] + j[5]) / 2.0) * M.persp.escala(perto.f), .12); H.mirar = true; if k % 26 == 0: H.atira()
		if k % 4 == 0: foto()
		if t > 17: return true
	elif modo == "parada":                                       # o cenario nao pode andar enquanto o homem anda na mesma tela
		var D := [Vector2.UP, Vector2.RIGHT, Vector2.DOWN, Vector2.LEFT, Vector2(1, -1), Vector2(-1, 1)]; M.direcao = D[(k / 170) % 6]; H.vida = 4; H.dor = 1.0; H.alvo = Vector2(M.larg * fmod(t, 1.0), 220)
		if k % 50 == 0: H.mirar = true; H.atira()
		var agora := [M.cam_x, M.fundo]; var antes = get_meta("cam", agora)
		if agora != antes: set_meta("trocas", get_meta("trocas", 0) + 1); if M.corte <= .05: set_meta("mexeu", get_meta("mexeu", 0) + 1)
		set_meta("cam", agora)
		if k % 85 == 0: foto()
		if t > 34: print("trocas de tela ", get_meta("trocas", 0), " cenario mexeu fora da troca ", get_meta("mexeu", 0)); return true
	elif modo == "corre":                                        # corre para os oito lados, para e corre de novo
		H.vida = 4; M.correr = true; M.direcao = Vector2.RIGHT.rotated(int(k / 45) * PI / 4) if k % 45 < 36 else Vector2.ZERO
		P.fundo_alav = true
		if k % 7 == 0: foto()
		if k > 340: print("velocidade ", H.vel.length()); return true
	elif modo == "soco":                                         # so no soco: quantos golpes derrubam
		var z = M.zumbis[0]; H.vida = 4
		if k == 2: z.rasteja = false; z.vida = 4; z.x = H.x + 60; z.f = H.f; z.atento = true; set_meta("m", 0)
		if k > 12 and k % 27 == 0 and M.mortos == 0: H.soca(); tiros += 1
		if k > 25 and k % 4 == 0 and fotos < 40: foto()
		if M.mortos > 0 and k % 50 == 0 or k > 700: print("golpes ", tiros, " mortos ", M.mortos, " distancia final ", int(z.x - H.x) if M.mortos == 0 else 0); return true
	elif modo == "carta":
		H.vida = 4; M.direcao = Vector2(1, -.3) if k < 70 else Vector2.ZERO
		if k in [30, 60]: foto()
		if k == 70: P.abre_mapa(); set_meta("x", H.x)
		if k == 80: foto(); M.direcao = Vector2.RIGHT
		if k == 110: print("com o mapa aberto andou ", snappedf(absf(H.xr - get_meta("x")), .1)); P.abre_mapa(); return true
	elif modo == "ajuste":
		if k == 5: P.abre_ajustes(); M.grade = true
		if k == 20: foto()
		if k == 25: return true
	return false
