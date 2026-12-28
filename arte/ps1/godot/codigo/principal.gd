extends Control
## Tela, controles e painel da cena PS1.
@onready var mundo: Mundo = $Tela/Janela/Mundo
var ponto := 3; var ui := 1.0; var alav := -1; var alav_v := Vector2.ZERO; var fundo_alav := false; var dedo := -1; var fim := -1; var recado := 0.0; var fonte: FontFile = load("res://arte/mortos.ttf")
func _ready() -> void:
	fonte.antialiasing = TextServer.FONT_ANTIALIASING_NONE; fonte.hinting = TextServer.HINTING_NONE; fonte.subpixel_positioning = TextServer.SUBPIXEL_POSITIONING_DISABLED
	mundo.toque = DisplayServer.is_touchscreen_available() and OS.has_feature("mobile") or OS.has_feature("web_android") or OS.has_feature("web_ios"); mundo.morreu.connect(func(n): fim = n); get_viewport().size_changed.connect(tamanho); tamanho(); $Painel.draw.connect(desenha)
func tamanho() -> void: ponto = maxi(1, roundi(minf(size.y, size.x * .75) / 240)); $Tela.stretch_shrink = ponto; ui = maxf(1, minf(size.x, size.y) / 400.0 if mundo.toque else size.y / 720.0); mundo.tamanho((size / ponto).ceil())
func gi() -> float: return maxf(.8, minf(size.x / 440, size.y / 330))
func area(n: String) -> Rect2:
	var u := 54 * ui; var m := 14 * ui
	match n:
		"alavanca": return Rect2(m, size.y - m - u * 2.1, u * 2.1, u * 2.1)
		"atira": return Rect2(size.x - m - u * 1.8, size.y - m - u, u * 1.8, u)
		"soca": return Rect2(size.x - m - u * 1.8, size.y - m * 1.7 - u * 2, u * 1.8, u)
		"mirar": return Rect2(size.x - m * 1.7 - u * 3.6, size.y - m - u, u * 1.8, u)
		"recarrega": return Rect2(size.x - m * 1.7 - u * 2.9, size.y - m * 1.7 - u * 2, u * 1.1, u)
		"cheia": return Rect2(size.x - 44 * ui, 4 * ui, 40 * ui, 40 * ui)
		"som": return Rect2(size.x - 88 * ui, 4 * ui, 40 * ui, 40 * ui)
		"homem": return Rect2(size.x - 132 * ui, 4 * ui, 40 * ui, 40 * ui)
		"abre_cheia": return Rect2(size / 2 + Vector2(-130, 34) * gi(), Vector2(260, 54) * gi())
		"abre_assim": return Rect2(size / 2 + Vector2(-130, 98) * gi(), Vector2(260, 44) * gi())
	return Rect2()
func inicio() -> void: mundo.comecou = true
func tela_cheia() -> void:
	if OS.has_feature("web"): var J = JavaScriptBridge.get_interface("window"); if J and not J.telaCheia(): recado = 5.0
	else: DisplayServer.window_set_mode(DisplayServer.WINDOW_MODE_WINDOWED if DisplayServer.window_get_mode() == DisplayServer.WINDOW_MODE_FULLSCREEN else DisplayServer.WINDOW_MODE_FULLSCREEN)
func _input(e: InputEvent) -> void:
	if e is InputEventKey and e.pressed and not e.echo:
		if e.keycode == KEY_F: tela_cheia(); return
		if not mundo.comecou: inicio(); return
		if fim >= 0: fim = -1; mundo.nova(); return
		match e.physical_keycode:
			KEY_SPACE: mundo.atira()
			KEY_R: mundo.recarrega()
			KEY_E: mundo.soca()
			KEY_Q: mundo.troca_mira()
			KEY_T: mundo.troca_homem()
			KEY_M: mundo.mudo = not mundo.mudo
	elif e is InputEventMouseMotion:
		if not mundo.toque: mundo.alvo = e.position / ponto
	elif e is InputEventMouseButton and e.pressed and not (mundo.toque and e.device == -1):
		if e.button_index == MOUSE_BUTTON_RIGHT and mundo.comecou and fim < 0: mundo.troca_mira()
		elif e.button_index == MOUSE_BUTTON_LEFT: mundo.toque = false; clique(e.position, -1)
	elif e is InputEventScreenTouch:
		if e.pressed:
			if not mundo.toque: mundo.toque = true; tamanho()
			clique(e.position, e.index)
		else:
			if e.index == alav: alav = -1; alav_v = Vector2.ZERO; fundo_alav = false
			if e.index == dedo: dedo = -1
	elif e is InputEventScreenDrag:
		if e.index == alav: puxa(e.position)
		elif e.index == dedo: mundo.alvo = (mundo.alvo + e.relative / ponto * 1.25).clamp(Vector2.ONE * 3, size / ponto - Vector2.ONE * 3)
