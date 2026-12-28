class_name Mundo extends Node2D
## Câmeras fixas com cenário já pintado: corte de uma tela para outra, o que está na frente de quem, onde se pode pisar, tiro, sangue, neblina e zumbis espalhados.

signal morreu(quantos: int)

@export var persp: Perspectiva
@export var fisica: Fisica
@export var clima: Clima
## Mostra as linhas de distância no chão e a base das coisas, para acertar a perspectiva com o desenho.
@export var grade := false

const VAO_F := 17.0                                              # distância entre fileiras de capim
const VAO_X := 13.0
const MEIA := 318.0                                              # meia largura de cada tela
const QUADRO := Vector2(1240, 90)                                 # largura do cenário pintado e quanto dele é céu acima da tela
const CEL := 160.0
const QUANTOS := 22                                              # zumbis no mapa inteiro
const LASER := Color("e0474c")

var info: Dictionary; var quadros: Dictionary; var mapa: Dictionary; var arte := {}; var larg := 640.0; var alt := 360.0; var sobra := 15.0; var cam := 0.0; var cam_x := 0.0; var fundo := 0.0; var corte := 0.0; var conta := 0; var vez := 0; var atual := 0; var raia := 205.0; var tempo := 0.0
var heroi: Heroi; var zumbis: Array = []; var corpos: Array = []; var gotas: Array = []; var pocas: Array = []; var capsulas: Array = []; var mortos := 0; var onda := 8.0; var clarao := 0.0; var linha := {}; var comecou := false
var direcao := Vector2.ZERO; var correr := false; var parado := false; var toque := false; var arrastando := false; var sons := {}; var mudo := false
var coisas: Array[Coisa] = []; var na_tela: Array[Coisa] = []; var miolos := {}; var tampas := []; var celas := {}; var vao := ShaderMaterial.new(); var esc: Array = []; var chao_img: Image
var capim: PackedByteArray; var capim_n := 0; var capim_f := 0; var folha_grama: Texture2D; var fileiras: Array[Capim] = []; var nevoas: Array[ColorRect] = []; var ar: Array = []

func _ready() -> void:
	info = load("res://arte/mundo.json").data; quadros = load("res://arte/gente.json").data; mapa = load("res://arte/mapa.json").data; esc = mapa.esc; raia = mapa.raia
	for nome in ["homem", "braco", "homem_peca"]: for n in 12: arte[nome + str(n)] = load("res://arte/%s%d.png" % [nome, n])
	for nome in ["zumbi", "zumbi_peca"]: for n in 17: arte[nome + str(n)] = load("res://arte/%s%d.png" % [nome, n])
	for nome in ["tiro", "seco", "tira", "poe", "acerta", "passo", "golpe", "soco", "corpo", "capsula", "dor", "geme0", "geme1", "geme2"]: sons[nome] = load("res://som/%s.wav" % nome)
	monta_mapa(); monta_capim(); monta_ar()
	$Pocas.draw.connect(desenha_pocas); $Efeitos.draw.connect(desenha_efeitos); $ArPerto.draw.connect(desenha_ar.bind($ArPerto, 0)); $ArLonge.draw.connect(desenha_ar.bind($ArLonge, 1))
	var v := AudioStreamPlayer.new(); var w: AudioStreamWAV = load("res://som/vento.wav"); w.loop_mode = AudioStreamWAV.LOOP_FORWARD; w.loop_end = w.data.size() / 2; v.stream = w; v.volume_db = -10; v.name = "Vento"; add_child(v); v.play()
	nova()

func monta_mapa() -> void:
	vao.shader = load("res://codigo/some.gdshader")
	var bits := {}
	for c in mapa.coisas:
		var o := Coisa.new(); o.tipo = c[0]; o.x = c[1]; o.f = c[2]; o.vira = c[3] == 1; o.F = mapa.folhas[o.tipo]; o.arvore = o.tipo.begins_with("pinheiro"); o.texture = load("res://arte/c_%s.png" % o.tipo); o.centered = false; o.region_enabled = true; o.flip_h = o.vira; o.visible = false
		if not o.arvore:
			if not bits.has(o.tipo): var r: Array = o.F.q[0]; var b := BitMap.new(); b.create_from_image_alpha(o.texture.get_image().get_region(Rect2i(r[0], r[1], r[2], r[3]))); bits[o.tipo] = b; miolos[o.tipo] = miolo(b)
			o.mapa_bits = bits[o.tipo]
		for p in mapa.pe["pinheiro" if o.arvore else o.tipo]: o.base.append(Vector2(o.x + (-p[0] if o.vira else p[0]), o.f + p[1]))
		var a := o.base[0]; var b := o.base[0]
		for p in o.base: a = a.min(p); b = b.max(p)
		for i in range(floori((a.x - 30) / CEL), floori((b.x + 30) / CEL) + 1): for j in range(floori((a.y - 30) / CEL), floori((b.y + 30) / CEL) + 1): celas.get_or_add(Vector2i(i, j), []).append(o)
		$Coisas.add_child(o); coisas.append(o)
	for i in 6: var n := ColorRect.new(); n.mouse_filter = Control.MOUSE_FILTER_IGNORE; n.material = ShaderMaterial.new(); n.material.shader = load("res://codigo/nevoa.gdshader"); $Nevoa.add_child(n); nevoas.append(n)

