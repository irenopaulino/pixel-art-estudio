class_name Zumbi extends Node2D
## Vaga pelo mapa. Vem quando vê o homem ou escuta tiro; perde o rastro se ele some. Quando morre vira um Corpo.

const VE := 270.0
const PERDE := 620.0
var mundo; var x := 0.0; var f := 0.0; var d := 1; var a := 0.0; var vel := 28.0; var vida := 4.0; var dor := 0.0; var bote := 0.0; var q := 27; var geme := 1.0
var rasteja := false; var idade := 0.0; var lateral := false; var empurrao := Vector2.ZERO
var atento := false; var alvo := Vector2.ZERO; var rumo := Vector2.ZERO; var pensa := 0.0; var para := 0.0; var preso := 0.0; var atalho := 0.0

func escuta(onde: Vector2, longe: float) -> void:
	if not atento and Vector2(x, f).distance_to(onde) < longe: alvo = onde + Vector2(randf_range(-60, 60), randf_range(-40, 40)); para = 0; pensa = 0

func passo(dt: float) -> void:
	idade += dt; var H = mundo.heroi; var eu := Vector2(x, f); var ele := Vector2(H.x, H.f); var k := eu.distance_to(ele)
	if empurrao.length() > .5: mundo.move(self, empurrao.x * dt, empurrao.y * dt, true); empurrao *= exp(-mundo.fisica.freio_recuo * dt)
	geme -= dt
	if geme < 0:
		geme = randf_range(3.5, 8)
		if k < 620: mundo.toca("geme" + str(randi() % 3), mundo.pe(self) - Vector2(0, 50), lerpf(-24, -3, clampf(1 - k / 620, 0, 1)))
	if dor > 0:
		dor -= dt
		if not rasteja: q = 20 if dor > .17 else 21
		return
	if bote > 0:
		var antes := bote; bote -= dt; var u := 1 - bote / .8
		if rasteja: q = 59 + int(u * 16) % 16
		else: q = 16 if u < .4 else 17 if u < .55 else 18 if u < .8 else 19
		if antes > .34 and bote <= .34 and absf(H.x - x) < 42 and absf(H.f - f) < 26: H.apanha(d)
		return
	if H.morto: atento = false
	elif k < VE: atento = true
	elif k > PERDE: atento = false
	if atento and absf(ele.x - x) < 34 and absf(ele.y - f) < 16:
		bote = .8; d = int(signf(ele.x - x)) if ele.x != x else d
		if not rasteja: q = 16
		return
	if atento: alvo = ele - Vector2((signf(ele.x - x) if ele.x != x else float(d)) * 24, 0)
	elif eu.distance_to(alvo) < 14 or alvo == Vector2.ZERO:         # sem rastro: fica parado um tempo e vaga por perto
		para = randf_range(1.5, 6); alvo = mundo.dentro(eu + Vector2(randf_range(-220, 220), randf_range(-120, 120)))
		if mundo.camera_de(alvo.x, alvo.y) < 0: alvo = eu         # nao vaga para onde nenhuma camera ve
	if para > 0:
		para -= dt
		if not rasteja and q < 27: q = 0
		return
	pensa -= dt; atalho -= dt
	if pensa <= 0 and atalho <= 0: pensa = randf_range(.2, .35); rumo = mundo.caminho(eu, alvo)
	var v := vel * dt * (1.0 if atento else .55); var p := (rumo - eu).normalized() * v
	for o in mundo.zumbis:
		if o != self and Vector2(o.x - x - p.x * 6, o.f - f - p.y * 6).length() < 13 and Vector2(o.x - H.x, o.f - H.f).length() < k:
			if q > 15 and q < 27: q = 0
			return
	if not mundo.move(self, p.x, p.y, true): preso += dt
	else: preso = maxf(0, preso - dt * .5)
	if preso > .4:                                               # travou numa quina: sai de lado um instante e pensa de novo
		preso = 0; atalho = .7; rumo = eu + Vector2(randf_range(-1, 1), randf_range(-1, 1)).normalized() * 90
		if not atento: alvo = eu
	a += v; var i := int(a / (24.0 if rasteja else 30.0) * 16) % 16
	if absf(p.x) > .15 * v: d = int(signf(p.x))
	lateral = rasteja or absf(p.x) > absf(p.y) * (.7 if lateral else 1.1)
	if not lateral: d = 1
	q = (59 if rasteja else 0 if lateral else 27 if p.y < 0 else 43) + i

## Cabeça, tronco e pernas seguem o quadro que está na tela. Devolve "" se o ponto não pega.
func parte(ponto: Vector2) -> String:
	var s: float = mundo.persp.escala(f); var c: Array = mundo.info.juntas[q]; var p: Vector2 = ponto - mundo.pe(self); p = Vector2(p.x * d, p.y) / s
	if p.distance_squared_to(Vector2(c[0], c[1])) < 50: return "cabeca"
	var o := Vector2(c[2], c[3]); var b := Vector2(c[4], c[5])
	if p.distance_squared_to(Geometry2D.get_closest_point_to_segment(p, b, o)) < 56: return "tronco"
	if rasteja: return "perna" if p.x < b.x and p.x > -44 and p.y > -10 and p.y < 2 else ""
	return "perna" if p.y > b.y and p.y < 0 and absf(p.x - b.x - 2) < 9 else ""

func arruma() -> void:
	var p: Vector2 = mundo.pe(self); position = p.round(); visible = mundo.na_vista(p, f)
	if not visible: return
	var e: float = mundo.persp.escala(f); z_index = mundo.ordem(mundo.fundo_visto(self)); visible = not mundo.tampado(Rect2(p - Vector2(40, 90) * e, Vector2(80, 92) * e), f)
	if visible: queue_redraw()

func _draw() -> void:
	var n: int = mundo.mais_perto(mundo.persp.escala(f), 17); mundo.sombra(self, 0.0 if rasteja else 3.0 * d, mundo.info.escalas[n], 60 if rasteja else 34)
	mundo.quadro(self, "zumbi", n, q, Vector2.ZERO, Vector2(60, 100), d)
