class_name Corpo extends Node2D
## Corpo mole: dez peças de verdade (RigidBody2D) presas por juntas (PinJoint2D), com chão próprio na distância em que caiu.
## A conta é feita no tamanho cheio, com o pé em (0, 0); só na hora de desenhar entram o lugar no mapa e a distância. Por isso as peças ficam invisíveis.

const MEDIDAS := {
	zumbi = {braco = [13.0, 13.0], perna = [21.0, 21.0], tronco = 31.0},
	homem = {braco = [15.0, 12.5], perna = [20.4, 22.8], tronco = 23.0}}
# peça, em quem está presa, dobra mínima e máxima (graus, olhando para a direita), peso, meia largura
const PECAS := [
	["braco", 0, 6, -175, 70, .8, 2.4], ["braco", 1, 0, -140, 4, .6, 2.0], ["perna", 0, 6, -105, 25, 2.0, 3.6], ["perna", 1, 2, -3, 130, 1.4, 2.8],
	["perna", 0, 6, -105, 25, 2.0, 3.6], ["perna", 1, 4, -3, 130, 1.4, 2.8], ["tronco", 0, -1, 0, 0, 6.0, 4.6], ["cabeca", 0, 6, -50, 45, 1.6, 5.0],
	["braco", 0, 6, -175, 70, .8, 2.4], ["braco", 1, 8, -140, 4, .6, 2.0]]
const HOMEM := [-1, -70, 0, -47, 1, -77, 0, -55, 2, -42.5, .5, -26.6, 0, -4, .5, -26.6, 0, -4, 0, -55, 2, -42.5, 0]
static var vaga := 0

var mundo; var tipo := "zumbi"; var x := 0.0; var f := 0.0; var d := 1; var s := 1.0; var y0 := 0.0
var pecas: Array[RigidBody2D] = []; var idade := 0.0; var bateu := false; var camada := 1; var pistola: RigidBody2D; var lado_queda := 0; var virou := 0

func monta(m, qual: String, onde_x: float, fundo: float, lado: int, ossos: Array, vel := Vector2.ZERO) -> void:
	lado_queda = int(signf(vel.x)) if vel.x != 0 else -lado
	mundo = m; tipo = qual; x = onde_x; f = fundo; d = lado; var base := Vector2.ZERO
	camada = 1 << (vaga % 30); vaga += 1
	var solo := StaticBody2D.new(); var reta := CollisionShape2D.new(); reta.shape = WorldBoundaryShape2D.new(); solo.add_child(reta)
	solo.collision_layer = camada; solo.collision_mask = 0; solo.top_level = true; solo.position = Vector2(0, y0 + 1.0); solo.physics_material_override = material(m.fisica.quique); add_child(solo)
	var P := func(i: int) -> Vector2: return base + Vector2(ossos[i * 2] * d, ossos[i * 2 + 1]) * s
	var M: Dictionary = MEDIDAS[tipo]
	var dirs := [P.call(3) - P.call(0), P.call(4) - P.call(3), P.call(5) - P.call(1), P.call(6) - P.call(5), P.call(7) - P.call(1), P.call(8) - P.call(7), P.call(1) - P.call(0), Vector2.DOWN.rotated(deg_to_rad(ossos[22]) * d), P.call(9) - P.call(0), P.call(10) - P.call(9)]
	pecas.resize(10)
	for i in [6, 7, 0, 1, 2, 3, 4, 5, 8, 9]:                      # tronco primeiro: o resto pendura nele
		var q: Array = PECAS[i]; var dir: Vector2 = dirs[i].normalized(); var giro := atan2(-dir.x, dir.y)
		var comp: float = (M.tronco if i == 6 else 10.0 if i == 7 else M[q[0]][q[1]]) * s
		var onde: Vector2 = P.call(0)
		if i == 7: onde = P.call(2)
		elif q[1] == 1: var pai := pecas[q[2]]; onde = pai.position + Vector2(0, M[q[0]][0] * s).rotated(pai.rotation)
		elif q[0] == "perna": onde = pecas[6].position + Vector2(0, (M.tronco - 1.0) * s).rotated(pecas[6].rotation)
		var b := peca(onde, giro, comp, q[6] * s, q[5], i == 7); pecas[i] = b; b.linear_velocity = vel
		if q[2] >= 0:
			var j := PinJoint2D.new(); j.top_level = true; j.position = onde; add_child(j); j.node_a = j.get_path_to(pecas[q[2]]); j.node_b = j.get_path_to(b)
	if tipo == "homem": pistola = peca(P.call(10), 0.0, 4.0 * s, 2.0 * s, .5, false); pistola.linear_velocity = vel + Vector2(d * 40, -60) * s; pistola.angular_velocity = d * 7.0

func material(q: float) -> PhysicsMaterial:
	var p := PhysicsMaterial.new(); p.friction = mundo.fisica.atrito; p.bounce = q; return p

func peca(onde: Vector2, giro: float, comp: float, raio: float, peso: float, cabeca: bool) -> RigidBody2D:
	var b := RigidBody2D.new(); b.top_level = true; b.visible = false; b.position = onde; b.rotation = giro; b.mass = peso; b.collision_layer = 0; b.collision_mask = camada
	b.gravity_scale = 0.0; b.linear_damp = mundo.fisica.amortece * .25; b.angular_damp = mundo.fisica.amortece; b.physics_material_override = material(mundo.fisica.quique); b.can_sleep = false
	var c := CollisionShape2D.new()
	if cabeca: c.shape = CircleShape2D.new(); c.shape.radius = raio; c.position = Vector2(0, -7.0 * s)
	else: c.shape = CapsuleShape2D.new(); c.shape.radius = raio; c.shape.height = maxf(comp + raio, raio * 2.0); c.position = Vector2(0, comp / 2.0)
	b.add_child(c); add_child(b); return b