## Maior caixa toda fechada no meio do desenho: o que estiver inteiro atrás dela não aparece.
func miolo(b: BitMap) -> Rect2:
	var t := b.get_size(); var a := Vector2i(t.x / 2, int(t.y * .62)); var z := a + Vector2i.ONE; var vai := [true, true, true, true]
	while vai.has(true):
		for l in 4:
			if not vai[l]: continue
			var x0 := a.x; var y0 := a.y; var x1 := z.x; var y1 := z.y
			match l:
				0: x0 -= 1; x1 = a.x
				1: y0 -= 1; y1 = a.y
				2: x0 = z.x; x1 = z.x + 1
				3: y0 = z.y; y1 = z.y + 1
			var cheio := x0 >= 0 and y0 >= 0 and x1 <= t.x and y1 <= t.y
			if cheio: for x in range(x0, x1): for y in range(y0, y1): if not b.get_bit(x, y): cheio = false; break
			vai[l] = cheio
			if cheio: a = Vector2i(mini(a.x, x0), mini(a.y, y0)); z = Vector2i(maxi(z.x, x1), maxi(z.y, y1))
	return Rect2(a, z - a) if z.x - a.x > 24 and z.y - a.y > 24 else Rect2()
func tampado(r: Rect2, f: float) -> bool:                        # inteiro atrás de uma parede? então nem desenha
	for t in tampas: if f > t[1] and not t[2].material and t[0].encloses(r): return true
	return false

func terra(x: float, f: float) -> Color: return chao_img.get_pixel(clampi(int(x / 8), 0, chao_img.get_width() - 1), clampi(int(f / 8), 0, chao_img.get_height() - 1))
func na_estrada(x: float, f: float) -> bool: return terra(x, f).r8 < 66
func monta_capim() -> void:                                      # sorteia uma vez onde nasce cada touceira
	chao_img = load("res://arte/chao.png").get_image(); folha_grama = load("res://arte/grama.png"); capim_n = int(mapa.larg / VAO_X); capim_f = int(mapa.fundo / VAO_F); capim.resize(capim_n * capim_f); var R := RandomNumberGenerator.new(); R.seed = 5
	for i in capim_f:
		for j in capim_n:
			var x := j * VAO_X; var f := i * VAO_F; var c := terra(x, f); var d := c.r8 / 2.0 + R.randf_range(-5, 5); var falha := sin(x * .021 + i * 1.7) + sin(x * .0083 - i * .9); var t := -1
			if d < 38 or bate(x, f): pass
			elif d < 56: t = (2 if R.randf() < .6 else 1) if R.randf() < .8 else -1
			elif c.g > .55: t = 3 if R.randf() < .4 + falha * .12 else -1
			elif R.randf() < .5 + falha * .16: t = 0 if R.randf() < .55 + c.g * .5 else 1
			capim[i * capim_n + j] = 0 if t < 0 else 1 + t * 8 + R.randi_range(0, 7)
	for i in 15: var l := Capim.new(); l.mundo = self; $Coisas.add_child(l); fileiras.append(l)

func nova() -> void:
	for o in zumbis + corpos: o.queue_free()
	if heroi: heroi.queue_free()
	zumbis = []; corpos = []; capsulas = []; gotas = []; pocas = []; mortos = 0; onda = 8.0; clarao = 0; linha = {}; vaga_som = 0
	heroi = Heroi.new(); heroi.mundo = self; heroi.x = mapa.inicio[0]; heroi.f = mapa.inicio[1]; heroi.alvo = Vector2(larg / 2 + 70, 236); $Gente.add_child(heroi); filma(camera_de(heroi.x, heroi.f)); corte = 0
	for i in QUANTOS: nasce(i < 1)

func tamanho(w: float, h: float) -> void:                        # janela alta: a cena fica no meio, com faixa escura em cima e embaixo, como cinema
	larg = w; alt = h; sobra = h - 330 if h < 330 else floorf((h - 330) / 2); position.y = sobra
	if heroi: filma(atual)

## Fonte do jogo, sem borda borrada.
static func letra() -> Font:
	var f: FontFile = load("res://arte/mortos.ttf"); f.antialiasing = TextServer.FONT_ANTIALIASING_NONE; f.hinting = TextServer.HINTING_NONE; f.subpixel_positioning = TextServer.SUBPIXEL_POSITIONING_DISABLED; return f

