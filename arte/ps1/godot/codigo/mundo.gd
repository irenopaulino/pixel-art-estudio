class_name Mundo extends Node3D
## A mesma cabana, em 3D de poucos polígonos. X = de lado, Z = para a câmera. 1 = 1 metro.
signal morreu(quantos: int)
const PENTE := 12
const RECARGA := 1.3
const NEBLINA := Color(20 / 31.0, 22 / 31.0, 20 / 31.0)
const CAMERAS := [                                                # [onde fica, para onde olha, abertura, onde o homem tem que estar: x, z, largura, fundura]
	[Vector3(-4.6, 1.35, 8.6), Vector3(.2, 1.35, 0), 44.0, Rect2(-9, 1.7, 11.6, 6)],
	[Vector3(11.6, 1.0, 5.6), Vector3(5.2, 1.05, 1.0), 46.0, Rect2(2.6, -5, 10, 13)],
	[Vector3(3.3, 3.1, 4.6), Vector3(-1.2, .7, .5), 50.0, Rect2(-3.0, -1, 5.6, 2.7)],
	[Vector3(-8.6, 1.5, 3.6), Vector3(-3.6, 1.1, -.6), 50.0, Rect2(-9, -5, 6.0, 6.7)]]
const SOCO := .55                                                 # segundos de um golpe
static var lista: Array = []; static var tela := Vector2(426, 240)
var cam := Camera3D.new(); var atual := -1; var tempo := 0.0; var barreira: Array = []; var redondos: Array = []; var caixas: Array = []; var laser := MeshInstance3D.new(); var risco := ImmediateMesh.new(); var placas: Array = []; var brilho := 0.0
var homem: Gente; var h := {}; var zumbis: Array = []; var gotas: Array = []; var direcao := Vector2.ZERO; var correr := false; var comecou := false; var mudo := false; var alvo := Vector2(260, 130); var base := Basis.IDENTITY; var dir_velha := Vector2.ZERO; var sons := {}; var vez := 0; var onda := 0.0; var toque := false
var congela := 0.0; var treme := 0.0; var chute := Vector2.ZERO; var fagulhas: Array = []; var nodoas: Array = []; var claro := 0.0

static func material(t: Texture2D, sh := "ps1") -> ShaderMaterial:
	var m := ShaderMaterial.new(); m.shader = load("res://codigo/%s.gdshader" % sh); m.set_shader_parameter("tex", t); m.set_shader_parameter("neblina", NEBLINA); m.set_shader_parameter("grade", tela); lista.append(m); return m
static func tex(n: String) -> Texture2D: return load("res://arte/%s.png" % n)
func poe(m: Malha, t: String, sh := "ps1") -> MeshInstance3D: var o := MeshInstance3D.new(); o.mesh = m.pronta(); o.material_override = material(tex(t), sh); add_child(o); return o
func escura(m: Malha) -> void: for k in m.c.size(): m.c[k] *= Color(.7, .68, .68)                 # madeira velha, no tom da cabana 2D
func abre() -> void:                                             # tela em pé: abre para os lados, senão o homem some
	var em_pe := razao < 1.4; cam.keep_aspect = Camera3D.KEEP_WIDTH if em_pe else Camera3D.KEEP_HEIGHT; var a: float = CAMERAS[maxi(0, atual)][2]; cam.fov = rad_to_deg(2 * atan(tan(deg_to_rad(a) / 2) * 1.4)) if em_pe else a
var razao := 1.78
func tamanho(t: Vector2) -> void:
	tela = t; razao = t.x / t.y; abre(); for m in lista: m.set_shader_parameter("grade", t)

func _ready() -> void:
	lista = []; cam.near = .08; cam.far = 90; add_child(cam); cam.make_current(); chao(); cabana(); carro(); poco(); mata()
	var im := Image.create(1, 1, false, Image.FORMAT_RGB8); im.fill(Color("6a2a2a")); tinta_sangue = material(ImageTexture.create_from_image(im)); tinta_sangue.render_priority = 0
	laser.mesh = risco; var ml := StandardMaterial3D.new(); ml.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED; ml.vertex_color_use_as_albedo = true; ml.vertex_color_is_srgb = true; ml.cull_mode = BaseMaterial3D.CULL_DISABLED; laser.material_override = ml; laser.extra_cull_margin = 90; laser.layers = 1; add_child(laser)
	for n in ["tiro", "seco", "tira", "poe", "acerta", "passo", "golpe", "soco", "cabeca", "capsula", "passo0", "passo1", "passo2", "corpo", "dor", "geme0", "geme1", "geme2"]: sons[n] = load("res://som/%s.wav" % n)
	for _i in 12: var p := AudioStreamPlayer.new(); p.name = "s%d" % _i; add_child(p)
	var v := AudioStreamPlayer.new(); var w: AudioStreamWAV = load("res://som/vento.wav"); w.loop_mode = AudioStreamWAV.LOOP_FORWARD; w.loop_end = w.data.size() / 2; v.stream = w; v.volume_db = -10; v.name = "Vento"; add_child(v); v.play(); nova()

# ---------- cenário
func chao() -> void:
	var m := Malha.new(); m.quadra([Vector3(-14, 0, -12), Vector3(18, 0, -12), Vector3(18, 0, 20), Vector3(-14, 0, 20)], Vector3.UP, Rect2(0, 0, 1, 1), Vector2i(40, 40), Color(.88, .88, .9), Color(.88, .88, .9)); poe(m, "chao")
	m = Malha.new(); for q in [[-60, -60, 120, 48], [-60, 20, 120, 40], [-60, -12, 46, 32], [18, -12, 42, 32]]: m.quadra([Vector3(q[0], 0, q[1]), Vector3(q[0] + q[2], 0, q[1]), Vector3(q[0] + q[2], 0, q[1] + q[3]), Vector3(q[0], 0, q[1] + q[3])], Vector3.UP, Rect2(.05, .05, .5, .16), Vector2i(12, 12))
	poe(m, "chao")