func clique(p: Vector2, i: int) -> void:
	if area("cheia").has_point(p): tela_cheia(); return
	if Mundo.tem_outro() and area("homem").has_point(p): mundo.troca_homem(); return
	if area("som").has_point(p): mundo.mudo = not mundo.mudo; return
	if not mundo.comecou:
		if area("abre_cheia").has_point(p): tela_cheia(); inicio()
		elif area("abre_assim").has_point(p): inicio()
		return
	if fim >= 0: fim = -1; mundo.nova(); return
	if i < 0: mundo.alvo = p / ponto; mundo.atira(); return
	if area("alavanca").has_point(p): alav = i; puxa(p)
	elif area("soca").has_point(p): mundo.soca()
	elif area("mirar").has_point(p): mundo.troca_mira()
	elif mundo.h.mirar and area("atira").has_point(p): mundo.atira()
	elif area("recarrega").has_point(p): mundo.recarrega()
	elif mundo.h.mirar: dedo = i
func puxa(p: Vector2) -> void: var q := area("alavanca"); var v := (p - q.get_center()) / (q.size.x * .34); alav_v = v.limit_length(1); fundo_alav = v.length() > (1.05 if fundo_alav else 1.3)
var teste := false
func _process(dt: float) -> void:
	var T := func(a, b) -> float: return 1.0 if Input.is_physical_key_pressed(a) or Input.is_physical_key_pressed(b) else 0.0
	var quieto: bool = mundo.mudo or not mundo.comecou; var V: AudioStreamPlayer = mundo.get_node("Vento"); if V.stream_paused != quieto: V.stream_paused = quieto
	if not teste: mundo.direcao = (alav_v if alav >= 0 else Vector2(T.call(KEY_D, KEY_RIGHT) - T.call(KEY_A, KEY_LEFT), T.call(KEY_S, KEY_DOWN) - T.call(KEY_W, KEY_UP))) if mundo.comecou else Vector2.ZERO; mundo.correr = fundo_alav or Input.is_physical_key_pressed(KEY_SHIFT)
	var seta := Input.MOUSE_MODE_HIDDEN if mundo.comecou and mundo.h.mirar and fim < 0 else Input.MOUSE_MODE_VISIBLE
	if Input.mouse_mode != seta: Input.mouse_mode = seta
	recado -= dt; $Painel.queue_redraw()