# ---------- perspectiva
func pe(o) -> Vector2: return Vector2(larg / 2 + (o.x - cam_x - larg / 2) * persp.proj(o.f), persp.chao_y(o.f))
func coluna(px: float, f: float) -> float: return cam_x + larg / 2 + (px - larg / 2) / persp.proj(f)       # o contrario: da tela para o mapa
func na_vista(p: Vector2, f: float) -> bool: return f - fundo > -50 and f - fundo < raia + 30 and absf(p.x - larg / 2) < larg / 2 + 60
func mais_perto(s: float, ate: int) -> int:
	var m := 0
	for i in ate: if absf(info.escalas[i] - s) < absf(info.escalas[m] - s): m = i
	return m
## Quem está mais longe é desenhado antes.
func ordem(f: float) -> int: return 3300 - 2 * roundi(clampf(f - fundo, -200, 1400))
## Distância que vale para saber quem cobre quem: ao lado de uma parede em diagonal, a pessoa pode estar mais longe que a quina e ainda assim na frente.
func fundo_visto(o) -> float:
	var m: float = o.f
	for c in celas.get(Vector2i(floori(o.x / CEL), floori(o.f / CEL)), []): if o.f > c.f and o.f <= c.frente(o.x): m = minf(m, c.f - 1)
	return m

# ---------- câmeras fixas
func folga(i: int, x: float, f: float) -> float:                 # quanto falta para sair do quadro dessa câmera; negativo = fora
	var c: Array = mapa.cameras[i]; var d: float = f - c[2]
	return minf(minf(d + 12, raia - d), MEIA - absf(x - c[1]) * persp.profundidade / maxf(60, persp.profundidade + d))
func camera_de(x: float, f: float) -> int:
	var m := -1; var g := 0.0
	for i in mapa.cameras.size(): var k := folga(i, x, f); if k > g: g = k; m = i
	return m
func filmado(x: float, f: float) -> bool: return folga(atual, x, f) > 0 or camera_de(x, f) >= 0
func filma(i: int) -> void:                                      # corta para outra câmera: nada anda, a tela inteira troca
	var p := pe(heroi); atual = maxi(0, i); var c: Array = mapa.cameras[atual]; cam = c[1] - larg / 2; cam_x = cam; fundo = c[2]; persp.cam_f = fundo; corte = .12; linha = {}
	$Cenario.texture = load("res://arte/f_%s.png" % c[0]); $Moldura.texture = load("res://arte/p_%s.png" % c[0])
	for k in [$Cenario, $Moldura]: k.position = Vector2(roundf(larg / 2 - QUADRO.x / 2), -QUADRO.y)
	if toque: heroi.alvo += pe(heroi) - p
	for o in coisas:
		var d := o.f - fundo; var s := persp.proj(o.f); var x: float = larg / 2 + (o.x - c[1]) * s; o.material = null; o.visible = d > -14 and d <= raia + 30 and absf(x - larg / 2) < QUADRO.x / 2 + 290 * s
		if o.visible: var n := clampi(roundi(log(minf(1, s)) / log(.965)), 0, 46); o.troca(n, esc[n]); o.position = Vector2(roundf(x), roundf(persp.chao_y(o.f))); o.z_index = ordem(o.f)
	na_tela.assign(coisas.filter(func(o): return o.visible and absf(o.position.x - larg / 2) < larg / 2 + 290)); tampas = []
	for o in na_tela:
		var m: Rect2 = miolos.get(o.tipo, Rect2()); if m.size == Vector2.ZERO: continue
		var e: float = esc[o.nivel]; var q: float = o.F.tam[0] - m.end.x if o.vira else m.position.x; var r: Array = o.F.q[o.nivel]; tampas.append([Rect2(o.position + o.offset + Vector2(q, m.position.y) * e, m.size * e).grow(-2).intersection(Rect2(o.position + o.offset, Vector2(r[2], r[3]))), o.f, o])
	for o in na_tela: var r: Array = o.F.q[o.nivel]; if tampado(Rect2(o.position + o.offset, Vector2(r[2], r[3])), o.f): o.visible = false
	for k in fileiras.size(): var j := ceili((fundo - 12) / VAO_F) + k; fileiras[k].visible = j * VAO_F < fundo + raia + 12; fileiras[k].arruma(j, ordem(j * VAO_F))

# ---------- onde se pisa
func bate(x: float, f: float) -> Coisa:
	for c in celas.get(Vector2i(floori(x / CEL), floori(f / CEL)), []): if Geometry2D.is_point_in_polygon(Vector2(x, f), c.base): return c
	return null
