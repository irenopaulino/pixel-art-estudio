class_name Mundo extends Node2D
## A mata: câmera, camadas, quem está na frente de quem, tiro, sangue, cápsula e a chegada dos zumbis.

signal morreu(quantos: int)

@export var persp: Perspectiva
@export var fisica: Fisica
@export var clima: Clima
## Mostra as linhas de distância no chão, para acertar a perspectiva com o desenho.
@export var grade := false

const Z_TRILHA := 65
const CAB := Vector2(420, 80)
const SILHUETA := [[46, 32], [222, 42], [252, 104], [238, 106], [238, 182], [84, 192], [14, 180], [14, 104], [8, 102]]
const PE_CABANA := [[84, 196], [246, 186], [214, 168], [6, 176]]
const LASER := Color("e0474c")

var info: Dictionary; var arte := {}; var larg := 640.0; var alt := 360.0; var sobra := 15.0; var cam := 0.0; var cam_x := 0.0; var treme := 0.0; var tempo := 0.0
var heroi: Heroi; var zumbis: Array = []; var corpos: Array = []; var gotas: Array = []; var pocas: Array = []; var capsulas: Array = []; var mortos := 0; var onda := 1.2; var clarao := 0.0; var linha := {}; var comecou := false
var direcao := Vector2.ZERO; var toque := false; var arrastando := false; var sil: PackedVector2Array; var base: PackedVector2Array; var folhas: Array = []; var sons := {}; var mudo := false

func _ready() -> void:
	info = load("res://arte/mundo.json").data
	for nome in ["homem", "braco", "homem_peca"]: for n in 10: arte[nome + str(n)] = load("res://arte/%s%d.png" % [nome, n])
	for nome in ["zumbi", "zumbi_peca"]: for n in 13: arte[nome + str(n)] = load("res://arte/%s%d.png" % [nome, n])
	for nome in ["tiro", "seco", "tira", "poe", "acerta", "passo", "corpo", "capsula", "dor", "geme0", "geme1", "geme2"]: sons[nome] = load("res://som/%s.wav" % nome)
	for p in SILHUETA: sil.append(CAB + Vector2(p[0], p[1]))
	for p in PE_CABANA: base.append(CAB + Vector2(p[0], p[1]))
	for i in 26: folhas.append([i * 71 % 760, 60 + i * 47 % 190, 4 + i % 5 * 2, i])
	$Folhas.draw.connect(desenha_folhas); $Pocas.draw.connect(desenha_pocas); $Efeitos.draw.connect(desenha_efeitos)
	var v := AudioStreamPlayer.new(); var w: AudioStreamWAV = load("res://som/vento.wav"); w.loop_mode = AudioStreamWAV.LOOP_FORWARD; w.loop_end = w.data.size() / 2; v.stream = w; v.volume_db = -10; v.name = "Vento"; add_child(v); v.play()
	nova()

func nova() -> void:
	for o in zumbis + corpos + capsulas: o.queue_free()
	if heroi: heroi.queue_free()
	zumbis = []; corpos = []; capsulas = []; gotas = []; pocas = []; mortos = 0; onda = 1.2; clarao = 0; linha = {}; vaga_som = 0
	heroi = Heroi.new(); heroi.mundo = self; heroi.alvo = Vector2(larg / 2 + 70, 236); $Gente.add_child(heroi); cam = clampf(heroi.x - larg / 2, 0, info.mundo - larg)

func tamanho(w: float, h: float) -> void:                        # sobra de tela: céu em cima, chão escuro embaixo
	larg = w; alt = h; sobra = h - 330 if h < 330 else minf(90, floorf((h - 330) / 2)); position.y = sobra
	if heroi: cam = clampf(cam, 0, info.mundo - larg)

## Fonte do jogo, sem borda borrada.
static func letra() -> Font:
	var f: FontFile = load("res://arte/mortos.ttf"); f.antialiasing = TextServer.FONT_ANTIALIASING_NONE; f.hinting = TextServer.HINTING_NONE; f.subpixel_positioning = TextServer.SUBPIXEL_POSITIONING_DISABLED; return f

# ---------- perspectiva
func pe(o) -> Vector2: var s := persp.escala(o.f); return Vector2(larg / 2 + (o.x - cam_x - larg / 2) * persp.arrasta(s), persp.chao_y(o.f))
func mais_perto(s: float, ate: int) -> int:
	var m := 0
	for i in ate: if absf(info.escalas[i] - s) < absf(info.escalas[m] - s): m = i
	return m
