extends Control
## Tela, controles e painel de ajustes (F1).

@onready var mundo: Mundo = $Tela/Janela/Mundo
var ponto := 2; var ui := 1.0; var alav := -1; var alav_v := Vector2.ZERO; var dedo := -1; var recado := 0.0; var fim := -1; var fonte: Font = Mundo.letra(); var botao := ""; var falsos := 0; var aberto := false; var pisca := 0.0
var carta: Texture2D = load("res://arte/carta.png"); var cartinha: Texture2D = load("res://arte/cartinha.png")

func _ready() -> void:
	mundo.toque = DisplayServer.is_touchscreen_available() and OS.has_feature("mobile") or OS.has_feature("web_android") or OS.has_feature("web_ios")
	mundo.morreu.connect(func(n): fim = n)
	get_viewport().size_changed.connect(tamanho); tamanho(); $Painel.draw.connect(desenha); $Ajustes.monta(mundo)

func tamanho() -> void:
	var w := size.x; var h := size.y; ponto = clampi(roundi(h / 345), 1, maxi(1, floori(w / 600)))      # ponto inteiro, com a tela toda do cenário cabendo
	while w / ponto > 900 and w / (ponto + 1) >= 560: ponto += 1
	$Tela.stretch_shrink = ponto; ui = maxf(1, minf(w, h) / 400.0 if mundo.toque else h / 720.0); mundo.tamanho(ceilf(w / ponto), ceilf(h / ponto))

func area(nome: String) -> Rect2:
	var u := 54 * ui; var m := 14 * ui
	match nome:
		"alavanca": return Rect2(m, size.y - m - u * 2.1, u * 2.1, u * 2.1)
		"atira": return Rect2(size.x - m - u * 1.8, size.y - m - u, u * 1.8, u)
		"recarrega": return Rect2(size.x - m * 1.7 - u * 2.9, size.y - m * 1.7 - u * 2, u * 1.1, u)
		"soca": return Rect2(size.x - m - u * 1.8, size.y - m * 1.7 - u * 2, u * 1.8, u)
		"mirar": return Rect2(size.x - m * 1.7 - u * 3.6, size.y - m - u, u * 1.8, u)
		"mapa": return Rect2(size.x - 176 * ui, 4 * ui, 40 * ui, 40 * ui)
		"mapinha": return Rect2(Vector2(8, 32) * ponto, Vector2(cartinha.get_size()) * ponto)
		"cheia": return Rect2(size.x - 44 * ui, 4 * ui, 40 * ui, 40 * ui)
		"abre_cheia": return Rect2(size / 2 + Vector2(-130, 34) * gi(), Vector2(260, 54) * gi())
		"abre_assim": return Rect2(size / 2 + Vector2(-130, 98) * gi(), Vector2(260, 44) * gi())
		"som": return Rect2(size.x - 88 * ui, 4 * ui, 40 * ui, 40 * ui)
		"ajustes": return Rect2(size.x - 132 * ui, 4 * ui, 40 * ui, 40 * ui)
	return Rect2()

func gi() -> float: return maxf(.8, minf(size.x / 440, size.y / 330))                       # tamanho da tela de início
func na_tela(p: Vector2) -> Vector2: return p / ponto - Vector2(0, mundo.sobra)
func inicio() -> void: mundo.comecou = true
func tela_cheia() -> void:                                       # no navegador quem pede é a página, porque ele só aceita na hora do toque
	if OS.has_feature("web"):
		var J = JavaScriptBridge.get_interface("window")
		if J and not J.telaCheia(): recado = 5.0
	else: DisplayServer.window_set_mode(DisplayServer.WINDOW_MODE_WINDOWED if DisplayServer.window_get_mode() == DisplayServer.WINDOW_MODE_FULLSCREEN else DisplayServer.WINDOW_MODE_FULLSCREEN)