func dentro(p: Vector2) -> Vector2: return p.clamp(Vector2(40, 30), Vector2(mapa.larg - 40, mapa.fundo - 50))
func move(o, dx: float, df: float, _solto: bool) -> bool:        # encosta e escorrega pela parede
	var era := bate(o.x, o.f) != null; var x0: float = o.x; var f0: float = o.f; var q := dentro(Vector2(x0 + dx, f0 + df))
	if o == heroi:                                               # só pisa onde alguma câmera enxerga
		if not filmado(q.x, f0): q.x = x0
		if not filmado(q.x, q.y): q.y = f0
	if era or not bate(q.x, f0): o.x = q.x
	if era or not bate(o.x, q.y): o.f = q.y
	return o.x != x0 or o.f != f0
func barra(a: Vector2, b: Vector2) -> Coisa:                     # primeira coisa no caminho reto
	var n := ceili(a.distance_to(b) / 7.0)
	for i in range(1, n + 1): var p := a.lerp(b, float(i) / n); var c := bate(p.x, p.y); if c: return c
	return null
## Para onde andar agora: reto se der, senão pela quina que faz o caminho mais curto.
func caminho(de: Vector2, ate: Vector2) -> Vector2:
	var meta := de + (ate - de).limit_length(260); var c := barra(de, meta)
	if not c: return ate
	var V: Array = []; var K: Array = []; var livre := func(a: Vector2, b: Vector2) -> bool: return Geometry2D.intersect_polyline_with_polygon([a, b], c.base).is_empty()
	for g in Geometry2D.offset_polygon(c.base, 12.0): for v in g: if not bate(v.x, v.y): V.append(v); K.append(v.distance_to(ate) if livre.call(v, ate) else INF)
	for _n in 3:                                                  # quina que nao ve o alvo passa pela vizinha
		for a in V.size(): for b in V.size(): if a != b and K[b] + V[a].distance_to(V[b]) < K[a] and livre.call(V[a], V[b]): K[a] = K[b] + V[a].distance_to(V[b])
	var melhor := ate; var custo := INF
	for a in V.size(): var k: float = K[a] + de.distance_to(V[a]); if k < custo and de.distance_to(V[a]) > 3 and livre.call(de, V[a]): custo = k; melhor = V[a]
	return melhor

# ---------- tiro: o laser sai do cano e entra na mata até o ponto escolhido
func tapa(p: Vector2) -> Coisa:                                  # a coisa mais perto pintada nesse ponto da tela, daqui para o fundo
	var m: Coisa = null
	for c in coisas: if c.visible and c.f > heroi.f and (m == null or c.f < m.f) and c.tem_ponto(p, esc[c.nivel]): m = c
	return m
func coberto(z) -> bool: var c := tapa(pe(z) - Vector2(0, 45 * persp.escala(z.f))); return c != null and c.f < fundo_visto(z)
func raio() -> Dictionary:
	var c := heroi.cano(); var alvo := heroi.alvo; var vivos := zumbis.filter(func(z): return z.visible); vivos.sort_custom(func(a, b): return a.f < b.f); var parede := tapa(alvo); var z1 = null
	for z in vivos: if z.parte(alvo) != "" and not (parede and parede.f < fundo_visto(z)): z1 = z; break
	var f1 := fundo + 900; var no_chao := alvo.y > persp.horizonte + 20
	if z1: f1 = z1.f
	elif parede: f1 = parede.f
	elif no_chao: f1 = clampf(persp.fundo_de(alvo.y), fundo - 60, fundo + 900)
	var s0 := persp.proj(heroi.f); var s1 := persp.proj(f1); var r := c.duplicate(); r.z = null; r.parte = ""; r.chao = false; r.parede = null
	var ate: Vector2 = c.boca + c.u * c.n; var cx := Rect2(c.boca, Vector2.ZERO).expand(ate).grow(4); var perto: Array = []     # só o que pode cruzar a linha
	for o in coisas: if o.visible and o.f > heroi.f + 3 and o.f < f1 - 3: var rr: Array = o.F.q[o.nivel]; if Rect2(o.position + o.offset, Vector2(rr[2], rr[3])).intersects(cx): perto.append([o, persp.proj(o.f)])
	for n in range(1, ceili(c.n) + 1):
		var p: Vector2 = c.boca + c.u * n; var s: float = lerpf(s0, s1, n / c.n)
		for z in vivos:
			if absf(persp.proj(z.f) - s) < .035:
				var q: String = z.parte(p)
				if q != "": r.fim = p; r.z = z; r.parte = q; r.f = z.f; return r
		if n % 2 == 0: for o in perto: if s <= o[1] and o[0].tem_ponto(p, esc[o[0].nivel]): r.fim = p; r.parede = o[0]; r.f = o[0].f; return r
	r.fim = ate; r.f = f1
	if z1 and r.fim.distance_to(alvo) < 4: r.z = z1; r.parte = z1.parte(alvo)
	else: r.parede = parede; r.chao = parede == null and no_chao
	return r

