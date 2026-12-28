extends SceneTree
## godot --script teste/teste.gd -- PASTA MODO. So desenha o quadro fotografado: precisa de --fixed-fps 60 e deixa de valer com particulas de GPU
var P; var M; var pasta := ""; var modo := ""; var k := 0; var fotos := 0; var tiros := 0
func _initialize() -> void: var a := OS.get_cmdline_user_args(); pasta = a[0]; modo = a[1]; P = load("res://Principal.tscn").instantiate(); root.add_child(P); RenderingServer.render_loop_enabled = false
func foto() -> void:
	var n := "%s/%s%d.png" % [pasta, modo, fotos]; fotos += 1; RenderingServer.render_loop_enabled = true
	for i in 4: await process_frame
	await RenderingServer.frame_post_draw; root.get_texture().get_image().save_png(n); RenderingServer.render_loop_enabled = false
func _physics_process(_dt: float) -> bool:
	if M == null: M = P.mundo; P.teste = true; M.comecou = modo != "toque"; return false
	k += 1; var h: Dictionary = M.h
	if modo == "cameras":
		h.vida = 4
		if k % 20 == 1: h.p = [Vector2(.4, 3.1), Vector2(4.6, 2.6), Vector2(-.6, .9), Vector2(-4.6, 2.0 - 3.2)][k / 20 % 4]; h.giro = .5; h.mirar = k / 20 % 2 == 1; M.alvo = Vector2(120, 130)
		if k % 20 == 15: foto()
		return k > 80
	if modo == "corpo":                                          # poses de perto
		h.vida = 4; for z in M.zumbis: if z.cai <= 0: z.p = h.p + Vector2(1.3, .2) if z == M.zumbis[0] else Vector2(-8, 7); z.bote = 0.0
		h.p = Vector2(.4, 4.2); M.cam.position = Vector3(1.0, 1.25, 7.4); M.cam.look_at(Vector3(1.0, .95, 4.2)); M.cam.fov = 40; h.v = Vector2.ZERO; var q := k / 12
		h.giro = [.0, 1.57, .8, PI][q % 4]; h.fase = k * .021
		if q >= 4 and q < 12: M.homem.corre(k * .03) if q >= 8 else M.homem.anda(k * .021); M.homem.aplica(.1, 60)
		if q == 12: h.mirar = true; M.alvo = Vector2(300, 60)
		if q >= 13 and k % 26 == 0: h.giro = 1.57; M.soca()
		if (k % 12 == 9 and q < 13) or (q >= 13 and k % 4 == 0): foto()
		return k > 220
	if modo == "perto":                       # andar, correr, mirar, socar e cair, de lado
		h.vida = 4; for z in M.zumbis: if z.cai <= 0: z.p = Vector2(-8, 7); z.bote = 0.0
		if k == 1: h.p = Vector2(-3, 4.2)
		M.direcao = Vector2.RIGHT if k > 5 and k < 130 else Vector2.ZERO; M.correr = k > 70; if k < 130 and h.p.x > 3: h.p.x = -3
		if k == 150: h.p = Vector2(.4, 4.2); h.giro = 1.57; M.alvo = Vector2(400, 90); M.troca_mira()
		if k == 170: M.atira()
		if k == 185: M.troca_mira()
		if k == 200 or k == 240: h.giro = 1.57; M.soca()
		if k == 285: h.morto = .001
		var q: Vector3 = M.homem.global_transform * M.homem.raiz if h.morto > 0 else Vector3(h.p.x, 0, h.p.y); M.cam.position = Vector3(q.x + (2.4 if OS.get_cmdline_user_args().size() > 2 else 0.0), 1.05, q.z + (1.6 if OS.get_cmdline_user_args().size() > 2 else 3.0)); M.cam.look_at(Vector3(q.x, .93 if h.morto <= 0 else .6, q.z)); M.cam.fov = 40
		if k < 130 and k % 6 == 0 or k >= 130 and k % 5 == 0: foto()
		return k > 350
	if modo == "passo":                                          # pes de perto, correndo, quadro a quadro
		h.vida = 4; for z in M.zumbis: if z.cai <= 0: z.p = Vector2(-8, 7); z.bote = 0.0
		if k == 1: h.p = Vector2(-3, 4.2)
		M.direcao = Vector2.RIGHT; M.correr = OS.get_cmdline_user_args().size() == 2; if h.p.x > 3: h.p.x = -3
		M.cam.position = Vector3(h.p.x, .7, h.p.y + 2.3); M.cam.look_at(Vector3(h.p.x, .6, h.p.y)); M.cam.fov = 42; if k > 60 and k % 3 == 0: foto()
		return k > 110
	if modo == "mira":                                           # levantar a arma, tiro quadro a quadro, trocar o pente, girar, soltar
		h.vida = 4; for z in M.zumbis: if z.cai <= 0: z.p = Vector2(-8, 7); z.bote = 0.0
		if k == 1: h.p = Vector2(.4, 4.2); h.giro = 1.0
		M.alvo = Vector2(380, 110) if k < 150 else Vector2(60, 120)
		if k == 10 or k == 190: M.troca_mira()
		if k == 46 or k == 60: M.atira()
		if k == 85: M.recarrega()
		var a := OS.get_cmdline_user_args().size() > 2; M.cam.position = Vector3(h.p.x + .3, 1.35, h.p.y + 2.1) if not a else Vector3(h.p.x + 2.0, 1.4, h.p.y + 1.0); M.cam.look_at(Vector3(h.p.x + .15, 1.05, h.p.y)); M.cam.fov = 48
		if k < 28 and k % 3 == 0 or k > 42 and k < 64 and k % 2 == 1 or k > 84 and k % 8 == 0: foto()
		return k > 215
	if modo == "rosto":                                          # cara de cada um, de perto, como sai no jogo
		h.vida = 4; for z in M.zumbis: if z != M.zumbis[0] and z != M.zumbis[1]: z.p = Vector2(-8, 7)
		h.p = Vector2(-3, 4.4); h.giro = .3; M.zumbis[0].p = Vector2(3, 4.4); M.zumbis[1].p = Vector2(3, 6.2); for z in M.zumbis: z.bote = 0.0
		var g = [M.homem, M.homem, M.zumbis[0].g, M.zumbis[1].g][mini(k / 40, 3)]; var c: Vector3 = g.global_transform * g.gpos[4]; var f: Vector3 = g.global_transform.basis.z; f = f.rotated(Vector3.UP, [.0, 1.0, .5, .5][mini(k / 40, 3)])
		M.cam.position = c + f * [.95, 1.3, 1.2, 1.2][mini(k / 40, 3)] + Vector3(0, .1, 0); M.cam.look_at(c + Vector3(0, .02, 0)); M.cam.fov = 38; if k % 40 == 30: foto()
		return k > 158
	if modo == "queda":                                          # seis mortes diferentes, cada uma seguida de perto
		h.vida = 4; M.homem.visible = false; h.p = Vector2(-7, 6.5);
		var v := (k - 1) / 110; var j := (k - 1) % 110; if v > 5: return true
		if k == 1:
			while M.zumbis.size() < 6: M.nasce(Vector2(-7, 6))
		var z = M.zumbis[v]; if j < 20: z.p = Vector2(0, 3.8); z.giro = [0.0, 1.57, 3.1, -1.57, .8, 2.4][v]
		if j == 20: z.g.morre(Vector3([1.0, -1.0, .7, 1.0, -.7, 0.0][v], .1, [0.0, 0.0, .7, 0.0, -.7, 1.0][v]), [2.4, 3.6, 2.4, 1.6, 3.0, 2.4][v], [8, 4, 2, 1, 5, 4][v]); z.cai = .001; z.vida = 0
		var q: Vector3 = z.g.global_transform * z.g.raiz; M.cam.position = Vector3(q.x, 1.5, q.z + 3.4); M.cam.look_at(Vector3(q.x, .55, q.z)); M.cam.fov = 40; if j >= 20 and j % 8 == 4: foto()
		return false
	if modo == "bicho":                                          # zumbis de perto: andar, levar tiro no ombro, na perna, na cabeca, soco e cair
		h.vida = 4; M.homem.visible = k > 420; var z = M.zumbis[0]; for o in M.zumbis: if o != z and o.cai <= 0: o.p = Vector2(-7, 6.5)
		if k == 1: z.p = Vector2(-2, 3.6); z.g.jeito = 1 if OS.get_cmdline_user_args().size() > 2 else 0
		M.congela = 0.0; h.p = Vector2(z.p.x + 3.2, 3.6) if k < 420 else h.p; if k < 420 and z.p.x > 5: z.p.x = -2
		var c: Vector3 = z.g.global_transform * z.g.gpos[8]
		if k == 160: M.fere(z, .5, c, 1.3, 8)
		if k == 215: M.fere(z, .5, z.g.global_transform * z.g.gpos[12], 1.3, 12)
		if k == 280: M.fere(z, 9.0, z.g.global_transform * z.g.gpos[4], 1.3, 4)
		M.cam.position = Vector3(z.p.x + .4, 1.05, z.p.y + 3.2); M.cam.look_at(Vector3(z.p.x + .4, .9, z.p.y)); M.cam.fov = 40; if M.congela <= 0 and (k < 160 and k % 12 == 0 or k >= 160 and k % 5 == 0): foto()
		return k > 400
	if modo == "toque":                                          # os botoes de toque respondem?
		var T := func(n, id, on): var e := InputEventScreenTouch.new(); e.index = id; e.pressed = on; e.position = P.area(n).get_center(); Input.parse_input_event(e)
		M.toque = true; P.teste = false
		if k == 5: T.call("abre_assim", 0, true)
		if k == 8: T.call("abre_assim", 0, false); print("toque comecou ", M.comecou)
		if k == 12: T.call("alavanca", 1, true); var e := InputEventScreenDrag.new(); e.index = 1; e.position = P.area("alavanca").get_center() + Vector2(P.area("alavanca").size.x * .5, 0); Input.parse_input_event(e)
		if k == 40: print("toque correndo ", M.correr, " velocidade ", h.v.length()); foto(); T.call("alavanca", 1, false)
		if k == 68: T.call("soca", 2, true); T.call("soca", 2, false)
		if k == 71: print("toque soco ", h.soco > 0)
		if k == 72: M.nova(); M.comecou = true
		if k == 80: T.call("alavanca", 1, true); var e := InputEventScreenDrag.new(); e.index = 1; e.position = P.area("alavanca").get_center() + Vector2(P.area("alavanca").size.x * .5, 0); Input.parse_input_event(e)
		if k == 95: T.call("mirar", 2, true); T.call("mirar", 2, false)
		if k == 109: print("toque mirando ", h.mirar, " velocidade ", h.v.length()); foto()
		if k == 137: T.call("mirar", 2, true); T.call("mirar", 2, false)
		if k == 160: print("toque soltou ", not h.mirar, " velocidade ", h.v.length()); foto(); return true
		if k == 110: T.call("atira", 2, true); T.call("atira", 2, false)
		if k == 135: print("toque balas ", h.tiros)
	if modo == "luta":
		h.mirar = true
		var z = null; for o in M.zumbis: if o.vida > 0 and (z == null or o.p.distance_to(h.p) < z.p.distance_to(h.p)): z = o
		if z: var c: Vector3 = (z.g.esq.global_transform * z.g.esq.get_bone_global_pose(2)).origin; M.alvo = M.cam.unproject_position(c); if k % 20 == 0 and not M.cam.is_position_behind(c): M.atira(); tiros += 1
		M.direcao = Vector2.from_angle(k * .004) if k / 200 % 2 else Vector2.ZERO; if k % 150 == 0: foto()
		if k > 1500 or h.morto > 2: print("luta mortos ", h.mortos, " tiros ", tiros, " vida ", h.vida, " s ", k / 60); return true
	if modo == "corre":
		h.vida = 4; M.correr = true; M.direcao = [Vector2.RIGHT, Vector2.UP, Vector2.LEFT, Vector2.DOWN][k / 90 % 4]; if k % 15 == 0: foto()
		for b in M.barreira: if b.has_point(h.p): print("DENTRO DA PAREDE ", h.p)
		return k > 360
	return false