func cabana() -> void:                                           # 4,1 m por 3,4 m; parede de 2,3 m
	var E := Color(.52, .5, .5); var m := Malha.new(); m.quadra([Vector3(-2.05, 2.34, 0), Vector3(2.05, 2.34, 0), Vector3(2.05, 0, 0), Vector3(-2.05, 0, 0)], Vector3(0, .35, 1).normalized(), Rect2(0, 0, 1, 1), Vector2i(6, 4), Color(.8, .78, .78)); poe(m, "parede")
	m = Malha.new()
	for x: int in [-1, 1]:
		var X := 2.05 * x; m.quadra([Vector3(X, 2.34, -3.4), Vector3(X, 2.34, 0), Vector3(X, 0, 0), Vector3(X, 0, -3.4)], Vector3(x, .2, .0).normalized(), Rect2(0, 0, 2, 1), Vector2i(5, 4), Color(1.1, 1.05, 1.05), Color(1.3, 1.25, 1.25))
		for k in 4: var a := k / 4.0; var b := (k + 1) / 4.0; m.quadra([Vector3(X, 2.34 + 1.32 * b, -1.7 - 1.7 * (1 - b)), Vector3(X, 2.34 + 1.32 * b, -1.7 + 1.7 * (1 - b)), Vector3(X, 2.34 + 1.32 * a, -1.7 + 1.7 * (1 - a)), Vector3(X, 2.34 + 1.32 * a, -1.7 - 1.7 * (1 - a))], Vector3(x, .1, 0), Rect2(a * .5, a * .5, 1 - a, .12))
	m.quadra([Vector3(2.05, 2.34, -3.4), Vector3(-2.05, 2.34, -3.4), Vector3(-2.05, 0, -3.4), Vector3(2.05, 0, -3.4)], Vector3.FORWARD, Rect2(0, 0, 3, 1), Vector2i(5, 3)); poe(m, "lateral")
	m = Malha.new(); var A := 3.72; var B := 2.13; var fr := .34; var W := 2.42                                      # telhado com beiral
	m.quadra([Vector3(-W, A, -1.7), Vector3(W, A, -1.7), Vector3(W, B, fr), Vector3(-W, B, fr)], Vector3(0, .79, .61), Rect2(0, 0, 1, 1), Vector2i(8, 4)); m.quadra([Vector3(W, A, -1.7), Vector3(-W, A, -1.7), Vector3(-W, B, -3.74), Vector3(W, B, -3.74)], Vector3(0, .79, -.61), Rect2(0, 0, 1, 1), Vector2i(8, 4))
	m.quadra([Vector3(-W, A - .10, -1.7), Vector3(W, A - .10, -1.7), Vector3(W, B - .10, fr), Vector3(-W, B - .10, fr)], Vector3.DOWN, Rect2(0, 0, 1, 1), Vector2i(4, 2), Color(.4, .4, .42), Color(.4, .4, .42)); poe(m, "telha")
	m = Malha.new()
	for x: float in [-W, W]: for z in [fr, -3.74]: m.barra(Vector3(x, B - .06, z), Vector3(x, A - .04, -1.7), .07, Rect2(0, 0, 1, 1))
	m.barra(Vector3(-W, B - .06, fr), Vector3(W, B - .06, fr), .06, Rect2(0, 0, 2, 1)); m.barra(Vector3(-W, A, -1.7), Vector3(W, A, -1.7), .07, Rect2(0, 0, 2, 1))
	for x: float in [-2.05, 2.05]: m.barra(Vector3(x, 0, .02), Vector3(x, 2.2, .02), .075, Rect2(0, 0, 1, 1))
	for x: float in [.42, 1.36]: m.barra(Vector3(x, 0, .05), Vector3(x, 2.02, .05), .06)
	m.barra(Vector3(.26, 2.08, .07), Vector3(1.58, 2.10, .07), .09); m.caixa(Vector3(.3, 0, .02), Vector3(1.5, .12, .55), Rect2(0, 0, 1, 1), E)
	for q in [[-1.62, 1.68, -.38, 1.80], [-1.66, 1.10, -.42, 1.02], [-1.50, 1.42, -.55, 1.33]]: m.barra(Vector3(q[0], q[1], .06), Vector3(q[2], q[3], .06), .055)
	escura(m); poe(m, "viga"); m = Malha.new(); m.caixa(Vector3(.62, 2.6, -1.3), Vector3(1.18, 4.55, -.78), Rect2(0, 0, 1, 1), Color.WHITE, Vector2i(1, 2)); m.caixa(Vector3(.56, 4.5, -1.36), Vector3(1.24, 4.64, -.72), Rect2(0, 0, 1, .15)); poe(m, "pedra")
	m = Malha.new(); var O := Rect2(.26, .515, .02, .005); var c := Vector3(.92, 2.30, .16)                                    # crânio de veado em cima da porta
	m.caixa(c - Vector3(.06, .16, .02), c + Vector3(.06, .06, .10), O)
	for x: int in [-1, 1]:
		var p := c + Vector3(.05 * x, .06, .04); for q in [[Vector3(.16, .12, .05), .022], [Vector3(.10, .22, .02), .018], [Vector3(-.03, .16, 0), .014]]: var z: Vector3 = p + Vector3(q[0].x * x, q[0].y, q[0].z); m.barra(p, z, q[1], O); m.barra(z, z + Vector3(.02 * x, .13, .08), .012, O); p = z
	poe(m, "homem"); barreira.append(Rect2(-2.2, -3.6, 4.4, 3.75)); caixas.append(AABB(Vector3(-2.1, 0, -3.5), Vector3(4.2, 3.0, 3.55)))
