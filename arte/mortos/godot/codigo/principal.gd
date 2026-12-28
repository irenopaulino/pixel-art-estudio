extends Control
## Tela, controles e painel de ajustes (F1).

@onready var mundo: Mundo = $Tela/Janela/Mundo
var ponto := 2; var ui := 1.0; var alav := -1; var alav_v := Vector2.ZERO; var dedo := -1; var dica := 6.0; var fim := -1; var fonte: Font = Mundo.letra(); var botao := ""; var falsos := 0

func _ready() -> void:
	mundo.toque = DisplayServer.is_touchscreen_available() and OS.has_feature("mobile") or OS.has_feature("web_android") or OS.has_feature("web_ios")
	mundo.morreu.connect(func(n): fim = n)
	get_viewport().size_changed.connect(tamanho); tamanho(); $Painel.draw.connect(desenha); $Ajustes.monta(mundo); Input.mouse_mode = Input.MOUSE_MODE_HIDDEN

func tamanho() -> void:
	var w := size.x; var h := size.y; ponto = clampi(roundi(h / 345), 1, maxi(1, floori(w / 600)))      # ponto inteiro, com a tela toda do cenário cabendo
	while w / ponto > 900 and w / (ponto + 1) >= 600: ponto += 1
	$Tela.stretch_shrink = ponto; ui = maxf(1, minf(w, h) / 400.0 if mundo.toque else h / 720.0); mundo.tamanho(ceilf(w / ponto), ceilf(h / ponto))

func area(nome: String) -> Rect2:
	var u := 54 * ui; var m := 14 * ui
	match nome:
		"alavanca": return Rect2(m, size.y - m - u * 2.1, u * 2.1, u * 2.1)
		"atira": return Rect2(size.x - m - u * 1.8, size.y - m - u, u * 1.8, u)
		"recarrega": return Rect2(size.x - m * 1.7 - u * 2.9, size.y - m - u, u * 1.1, u)
		"som": return Rect2(size.x - 44 * ui, 4 * ui, 40 * ui, 40 * ui)
		"ajustes": return Rect2(size.x - 88 * ui, 4 * ui, 40 * ui, 40 * ui)
	return Rect2()

func na_tela(p: Vector2) -> Vector2: return p / ponto - Vector2(0, mundo.sobra)
func inicio() -> void: mundo.comecou = true

func _input(e: InputEvent) -> void:
	if e is InputEventKey and e.pressed and not e.echo and e.keycode == KEY_F1: abre_ajustes(); return
	if $Ajustes.visible and ("position" in e) and $Ajustes.get_global_rect().has_point(e.position): return
	if e is InputEventKey and e.pressed and not e.echo:
		inicio()
		if fim >= 0 and e.keycode in [KEY_ENTER, KEY_SPACE, KEY_KP_ENTER]: recomeca(); return
		match e.physical_keycode:
			KEY_SPACE: mundo.heroi.atira()
			KEY_R: mundo.heroi.recarrega()
			KEY_M: mundo.mudo = not mundo.mudo
	elif e is InputEventMouseMotion:
		if not mundo.toque: mundo.heroi.alvo = na_tela(e.position); mundo.heroi.levanta()
	elif e is InputEventMouseButton and e.pressed and e.button_index == MOUSE_BUTTON_LEFT and not (mundo.toque and e.device == -1): mundo.toque = false; clique(e.position, -1)
	elif e is InputEventScreenTouch:
		if e.pressed:
			if not mundo.toque: mundo.toque = true; tamanho()
			clique(e.position, e.index)
		else:
			if e.index == alav: alav = -1; alav_v = Vector2.ZERO
			if e.index == dedo: dedo = -1; mundo.arrastando = false
	elif e is InputEventScreenDrag:
		if e.index == alav: puxa(e.position)
		elif e.index == dedo: mundo.heroi.alvo += e.relative / ponto * 1.25; mundo.heroi.levanta()

func clique(p: Vector2, i: int) -> void:
	inicio()
	if area("som").has_point(p): mundo.mudo = not mundo.mudo; return
	if area("ajustes").has_point(p): abre_ajustes(); return
	if fim >= 0: recomeca(); return
	if i < 0: mundo.heroi.alvo = na_tela(p); mundo.heroi.atira(); return
	if area("alavanca").has_point(p): alav = i; puxa(p)
	elif area("atira").has_point(p): mundo.heroi.atira()
	elif area("recarrega").has_point(p): mundo.heroi.recarrega()
	else: dedo = i; mundo.arrastando = true; mundo.heroi.levanta()

func puxa(p: Vector2) -> void: var q := area("alavanca"); alav_v = ((p - q.get_center()) / (q.size.x * .34)).limit_length(1)
func recomeca() -> void: fim = -1; mundo.nova()
func abre_ajustes() -> void: $Ajustes.visible = not $Ajustes.visible; mundo.grade = false; $Ajustes.atualiza(); Input.mouse_mode = Input.MOUSE_MODE_VISIBLE if $Ajustes.visible else Input.MOUSE_MODE_HIDDEN

func _process(dt: float) -> void:
	var T := func(a, b) -> float: return 1.0 if Input.is_physical_key_pressed(a) or Input.is_physical_key_pressed(b) else 0.0
	mundo.get_node("Vento").stream_paused = mundo.mudo or not mundo.comecou
	mundo.direcao = alav_v if alav >= 0 else Vector2(T.call(KEY_D, KEY_RIGHT) - T.call(KEY_A, KEY_LEFT), T.call(KEY_S, KEY_DOWN) - T.call(KEY_W, KEY_UP))
	if mundo.comecou: dica -= dt * 2
	$Painel.queue_redraw()