func disparo(r: Dictionary) -> void:
	var H := heroi; clarao = .075; linha = r.duplicate(); linha.t = .05; toca("tiro", r.boca, 2); capsula(r)
	for z in zumbis: z.escuta(Vector2(H.x, H.f), 680.0)
	for i in 6: solta(r.boca + r.u * i, H.f, Vector2(r.u.x * randf_range(5, 30), randf_range(4, 18) - r.u.y * 14), randf_range(.35, .9), ["a4b4a2", "b5c6b3"][i % 2], -14.0)
	if r.z:
		var z: Zumbi = r.z; var lado := 1 if pe(z).x >= pe(H).x else -1; var forte: bool = r.parte == "cabeca"; toca("acerta", r.fim)
		respinga(r.fim, 18 if forte else 10, ["7b3c3c", "4a1a1c", "934a4c"], lado, 90 if forte else 62, z.f)
		z.vida -= {cabeca = 9.0, tronco = 1.0, perna = .7}[r.parte]; z.atento = true; z.para = 0; z.d = -lado
		if z.vida <= 0: derruba(z, r)
		else:
			z.dor = .5 if r.parte == "perna" else .34; z.bote = 0; z.empurrao = Vector2(z.x - H.x, z.f - H.f).normalized() * fisica.recuo_zumbi
			if r.parte == "perna": z.vel *= .7
		return
	for c in corpos:                                              # quem já caiu também leva o tranco
		if absf(c.f - r.f) < 60 and c.leva_tiro(r.fim, r.u): toca("acerta", r.fim); respinga(r.fim, 8, ["7b3c3c", "4a1a1c"], signf(r.u.x), 50, c.f); return
	if r.parede:                                                  # lasca do material: madeira, lata ou pedra
		var t: String = r.parede.tipo; toca("acerta", r.fim, -8); respinga(r.fim, 9, ["a3a395", "847c73", "e5d0a9"] if t in ["carro", "silo"] else ["847c73", "636463"] if t == "poco" else ["8c6b4a", "a47254", "33231c"], 0, 55, r.f)
	elif r.chao: poeira(r.fim, r.f, 9, 55)

func barulho(o, longe: float) -> void: for z in zumbis: z.escuta(Vector2(o.x, o.f), longe)
func leva_soco(z: Zumbi, lado: int, golpe: int) -> void:
	var s := persp.escala(z.f); var onde := pe(z) - Vector2(lado * 4, (16 if z.rasteja else 66) * s); toca("soco", onde, 3); respinga(onde, 5 + golpe * 5, ["7b3c3c", "4a1a1c", "934a4c"], lado, 50, z.f)
	z.vida -= .8 + golpe * .8; z.atento = true; z.para = 0; z.bote = 0; z.d = -lado; z.dor = .34 + golpe * .12; z.empurrao = Vector2(lado * fisica.forca_soco * (1 + golpe * .35), 0)
	if z.vida <= 0: derruba(z, {parte = "tronco", u = Vector2(lado, -.25), fim = onde})

func derruba(z: Zumbi, r: Dictionary) -> void:
	mortos += 1; zumbis.erase(z); var o = info.ossos[z.q]
	if o == null: o = info.ossos[int(info.z.ferido + info.z.nferido) - 1]                              # estava de frente ou de costas: cai de lado
	var c := Corpo.new(); $Gente.add_child(c); c.monta(self, "zumbi", z.x, z.f, z.d, o); c.lado_queda = 1 if r.u.x >= 0 else -1; c.empurra({cabeca = 7, tronco = 6, perna = 4}[r.parte], r.u); corpos.append(c); z.queue_free()
	pocas.append({c = c, t = 0.0})
	if corpos.size() > 14: var v = corpos.pop_front(); pocas = pocas.filter(func(p): return p.c != v); v.queue_free()

func homem_cai(lado: int) -> void:
	var c := Corpo.new(); $Gente.add_child(c); c.monta(self, "homem", heroi.x, heroi.f, heroi.d, Corpo.HOMEM, Vector2(lado * 45, -25)); corpos.append(c)
	await get_tree().create_timer(1.8).timeout; morreu.emit(mortos)

func capsula(r: Dictionary) -> void:
	capsulas.append({x = coluna(r.boca.x - heroi.d * 8, heroi.f), f = heroi.f, h = (persp.chao_y(heroi.f) - r.boca.y) / persp.proj(heroi.f), v = Vector2(-heroi.d * randf_range(20, 45), randf_range(70, 110)), a = 0.0, t = 6.0, parou = false})