func carro() -> void:                                            # frente para a esquerda, como no desenho. Medidas em pontos do desenho, 49 por metro
	var X := 4.2; var Z := .1; var m := Malha.new(); var E := [[9, 62, 62, 78, .60, .5], [22, 54, 54, 88, .74, .62], [50, 52, 52, 90, .82, .70], [79, 49, 49, 91, .84, .72], [87, 47, 46, 91, .84, .70], [103, 47, 25, 91, .84, .56], [130, 47, 23, 91, .84, .58], [152, 47, 27, 91, .84, .57], [172, 49, 37, 91, .84, .54], [192, 54, 49, 91, .84, .56], [218, 58, 57, 90, .82, .60], [238, 68, 66, 86, .70, .52], [246, 78, 77, 84, .58, .44]]
	var uv := func(x: float, y: float) -> Vector2: return Vector2(x / 249, y / 105)
	var alto := func(y: float) -> float: return (105 - y) / 49.0
	for k in E.size() - 1:
		var a: Array = E[k]; var b: Array = E[k + 1]; var xa: float = X + a[0] / 49.0; var xb: float = X + b[0] / 49.0
		for l: int in [-1, 1]:
			var P := [[[a[3], .90 * a[4]], [b[3], .90 * b[4]]], [[lerpf(a[1], a[3], .45), a[4]], [lerpf(b[1], b[3], .45), b[4]]], [[a[1], .93 * a[4]], [b[1], .93 * b[4]]], [[a[2], a[5]], [b[2], b[5]]]]; var N := [Vector3(0, -.1, l), Vector3(0, .4, l).normalized(), Vector3(0, .7, l).normalized()]
			for j in 3:
				var z := m.v.size()
				for q in [[a, P[j + 1][0], xa], [b, P[j + 1][1], xb], [b, P[j][1], xb], [a, P[j][0], xa]]: m.canto(Vector3(q[2], alto.call(q[1][0]), Z + l * q[1][1]), N[j], uv.call(q[0][0], minf(q[1][0], 92)), Color.WHITE)
				m.i.append_array([z, z + 1, z + 2, z, z + 2, z + 3])
		var vidro: bool = a[0] == 87 or a[0] == 152 or a[0] == 172; var y0: float = 38.0 if vidro else 27.0; var r := Rect2(118.0 / 249, 36.0 / 105, 12.0 / 249, 8.0 / 105) if vidro else Rect2(110.0 / 249, 60.0 / 105, 26.0 / 249, 10.0 / 105)
		var za: float = a[5]; var zb: float = b[5]; m.quadra([Vector3(xa, alto.call(a[2]), Z - za), Vector3(xb, alto.call(b[2]), Z - zb), Vector3(xb, alto.call(b[2]), Z + zb), Vector3(xa, alto.call(a[2]), Z + za)], Vector3(-.6 if a[0] == 87 else .3, .9, 0).normalized(), r, Vector2i(1, 2), Color(1.12, 1.12, 1.1), Color(1.12, 1.12, 1.1))
	var T := func(x0, y0, x1, y1) -> Rect2: return Rect2(x0 / 249.0, y0 / 105.0, (x1 - x0) / 249.0, (y1 - y0) / 105.0)
	m.quadra([Vector3(X + .18, alto.call(62), Z - .6), Vector3(X + .18, alto.call(62), Z + .6), Vector3(X + .18, alto.call(80), Z + .58), Vector3(X + .18, alto.call(80), Z - .58)], Vector3.LEFT, T.call(24, 58, 50, 68)); m.quadra([Vector3(X + .15, alto.call(66), Z - .24), Vector3(X + .15, alto.call(66), Z + .24), Vector3(X + .15, alto.call(80), Z + .2), Vector3(X + .15, alto.call(80), Z - .2)], Vector3.LEFT, T.call(7, 71, 13, 83))
	for l: float in [-.42, .42]: m.caixa(Vector3(X + .10, alto.call(70), Z + l - .09), Vector3(X + .22, alto.call(60), Z + l + .09), T.call(10, 60, 13, 68))
	for q in [[-.02, .10], [4.9, 5.05]]: m.caixa(Vector3(X + q[0], alto.call(91), Z - .82), Vector3(X + q[1], alto.call(85), Z + .82), T.call(218, 84, 246, 89))
	m.barra(Vector3(X + 1.68, alto.call(48), Z - .02), Vector3(X + .50, alto.call(0), Z - .02), .02, T.call(120, 60, 140, 66)); var g := Vector3(.72, .88, 0).normalized()
	for s: float in [0, .03]: m.quadra([Vector3(X + .50, alto.call(2) + s, Z - .52), Vector3(X + .50, alto.call(2) + s, Z + .52), Vector3(X + 1.68, alto.call(48) + s, Z + .62), Vector3(X + 1.68, alto.call(48) + s, Z - .62)], -g if s == 0 else g, T.call(112, 62, 140, 74) if s else T.call(30, 80, 60, 88), Vector2i(2, 3))
	m.quadra([Vector3(X + .5, alto.call(52) + .02, Z - .6), Vector3(X + 1.65, alto.call(48) + .02, Z - .6), Vector3(X + 1.65, alto.call(48) + .02, Z + .6), Vector3(X + .5, alto.call(52) + .02, Z + .6)], Vector3.UP, T.call(118, 36, 130, 44)); m.caixa(Vector3(X + .75, alto.call(52), Z - .25), Vector3(X + 1.35, alto.call(44), Z + .25), T.call(39, 44, 55, 51))
	m.caixa(Vector3(X + 1.38, 0, Z + .45), Vector3(X + 1.78, .26, Z + .7), T.call(67, 94, 86, 104))
	for q in [[187, 88, 19, .70], [187, 88, 19, -.70], [45, 87, 8, .72], [45, 87, 8, -.72]]:
		var cx: float = X + q[0] / 49.0; var cy: float = maxf(alto.call(q[1]), q[2] / 49.0); var R: float = q[2] / 49.0; var l := signf(q[3]); var c := m.v.size(); var gr := .17 if q[2] > 10 else .03
		for k in 10: var a := TAU * k / 10; m.canto(Vector3(cx + cos(a) * R, cy + sin(a) * R, Z + q[3] + l * gr), Vector3(0, .3, l), uv.call(q[0] + cos(a) * q[2] * .96, q[1] - sin(a) * q[2] * .96))
		for k in range(1, 9): m.i.append_array([c, c + k, c + k + 1])
		for k in 10: var a := TAU * k / 10; var b := TAU * (k + 1) / 10; m.quadra([Vector3(cx + cos(a) * R, cy + sin(a) * R, Z + q[3]), Vector3(cx + cos(b) * R, cy + sin(b) * R, Z + q[3]), Vector3(cx + cos(b) * R, cy + sin(b) * R, Z + q[3] + l * gr), Vector3(cx + cos(a) * R, cy + sin(a) * R, Z + q[3] + l * gr)], Vector3(cos(a), sin(a), 0), T.call(172, 84, 175, 88))
	poe(m, "carro"); mancha(Vector3(X + 2.55, .012, Z), Vector2(5.4, 2.4)); barreira.append(Rect2(X - .15, Z - 1.0, 5.3, 2.0)); caixas.append(AABB(Vector3(X + .1, 0, Z - .84), Vector3(4.9, 1.1, 1.68))); caixas.append(AABB(Vector3(X + 1.9, 1.0, Z - .6), Vector3(1.8, .62, 1.2)))