## Atrás de quais desenhos a pessoa fica. X é a coluna do cenário.
func ordem(y: float, X: float) -> int:
	if y < 241: return 25
	if y < 246: return 35
	if y < 257: return 45
	if y < ((260 + (X - 434) * 12 / 70 if X < 504 else 272 - (X - 504) * 10 / 154) if X > 428 and X < 664 else 260.0): return 55
	var t: Array = info.trilha; return 56 if y < t[clampi(roundi(X / 8), 0, t.size() - 1)] - 3 else Z_TRILHA
func coberto(o) -> bool: var p := pe(o); return ordem(p.y, p.x + cam_x) < 56
func na_cabana(p: Vector2) -> bool: return Geometry2D.is_point_in_polygon(p + Vector2(cam_x, 0), sil)
func no_pe(o) -> bool: return Geometry2D.is_point_in_polygon(pe(o) + Vector2(cam_x, 0), base)
func move(o, dx: float, df: float, solto: bool) -> bool:         # encosta na cabana e escorrega pela parede
	var era := no_pe(o); var x0: float = o.x; var f0: float = o.f; var foi := false
	o.x = x0 + dx if solto else clampf(x0 + dx, 24, info.mundo - 24)
	if no_pe(o) and not era: o.x = x0
	elif o.x != x0: foi = true
	o.f = maxf(persp.limite_perto, f0 + df) if solto else clampf(f0 + df, persp.limite_perto, persp.limite_longe)
	if no_pe(o) and not era: o.f = f0
	elif o.f != f0: foi = true
	return foi

# ---------- tiro: o laser sai do cano e entra na mata até o ponto escolhido
func raio() -> Dictionary:
	var c := heroi.cano(); var alvo := heroi.alvo; var vivos := zumbis.duplicate(); vivos.sort_custom(func(a, b): return a.f < b.f); var parede := na_cabana(alvo); var z1 = null
	for z in vivos: if z.parte(alvo) != "" and not (parede and coberto(z)): z1 = z; break
	var f1 := 290.0
	if z1: f1 = z1.f
	elif parede and not coberto(heroi): f1 = 50
	elif alvo.y > 238: f1 = clampf(persp.fundo_de(alvo.y), persp.limite_perto, 260)
	var s0 := persp.escala(heroi.f); var s1 := persp.escala(f1); var r := c.duplicate(); r.z = null; r.parte = ""; r.chao = false; r.parede = false
	for n in range(1, ceili(c.n) + 1):
		var p: Vector2 = c.boca + c.u * n; var s: float = lerpf(s0, s1, n / c.n)
		for z in vivos:
			if absf(persp.escala(z.f) - s) < .035:
				var q: String = z.parte(p)
				if q != "": r.fim = p; r.z = z; r.parte = q; r.s = s; return r
	r.fim = c.boca + c.u * c.n; r.s = s1
	if z1 and r.fim.distance_to(alvo) < 4: r.z = z1; r.parte = z1.parte(alvo)
	else: r.chao = not parede and alvo.y > 238; r.parede = parede
	return r

func disparo(r: Dictionary) -> void:
	var H := heroi; clarao = .075; treme = 2; linha = r.duplicate(); linha.t = .05; toca("tiro", r.boca, 2); capsula(r)
	for i in 4: gotas.append({p = r.boca + Vector2(cam_x, 0), v = r.u * randf_range(5, 26) + Vector2(0, randf_range(-16, -4)), t = randf_range(.3, .6), c = Color("a4b4a2"), g = -10.0, chao = 400.0})
	if r.z:
		var z: Zumbi = r.z; var lado := 1 if pe(z).x >= pe(H).x else -1; var forte: bool = r.parte == "cabeca"; toca("acerta", r.fim)
		respinga(r.fim, 18 if forte else 10, ["7b3c3c", "4a1a1c", "934a4c"], lado, 90 if forte else 62, z.f)
		z.vida -= {cabeca = 9.0, tronco = 1.0, perna = .7}[r.parte]; z.solto = 0; z.d = -lado
		if z.vida <= 0: derruba(z, r)
		else:
			z.dor = .5 if r.parte == "perna" else .34; z.bote = 0; z.empurrao = Vector2(z.x - H.x, z.f - H.f).normalized() * fisica.recuo_zumbi
			if r.parte == "perna": z.vel *= .7
		return
	for c in corpos:                                              # quem já caiu também leva o tranco
		if absf(c.s - r.s) < .09 and c.leva_tiro(r.fim, r.u): toca("acerta", r.fim); respinga(r.fim, 8, ["7b3c3c", "4a1a1c"], signf(r.u.x), 50, c.f); return
	if r.chao: respinga(r.fim, 8, ["d3b48a", "e5d0a9", "8c6b4a"] if r.fim.y > 268 else ["8ea193", "70857d"], 0, 50 * r.s, persp.fundo_de(r.fim.y))
	if r.parede: respinga(r.fim, 7, ["8c6b4a", "a47254", "33231c"], 0, 45, 40)