# ---------- os zumbis vagam pelo mapa inteiro; quando um cai, outro aparece longe da vista
func nasce(na_tela := false) -> Zumbi:
	var z := Zumbi.new(); z.mundo = self; z.Z = info.z; z.a = randf_range(0, 30); z.vel = randf_range(24, 34) + minf(10, mortos * .4); z.geme = randf_range(.5, 6); z.rasteja = randf() < .18
	for _i in 80:
		var i := atual if na_tela else randi() % int(mapa.cameras.size()); var c: Array = mapa.cameras[i]; z.f = clampf(c[2] + randf_range(0, raia), 40, mapa.fundo - 60); z.x = clampf(c[1] + randf_range(-1, 1) * (MEIA - 20) / (persp.profundidade / (persp.profundidade + z.f - c[2])), 50, mapa.larg - 50)
		var k := Vector2(z.x, z.f).distance_to(Vector2(heroi.x, heroi.f)); if not bate(z.x, z.f) and (k > 280 if na_tela else folga(atual, z.x, z.f) < -30 and k > 380): break
	if z.rasteja: z.vel = randf_range(15, 21); z.vida = 3; z.q = int(info.z.rasteja)
	$Gente.add_child(z); zumbis.append(z); return z

## Entre dois passos da física a tela mostra a posição do meio, para o andar não engasgar em monitor de qualquer velocidade.
func volta_real() -> void:
	for o in zumbis + [heroi]:
		if o.x == o.vx and o.f == o.vf: o.x = o.xr; o.f = o.fr
		o.xa = o.x; o.fa = o.f
func suaviza() -> void:
	var k := Engine.get_physics_interpolation_fraction()
	for o in zumbis + [heroi]:
		if o.x != o.vx or o.f != o.vf: o.xr = o.x; o.fr = o.f
		if (not o.visible or absf(o.xr - o.xa) + absf(o.fr - o.fa) > 12): o.xa = o.xr; o.fa = o.fr
		o.x = lerpf(o.xa, o.xr, k); o.f = lerpf(o.fa, o.fr, k); o.vx = o.x; o.vf = o.f

func _physics_process(dt: float) -> void:
	volta_real()
	if parado: return
	tempo += dt; var H := heroi; H.passo(dt, direcao)
	conta += 1
	for i in range(zumbis.size() - 1, -1, -1):                   # quem está fora da tela pensa uma vez a cada 6 quadros, com passo 6 vezes maior
		var z: Zumbi = zumbis[i]
		if z.visible or z.atento: z.passo(dt)
		elif (conta + i) % 6 == 0: z.passo(dt * 6)
	if comecou and not H.morto:
		onda -= dt
		if onda < 0 and zumbis.size() < QUANTOS: nasce(); onda = 5.0
	for p in pocas: if p.c.bateu: p.t += dt
	for i in range(gotas.size() - 1, -1, -1):
		var g: Dictionary = gotas[i]; g.v.y -= g.g * dt; g.x += g.v.x * dt; g.h += g.v.y * dt; g.t -= dt
		if g.h < 0: g.h = 0.0; g.v = Vector2.ZERO
		if g.t < 0: gotas.remove_at(i)
	for i in range(capsulas.size() - 1, -1, -1):
		var b: Dictionary = capsulas[i]; b.t -= dt
		if not b.parou:
			b.v.y -= fisica.gravidade * dt; b.x += b.v.x * dt; b.h += b.v.y * dt; b.a += b.v.x * .3 * dt
			if b.h <= 0:
				b.h = 0.0
				if b.v.y < -40: toca("capsula", pe(b), -14)
				b.v *= Vector2(.6, -fisica.quique_capsula); b.parou = absf(b.v.y) < 12
		if b.t < 0: capsulas.remove_at(i)
	clarao -= dt
	if linha: linha.t -= dt; if linha.t < 0: linha = {}
	corte -= dt
	if folga(atual, H.x, H.f) <= 0: var i := camera_de(H.x, H.f); if i >= 0: filma(i)

func _process(_dt: float) -> void:
	suaviza()
	for o in zumbis + corpos + [heroi]: o.arruma()
	arruma_coisas(); arruma_nevoa()
	var foco := pe(heroi); $Escuro.size = Vector2(larg, alt); $Escuro.position.y = -sobra; $Escuro.visible = clima.escuridao > 0; var E: ShaderMaterial = $Escuro.material
	E.set_shader_parameter("tela", Vector2(larg, alt)); E.set_shader_parameter("foco", Vector2(lerpf(larg / 2, foco.x, .6), foco.y + sobra - 55)); E.set_shader_parameter("raio", clima.alcance_da_vista); E.set_shader_parameter("forca", clima.escuridao * (1.0 - clima.clarao_do_tiro if clarao > 0 else 1.0))
	vez = 1 - vez; $Pocas.queue_redraw(); $Efeitos.queue_redraw(); [$ArPerto, $ArLonge][vez].queue_redraw()                            # poeira: uma camada por quadro

func arruma_coisas() -> void:                                    # atrás de uma coisa grande abre só um vão em volta do homem; o cenário fica como está
	var h := pe(heroi); var hf := fundo_visto(heroi); var e := persp.escala(heroi.f); var corpo := Rect2(h - Vector2(13, 86) * e, Vector2(26, 78) * e)
	vao.set_shader_parameter("homem", $Coisas.to_global(h - Vector2(0, 44) * e).round()); vao.set_shader_parameter("raio", Vector2(24, 54) * e)
	for c in na_tela:
		if c.visible: var r: Array = c.F.q[c.nivel]; c.material = vao if c.f < hf and Rect2(c.position + c.offset, Vector2(r[2], r[3])).intersects(corpo) else null