func poco() -> void:
	var C := Vector3(-5.2, 0, .4); var m := Malha.new()
	for k in 10:
		var a := TAU * k / 10; var b := TAU * (k + 1) / 10; var P := func(t, r, y) -> Vector3: return C + Vector3(cos(t) * r, y, sin(t) * r)
		m.quadra([P.call(a, .72, .62), P.call(b, .72, .62), P.call(b, .78, 0), P.call(a, .78, 0)], Vector3(cos(a), .2, sin(a)).normalized(), Rect2(k * .2, .1, .2, .85), Vector2i.ONE, Color.WHITE, Color(.7, .7, .7)); m.quadra([P.call(a, .72, .62), P.call(b, .72, .62), P.call(b, .52, .62), P.call(a, .52, .62)], Vector3.UP, Rect2(k * .2, .2, .2, .25)); m.quadra([P.call(a, .52, .62), P.call(b, .52, .62), P.call(b, .5, .1), P.call(a, .5, .1)], -Vector3(cos(a), 0, sin(a)), Rect2(k * .2, .1, .2, .85), Vector2i.ONE, Color(.4, .4, .45), Color(.05, .05, .08))
		m.quadra([P.call(a, .5, .12), P.call(b, .5, .12), C + Vector3(0, .12, 0), C + Vector3(0, .12, 0)], Vector3.UP, Rect2(0, 0, .1, .1), Vector2i.ONE, Color(.05, .05, .08), Color(.05, .05, .08))
	poe(m, "poco_pedra"); m = Malha.new()
	for x: float in [-.66, .66]: m.barra(C + Vector3(x, 0, 0), C + Vector3(x, 1.95, 0), .055)
	m.barra(C + Vector3(-.8, 1.35, 0), C + Vector3(.8, 1.35, 0), .08); m.barra(C + Vector3(.8, 1.35, 0), C + Vector3(.95, 1.35, 0), .02); m.barra(C + Vector3(.95, 1.35, 0), C + Vector3(.95, 1.08, .1), .02); m.barra(C + Vector3(0, 1.3, 0), C + Vector3(0, .95, 0), .012); m.caixa(C + Vector3(-.12, .72, -.12), C + Vector3(.12, .96, .12)); escura(m); poe(m, "viga")
	m = Malha.new(); for z: int in [-1, 1]: m.quadra([C + Vector3(-.92, 2.35, 0), C + Vector3(.92, 2.35, 0), C + Vector3(1.0, 1.78, .72 * z), C + Vector3(-1.0, 1.78, .72 * z)], Vector3(0, .7, .7 * z), Rect2(0, 0, 1, 1), Vector2i(3, 2))
	poe(m, "poco_telha"); mancha(C + Vector3(0, .012, 0), Vector2(2.2, 2.0)); redondos.append([C.x, C.z, 1.0]); caixas.append(AABB(C - Vector3(.75, 0, .75), Vector3(1.5, .62, 1.5)))
func mancha(p: Vector3, t: Vector2) -> MeshInstance3D: var m := Malha.new(); m.quadra([Vector3(-t.x / 2, 0, -t.y / 2), Vector3(t.x / 2, 0, -t.y / 2), Vector3(t.x / 2, 0, t.y / 2), Vector3(-t.x / 2, 0, t.y / 2)], Vector3.UP, Rect2(0, 0, 1, 1), Vector2i(2, 2)); var o := poe(m, "chao", "ps1_sombra"); o.position = p; return o
func mata() -> void:                                             # pinheiros: placas com o desenho do jogo, viradas para a câmera em cada corte
	var R := RandomNumberGenerator.new(); R.seed = 11; var tam := [Vector2(136, 263), Vector2(165, 291), Vector2(116, 215), Vector2(144, 319)]; var L := [[Vector3(-3.6, 0, -2.6), "seca", Vector2(217, 211)]]
	for _n in 900:
		var p := Vector3(R.randf_range(-34, 40), 0, R.randf_range(-34, 34)); var j := R.randi_range(0, 3)
		if p.x > -10.5 and p.x < 13.5 and p.z > -5.4 and p.z < 10.5 or absf(p.z - 3.5) < 3.2: continue
		if L.any(func(q): return Vector2(q[0].x - p.x, q[0].z - p.z).length() < 1.7): continue
		if CAMERAS.any(func(c): return Vector2(c[0].x - p.x, c[0].z - p.z).length() < 3.5): continue
		L.append([p, "pinheiro%d" % (j + 1), tam[j] * R.randf_range(.95, 1.35)])
	var M := {}
	for q in L:
		var t: Vector2 = q[2] / 49.0; var o := MeshInstance3D.new(); var m := Malha.new(); m.quadra([Vector3(-t.x / 2, t.y, 0), Vector3(t.x / 2, t.y, 0), Vector3(t.x / 2, -.04, 0), Vector3(-t.x / 2, -.04, 0)], Vector3(0, .5, .5), Rect2(0, 0, 1, 1), Vector2i(1, 3), Color(1.0, 1.0, 1.0), Color(.86, .88, .9)); o.mesh = m.pronta()
		if not M.has(q[1]): M[q[1]] = material(tex(q[1]))
		o.material_override = M[q[1]]; o.position = q[0]; add_child(o); placas.append(o)
	redondos.append([-3.6, -2.6, .4]); var m := Malha.new()
	for _n in 420:
		var p := Vector3(R.randf_range(-12, 15), 0, R.randf_range(-7, 10)); if absf(p.z - 3.5 - .5 * sin(p.x * .33 + 1)) < 1.9 or barreira.any(func(b): return b.grow(-.1).has_point(Vector2(p.x, p.z))): continue
		var w := R.randf_range(.22, .42); var a := R.randf() * PI
		for k in 2: var d := Vector3(cos(a + k * PI / 2), 0, sin(a + k * PI / 2)) * w; var y := Vector3(0, w * 1.3, 0); m.quadra([p - d + y, p + d + y, p + d, p - d], Vector3(0, .8, .3), Rect2(.02, .02, .96, .96))
	poe(m, "mato")

# ---------- quem anda
func nova() -> void:
	if homem: homem.queue_free(); h.sombra.queue_free()
	for z in zumbis: z.g.queue_free(); z.sombra.queue_free()
	zumbis = []; gotas = []; fagulhas = []; for n in nodoas: n.queue_free()
	nodoas = []; homem = Gente.new(); add_child(homem); homem.monta(tex("homem")); h = {p = Vector2(.2, 3.2), v = Vector2.ZERO, giro = 0.0, fase = .25, vida = 4, tiros = PENTE, rec = 0.0, mira = 0.0, mirar = false, sobe = 0.0, espera = 0.0, coice = 0.0, soco = 0.0, golpe = 0, bateu = false, dor = 0.0, morto = 0.0, empurra = Vector2.ZERO, corre = false, sombra = mancha(Vector3.ZERO, Vector2(.95, .7)), alvo3 = Vector3(3, 1, 3), a = Vector3(3, 1, 3), quem = null, mortos = 0}
	atual = -1; camera(); for p in [Vector2(-6.8, 3.4), Vector2(9.6, 2.6), Vector2(2.4, -4.4)]: nasce(p)