func derruba(z: Zumbi, r: Dictionary) -> void:
	mortos += 1; zumbis.erase(z); var o = info.ossos[z.q]
	if o == null: o = info.ossos[21]                              # estava de frente ou de costas: cai de lado
	var c := Corpo.new(); $Gente.add_child(c); c.monta(self, "zumbi", z.x, z.f, z.d, o); c.lado_queda = 1 if r.u.x >= 0 else -1; c.empurra({cabeca = 7, tronco = 6, perna = 4}[r.parte], r.u, r.fim); corpos.append(c); z.queue_free()
	pocas.append({c = c, t = 0.0})
	if corpos.size() > 14: var v = corpos.pop_front(); pocas = pocas.filter(func(p): return p.c != v); v.queue_free()

func homem_cai(lado: int) -> void:
	var c := Corpo.new(); $Gente.add_child(c); c.monta(self, "homem", heroi.x, heroi.f, heroi.d, Corpo.HOMEM, Vector2(lado * 45, -25) * persp.escala(heroi.f)); corpos.append(c)
	await get_tree().create_timer(1.8).timeout; morreu.emit(mortos)

func capsula(r: Dictionary) -> void:
	var s := persp.escala(heroi.f); var b := RigidBody2D.new(); var c := CollisionShape2D.new(); c.shape = RectangleShape2D.new(); c.shape.size = Vector2(2, 1); b.add_child(c)
	b.collision_layer = 0; b.collision_mask = 1 << 31; b.top_level = true; b.position = r.boca + Vector2(cam_x - heroi.d * 8 * s, 0); b.visible = false; b.gravity_scale = 0; b.mass = .1
	b.physics_material_override = PhysicsMaterial.new(); b.physics_material_override.bounce = 0.0
	b.linear_velocity = Vector2(-heroi.d * randf_range(20, 45), -randf_range(70, 110)) * s; b.angular_velocity = randf_range(-20, 20); b.set_meta("chao", persp.chao_y(heroi.f) + 1.0); b.set_meta("s", s); b.set_meta("t", 6.0); $Gente.add_child(b); capsulas.append(b)

# ---------- chegada dos zumbis: saem da neblina, de trás da cabana ou pelos lados
func nasce() -> Zumbi:
	var t := randf(); var n := mortos + zumbis.size(); var meia := larg / 2; var z := Zumbi.new(); z.mundo = self; z.a = randf_range(0, 30); z.vel = randf_range(24, 34) + minf(10, mortos * .4); z.geme = randf_range(.5, 4); z.rasteja = n > 1 and t < .28
	if z.rasteja or n > 2 and t < .5: z.f = randf_range(8 if z.rasteja else 20, 110); z.x = cam + meia + [-1, 1].pick_random() * (meia + 46) / persp.arrasta(persp.escala(z.f))
	else: z.f = randf_range(300, 350); z.x = cam + meia + randf_range(-.85, .85) * meia / persp.arrasta(persp.escala(z.f)); z.solto = randf_range(10, 150); z.rumo = [-1, 1].pick_random() * randf_range(30, 160)
	if z.x < -60 or z.x > info.mundo + 60: z.x = info.mundo - z.x
	if z.rasteja: z.vel = randf_range(15, 21); z.vida = 3; z.q = 59
	if no_pe(z): z.f = 120
	$Gente.add_child(z); zumbis.append(z); return z