func _input(e: InputEvent) -> void:
	if e is InputEventKey and e.pressed and not e.echo and e.keycode == KEY_F1: abre_ajustes(); return
	if $Ajustes.visible and ("position" in e) and $Ajustes.get_global_rect().has_point(e.position): return
	if e is InputEventKey and e.pressed and not e.echo:
		if e.keycode == KEY_F: tela_cheia(); return
		if not mundo.comecou: inicio(); return
		if fim < 0 and (e.physical_keycode in [KEY_TAB, KEY_N] or aberto): abre_mapa(); return
		if fim >= 0 and e.keycode in [KEY_ENTER, KEY_SPACE, KEY_KP_ENTER]: recomeca(); return
		match e.physical_keycode:
			KEY_SPACE: mundo.heroi.atira()
			KEY_R: mundo.heroi.recarrega()
			KEY_E: mundo.heroi.soca()
			KEY_Q: mundo.heroi.troca_mira()
			KEY_M: mundo.mudo = not mundo.mudo
	elif e is InputEventMouseMotion:
		if not mundo.toque: mundo.heroi.alvo = na_tela(e.position)
	elif e is InputEventMouseButton and e.pressed and e.button_index == MOUSE_BUTTON_RIGHT:
		if mundo.comecou and fim < 0 and not aberto: mundo.heroi.troca_mira()
	elif e is InputEventMouseButton and e.pressed and e.button_index == MOUSE_BUTTON_LEFT and not (mundo.toque and e.device == -1): mundo.toque = false; clique(e.position, -1)
	elif e is InputEventScreenTouch:
		if e.pressed:
			if not mundo.toque: mundo.toque = true; tamanho()
			clique(e.position, e.index)
		else:
			if e.index == alav: alav = -1; alav_v = Vector2.ZERO; fundo_alav = false
			if e.index == dedo: dedo = -1
	elif e is InputEventScreenDrag:
		if e.index == alav: puxa(e.position)
		elif e.index == dedo: mundo.heroi.alvo += e.relative / ponto * 1.25

func clique(p: Vector2, i: int) -> void:
	if area("cheia").has_point(p): tela_cheia(); return
	if area("som").has_point(p): mundo.mudo = not mundo.mudo; return
	if area("ajustes").has_point(p): abre_ajustes(); return
	if not mundo.comecou:
		if area("abre_cheia").has_point(p): tela_cheia(); inicio()
		elif area("abre_assim").has_point(p): inicio()
		return
	if fim >= 0: recomeca(); return
	if aberto or area("mapa").has_point(p) or i >= 0 and area("mapinha").has_point(p): abre_mapa(); return
	if i < 0: mundo.heroi.alvo = na_tela(p); mundo.heroi.atira(); return
	if area("alavanca").has_point(p): alav = i; puxa(p)
	elif area("soca").has_point(p): mundo.heroi.soca()
	elif area("mirar").has_point(p): mundo.heroi.troca_mira()
	elif mundo.heroi.mirar and area("atira").has_point(p): mundo.heroi.atira()
	elif area("recarrega").has_point(p): mundo.heroi.recarrega()
	elif mundo.heroi.mirar: dedo = i

var fundo_alav := false                                          # alavanca puxada até o fim: corre
func puxa(p: Vector2) -> void: var q := area("alavanca"); var v := (p - q.get_center()) / (q.size.x * .34); alav_v = v.limit_length(1); fundo_alav = v.length() > (1.05 if fundo_alav else 1.3)
func abre_mapa() -> void: aberto = not aberto; mundo.parado = aberto; pisca = 0; alav = -1; alav_v = Vector2.ZERO; fundo_alav = false; dedo = -1
func recomeca() -> void: fim = -1; mundo.nova()
func abre_ajustes() -> void: $Ajustes.visible = not $Ajustes.visible; mundo.grade = false; $Ajustes.atualiza()

func _process(dt: float) -> void:
	var T := func(a, b) -> float: return 1.0 if Input.is_physical_key_pressed(a) or Input.is_physical_key_pressed(b) else 0.0
	var quieto: bool = mundo.mudo or not mundo.comecou; var V: AudioStreamPlayer = mundo.get_node("Vento")
	if V.stream_paused != quieto: V.stream_paused = quieto       # so quando muda: no navegador cada ordem dessas cria uma copia do som na memoria
	mundo.direcao = alav_v if alav >= 0 else Vector2(T.call(KEY_D, KEY_RIGHT) - T.call(KEY_A, KEY_LEFT), T.call(KEY_S, KEY_DOWN) - T.call(KEY_W, KEY_UP))
	mundo.correr = fundo_alav or Input.is_physical_key_pressed(KEY_SHIFT)
	recado -= dt; pisca += dt; var seta_m := Input.MOUSE_MODE_HIDDEN if mundo.comecou and mundo.heroi.mirar and fim < 0 and not aberto and not $Ajustes.visible else Input.MOUSE_MODE_VISIBLE      # sem mira, o mouse volta a ser seta
	if Input.mouse_mode != seta_m: Input.mouse_mode = seta_m
	$Painel.queue_redraw()