func arruma_nevoa() -> void:                                     # bancos de neblina parados em cada distância; só o vento mexe neles
	for k in nevoas.size():
		var f := fundo + 28 + k * 62.0; var j := k + atual * 3; var s := persp.proj(f); var n := nevoas[k]; var alta := roundf((58 + 26 * (j % 3)) * s) + 6; n.size = Vector2(larg, alta); n.position = Vector2(0, roundf(persp.chao_y(f)) - alta * .72); n.z_index = ordem(f); n.visible = clima.nevoa > 0
		var m: ShaderMaterial = n.material; m.set_shader_parameter("tam", n.size); m.set_shader_parameter("onde", Vector3(cam_x + larg / 2, j * 7.3, s)); m.set_shader_parameter("tempo", tempo); m.set_shader_parameter("vento", clima.vento); m.set_shader_parameter("forca", clima.nevoa * (.75 if k == 0 else 1.0))

# ---------- desenho
func quadro(o: CanvasItem, nome: String, n: int, i: int, p: Vector2, pe_em: Vector2, lado: int) -> void:
	var e: float = info.escalas[n]; var q: Array = quadros[nome + str(n)][i]; if q[2] == 0: return
	o.draw_set_transform(p, 0, Vector2(lado, 1)); o.draw_texture_rect_region(arte[nome + str(n)], Rect2(q[4] - roundi(pe_em.x * e), q[5] - roundi(pe_em.y * e), q[2], q[3]), Rect2(q[0], q[1], q[2], q[3])); o.draw_set_transform(Vector2.ZERO)
func sombra(o, dx: float, s: float, l: float) -> void:
	for k in [[1.0, 0], [.8, 1], [.5, 2]]: o.draw_rect(Rect2(roundf(dx - l * k[0] * s / 2), k[1], roundf(l * k[0] * s), 1), Color("8c6b4a" if na_estrada(o.x, o.f) else "425359" if s > .6 else "647571"))
func solta(p: Vector2, f: float, v: Vector2, t: float, cor: String, g: float) -> void: gotas.append({x = coluna(p.x, f), f = f, h = maxf(0, (persp.chao_y(f) - p.y) / persp.proj(f)), v = v, t = t, c = Color(cor), g = g})
func respinga(p: Vector2, n: int, cores: Array, lado: float, forca: float, f: float) -> void:
	for i in n: solta(p, f, Vector2(lado * randf_range(.2, 1) * forca + randf_range(-18, 18), randf_range(-forca * .2, forca)), randf_range(.25, .7), cores[i % cores.size()], fisica.gravidade * .4)
func poeira(p: Vector2, f: float, n: int, forca := 16.0) -> void: respinga(p, n, ["e5d0a9", "d3b48a"] if na_estrada(coluna(p.x, f), f) else ["8ea193", "70857d", "544233"], 0, forca, f)
func bafo(o) -> void:
	if o.vista == "costas" and o.mira <= 0 or o.mira > 0 and o.mirando == "costas": return
	var l := float(o.d) if o.mira > 0 and o.mirando == "lado" or o.mira <= 0 and o.vista == "lado" else 0.0
	for i in 7: solta(pe(o) + Vector2(l * 7, -78), o.f, Vector2(l * randf_range(6, 15) + clima.vento * .3 + randf_range(-3, 3), randf_range(1, 6)), randf_range(.5, 1.2), ["d3dcc0", "b5c6b3"][i % 2], -5.0)

# cinza e folha seca presas no mapa: o vento leva, a camera passa por elas
var ar_de := -1.0; var ar_camada := [[], []]
func monta_ar() -> void:
	var R := RandomNumberGenerator.new(); R.seed = 3
	for i in 640: ar.append([R.randf() * 1500, R.randf() * 460, R.randf() * 230, R.randf_range(.6, 1.5), i % 6 == 0, R.randf() * TAU])