var nascidos := 0
func nasce(p: Vector2) -> void: var g := Gente.new(); add_child(g); var tipo := "podre" if FileAccess.file_exists("res://gente/podre.json") and (nascidos % 2 == 0) else "zumbi"; nascidos += 1; g.monta(tex(tipo), .88, false, tipo); zumbis.append({g = g, p = p, giro = 0.0, fase = randf(), vida = 4.0, dor = 0.0, bote = 0.0, cai = 0.0, geme = randf_range(1, 5), vel = randf_range(.9, 1.15), manca = 0.0, v = Vector2.ZERO, empurra = Vector2.ZERO, sombra = mancha(Vector3.ZERO, Vector2(.95, .7))})
func anda_para(p: Vector2, d: Vector2, r: float) -> Vector2:     # encosta e escorrega
	p += d
	for b in barreira:
		var q: Rect2 = b.grow(r); if not q.has_point(p): continue
		var f := [p.x - q.position.x, q.end.x - p.x, p.y - q.position.y, q.end.y - p.y]; var k: int = f.find(f.min()); if k < 2: p.x = q.position.x if k == 0 else q.end.x
		else: p.y = q.position.y if k == 2 else q.end.y
	for c in redondos: var e := p - Vector2(c[0], c[1]); if e.length() < c[2] + r: p = Vector2(c[0], c[1]) + e.normalized() * (c[2] + r)
	return p.clamp(Vector2(-7.4, -4.6), Vector2(10.0, 6.6))
func camera() -> void:                                           # corte seco quando ele sai da área da câmera
	if atual >= 0 and (CAMERAS[atual][3] as Rect2).grow(.45).has_point(h.p): return
	var n := maxi(0, atual)
	for k in CAMERAS.size(): if CAMERAS[k][3].has_point(h.p): n = k; break
	if n == atual: return
	atual = n; var c: Array = CAMERAS[n]; cam.position = c[0]; cam.look_at(c[1]); abre()
	for o in placas: var d: Vector3 = cam.position - o.position; o.rotation.y = atan2(d.x, d.z)
func toca(n: String, db := 0.0) -> void: if not mudo: var p: AudioStreamPlayer = get_node("s%d" % vez); vez = (vez + 1) % 12; p.stream = sons[n]; p.pitch_scale = randf_range(.93, 1.07); p.volume_db = db - 4; p.play()
func respinga(p: Vector3, n: int, d: Vector3) -> void: for k in n: gotas.append([p, d * randf_range(.3, 1.6) + Vector3(randf_range(-.6, .6), randf_range(0, 1.6), randf_range(-.6, .6)), randf_range(.5, 1.1), [Color("7b3c3c"), Color("4a1a1c"), Color("934a4c")][k % 3]])

func mirado() -> void:                                           # o que está debaixo da mira
	var o := cam.project_ray_origin(alvo); var d := cam.project_ray_normal(alvo); var longe := 40.0; h.quem = null
	if d.y < -.01: longe = minf(longe, -o.y / d.y)
	for b in caixas: var q = b.grow(.08).intersects_segment(o, o + d * longe); if q != null: longe = minf(longe, o.distance_to(q))
	for z in zumbis:
		if z.vida <= 0: continue
		for k in [[Gente.CABECA, .15, .10], [Gente.PEITO, .24, .08], [Gente.PELVE, .22, 0.0], [Gente.CANELA_D, .16, 0.0], [Gente.CANELA_E, .16, 0.0]]:
			var c: Vector3 = z.g.esq.global_transform * z.g.esq.get_bone_global_pose(k[0]) * Vector3(0, k[2], 0); var t := (c - o).dot(d); if t > 0 and t < longe + .3 and (o + d * t).distance_to(c) < k[1]: longe = t; h.quem = z; h.parte = k[0]
	h.alvo3 = o + d * longe
func troca_mira() -> void:                                       # um toque levanta a arma, outro solta
	if h.morto > 0: return
	h.mirar = not h.mirar; h.pede = false; if not h.mirar or not toque: return
	var f := Vector3(h.p.x + sin(h.giro) * 3, 1.3, h.p.y + cos(h.giro) * 3); var t := Vector2((get_viewport() as SubViewport).size); alvo = t / 2 if cam.is_position_behind(f) else cam.unproject_position(f).clamp(t * .12, t * .88)
## Tudo que faz o golpe pesar: o tempo prende um instante, a câmera sacode, o aparelho vibra.
func impacto(para: float, sacode: float, vibra := 0) -> void:
	congela = maxf(congela, para); treme = minf(1, treme + sacode); if vibra > 0 and toque and not mudo: Input.vibrate_handheld(vibra)
func fagulha(p: Vector3, v: Vector3, vida: float, tam: float, cor: Color, tipo := 0) -> void: if fagulhas.size() < 90: fagulhas.append([p, v, vida, tam, cor, tipo, vida])      # tipo 0 fumaça e poeira, 1 cápsula
func poeira(p: Vector3, n: int, f: float) -> void: for k in n: fagulha(p + Vector3(randf_range(-.1, .1), .03, randf_range(-.1, .1)), Vector3(randf_range(-f, f), randf_range(.15, .5) * f, randf_range(-f, f)), randf_range(.25, .5), randf_range(.03, .06), [Color("a98a66"), Color("c4a57c"), Color("8f7355")][k % 3])
func suja(p: Vector3, t: float) -> void:                         # sangue que fica no chão
	var m := Malha.new(); var c := Vector3(p.x, .013 + randf() * .004, p.z); var g := randf() * TAU; var R := []
	for k in 9: var a := g + TAU * k / 9; R.append(c + Vector3(cos(a), 0, sin(a)) * t * randf_range(.45, 1.0))
	for k in 9: m.quadra([c, c, R[k], R[(k + 1) % 9]], Vector3.UP, Rect2(0, 0, 1, 1))
	var o := MeshInstance3D.new(); o.mesh = m.pronta(); o.material_override = tinta_sangue; add_child(o); nodoas.append(o); if nodoas.size() > 36: nodoas.pop_front().queue_free()
var tinta_sangue: ShaderMaterial
func atira() -> void:
	if not h.mirar or h.morto > 0 or h.rec > 0 or h.espera > 0 or h.soco > 0: return
	if h.sobe < .85: h.pede = true; return
	h.pede = false
	if h.tiros <= 0: toca("seco"); recarrega(); return
	h.tiros -= 1; h.espera = .24; h.coice = 1.0; h.fuma = .7; brilho = .05; giro_fogo = randf() * TAU; rastro = .035; claro = 1.0; toca("tiro", 4); mirado(); impacto(0, .22, 25)
	var b := homem.boca(); var d: Vector3 = (h.alvo3 - b).normalized(); var lado := d.cross(Vector3.UP).normalized(); homem.tiro(); homem.vazia = h.tiros <= 0; chute += Vector2(randf_range(-1.2, 1.2), 2.8); h.empurra -= Vector2(d.x, d.z) * .35
	fagulha(b - d * .14 + Vector3(0, .03, 0), lado * randf_range(1.0, 1.7) + Vector3(0, randf_range(1.0, 1.6), 0) - d * .4, 1.6, .011, Color("d3a85a"), 1)
	for k in 4: fagulha(b + d * .06 * k, d * (1.1 - k * .2) + Vector3(0, .25 + .1 * k, 0), randf_range(.14, .32), .012 + .006 * k, Color("b9beb4") if k % 2 else Color("98a19a"))
	if h.quem: fere(h.quem, 9.0 if h.parte == Gente.CABECA else 1.0 if h.parte == Gente.PEITO or h.parte == Gente.PELVE else .7, h.alvo3, 1.3, h.parte); toca("cabeca" if h.parte == Gente.CABECA else "acerta", 3)
	else:                                                        # bala na madeira, na lata ou na terra levanta lasca
		for k in 6: fagulha(h.alvo3 - d * .04, -d * randf_range(.4, 1.6) + Vector3(randf_range(-.8, .8), randf_range(.3, 1.6), randf_range(-.8, .8)), randf_range(.2, .45), randf_range(.018, .04), [Color("a98a66"), Color("6e5236"), Color("c4a57c")][k % 3])
	if h.tiros <= 0: recarrega()
