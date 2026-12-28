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
			H.levanta()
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
		if k % 12 == 0:
			var i := k / 12 - 1
			if i >= 16: print("maior dobra ", snappedf(get_meta("pior", 0.0), .01)); return true
			H.levanta(); H.alvo = M.pe(H) + Vector2(0, -64) + Vector2.from_angle(-i * PI / 8) * 60
		if k % 12 == 10 and k > 12:
			var c: Dictionary = H.cano(); var g := rad_to_deg(atan2(-c.u.y, c.u.x * H.d)); set_meta("pior", maxf(get_meta("pior", 0.0), absf(wrapf(g - c.giro, -180, 180))))
			if k / 12 % 2: foto()
	elif modo == "mapa":                                         # passeio: um retrato em cada canto
		var L := [[1060, 318], [900, 352], [800, 470], [430, 330], [1310, 560], [1800, 1240], [2330, 330], [2900, 840], [3060, 890], [560, 1440], [1700, 760], [2700, 1900]]; var i := k / 24
		if i >= L.size(): return true
		if k % 24 == 0: H.x = L[i][0]; H.f = L[i][1]; M.fundo = H.f; M.cam = clampf(H.x - M.larg / 2, 0, M.mapa.larg - M.larg); H.mira = 0.0; H.vista = "costas" if i % 3 else "lado"; M.direcao = Vector2.ZERO
		if k % 24 == 14: foto()
	elif modo == "filme":                                        # partida gravada: 15 retratos por segundo
		var perto = null; M.mortos = M.mortos
		for o in M.zumbis: if perto == null or Vector2(o.x - H.x, o.f - H.f).length() < Vector2(perto.x - H.x, perto.f - H.f).length(): perto = o
		var eu := Vector2(H.x, H.f); var la := Vector2(perto.x, perto.f); var v: Vector2 = M.caminho(eu, la) - eu; M.direcao = Vector2(v.x, -v.y).normalized() if eu.distance_to(la) > 170 else Vector2.ZERO
		if perto.visible and eu.distance_to(la) < 330 and not M.coberto(perto): var j: Array = M.info.juntas[perto.q]; H.alvo = H.alvo.lerp(M.pe(perto) + Vector2(j[2] * perto.d, (j[3] + j[5]) / 2.0) * M.persp.escala(perto.f), .12); H.levanta(); if k % 26 == 0: H.atira()
		if k % 4 == 0: foto()
		if t > 17: return true
	elif modo == "ajuste":
		if k == 5: P.abre_ajustes(); M.grade = true
		if k == 20: foto()
		if k == 25: return true
	return false