func todas() -> Array: return pecas + [pistola] if pistola else pecas

func _physics_process(dt: float) -> void:
	idade += dt
	if pecas[6].freeze: return
	var F: Fisica = mundo.fisica; var anda := 0.0
	for b in todas(): b.apply_central_force(Vector2(0, F.gravidade * s * b.mass)); anda = maxf(anda, b.linear_velocity.length())
	for i in 10:                                                  # junta que passou do limite do osso é empurrada de volta
		var q: Array = PECAS[i]
		if q[2] < 0: continue
		var pai := pecas[q[2]]; var b := pecas[i]; var a := wrapf(b.rotation - pai.rotation, -PI, PI) * d; var passa := 0.0
		var solta := deg_to_rad(virou * 35.0)                     # quem travou de joelhos vai afrouxando ate deitar
		if a < deg_to_rad(q[3]) - solta: passa = a - deg_to_rad(q[3]) + solta
		elif a > deg_to_rad(q[4]) + solta: passa = a - deg_to_rad(q[4]) - solta
		if passa != 0.0:
			var w := (b.angular_velocity - pai.angular_velocity) * d; var alvo := -clampf(passa, -1.2, 1.2) * F.firmeza_junta
			var muda := (alvo - w) * minf(1.0, F.firmeza_junta * dt) * d; var parte := b.mass / (b.mass + pai.mass); b.angular_velocity += muda * (1.0 - parte); pai.angular_velocity -= muda * parte
	var tr := pecas[6]; if idade > 1.3 * (virou + 1) and virou < 4 and absf(cos(tr.rotation)) > .55: virou += 1; lado_queda = -lado_queda     # travou sentado: cai para o outro lado
	var tomba := Vector2(lado_queda * F.gravidade * s * tr.mass * F.desmaio * cos(tr.rotation), 0)
	if idade > .25: tr.apply_force(tomba); tr.apply_force(-tomba, Vector2(0, 31.0 * s).rotated(tr.rotation))
	if not bateu and pecas[6].position.y + 9.0 * s > y0 - 6.0 * s: bateu = true; mundo.toca("corpo", posicao(6)); mundo.poeira(posicao(6), f, 6)
	if idade > 2.0 and anda < 3.0 * s and absf(cos(tr.rotation)) < .55 or idade > 9.0:
		for b in todas(): b.freeze = true

func longe() -> float: return mundo.persp.escala(f)
func posicao(i: int) -> Vector2: return mundo.pe(self) + pecas[i].position * longe()            # na tela

## Bala em alguém já caído: acha a peça mais perto do ponto e empurra.
func leva_tiro(onde: Vector2, dir: Vector2, perto := 9.0) -> bool:
	var melhor := -1; var dist := perto; onde = (onde - mundo.pe(self)) / longe()
	for i in 10:
		var m: float = 0.0 if i == 7 else 7.0 * s; var c := pecas[i].position + Vector2(0, -7.0 * s if i == 7 else m).rotated(pecas[i].rotation)
		if c.distance_to(onde) < dist: dist = c.distance_to(onde); melhor = i
	if melhor < 0: return false
	empurra(melhor, dir, onde); return true

func empurra(i: int, dir: Vector2, onde := Vector2.INF) -> void:
	for b in todas(): b.freeze = false
	idade = minf(idade, 1.0); var b := pecas[i]; var p := (onde - pecas[i].position) if onde != Vector2.INF else Vector2.ZERO
	b.apply_impulse(dir * mundo.fisica.impulso_tiro * s * minf(b.mass, 1.6), p.limit_length(14.0 * s)); pecas[6].apply_central_impulse(dir * mundo.fisica.impulso_tiro * s * .9)

func arruma() -> void:                                           # chamada a cada quadro pelo mundo
	var p: Vector2 = mundo.pe(self); position = p.round(); visible = mundo.na_vista(p, f); z_index = mundo.ordem(mundo.fundo_visto(self))
	if visible: queue_redraw()

func _draw() -> void:
	if pecas.is_empty(): return
	var n: int = mundo.mais_perto(longe(), 17 if tipo == "zumbi" else 12); var F: Dictionary = mundo.info[tipo + "_peca"]; var e: float = mundo.info.escalas[n]; var w := roundi(F.w * e); var h := roundi(F.h * e); var o := Vector2(roundi(22 * e), roundi(22 * e)); var t: Texture2D = mundo.arte[tipo + "_peca" + str(n)]
	for i in (11 if pistola else 10):
		var b: RigidBody2D = pistola if i == 10 else pecas[i]
		draw_set_transform((b.position * e).round(), b.rotation, Vector2(d, 1))
		draw_texture_rect_region(t, Rect2(-o, Vector2(w, h)), Rect2(i * w, 0, w, h))
	draw_set_transform(Vector2.ZERO)
	if idade > 5.0:                                               # mosca em cima do morto
		for i in 5: var m: float = mundo.tempo * (2.1 + i * .37) + i * 2.0; draw_rect(Rect2(((pecas[6].position + Vector2(sin(m) * (9 + i * 3) + 6 * sin(m * 2.7), -14 - i * 3 + 6 * sin(m * 1.9 + i))) * e).round(), Vector2.ONE), Color("17141f"))