func tamanho_letra(tam: float) -> int: return 16 * maxi(1, roundi(tam * ui / 16.0))        # so multiplo de 16: cada ponto da letra fica inteiro
func texto(t: String, centro: Vector2, tam: float, cor: String) -> void: var s := tamanho_letra(tam); var w := fonte.get_string_size(t, 0, -1, s).x; $Painel.draw_string(fonte, (centro + Vector2(-w / 2, s * .32)).round(), t, 0, -1, s, Color(cor))
func caixa(r: Rect2, cor: String) -> void: $Painel.draw_rect(r, Color("17141f")); $Painel.draw_rect(r.grow(-3 * ui), Color(cor))
func desenha() -> void:
	if not mundo.comecou and fim < 0: desenha_inicio(); desenha_icones(); return
	desenha_mapinha(); desenha_icones(); var P := $Painel; var H := mundo.heroi; var k := float(ponto); var z := 2.2 * ui; var c := Vector2.ZERO
	for i in 4:
		P.draw_rect(Rect2((8 + i * 11) * k, 8 * k, 10 * k, 7 * k), Color("17141f")); P.draw_rect(Rect2((9 + i * 11) * k, 9 * k, 8 * k, 5 * k), Color("934a4c" if i < H.vida else "333a3c"))
		if i < H.vida: P.draw_rect(Rect2((9 + i * 11) * k, 9 * k, 8 * k, k), Color("d4a3a9"))
	var cheio := int((1 - H.rec / Heroi.RECARGA) * 12) if H.rec > 0 else H.tiros
	for i in 12: P.draw_rect(Rect2((8 + i * 4) * k, 18 * k, 4 * k, 9 * k), Color("17141f")); P.draw_rect(Rect2((9 + i * 4) * k, 19 * k, 2 * k, 7 * k), Color("d3b48a" if i < cheio else "333a3c"))
	P.draw_string_outline(fonte, Vector2(60, 27) * k, "%d/12" % cheio, 0, -1, 16 * ponto, 2 * ponto, Color("17141f")); P.draw_string(fonte, Vector2(60, 27) * k, "%d/12" % cheio, 0, -1, 16 * ponto, Color("e5d0a9"))
	if mundo.toque and fim < 0:
		var q := area("alavanca"); P.draw_rect(q, Color("333a3c", .6)); P.draw_rect(q, Color("17141f"), false, 3 * ui); var m := Vector2(36, 36) * ui; caixa(Rect2(q.get_center() - m / 2 + alav_v * q.size.x * (.42 if fundo_alav else .3), m), "934a4c" if fundo_alav else "847c73")
		caixa(area("soca"), "333a3c"); texto("Socar", area("soca").get_center(), 17, "d3dcc0"); caixa(area("mirar"), "934a4c" if H.mirar else "333a3c"); texto("Soltar" if H.mirar else "Mirar", area("mirar").get_center(), 17, "d3dcc0"); caixa(area("recarrega"), "333a3c"); c = area("recarrega").get_center()
		for i in 3: P.draw_rect(Rect2(c + Vector2(-5.5 + i * 4, -5) * z, Vector2(3, 10) * z), Color("d3dcc0"))
		if H.mirar: caixa(area("atira"), "4a1a1c"); texto("Atirar", area("atira").get_center(), 17, "d3dcc0")
	desenha_recado()
	if aberto: desenha_mapa()
	if fim >= 0:
		P.draw_rect(Rect2(Vector2.ZERO, size), Color("17141f", .8)); texto("Você morreu", size / 2 - Vector2(0, 46 * ui), 34, "d3dcc0"); texto("%d zumbi%s" % [fim, " derrubado" if fim == 1 else "s derrubados"], size / 2, 17, "d3dcc0")
		var b := Rect2(size / 2 + Vector2(-95, 30) * ui, Vector2(190, 52) * ui); caixa(b, "333a3c"); texto("Jogar de novo", b.get_center(), 17, "d3dcc0")