var giro_fogo := 0.0; var rastro := 0.0
func recarrega() -> void: if h.rec <= 0 and h.tiros < PENTE and h.morto <= 0 and h.soco <= 0: h.rec = RECARGA; toca("tira")
func soca() -> void:
	if h.morto > 0 or h.rec > 0 or h.soco > 0: return
	h.soco = SOCO; h.bateu = false; h.golpe = 1 - h.golpe; h.pede = false; toca("golpe", -4); var m = null; var k := 1.9
	for z in zumbis: if z.vida > 0 and z.p.distance_to(h.p) < k: k = z.p.distance_to(h.p); m = z
	if m: h.giro = atan2(m.p.x - h.p.x, m.p.y - h.p.y)
func fere(z: Dictionary, quanto: float, onde: Vector3, forca: float, parte := Gente.PEITO) -> void:
	var d: Vector2 = (z.p - h.p).normalized(); var d3 := Vector3(d.x, .12, d.y); var testa := parte == Gente.CABECA; z.vida -= quanto; z.dor = .55; z.bote = 0; z.empurra = d * forca * 1.7
	respinga(onde, 26 if testa else 14, d3 * 1.8 + Vector3(0, .5 if testa else .2, 0)); respinga(onde, 5, -d3 * .8); suja(Vector3(z.p.x + d.x * randf_range(.3, .9), 0, z.p.y + d.y * randf_range(.3, .9)), randf_range(.14, .28)); h.acertou = .14
	var ombro: int = parte; if parte == Gente.PEITO: var l: Vector3 = z.g.global_transform.affine_inverse() * onde; ombro = Gente.BRACO_D if l.x < -.05 else Gente.BRACO_E if l.x > .05 else Gente.PEITO
	z.g.tranco(Gente.PEITO, d3, 4.2 * forca); z.g.tranco(ombro if ombro < Gente.COXA_D else Gente.PELVE, d3, 4.5 * forca); z.g.tranco(Gente.CABECA, -d3 if parte != Gente.CABECA else d3, 5.0); z.g.torce((-1.0 if ombro == Gente.BRACO_D else 1.0 if ombro == Gente.BRACO_E else 0.0) * -9.0 * forca)
	if parte >= Gente.COXA_D: z.manca = 1.6; z.g.assenta(2.2)
	if z.vida <= 0: h.mortos += 1; z.cai = .001; z.g.morre(d3, 2.7 if testa else 2.4 * forca, parte); impacto(.085, .3, 45)
	else: impacto(.045, .1, 20)

func sacode(dt: float) -> void:                                   # tremor em pontos inteiros da tela: parado, a imagem fica limpa
	treme = maxf(0, treme - dt * 2.6); chute *= exp(-13 * dt); var f := treme * treme * 9; var s := Vector2(sin(Time.get_ticks_msec() * .071) + sin(Time.get_ticks_msec() * .113), sin(Time.get_ticks_msec() * .089) + sin(Time.get_ticks_msec() * .131)) * f * .5 + chute
	var u := 2 * tan(deg_to_rad(cam.fov) / 2) * cam.near / (tela.x if cam.keep_aspect == Camera3D.KEEP_WIDTH else tela.y); cam.h_offset = roundf(s.x) * u * 40; cam.v_offset = roundf(s.y) * u * 40