func desenha_ar(E: Node2D, qual: int) -> void:
	if ar_de != fundo:                                           # separa perto e longe só quando troca a tela
		ar_de = fundo; ar_camada = [[], []]
		for i in ar.size(): ar_camada[1 if fposmod(ar[i][1] - fundo, 460.0) - 30.0 > 130 else 0].append(i)
	for i in ar_camada[qual]:
		if i >= int(ar.size() * clima.particulas): break
		var p: Array = ar[i]; var f := fposmod(p[1] - fundo, 460.0) - 30.0
		var s := persp.profundidade / (persp.profundidade + f); var x := fposmod(p[0] + tempo * clima.vento * p[3] * (1.6 if p[4] else 1.0) + sin(tempo * .9 + p[5]) * 9 - cam_x, 1500.0) - 750 + 0.0
		var h := fposmod(p[2] - tempo * (17.0 if p[4] else 5.0) * p[3] + sin(tempo * .6 + p[5]) * 6, 230.0); var q := Vector2(larg / 2 + x * s, persp.horizonte + (persp.chao - persp.horizonte) * s - h * s).round()
		if q.x < 0 or q.x > larg: continue
		if p[4]: var g := int(tempo * 5 * p[3] + p[5] * 3) % 4; E.draw_rect(Rect2(q, Vector2([3, 2, 1, 2][g], [1, 2, 3, 2][g]) if s > .7 else Vector2(2, 1)), Color(["8c6b4a", "5b3c24", "a47254"][i % 3]))      # folha rodando
		else: E.draw_rect(Rect2(q, Vector2(2, 1) if s > .85 and i % 3 == 0 else Vector2.ONE), Color("d3dcc0" if i % 4 else "425359"))

func desenha_pocas() -> void:
	for p in pocas:
		var c: Corpo = p.c; if p.t <= 0 or not c.visible: continue
		var e := c.longe(); var y := roundf(persp.chao_y(c.f)) + 1; var w := roundf((8 + 34 * minf(1, p.t / 5)) * e); var x := roundf(c.posicao(6).x - w / 2); var E := $Pocas
		E.draw_rect(Rect2(x, y, w, 2), Color("7b3c3c")); E.draw_rect(Rect2(x + 5 * e, y - 1, maxf(1, w - 13 * e), 4), Color("7b3c3c")); E.draw_rect(Rect2(x + 4 * e, y, maxf(2, w - 16 * e), 1), Color("934a4c"))
func desenha_efeitos() -> void:
	var E := $Efeitos; var H := heroi; var r := {}
	for b in capsulas: var s := persp.proj(b.f); E.draw_set_transform((pe(b) - Vector2(0, b.h * s)).round(), snappedf(b.a, PI / 4)); E.draw_rect(Rect2(-1, -1, 2, 1), Color("a47254"))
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
	for g in gotas: var s := persp.proj(g.f); E.draw_rect(Rect2((pe(g) - Vector2(0, g.h * s)).round(), Vector2(2, 1) if g.g > 0 else Vector2(1 + int(g.t * 3) % 2, 1)), g.c)
	if grade: desenha_grade(E)
	if sobra > QUADRO.y: E.draw_rect(Rect2(0, -sobra, larg, sobra - QUADRO.y), Color("22242b"))
	if corte > 0: E.draw_rect(Rect2(0, -sobra, larg, alt), Color("17141f"))                     # um instante preto no corte
	if H.dor > .6: E.draw_rect(Rect2(0, -sobra, larg, alt), Color("7b3c3c", .35))
	if not H.morto and (not toque or r): reticulo(E, r)
func reticulo(E: CanvasItem, r: Dictionary) -> void:            # fecha quando o laser está em cima de alguém
	var p := heroi.alvo.round(); var a := (2 if r and r.z else 4) + roundi(heroi.coice * 4)
	for k in [[Color("17141f"), 1], [Color("fcccc5"), 0]]:
		for q in [-a - 4, a + 1]: E.draw_rect(Rect2(p.x + q - k[1], p.y - k[1], 4 + 2 * k[1], 1 + 2 * k[1]), k[0]); E.draw_rect(Rect2(p.x - k[1], p.y + q - k[1], 1 + 2 * k[1], 4 + 2 * k[1]), k[0])
func desenha_grade(E: CanvasItem) -> void:
	E.draw_rect(Rect2(0, persp.horizonte, larg, 1), Color("fcccc5", .8)); var f0 := ceili(fundo / 30) * 30
	for f in range(f0, f0 + 390, 30):
		var y := roundf(persp.chao_y(f)); var s := persp.escala(f); E.draw_rect(Rect2(0, y, larg, 1), Color("fcccc5", .55)); E.draw_rect(Rect2(6 + (f - f0) / 30.0 * 9, y - 88 * s, 3, 88 * s), Color(LASER, .8))        # barra = altura de um homem ali
	for c in coisas:
		if c.visible: var l := PackedVector2Array(); for p in c.base: l.append(pe({x = p.x, f = p.y})); l.append(l[0]); E.draw_polyline(l, LASER)

# ---------- som, com lado e distância
var vaga_som := 0
func toca(nome: String, onde: Vector2, db := 0.0) -> void:
	if mudo: return
	var p: AudioStreamPlayer2D = $Sons.get_child(vaga_som % $Sons.get_child_count()); vaga_som += 1; p.stream = sons[nome]; p.global_position = Vector2(clampf(onde.x, -200, larg + 200), alt / 2); p.volume_db = db - 4; p.play()