## Seta que aponta para onde ele vai, no ponto p do mapa, com cada ponto do tamanho z.
func seta(p: Vector2, z: float) -> void:
	var H := mundo.heroi; var r := Vector2(H.vel.x, H.vel.y); if r.length() < 6: r = Vector2(H.d, 0) if H.vista == "lado" or H.mira > 0 and H.mirando == "lado" else Vector2(0, 1 if H.vista == "frente" else -1)
	var l := posmod(roundi(r.angle() / (PI / 4)), 8); var D: Array = ["KK.....|KRKK...|KRRRKK.|KRRRRRK|KRRRKK.|KRKK...|KK.....", "KKKKKKK|.KRRRRK|..KRRRK|...KRRK|....KRK|.....KK|......K"][l % 2].split("|"); var w: int = D[0].length(); var h: int = D.size(); var a := l / 2 * PI / 2 if l % 2 == 0 else (l + 1) / 2 * PI / 2
	for y in h: for x in w:
		if D[y][x] == ".": continue
		var v := (Vector2(x, y) - Vector2(w - 1, h - 1) / 2).rotated(a); $Painel.draw_rect(Rect2((p / z + v).round() * z, Vector2(z, z)), Color("17141f" if D[y][x] == "K" else "e0474c"))
func desenha_mapinha() -> void:                                  # some quando a mira passa por ali
	var r := area("mapinha"); var H := mundo.heroi; var m: Vector2 = (H.alvo + Vector2(0, mundo.sobra)) * ponto
	if fim >= 0 or aberto or H.mira > 0 and r.grow(10 * ponto).has_point(m): return
	var P := $Painel; P.draw_rect(r.grow(ponto), Color("17141f")); P.draw_texture_rect(cartinha, r, false); var e: float = r.size.x / mundo.mapa.larg
	var c: Array = mundo.mapa.cameras[mundo.atual]; var q: Vector2 = r.position + Vector2(c[1], mundo.mapa.fundo - c[2]) * e; var meia := (Vector2(9, 3) * ponto)      # a tela em que ele está
	var tela := Rect2((q / ponto).round() * ponto - Vector2(meia.x, meia.y * 2), Vector2(meia.x * 2, meia.y * 2 + ponto)).intersection(r); P.draw_rect(Rect2(tela.position, tela.size), Color("d3dcc0", .28))
	var p: Vector2 = r.position + Vector2(H.x, mundo.mapa.fundo - H.f) * e; p = (p / ponto).round() * ponto; P.draw_rect(Rect2(p - Vector2(2, 2) * ponto, Vector2(5, 5) * ponto), Color("17141f")); P.draw_rect(Rect2(p - Vector2(1, 1) * ponto, Vector2(3, 3) * ponto), Color("e0474c" if fmod(mundo.tempo, 1.0) < .7 else "fcccc5"))
	var dir := (H.vel if H.vel.length() > 6 else Vector2(H.d, 0) if H.vista == "lado" else Vector2(0, 1 if H.vista == "frente" else -1)).normalized(); P.draw_rect(Rect2(p + (dir * 3).round() * ponto, Vector2(ponto, ponto)), Color("fcccc5"))
func desenha_mapa() -> void:                                     # papel aberto na mão: o jogo espera
	var P := $Painel; var t := carta.get_size(); P.draw_rect(Rect2(Vector2.ZERO, size), Color("17141f", .82)); var e := minf(size.x / t.x, size.y / t.y); var z := floorf(e) if e >= 1 else e; var o := ((size - t * z) / 2).round()
	P.draw_texture_rect(carta, Rect2(o, t * z), false); var no := func(x: float, f: float) -> Vector2: return o + (Vector2(14, 14) + Vector2(x, mundo.mapa.fundo - f) / 8) * z
	var s := 16 * maxi(1, floori(z))
	for n in mundo.mapa.nomes:
		var w := fonte.get_string_size(n[0], 0, -1, s).x; var p: Vector2 = no.call(n[1], n[2]) + Vector2(-w / 2, n[3] * z); p.x = clampf(p.x, o.x + 8 * z, o.x + t.x * z - w - 8 * z); p = p.round()
		P.draw_string_outline(fonte, p, n[0], 0, -1, s, 4 * s / 16, Color("e5d0a9")); P.draw_string(fonte, p, n[0], 0, -1, s, Color("4a1a1c"))
	var eu: Vector2 = no.call(mundo.heroi.x, mundo.heroi.f); var w := fonte.get_string_size("Você", 0, -1, s).x; var p := (eu + Vector2(-w / 2, 25 * z)).round()
	P.draw_string_outline(fonte, p, "Você", 0, -1, s, 4 * s / 16, Color("17141f")); P.draw_string(fonte, p, "Você", 0, -1, s, Color("fcccc5"))
	if fmod(pisca, .9) < .65: seta(eu, z * 2)