func _physics_process(dt: float) -> void:
	sacode(dt); if congela > 0: congela -= dt; dt *= .04
	var luz := claro; claro = maxf(0, claro - dt * 14); if luz > 0: var b := homem.boca(); for m in lista: m.set_shader_parameter("clarao", Vector4(b.x, b.y, b.z, claro))
	tempo += dt; brilho -= dt; rastro -= dt; h.acertou = maxf(0, h.get("acertou", 0.0) - dt); var F := homem; h.espera -= dt; h.dor -= dt; h.coice = maxf(0, h.coice - dt / .15); h.mira = 1.0 if h.mirar else 0.0
	if h.morto > 0:
		if not F.morto: F.morre(Vector3(h.empurra.x, 0, h.empurra.y).normalized(), 1.6); impacto(.12, .5, 120)
		h.morto += dt; F.aplica(dt); if F.caiu and not h.get("tombou", false): h.tombou = true; toca("corpo", 4); poeira(Vector3(h.p.x, 0, h.p.y), 10, 1.0); impacto(0, .25)
		if h.morto > 2.2 and h.morto - dt <= 2.2: morreu.emit(h.mortos)
	else:
		var dir := direcao.limit_length(1); var frente := -cam.global_transform.basis.z; frente.y = 0
		if dir.length() < .15 or absf(dir.angle_to(dir_velha)) > .6: base = Basis.looking_at(frente.normalized()); dir_velha = dir              # depois do corte ele segue reto até você mudar o comando
		var m3 := base * Vector3(dir.x, 0, dir.y); var quer := Vector2(m3.x, m3.z); var corre: bool = correr and h.soco <= 0 and not h.mirar and dir.length() > .15
		h.v = h.v.move_toward(quer * (4.0 if corre else .95 if h.mira > 0 else 1.45) * (.2 if h.soco > 0 else 1.0), dt * (13.0 if corre or h.v.length() > 1.9 else 9.0)); F.folego = move_toward(F.folego, 1.0 if h.corre else 0.0, dt * (.22 if h.corre else .10)); h.empurra *= exp(-9 * dt); var antes: Vector2 = h.p; h.p = anda_para(h.p, (h.v + h.empurra) * dt, .24)
		var fez: float = (h.p - antes - h.empurra * dt).length(); var andando: bool = h.v.length() > .15 and fez > dt * .1; h.corre = h.v.length() > 1.9 and h.mira <= 0
		mirado(); var para: Vector2 = Vector2(h.alvo3.x, h.alvo3.z) - h.p
		if h.mira > 0 and h.soco <= 0 and para.length() > .5: h.giro = lerp_angle(h.giro, atan2(para.x, para.y), 1 - exp(-13 * dt))
		elif andando and h.soco <= 0: h.giro = lerp_angle(h.giro, atan2(h.v.x, h.v.y), 1 - exp(-(9.0 if h.corre else 11.0) * dt))
		h.gira = lerpf(h.get("gira", 0.0), absf(angle_difference(h.get("giro0", h.giro), h.giro)) / maxf(dt, .001), 1 - exp(-12 * dt)); h.giro0 = h.giro; var olha := Vector2(sin(h.giro), cos(h.giro)); var pisou := floori(h.fase * 2)
		if andando: h.fase += fez / F.passada("corre" if h.corre else "devagar" if h.mira > 0 else "anda") * (-1.0 if h.v.dot(olha) < -.2 and h.mira > 0 else 1.0)
		if andando and floori(h.fase * 2) != pisou:
			toca("passo%d" % (randi() % 3), -2 if h.corre else -9); F.assenta(.42 if h.corre else .14)
			if h.corre: poeira(Vector3(h.p.x, 0, h.p.y) - Vector3(olha.x, 0, olha.y) * .25, 4, .55); treme = maxf(treme, .16)
		if h.corre: F.corre(h.fase)
		elif andando and h.mira > 0: var l: Vector2 = h.v if h.v.dot(olha) >= -.2 else -h.v; F.ronda(h.fase, clampf(angle_difference(h.giro, atan2(l.x, l.y)), -1.2, 1.2))
		elif andando: F.anda(h.fase)
		elif h.mira > 0 and h.soco <= 0 and h.gira > .9: h.fase += h.gira * dt * .22; F.ronda(h.fase, 0)      # girou no lugar: os pés acompanham
		elif h.mira > 0 and h.soco <= 0: F.firma(tempo); h.fase = .25
		else: F.parado(tempo); h.fase = .25
		h.sobe = clampf(h.sobe + (dt / .24 if (h.mira > 0 or h.rec > 0) and h.soco <= 0 else -dt / .30), 0, 1); if h.get("pede", false) and h.sobe >= .85: atira()
		if h.sobe > .01 and h.soco <= 0:
			var p := Vector3(h.p.x, 0, h.p.y); var baixo := p + Vector3(olha.x * .5, .1, olha.y * .5); var a: Vector3 = h.alvo3 if para.length() > .5 else p + Vector3(olha.x * 2, 1.2, olha.y * 2); if h.mira <= 0: a = p + Vector3(olha.x * 2, 1.0, olha.y * 2)
			h.a = a if h.sobe < .1 or (h.a as Vector3).distance_to(a) > 9 else (h.a as Vector3).lerp(a, 1 - exp(-24 * dt)); F.aponta(baixo.lerp(h.a, smoothstep(0, 1, h.sobe)), 1 - h.rec / RECARGA if h.rec > 0 else 0.0, h.sobe)      # a mão persegue a mira, não gruda nela
		if h.soco > 0:
			h.soco = maxf(0, h.soco - dt); var u: float = 1 - h.soco / SOCO; F.soco(u, h.golpe)
			if u > .12 and u < .45: h.p = anda_para(h.p, olha * 1.9 * dt, .24)      # o corpo vai junto com o golpe
			if u > .42 and not h.bateu:
				h.bateu = true
				for z in zumbis:
					var e: Vector2 = z.p - h.p
					if z.vida > 0 and e.length() < 1.25 and e.normalized().dot(olha) > .4: fere(z, .8 + .8 * h.golpe, Vector3(z.p.x - e.normalized().x * .15, 1.45, z.p.y - e.normalized().y * .15), 1.7 + h.golpe * .5); toca("soco", 5); impacto(.09, .35, 40); F.tranco(Gente.PEITO, -Vector3(e.x, 0, e.y).normalized(), 2.0); if h.golpe == 0: break
		if h.rec > 0: var r: float = h.rec; h.rec -= dt; if r > .45 and h.rec <= .45: toca("poe"); F.coice_v -= 9; F.vazia = false; F.ferrolho = 1.0
		if h.rec <= 0 and h.rec + dt > 0 and h.tiros < PENTE and h.get("rr", false): h.tiros = PENTE
		h.rr = h.rec > 0
		h.fuma = maxf(0, h.get("fuma", 0.0) - dt); if h.fuma > 0 and h.sobe > .5 and randf() < dt * 26: fagulha(F.boca(), Vector3(randf_range(-.06, .06), randf_range(.25, .4), 0), randf_range(.4, .7), (.008 + .007 * h.fuma), Color("b9beb4"))      # o cano fica soltando fumaça
		F.aplica(dt); camera()
	F.position = Vector3(h.p.x, 0, h.p.y); F.rotation.y = h.giro; h.sombra.position = Vector3(h.p.x, .014, h.p.y); F.mat.set_shader_parameter("apaga", .25 if h.dor > .75 else 0.0)
	for z in zumbis.duplicate(): zumbi(z, dt)
	if comecou and h.morto <= 0: onda -= dt; if onda < 0 and zumbis.filter(func(z): return z.vida > 0).size() < 4: onda = 6.0; nasce([Vector2(-7.3, 3.4), Vector2(9.9, 2.6), Vector2(-3, 6.5), Vector2(3.0, -4.4)].filter(func(p): return p.distance_to(h.p) > 5).pick_random())
	for k in range(gotas.size() - 1, -1, -1): var g: Array = gotas[k]; g[1].y -= 9.8 * dt; g[0] += g[1] * dt; g[2] -= dt; if g[0].y < .02: g[0].y = .02; g[1] = Vector3.ZERO
	gotas = gotas.filter(func(g): return g[2] > 0)
	for g in fagulhas:
		g[2] -= dt; g[0] += g[1] * dt
		if g[5] == 1:                                              # cápsula quica e tilinta
			g[1].y -= 9.8 * dt; if g[0].y < .02 and g[1].y < -.4: g[1] = Vector3(g[1].x * .5, -g[1].y * .35, g[1].z * .5); toca("capsula", -8)
			g[0].y = maxf(g[0].y, .02)
		else: g[1] *= exp(-3.5 * dt)
	fagulhas = fagulhas.filter(func(g): return g[2] > 0); riscos()