func escreve(t: String, y: float, tam: int, cor: String) -> void: var s := 16 * maxi(1, floori(tam * gi() / 16.0)); var w := fonte.get_string_size(t, 0, -1, s).x; $Painel.draw_string(fonte, (size / 2 + Vector2(-w / 2, y * gi() + s * .32)).round(), t, 0, -1, s, Color(cor))
func texto(t: String, c: Vector2, cor := "d3dcc0") -> void: var s := 16 * maxi(1, roundi(17 * ui / 16.0)); var w := fonte.get_string_size(t, 0, -1, s).x; $Painel.draw_string(fonte, (c + Vector2(-w / 2, s * .32)).round(), t, 0, -1, s, Color(cor))
func caixa(r: Rect2, cor: String) -> void: $Painel.draw_rect(r, Color("17141f")); $Painel.draw_rect(r.grow(-3 * ui), Color(cor))
func desenha() -> void:
	var P := $Painel; var k := float(ponto); var h: Dictionary = mundo.h; var z := 2.2 * ui; var c := area("som").get_center()
	P.draw_colored_polygon(PackedVector2Array([c + Vector2(-5, -2) * z, c + Vector2(-2, -2) * z, c + Vector2(1, -5) * z, c + Vector2(1, 5) * z, c + Vector2(-2, 2) * z, c + Vector2(-5, 2) * z]), Color("17141f"))
	if not mundo.mudo: P.draw_rect(Rect2(c + Vector2(2.5, -1.5) * z, Vector2(1, 3) * z), Color("17141f")); P.draw_rect(Rect2(c + Vector2(4.5, -3.5) * z, Vector2(1, 7) * z), Color("17141f"))
	if Mundo.tem_outro():                                        # botão que troca de homem: cabeça e ombros
		c = area("homem").get_center(); P.draw_rect(Rect2(c + Vector2(-2, -5) * z, Vector2(4, 4) * z), Color("17141f")); P.draw_rect(Rect2(c + Vector2(-4, 0) * z, Vector2(8, 5) * z), Color("17141f"))
	c = area("cheia").get_center(); for a in [Vector2(-1, -1), Vector2(1, -1), Vector2(-1, 1), Vector2(1, 1)]: var o: Vector2 = c + a * 4.5 * z; P.draw_rect(Rect2(o - Vector2(.5 + maxf(0, a.x) * 2, .5) * z, Vector2(3, 1) * z), Color("17141f")); P.draw_rect(Rect2(o - Vector2(.5, .5 + maxf(0, a.y) * 2) * z, Vector2(1, 3) * z), Color("17141f"))
	if not mundo.comecou:
		P.draw_rect(Rect2(Vector2.ZERO, size), Color("17141f", .72)); escreve("A Cabana na Mata", -118, 32, "d3dcc0"); escreve("Teste em PS1", -84, 16, "d3b48a")
		var L := ["Alavanca: andar    Até o fim: correr", "Mirar: anda devagar    Soltar: corre"] if mundo.toque else ["WASD: andar    Shift: correr    E: socar", "Botão direito: mirar e soltar    Clique: atirar"]
		if Mundo.tem_outro(): L.append("Boneco no alto da tela%s: trocar de homem" % ("" if mundo.toque else " ou tecla T"))
		for i in L.size(): escreve(L[i], -52 + i * 26, 16, "d3dcc0")
		for b in [["abre_cheia", "4a1a1c", "Jogar em tela cheia", 61], ["abre_assim", "333a3c", "Jogar sem tela cheia", 120]]: P.draw_rect(area(b[0]), Color("17141f")); P.draw_rect(area(b[0]).grow(-3 * gi()), Color(b[1])); escreve(b[2], b[3], 16, "d3dcc0")
		return
	for i in 4: P.draw_rect(Rect2((8 + i * 11) * k, 8 * k, 10 * k, 7 * k), Color("17141f")); P.draw_rect(Rect2((9 + i * 11) * k, 9 * k, 8 * k, 5 * k), Color("934a4c" if i < h.vida else "333a3c"))
	var cheio := int((1 - h.rec / Mundo.RECARGA) * 12) if h.rec > 0 else int(h.tiros)
	for i in 12: P.draw_rect(Rect2((8 + i * 4) * k, 18 * k, 4 * k, 9 * k), Color("17141f")); P.draw_rect(Rect2((9 + i * 4) * k, 19 * k, 2 * k, 7 * k), Color("d3b48a" if i < cheio else "333a3c"))
	if mundo.toque and fim < 0:
		var q := area("alavanca"); P.draw_rect(q, Color("333a3c", .6)); P.draw_rect(q, Color("17141f"), false, 3 * ui); var m := Vector2(36, 36) * ui; caixa(Rect2(q.get_center() - m / 2 + alav_v * q.size.x * (.42 if fundo_alav else .3), m), "934a4c" if fundo_alav else "847c73")
		caixa(area("soca"), "333a3c"); texto("Socar", area("soca").get_center()); caixa(area("mirar"), "934a4c" if h.mirar else "333a3c"); texto("Soltar" if h.mirar else "Mirar", area("mirar").get_center()); caixa(area("recarrega"), "333a3c"); c = area("recarrega").get_center(); for i in 3: P.draw_rect(Rect2(c + Vector2(-5.5 + i * 4, -5) * z, Vector2(3, 10) * z), Color("d3dcc0"))
		if h.mirar: caixa(area("atira"), "4a1a1c"); texto("Atirar", area("atira").get_center())
	if h.dor > .55 and fim < 0:                                  # levou mordida: a borda da tela fecha em vermelho
		var b := roundf((h.dor - .55) / .35 * 9) * k
		for r in [Rect2(0, 0, size.x, b), Rect2(0, size.y - b, size.x, b), Rect2(0, 0, b, size.y), Rect2(size.x - b, 0, b, size.y)]: P.draw_rect(r, Color("6a1a1c", .85))
	if fim < 0 and h.morto <= 0 and h.mirar:
		var p: Vector2 = mundo.alvo.floor() * k; var a := 2 if h.quem else 4
		for g in [[Color("17141f"), 1], [Color("fcccc5"), 0]]: for q in [-a - 4, a + 1]: P.draw_rect(Rect2(p + Vector2(q - g[1], -g[1]) * k, Vector2(4 + 2 * g[1], 1 + 2 * g[1]) * k), g[0]); P.draw_rect(Rect2(p + Vector2(-g[1], q - g[1]) * k, Vector2(1 + 2 * g[1], 4 + 2 * g[1]) * k), g[0])
	if h.get("acertou", 0.0) > 0 and h.mirar:                    # marca de acerto em volta da mira
		var p: Vector2 = mundo.alvo.floor() * k
		for a in [Vector2(-1, -1), Vector2(1, -1), Vector2(-1, 1), Vector2(1, 1)]:
			for j in 3: P.draw_rect(Rect2(p + a * (4 + j) * k, Vector2(k, k)), Color("e0474c"))
	if recado > 0: texto("Este aparelho não deixa abrir em tela cheia.", Vector2(size.x / 2, 60 * ui))
	if fim >= 0: P.draw_rect(Rect2(Vector2.ZERO, size), Color("17141f", .8)); texto("Você morreu", size / 2 - Vector2(0, 46 * ui)); texto("%d zumbi%s" % [fim, " derrubado" if fim == 1 else "s derrubados"], size / 2); texto("Toque para jogar de novo", size / 2 + Vector2(0, 50 * ui), "d3b48a")