func tamanho_letra(tam: float) -> int: return 16 * maxi(1, roundi(tam * ui / 16.0))        # so multiplo de 16: cada ponto da letra fica inteiro
func texto(t: String, centro: Vector2, tam: float, cor: String) -> void: var s := tamanho_letra(tam); var w := fonte.get_string_size(t, 0, -1, s).x; $Painel.draw_string(fonte, (centro + Vector2(-w / 2, s * .32)).round(), t, 0, -1, s, Color(cor))
func caixa(r: Rect2, cor: String) -> void: $Painel.draw_rect(r, Color("17141f")); $Painel.draw_rect(r.grow(-3 * ui), Color(cor))
func desenha() -> void:
	var P := $Painel; var H := mundo.heroi; var k := float(ponto)
	for i in 4:
		P.draw_rect(Rect2((8 + i * 11) * k, 8 * k, 10 * k, 7 * k), Color("17141f")); P.draw_rect(Rect2((9 + i * 11) * k, 9 * k, 8 * k, 5 * k), Color("934a4c" if i < H.vida else "333a3c"))
		if i < H.vida: P.draw_rect(Rect2((9 + i * 11) * k, 9 * k, 8 * k, k), Color("d4a3a9"))
	var cheio := int((1 - H.rec / Heroi.RECARGA) * 12) if H.rec > 0 else H.tiros
	for i in 12: P.draw_rect(Rect2((8 + i * 4) * k, 18 * k, 4 * k, 9 * k), Color("17141f")); P.draw_rect(Rect2((9 + i * 4) * k, 19 * k, 2 * k, 7 * k), Color("d3b48a" if i < cheio else "333a3c"))
	for nome in ["som", "ajustes"]: P.draw_rect(area(nome).grow(-3 * ui), Color("a3b3a0", .75))
	P.draw_string_outline(fonte, Vector2(60, 27) * k, "%d/12" % cheio, 0, -1, 16 * ponto, 2 * ponto, Color("17141f")); P.draw_string(fonte, Vector2(60, 27) * k, "%d/12" % cheio, 0, -1, 16 * ponto, Color("e5d0a9"))
	var u := area("som"); var c := u.get_center(); var z := 2.2 * ui
	P.draw_colored_polygon(PackedVector2Array([c + Vector2(-5, -2) * z, c + Vector2(-2, -2) * z, c + Vector2(1, -5) * z, c + Vector2(1, 5) * z, c + Vector2(-2, 2) * z, c + Vector2(-5, 2) * z]), Color("17141f"))
	if not mundo.mudo: P.draw_rect(Rect2(c + Vector2(2.5, -1.5) * z, Vector2(1, 3) * z), Color("17141f")); P.draw_rect(Rect2(c + Vector2(4.5, -3.5) * z, Vector2(1, 7) * z), Color("17141f"))
	c = area("ajustes").get_center()
	for i in 3: P.draw_rect(Rect2(c + Vector2(-5, -4 + i * 4) * z, Vector2(10, 1) * z), Color("17141f")); P.draw_rect(Rect2(c + Vector2([-3, 2, -1][i], -5 + i * 4) * z, Vector2(2, 3) * z), Color("17141f"))
	if mundo.toque and fim < 0:
		var q := area("alavanca"); P.draw_rect(q, Color("333a3c", .6)); P.draw_rect(q, Color("17141f"), false, 3 * ui); var m := Vector2(36, 36) * ui; caixa(Rect2(q.get_center() - m / 2 + alav_v * q.size.x * .3, m), "847c73")
		caixa(area("atira"), "4a1a1c"); texto("Atirar", area("atira").get_center(), 17, "d3dcc0"); caixa(area("recarrega"), "333a3c"); c = area("recarrega").get_center()
		for i in 3: P.draw_rect(Rect2(c + Vector2(-5.5 + i * 4, -5) * z, Vector2(3, 10) * z), Color("d3dcc0"))
	if dica > 0 and fim < 0:
		var L := ["Alavanca anda para todo lado.", "Arraste o dedo na mata para mirar."] if mundo.toque else ["WASD anda para todo lado. Mouse mira, clique atira, R recarrega.", "Saia pela borda da tela para trocar de lugar. O tiro chama os que estão perto."]
		var w := 0.0
		for t in L: w = maxf(w, fonte.get_string_size(t, 0, -1, tamanho_letra(16)).x)
		P.draw_rect(Rect2(size.x / 2 - w / 2 - 12 * ui, 54 * ui, w + 24 * ui, 52 * ui), Color("17141f", minf(1, dica) * .85))
		if dica > .5: for i in 2: texto(L[i], Vector2(size.x / 2, (69 + i * 22) * ui), 16, "d3dcc0")
	if fim >= 0:
		P.draw_rect(Rect2(Vector2.ZERO, size), Color("17141f", .8)); texto("Você morreu", size / 2 - Vector2(0, 46 * ui), 34, "d3dcc0"); texto("%d zumbi%s" % [fim, " derrubado" if fim == 1 else "s derrubados"], size / 2, 17, "d3dcc0")
		var b := Rect2(size / 2 + Vector2(-95, 30) * ui, Vector2(190, 52) * ui); caixa(b, "333a3c"); texto("Jogar de novo", b.get_center(), 17, "d3dcc0")