func zumbi(z: Dictionary, dt: float) -> void:
	var g: Gente = z.g; g.position = Vector3(z.p.x, 0, z.p.y); g.rotation.y = z.giro; z.sombra.position = Vector3(z.p.x, .013, z.p.y)
	if z.cai > 0:
		var antes: float = z.cai; z.cai += dt; g.aplica(dt); var pe: Vector3 = g.global_transform * g.raiz; z.sombra.position = Vector3(pe.x, .013, pe.z)
		if g.caiu and not z.get("tombou", false): z.tombou = true; toca("corpo", 2 - e_longe(pe)); poeira(Vector3(pe.x, 0, pe.z), 9, .9); treme = maxf(treme, .22)
		if antes < 1.4 and z.cai >= 1.4: var c: Vector3 = g.global_transform * g.gpos[Gente.PEITO]; suja(c, .42)
		if z.cai > 14: g.queue_free(); z.sombra.queue_free(); zumbis.erase(z)
		return
	var e: Vector2 = h.p - z.p; z.geme -= dt; if z.geme < 0: z.geme = randf_range(4, 9); toca("geme%d" % (randi() % 3), -6 - e.length())
	z.empurra *= exp(-7 * dt); z.p = anda_para(z.p, z.empurra * dt, .24); z.manca = maxf(0, z.manca - dt); var quer := Vector2.ZERO; g.arrasta(z.fase, tempo + z.vel * 40, 0.0, smoothstep(3.4, 1.3, e.length()) if comecou and h.morto <= 0 else 0.0, z.v.length() < .06 and z.dor <= 0 and z.bote <= 0)
	if z.dor > 0: z.dor -= dt; z.fase -= z.empurra.length() * dt / g.passada("zumbi%d" % g.jeito)
	elif z.bote > 0:
		var a: float = z.bote; z.bote -= dt; if z.bote < .6 and z.bote > .35 and e.length() > .55: z.p = anda_para(z.p, e.normalized() * 1.7 * dt, .24); z.fase += 1.7 * dt / g.passada("zumbi%d" % g.jeito)
		g.arrasta(z.fase, tempo, 1 - z.bote / .8)
		if a > .36 and z.bote <= .36 and e.length() < 1.05 and h.morto <= 0 and h.dor <= 0: h.vida -= 1; h.dor = .9; h.empurra = e.normalized() * 3.4; toca("dor"); toca("soco", 2); impacto(.10, .6, 90); homem.tranco(Gente.PEITO, Vector3(e.x, .1, e.y).normalized(), 9.0); homem.tranco(Gente.CABECA, Vector3(e.x, 0, e.y).normalized(), 6.0); suja(Vector3(h.p.x, 0, h.p.y), .2); respinga(Vector3(h.p.x, 1.4, h.p.y), 8, Vector3(e.x, .3, e.y)); if h.vida <= 0: h.morto = .001
	elif not comecou or h.morto > 0: pass
	elif e.length() < .8: z.bote = .8
	else:
		var d := e.normalized(); for o in zumbis: if o != z and o.vida > 0 and o.p.distance_to(z.p) < 1.1: d += (z.p - o.p).normalized() * (1.1 - o.p.distance_to(z.p)) * 3.5
		var pressa: float = z.vel * g.ritmo() * (.45 if z.manca > 0 else 1.0); quer = d.normalized() * pressa
	z.v = z.v.lerp(quer, 1 - exp(-(4.0 if quer != Vector2.ZERO else 7.0) * dt)) if z.dor <= 0 and z.bote <= 0 else z.v * exp(-8 * dt)      # pega e perde embalo como corpo pesado
	if quer != Vector2.ZERO or z.v.length() > .02:
		var novo := anda_para(z.p, z.v * dt, .24); if novo.distance_to(z.p) < z.v.length() * dt * .4: novo = anda_para(z.p, Vector2(-z.v.y, z.v.x) * dt * (1.0 if z.vel > 1 else -1.0), .24)
		z.fase += novo.distance_to(z.p) / g.passada("zumbi%d" % g.jeito); z.p = novo
	if e.length() > .1: z.giro = lerp_angle(z.giro, atan2(e.x, e.y), 1 - exp(-3.5 * dt))
	g.aplica(dt)
func e_longe(p: Vector3) -> float: return cam.global_position.distance_to(p) * .8
func riscos() -> void:                                           # laser, clarão e sangue
	risco.clear_surfaces(); var arma: bool = h.sobe >= .85 and h.rec <= 0 and h.morto <= 0 and h.soco <= 0 and comecou
	if arma:
		var b := homem.boca(); var ate: Vector3 = b + homem.para_onde() * b.distance_to(h.alvo3)
		if h.quem == null: for c in caixas: var q = c.intersects_segment(b, ate); if q != null and c.size.y > 1.9 and not c.has_point(b): ate = q      # o feixe para na parede da cabana
		risco.surface_begin(Mesh.PRIMITIVE_LINES); risco.surface_set_color(Color("e0474c")); risco.surface_add_vertex(b); risco.surface_set_color(Color("e0474c")); risco.surface_add_vertex(ate); risco.surface_end()
	if rastro > 0: risco.surface_begin(Mesh.PRIMITIVE_LINES); for v in [homem.boca(), h.alvo3]: risco.surface_set_color(Color("fff3d0")); risco.surface_add_vertex(v)
	if rastro > 0: risco.surface_end()
	if gotas.is_empty() and brilho <= 0 and fagulhas.is_empty(): return
	risco.surface_begin(Mesh.PRIMITIVE_TRIANGLES); var x := cam.global_transform.basis.x; var y := cam.global_transform.basis.y; var L := gotas.map(func(g): return [g[0], .018 + .02 * g[2], g[3]])
	for g in fagulhas: L.append([g[0], g[3] * (1.0 if g[5] == 1 else 1.6 - .9 * g[2] / g[6]), g[4]])
	if brilho > 0:                                               # clarão em ponta de estrela, um jeito a cada tiro
		var b := homem.boca() + homem.para_onde() * .01; var d := homem.para_onde()
		var u := Vector3.UP.cross(d).normalized(); var w := d.cross(u); var eu := (cam.global_position - b).normalized(); var l := d.cross(eu).normalized()
		for c in [[1.0, Color("d98f45")], [.62, Color("f6dfa6")]]:      # língua de fogo para a frente e duas curtas de lado, como sai de uma pistola
			for t in [[d, .17, .030], [(d + l * .9).normalized(), .085, .020], [(d - l * .9).normalized(), .075, .020], [(d * .5 + w * cos(giro_fogo) + u * sin(giro_fogo)).normalized(), .07, .018]]:
				var n: Vector3 = (t[0] as Vector3).cross(eu).normalized() * t[2] * c[0]; for q in [b - n, b + n, b + t[0] * t[1] * c[0]]: risco.surface_set_color(c[1]); risco.surface_add_vertex(q)
	for g in L:
		for q in [-x - y, x - y, x + y, -x - y, x + y, -x + y]: risco.surface_set_color(g[2]); risco.surface_add_vertex(g[0] + q * g[1])
	risco.surface_end()