func desenha_icones() -> void:
	var P := $Painel
	if aberto: return
	for nome in ["som", "ajustes", "cheia"] + (["mapa"] if mundo.comecou else []): P.draw_rect(area(nome).grow(-3 * ui), Color("a3b3a0", .75))
	var u := area("som"); var c := u.get_center(); var z := 2.2 * ui
	P.draw_colored_polygon(PackedVector2Array([c + Vector2(-5, -2) * z, c + Vector2(-2, -2) * z, c + Vector2(1, -5) * z, c + Vector2(1, 5) * z, c + Vector2(-2, 2) * z, c + Vector2(-5, 2) * z]), Color("17141f"))
	if not mundo.mudo: P.draw_rect(Rect2(c + Vector2(2.5, -1.5) * z, Vector2(1, 3) * z), Color("17141f")); P.draw_rect(Rect2(c + Vector2(4.5, -3.5) * z, Vector2(1, 7) * z), Color("17141f"))
	if mundo.comecou:                                            # papel dobrado em três
		c = area("mapa").get_center()
		for i in 3: P.draw_rect(Rect2(c + Vector2(-5.5 + i * 4, -4 + (i % 2) * 1.5) * z, Vector2(3, 7) * z), Color("17141f"))
	c = area("ajustes").get_center()
	for i in 3: P.draw_rect(Rect2(c + Vector2(-5, -4 + i * 4) * z, Vector2(10, 1) * z), Color("17141f")); P.draw_rect(Rect2(c + Vector2([-3, 2, -1][i], -5 + i * 4) * z, Vector2(2, 3) * z), Color("17141f"))
	c = area("cheia").get_center()
	for a in [Vector2(-1, -1), Vector2(1, -1), Vector2(-1, 1), Vector2(1, 1)]:                     # quatro cantos
		var o: Vector2 = c + a * 4.5 * z; P.draw_rect(Rect2(o - Vector2(.5 + maxf(0, a.x) * 2, .5) * z, Vector2(3, 1) * z), Color("17141f")); P.draw_rect(Rect2(o - Vector2(.5, .5 + maxf(0, a.y) * 2) * z, Vector2(1, 3) * z), Color("17141f"))

func desenha_recado() -> void: if recado > 0: texto("Este aparelho não deixa abrir em tela cheia.", Vector2(size.x / 2, 60 * ui), 16, "d3dcc0" if not mundo.comecou else "17141f")
func escreve(t: String, y: float, tam: int, cor: String) -> void:
	var s := 16 * maxi(1, floori(tam * gi() / 16.0)); var w := fonte.get_string_size(t, 0, -1, s).x; $Painel.draw_string(fonte, (size / 2 + Vector2(-w / 2, y * gi() + s * .32)).round(), t, 0, -1, s, Color(cor))
func desenha_inicio() -> void:                                   # as instruções ficam aqui; durante o jogo nada cobre a mira
	var P := $Painel; P.draw_rect(Rect2(Vector2.ZERO, size), Color("17141f", .8)); escreve("A Cabana na Mata", -118, 32, "d3dcc0")
	var L := ["Alavanca: andar    Até o fim: correr", "Mirar: anda devagar    Soltar: corre", "Arrastar o dedo: mover a mira", "Toque no mapinha: abrir o mapa"] if mundo.toque else ["WASD: andar    Shift: correr", "Botão direito: mirar e soltar a mira", "Clique: atirar    E: socar    R: recarregar", "Tab: mapa    M: som    F: tela cheia"]
	if mundo.toque and size.y > size.x: L[3] = "Vire o celular de lado"
	for i in 4: escreve(L[i], -76 + i * 25, 16, "d3b48a" if i == 1 else "d3dcc0")
	for b in [["abre_cheia", "4a1a1c", "Jogar em tela cheia", 61], ["abre_assim", "333a3c", "Jogar sem tela cheia", 120]]: P.draw_rect(area(b[0]), Color("17141f")); P.draw_rect(area(b[0]).grow(-3 * gi()), Color(b[1])); escreve(b[2], b[3], 16, "d3dcc0")
	desenha_recado()