func _physics_process(dt: float) -> void:
	tempo += dt; var H := heroi; H.passo(dt, direcao)
	for z in zumbis.duplicate(): z.passo(dt)
	if comecou and not H.morto:
		onda -= dt
		if onda < 0 and zumbis.size() < mini(6, 2 + mortos / 3): nasce(); onda = maxf(1.5, 4 - mortos * .12)
	for p in pocas: if p.c.bateu: p.t += dt
	for i in range(gotas.size() - 1, -1, -1):
		var g: Dictionary = gotas[i]; g.v.y += g.g * dt; g.p += g.v * dt; g.t -= dt
		if g.p.y > g.chao: g.p.y = g.chao; g.v = Vector2.ZERO
		if g.t < 0: gotas.remove_at(i)
	for b in capsulas.duplicate():
		var s: float = b.get_meta("s"); var y: float = b.get_meta("chao"); b.set_meta("t", b.get_meta("t") - dt)
		if b.position.y >= y and b.linear_velocity.y > 0:
			if b.linear_velocity.y > 40 * s: toca("capsula", b.position - Vector2(cam_x, 0), -14)
			b.position.y = y; b.linear_velocity *= Vector2(.6, -fisica.quique_capsula); b.angular_velocity *= .6
			if absf(b.linear_velocity.y) < 12 * s: b.freeze = true
		elif not b.freeze: b.apply_central_force(Vector2(0, fisica.gravidade * s * b.mass))
		if b.get_meta("t") < 0: capsulas.erase(b); b.queue_free()
	clarao -= dt; treme = maxf(0, treme - dt * 22)
	if linha: linha.t -= dt; if linha.t < 0: linha = {}
	var olha := (H.alvo.x - larg / 2) * .42 if H.mira > 0 else H.d * larg * .08 if H.vista == "lado" else 0.0
	cam = lerpf(cam, clampf(H.x + olha - larg / 2, 0, info.mundo - larg), .05); cam_x = cam

func _process(_dt: float) -> void:
	var c := roundf(clampf(cam + (sin(tempo * 90) * treme if treme > .5 else 0.0), 0, info.mundo - larg))
	for k in $Camadas.get_children(): k.position.x = -roundf(c * k.arrasta)
	for o in zumbis + corpos + [heroi]: o.arruma(cam_x)
	var foco := pe(heroi); $Escuro.size = Vector2(larg, alt); $Escuro.position.y = -sobra; var E: ShaderMaterial = $Escuro.material
	E.set_shader_parameter("tela", Vector2(larg, alt)); E.set_shader_parameter("foco", Vector2(lerpf(larg / 2, foco.x, .6), foco.y + sobra - 55)); E.set_shader_parameter("raio", clima.alcance_da_vista); E.set_shader_parameter("forca", clima.escuridao * (1.0 - clima.clarao_do_tiro if clarao > 0 else 1.0))
	for q in [[$NevoaLonge, .55], [$NevoaPerto, .9]]: q[0].size.x = larg; q[0].material.set_shader_parameter("forca", clima.nevoa); q[0].material.set_shader_parameter("anda", Vector2(cam * q[1] + tempo * clima.vento * q[1], tempo * .15)); q[0].visible = clima.nevoa > 0
	for k in [$Folhas, $Pocas, $Efeitos]: k.queue_redraw()

# ---------- desenho
func quadro(o: CanvasItem, nome: String, n: int, i: int, p: Vector2, pe_em: Vector2, lado: int) -> void:
	var F: Dictionary = info[nome]; var e: float = info.escalas[n]; var w := roundi(F.w * e); var h := roundi(F.h * e); var col := int(F.col)
	o.draw_set_transform(p, 0, Vector2(lado, 1)); o.draw_texture_rect_region(arte[nome + str(n)], Rect2(-roundi(pe_em.x * e), -roundi(pe_em.y * e), w, h), Rect2(i % col * w, i / col * h, w, h)); o.draw_set_transform(Vector2.ZERO)
func sombra(o: CanvasItem, dx: float, s: float, l: float) -> void:
	for k in [[1.0, 0], [.8, 1], [.5, 2]]: o.draw_rect(Rect2(roundf(dx - l * k[0] * s / 2), k[1], roundf(l * k[0] * s), 1), Color("8c6b4a"))
func respinga(p: Vector2, n: int, cores: Array, lado: float, forca: float, f: float) -> void:
	for i in n: gotas.append({p = p + Vector2(cam_x, 0), v = Vector2(lado * randf_range(.2, 1) * forca + randf_range(-18, 18), randf_range(-forca, forca * .2)), t = randf_range(.25, .7), c = Color(cores[i % cores.size()]), g = fisica.gravidade * .4, chao = persp.chao_y(f) + 1})
func poeira(p: Vector2, f: float, n: int) -> void: respinga(p, n, ["e5d0a9", "d3b48a"] if persp.chao_y(f) > 268 else ["8ea193", "70857d"], 0, 16, f)

func desenha_folhas() -> void:
	for p in folhas: $Folhas.draw_rect(Rect2(roundf(fposmod(p[0] + tempo * p[2] - cam * .5, 780) - 10), roundf(p[1] + sin(tempo * .7 + p[3]) * 7), 1 + p[3] % 2, 1), Color("d3dcc0"))
