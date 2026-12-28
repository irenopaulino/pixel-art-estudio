class_name Zumbi extends Node2D
## Ronda entre as árvores, vem para cima, ataca. Quando morre vira um Corpo.

var mundo; var x := 0.0; var f := 0.0; var d := 1; var a := 0.0; var vel := 28.0; var vida := 4.0; var dor := 0.0; var bote := 0.0; var q := 27; var geme := 1.0
var rasteja := false; var idade := 0.0; var solto := 0.0; var rumo := 0.0; var desvia := 0.0; var lado := 1; var lateral := false; var empurrao := Vector2.ZERO

func passo(dt: float) -> void:
	idade += dt; var H = mundo.heroi
	if empurrao.length() > .5: mundo.move(self, empurrao.x * dt, empurrao.y * dt, true); empurrao *= exp(-mundo.fisica.freio_recuo * dt)
	var hx: float = H.x - x; var hf: float = H.f - f; var k := Vector2(hx, hf).length()
	geme -= dt
	if geme < 0: geme = randf_range(3.5, 8); mundo.toca("geme" + str(randi() % 3), mundo.pe(self) - Vector2(0, 50), lerpf(-16, -3, clampf(1 - k / 330, 0, 1)))
	if dor > 0:
		dor -= dt
		if not rasteja: q = 20 if dor > .17 else 21
		return
	if bote > 0:
		var antes := bote; bote -= dt; var u := 1 - bote / .8
		if rasteja: q = 59 + int(u * 16) % 16
		else: q = 16 if u < .4 else 17 if u < .55 else 18 if u < .8 else 19
		if antes > .34 and bote <= .34 and absf(hx) < 42 and absf(hf) < 26: H.apanha(d)
		return
	if H.morto: return
	if absf(hx) < 34 and absf(hf) < 16:
		bote = .8; d = int(signf(hx)) if hx != 0 else d
		if not rasteja: q = 16
		return
	var ronda := solto > 0 and f > 90
	var tx: float = H.x + rumo - x if ronda else hx - (signf(hx) if hx != 0 else float(d)) * 24; var tf := -40.0 if ronda else hf
	if desvia > 0:                                               # contorna a cabana: anda rente a parede ate ter passagem, depois desce
		desvia -= dt; f -= 3; var tapado: bool = mundo.no_pe(self); f += 3
		tx = lado * 100.0 if tapado else lado * 12.0; tf = 0.0 if tapado else -100.0
		if f < 32: desvia = 0
	var v := vel * dt; var p := Vector2(tx, tf).normalized() * v; solto -= v
	for o in mundo.zumbis:
		if o != self and Vector2(o.x - x - p.x * 6, o.f - f - p.y * 6).length() < 13 and Vector2(o.x - H.x, o.f - H.f).length() < k:
			if q > 15 and q < 27: q = 0
			return
	var f0 := f; var x0 := x; mundo.move(self, p.x, p.y, true)
	if f == f0 and absf(p.y) > .1 * v and desvia <= 0: desvia = 12; lado = 1 if mundo.pe(self).x + mundo.cam_x > 546 else -1
	elif desvia > 0 and f == f0 and x == x0: f += v          # encostou na quina: recua um passo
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

func arruma(cam: float) -> void:
	var p: Vector2 = mundo.pe(self); position = p.round(); z_index = mundo.ordem(p.y, p.x + cam); modulate.a = minf(1, idade / 1.6) if f > 200 else 1.0; queue_redraw()

func _draw() -> void:
	var n: int = mundo.mais_perto(mundo.persp.escala(f), 13)
	if z_index == mundo.Z_TRILHA: mundo.sombra(self, 0.0 if rasteja else 3.0 * d, mundo.info.escalas[n], 60 if rasteja else 34)
	mundo.quadro(self, "zumbi", n, q, Vector2.ZERO, Vector2(60, 100), d)