func desenha_pocas() -> void:
	for p in pocas:
		var c: Corpo = p.c; var y := roundf(c.y0) + 1; var w := roundf((8 + 34 * minf(1, p.t / 5)) * c.s)
		if p.t <= 0 or y < 272: continue
		var x := roundf(c.posicao(6).x - w / 2); $Pocas.draw_rect(Rect2(x, y, w, 2), Color("7b3c3c")); $Pocas.draw_rect(Rect2(x + 5, y - 1, maxf(1, w - 13), 4), Color("7b3c3c")); $Pocas.draw_rect(Rect2(x + 4, y, maxf(2, w - 16), 1), Color("934a4c"))
func desenha_efeitos() -> void:
	var E := $Efeitos; var H := heroi; var r := {}
	for b in capsulas: E.draw_set_transform((b.position - Vector2(cam_x, 0)).round(), snappedf(b.rotation, PI / 4)); E.draw_rect(Rect2(-1, -1, 2, 1), Color("a47254"))
	E.draw_set_transform(Vector2.ZERO)
	if H.sobe >= .9 and H.rec <= 0 and not H.morto:
		r = raio()
		for i in range(2, int(r.boca.distance_to(r.fim))):       # fio de luz que cintila na neblina
			var b := sin(i * .21 - tempo * 5) + sin(i * .073 + tempo * 2.1); E.draw_rect(Rect2((r.boca + r.u * i).round(), Vector2.ONE), Color(LASER, .95 if b > .9 else .62 if b > -.5 else .38))
		var p: Vector2 = r.fim.round(); E.draw_rect(Rect2(p - Vector2(1, 0), Vector2(3, 1)), LASER); E.draw_rect(Rect2(p - Vector2(0, 1), Vector2(1, 3)), LASER); E.draw_rect(Rect2(p, Vector2.ONE), Color("fcccc5"))
	if linha:
		for i in range(6, int(linha.boca.distance_to(linha.fim))): if i % 9 < 6: E.draw_rect(Rect2((linha.boca + linha.u * i).round(), Vector2.ONE), Color("e5d0a9"))
		if clarao > 0:
			var s := persp.escala(H.f); var T := [2, 4, 5, 5, 4, 5, 3, 3, 2, 2, 1, 1, 1]
			for i in 13: var e := maxf(1, roundf(T[i] * s)); E.draw_rect(Rect2((linha.boca + linha.u * i * s - Vector2(e, e) / 2).round(), Vector2(e, e)), Color("fcccc5" if i < 5 else "e5d0a9" if i < 9 else "d3b48a"))
	for g in gotas: E.draw_rect(Rect2((g.p - Vector2(cam_x, 0)).round(), Vector2(2, 1) if g.g > 0 else Vector2(3, 2)), g.c)
	if grade: desenha_grade(E)
	if H.dor > .6: E.draw_rect(Rect2(0, -sobra, larg, alt), Color("7b3c3c", .35))
	if not H.morto and (not toque or r): reticulo(E, r)
func reticulo(E: CanvasItem, r: Dictionary) -> void:            # fecha quando o laser está em cima de alguém
	var p := heroi.alvo.round(); var a := (2 if r and r.z else 4) + roundi(heroi.coice * 4)
	for k in [[Color("17141f"), 1], [Color("fcccc5"), 0]]:
		for q in [-a - 4, a + 1]: E.draw_rect(Rect2(p.x + q - k[1], p.y - k[1], 4 + 2 * k[1], 1 + 2 * k[1]), k[0]); E.draw_rect(Rect2(p.x - k[1], p.y + q - k[1], 1 + 2 * k[1], 4 + 2 * k[1]), k[0])
func desenha_grade(E: CanvasItem) -> void:
	E.draw_rect(Rect2(0, persp.horizonte, larg, 1), Color("fcccc5", .8))
	for f in range(0, 361, 30):
		var y := roundf(persp.chao_y(f)); var s := persp.escala(f); E.draw_rect(Rect2(0, y, larg, 1), Color("fcccc5", .55)); E.draw_rect(Rect2(6 + f / 30.0 * 9, y - 88 * s, 3, 88 * s), Color(LASER, .8))        # barra = altura de um homem ali
	for X in range(0, int(info.mundo) + 1, 80):
		var ant := Vector2.INF
		for f in range(-14, 361, 22): var p := pe({x = X, f = f}); if ant != Vector2.INF: E.draw_line(ant, p, Color("fcccc5", .35)); ant = p

# ---------- som, com lado e distância
var vaga_som := 0
func toca(nome: String, onde: Vector2, db := 0.0) -> void:
	if mudo: return
	var p: AudioStreamPlayer2D = $Sons.get_child(vaga_som % $Sons.get_child_count()); vaga_som += 1; p.stream = sons[nome]; p.global_position = Vector2(clampf(onde.x, -200, larg + 200), alt / 2); p.volume_db = db - 4; p.play()
