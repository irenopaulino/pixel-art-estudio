class_name Gente extends Node3D
## Pessoa de 1,78 m com 15 ossos numa malha só: sem risco nas juntas. Mãos e pés vão para onde a pose manda; cotovelo e joelho dobram sozinhos.
enum {PELVE, BARRIGA, PEITO, PESCOCO, CABECA, BRACO_D, ANTE_D, MAO_D, BRACO_E, ANTE_E, MAO_E, COXA_D, CANELA_D, PE_D, COXA_E, CANELA_E, PE_E}
const PAI := [-1, 0, 1, 2, 3, 2, 5, 6, 2, 8, 9, 0, 11, 12, 0, 14, 15]
const LUGAR := [Vector3(0, .92, 0), Vector3(0, 1.06, 0), Vector3(0, 1.22, 0), Vector3(0, 1.48, 0), Vector3(0, 1.56, .012), Vector3(-.185, 1.42, 0), Vector3(-.20, 1.15, 0), Vector3(-.20, .88, .0), Vector3(.185, 1.42, 0), Vector3(.20, 1.15, 0), Vector3(.20, .88, 0), Vector3(-.092, .90, 0), Vector3(-.10, .49, .0), Vector3(-.105, .09, 0), Vector3(.092, .90, 0), Vector3(.10, .49, 0), Vector3(.105, .09, 0)]
const UMERO := .27; const ANTE := .27; const COXA := .412; const CANELA := .40
var esq := Skeleton3D.new(); var corpo := MeshInstance3D.new(); var mat: ShaderMaterial; var armado := true
var q := []; var fixo := []; var alto := 0.0; var inclina := 0.0                       # giro de cada osso agora e o que a pose pede
var mira_mao = null                                                              # para onde o cano aponta, no espaço do peito

func monta(tex: Texture2D, magro := 1.0, com_arma := true) -> void:
	armado = com_arma; add_child(esq)
	for k in PAI.size(): esq.add_bone(str(k)); if PAI[k] >= 0: esq.set_bone_parent(k, PAI[k])
	for k in PAI.size(): var t := Transform3D(Basis.IDENTITY, LUGAR[k] - (LUGAR[PAI[k]] if PAI[k] >= 0 else Vector3.ZERO)); esq.set_bone_rest(k, t); esq.set_bone_pose_position(k, t.origin); q.append(Quaternion.IDENTITY); fixo.append(Quaternion.IDENTITY)
	var m := Malha.new(); var e := 1.0 / 128; var F := func(x, y, w, h) -> Rect2: return Rect2(x * e, y * e, w * e, h * e)
	var g := magro
	m.tubo([[Vector3(0, 1.525, -.005), .068, .062, PESCOCO], [Vector3(0, 1.475, -.01), .125, .085, PEITO], [Vector3(0, 1.43, -.005), .190 * g, .112, PEITO], [Vector3(0, 1.33, .005), .198 * g, .135, PEITO], [Vector3(0, 1.20, .005), .182 * g, .13, PEITO, BARRIGA, .5], [Vector3(0, 1.07, .0), .170 * g, .122, BARRIGA], [Vector3(0, .97, 0), .172 * g, .122, BARRIGA, PELVE, .6], [Vector3(0, .87, 0), .180 * g, .130, PELVE]], F.call(0, 0, 64, 32), true)
	for l: int in [-1, 1]:
		var o: int = COXA_D if l < 0 else COXA_E; var x := .092 * l
		m.tubo([[Vector3(x * .9, .95, -.004), .088 * g, .108, PELVE], [Vector3(x, .86, -.004), .092 * g, .108, o, PELVE, .4], [Vector3(x * 1.02, .70, .0), .084 * g, .092, o], [Vector3(x * 1.06, .53, .004), .064, .072, o, o + 1, .25], [Vector3(x * 1.08, .45, .0), .060, .068, o + 1, o, .25], [Vector3(x * 1.10, .32, -.01), .060, .066, o + 1], [Vector3(x * 1.13, .10, -.004), .056, .064, o + 1]], F.call(64, 0, 64, 39))
		var b: int = BRACO_D if l < 0 else BRACO_E; var y := .185 * l
		m.tubo([[Vector3(y * .84, 1.468, -.004), .030, .046, PEITO, b, .3], [Vector3(y * .97, 1.425, 0), .056, .062, b, PEITO, .4], [Vector3(y * 1.05, 1.33, 0), .056, .062, b], [Vector3(y * 1.09, 1.19, 0), .052, .056, b, b + 1, .25], [Vector3(y * 1.09, 1.11, 0), .050, .054, b + 1, b, .25], [Vector3(y * 1.08, 1.00, 0), .048, .052, b + 1], [Vector3(y * 1.08, .885, 0), .041, .045, b + 1]], F.call(0, 32, 64, 31), true)
		m.tubo([[Vector3(y * 1.08, .90, 0), .024, .030, b + 2], [Vector3(y * 1.08, .855, .004), .024, .044, b + 2], [Vector3(y * 1.08, .80, .01), .022, .042, b + 2], [Vector3(y * 1.08, .755, .014), .014, .026, b + 2]], F.call(16.5, 64.5, 7, 7), true)
		var z := x * 1.13; var R: Rect2 = F.call(.5, 64.5, 15, 7)                          # bota: calcanhar, peito do pé, bico
		var S := [[-.085, .105, .045], [.045, .105, .05], [.12, .062, .052], [.175, .042, .036]]
		for k in 3:
			var A: Array = S[k]; var B: Array = S[k + 1]; var u0 := R.position.x + R.size.x * k / 3.0; var c := m.v.size()
			m.quadra([Vector3(z - A[2] * .8, A[1], A[0]), Vector3(z + A[2] * .8, A[1], A[0]), Vector3(z + B[2] * .8, B[1], B[0]), Vector3(z - B[2] * .8, B[1], B[0])], Vector3.UP, Rect2(u0, R.position.y, R.size.x / 3, R.size.y * .4))
			for h: int in [-1, 1]: m.quadra([Vector3(z + h * A[2] * .8, A[1], A[0]), Vector3(z + h * B[2] * .8, B[1], B[0]), Vector3(z + h * B[2], 0, B[0]), Vector3(z + h * A[2], 0, A[0])], Vector3(h, .2, 0).normalized(), Rect2(u0, R.position.y, R.size.x / 3, R.size.y))
			if k == 0: m.quadra([Vector3(z - .036, .105, -.085), Vector3(z + .036, .105, -.085), Vector3(z + .045, 0, -.085), Vector3(z - .045, 0, -.085)], Vector3.FORWARD, Rect2(u0, R.position.y, R.size.x / 3, R.size.y))
			if k == 2: m.quadra([Vector3(z - .029, .042, .175), Vector3(z + .029, .042, .175), Vector3(z + .036, 0, .18), Vector3(z - .036, 0, .18)], Vector3.BACK, Rect2(u0, R.position.y, R.size.x / 3, R.size.y))
			for j in range(c, m.v.size()): m.b[j * 4] = o + 2
	m.tubo([[Vector3(0, 1.80, -.005), .030, .045, CABECA], [Vector3(0, 1.775, -.004), .064, .082, CABECA], [Vector3(0, 1.72, .0), .076, .098, CABECA], [Vector3(0, 1.665, .006), .074, .098, CABECA], [Vector3(0, 1.62, .010), .070, .092, CABECA], [Vector3(0, 1.575, .016), .060, .080, CABECA], [Vector3(0, 1.545, .02), .040, .055, CABECA], [Vector3(0, 1.50, -.004), .052, .054, PESCOCO]], F.call(64, 40, 64, 14), true)
	var c0 := m.v.size(); var N: Rect2 = F.call(71, 46, 2, 3)                             # nariz
	m.quadra([Vector3(-.008, 1.682, .102), Vector3(.008, 1.682, .102), Vector3(.016, 1.635, .128), Vector3(-.016, 1.635, .128)], Vector3(0, .5, .8), N); m.quadra([Vector3(-.016, 1.635, .128), Vector3(.016, 1.635, .128), Vector3(.012, 1.625, .098), Vector3(-.012, 1.625, .098)], Vector3.DOWN, N)
	for j in range(c0, m.v.size()): m.b[j * 4] = CABECA
	if com_arma:                                                 # pistola apontando para o chão no descanso: o cano segue a mão
		c0 = m.v.size(); var x := -.20; m.caixa(Vector3(x - .014, .62, .030), Vector3(x + .014, .83, .062), F.call(32.5, 64.5, 15, 5)); m.caixa(Vector3(x - .013, .775, -.05), Vector3(x + .013, .82, .035), F.call(32.5, 69, 15, 2))
		for j in range(c0, m.v.size()): m.b[j * 4] = MAO_D
	corpo.mesh = m.pronta(true); mat = Mundo.material(tex); corpo.material_override = mat; corpo.extra_cull_margin = 2; esq.add_child(corpo); corpo.skin = esq.create_skin_from_rest_transforms(); corpo.skeleton = NodePath("..")

func gira(o: int, x: float, y := 0.0, z := 0.0) -> void: fixo[o] = Quaternion.from_euler(Vector3(deg_to_rad(x), deg_to_rad(y), deg_to_rad(z)))
## Braço (l = -1 direito, 1 esquerdo): mão no ponto t do espaço do peito, cotovelo para o lado de polo.
func braco(l: int, t: Vector3, polo := Vector3(0, -.4, -1), mao = null) -> void:
	var o: int = BRACO_D if l < 0 else BRACO_E; var s: Vector3 = LUGAR[o] - LUGAR[PEITO]; var d := t - s; var D := clampf(d.length(), .08, UMERO + ANTE - .004); d = d.normalized()
	var p := (polo - d * polo.dot(d)).normalized(); var a := acos(clampf((UMERO * UMERO + D * D - ANTE * ANTE) / (2 * UMERO * D), -1, 1)); var e := d * cos(a) * UMERO + p * sin(a) * UMERO
	var u := Quaternion(Vector3.DOWN, e.normalized()); var f := Quaternion(Vector3.DOWN, (d * D - e).normalized()); fixo[o] = u; fixo[o + 1] = u.inverse() * f; fixo[o + 2] = Quaternion.IDENTITY if mao == null else f.inverse() * (mao as Quaternion)
## Perna: tornozelo z à frente e y do chão; pé = quanto o bico desce, em graus.
func perna(l: int, z: float, y: float, pe := 0.0, abre := 0.0) -> void:
	var o: int = COXA_D if l < 0 else COXA_E; var h: float = LUGAR[o].y + alto - y; var D := clampf(Vector2(z, h).length(), .15, COXA + CANELA - .003); var k := atan2(z, h)
	var a := acos(clampf((COXA * COXA + D * D - CANELA * CANELA) / (2 * COXA * D), -1, 1)); var j := PI - acos(clampf((COXA * COXA + CANELA * CANELA - D * D) / (2 * COXA * CANELA), -1, 1)); var t := k + a
	fixo[o] = Quaternion(Vector3.BACK, deg_to_rad(abre * l)) * Quaternion(Vector3.RIGHT, -t); fixo[o + 1] = Quaternion(Vector3.RIGHT, j); fixo[o + 2] = Quaternion(Vector3.RIGHT, deg_to_rad(pe) + t - j)
## passa liso pelos pontos [quando, z, y, pé]
static func curva(P: Array, k: float) -> Array:
	var n := 0
	while n < P.size() - 2 and P[n + 1][0] <= k: n += 1
	var a: Array = P[n]; var z: Array = P[n + 1]; var u := clampf((k - a[0]) / (z[0] - a[0]), 0, 1); var o := []
	for j in range(1, a.size()): o.append(cubic_interpolate(a[j], z[j], P[maxi(0, n - 1)][j], P[mini(P.size() - 1, n + 2)][j], u))
	return o

func parado(t: float) -> void:
	alto = -.012 + .004 * sin(t * 2); gira(PELVE, 0); gira(BARRIGA, 1); gira(PEITO, 1 + sin(t * 2)); gira(PESCOCO, 4); gira(CABECA, -5, 6 * sin(t * .5))
	perna(-1, .05, .09, 0, 3); perna(1, -.05, .09, 0, 3); braco(-1, Vector3(-.23, -.31, .04)); braco(1, Vector3(.23, -.31, .03))
func anda(f: float) -> void:
	var s := cos(TAU * f); alto = -.030 + .018 * cos(2 * TAU * (f - .25)); gira(PELVE, 1, 6 * s, 1.5 * sin(TAU * f)); gira(BARRIGA, 2, -5 * s); gira(PEITO, 2, -6 * s); gira(PESCOCO, 3, 3 * s); gira(CABECA, -5, 2 * s)
	for l: int in [-1, 1]:
		var g := fposmod(f + (0.0 if l < 0 else .5), 1); var P := curva([[0, .27, .10, -14], [.08, .22, .09, 0], [.36, -.13, .09, 0], [.5, -.27, .145, 32], [.62, -.18, .21, 40], [.78, .09, .165, 12], [.92, .28, .13, -12], [1, .27, .10, -14]], g); perna(l, P[0], P[1], P[2], 1.5)
		var b := cos(TAU * g) * (.45 if l < 0 else 1.0); braco(l, Vector3(.225 * l, -.30 + .03 * absf(b), .05 - .17 * b))
func corre(f: float) -> void:
	alto = -.05 + .045 * cos(2 * TAU * (f - .42)); var s := cos(TAU * f); gira(PELVE, 6, 9 * s, 2 * sin(TAU * f)); gira(BARRIGA, 7, -9 * s); gira(PEITO, 5, -11 * s); gira(PESCOCO, -4, 6 * s); gira(CABECA, -10, 4 * s)
	for l: int in [-1, 1]:
		var g := fposmod(f + (0.0 if l < 0 else .5), 1); var P := curva([[0, .31, .10, -10], [.10, .20, .09, 0], [.24, -.18, .10, 10], [.34, -.40, .22, 42], [.48, -.44, .45, 74], [.62, -.20, .54, 52], [.77, .18, .46, 16], [.90, .37, .25, -8], [1, .31, .10, -10]], g); perna(l, P[0], P[1], P[2])
		var b := cos(TAU * (g - .03)); braco(l, Vector3((.20 - .05 * maxf(0, -b)) * l, -.12 + .06 * maxf(0, -b), .16 - .27 * b), Vector3(l * .25, -.3, -1))
## Pistola nas duas mãos; ponto = alvo no espaço do mundo
func aponta(ponto: Vector3, recuo: float) -> void:
	var p := esq.global_transform * esq.get_bone_global_pose(PEITO); var a: Vector3 = p.affine_inverse() * ponto; var ombro := Vector3(-.06, .20, 0); var d := (a - ombro).normalized(); var m := ombro + d * (.47 - .06 * recuo) + Vector3(0, .02 * recuo, 0)
	d = (a - m).normalized(); if recuo > 0: d = d.rotated(d.cross(Vector3.UP).normalized(), recuo * .16)
	var z := d; var y := Vector3.UP; var x := y.cross(z).normalized(); y = z.cross(x); var b := Basis(x, z.cross(x) * 1.0, z)                  # cano (que desce no descanso) vira para o alvo, cabo para baixo
	mira_mao = Quaternion(Basis(b.x, -b.z, b.y).orthonormalized()); braco(-1, m - d * .06 - b.y * .015, Vector3(-.5, -1, -.2), mira_mao); braco(1, m - d * .03 - b.y * .05 + b.x * .035, Vector3(.5, -1, -.2), mira_mao)
	gira(CABECA, -4, 0, 0)
func boca() -> Vector3: return esq.global_transform * esq.get_bone_global_pose(MAO_D) * Vector3(0, .60 - .88, .046)
## u de 0 a 1. qual 0: direto de esquerda; 1: coronhada
func soco(u: float, qual: int) -> void:
	var P := curva([[0, 0, 0, 0], [.22, -.35, -16, -4], [.42, 1, 26, 12], [.58, 1, 28, 13], [.8, .35, 10, 5], [1, 0, 0, 0]], u); var k: float = P[0]; var s := -1.0 if qual == 0 else 1.0
	alto = -.05 - .02 * k; gira(PELVE, P[2] * .5, s * P[1] * .5); gira(BARRIGA, P[2] * .5, s * P[1] * .4); gira(PEITO, 3, s * P[1] * .6); gira(CABECA, -P[2], -s * P[1]); perna(1, .20, .09, 0, 3); perna(-1, -.24, .10 + .03 * maxf(0, k), 18 * maxf(0, k), 3)
	var guarda := Vector3(.13, .17, .26); braco(1, guarda.lerp(Vector3(.06, .20, .56), k) if qual == 0 else guarda, Vector3(.7, -1, 0)); fixo[MAO_E] = Quaternion.IDENTITY
	if qual == 0: braco(-1, Vector3(-.16, .05, .24), Vector3(-.6, -1, -.2))
	else: var C := curva([[0, -.16, .05, .24], [.22, -.24, .48, -.10], [.34, -.17, .56, .22], [.46, -.05, .20, .52], [.6, -.04, .02, .48], [1, -.16, .05, .24]], u); braco(-1, Vector3(C[0], C[1], C[2]), Vector3(-1, -.3, -.2))

func arrasta(f: float, t: float, bote: float) -> void:                       # zumbi: uma perna puxa a outra, tronco caído
	var s := sin(TAU * f); alto = -.07 + .02 * cos(2 * TAU * f); gira(PELVE, 5, 5 * s, 3 * s); gira(BARRIGA, 15 + 3 * s, -4 * s, 3 * s); gira(PEITO, 13, -5 * s, 4 * s); gira(PESCOCO, 4, 0, -10); gira(CABECA, -22 + 4 * sin(t * 1.7), 8 * sin(t * .9), -14 + 6 * s)
	for l: int in [-1, 1]:
		var g := fposmod(f + (0.0 if l < 0 else .5), 1); var P := curva([[0, .17, .09, 0], [.5, -.19, .10, 8], [.75, .0, .10 if l < 0 else .17, 34 if l < 0 else 10], [1, .17, .09, 0]], g); perna(l, P[0], P[1], P[2], 2)
		var q0 := Vector3(.21 * l, -.12 + .06 * l + .03 * s * l, .33 + .05 * s * l); var b := sin(clampf(bote, 0, 1) * PI); braco(l, q0.lerp(Vector3(.10 * l, .22, .52), b), Vector3(.6 * l, -1, -.3))
func leva(u: float) -> void: var k := sin(u * PI); gira(BARRIGA, 12 - 30 * k); gira(PEITO, 10 - 26 * k); gira(CABECA, -20 - 14 * k, 0, 10); braco(-1, Vector3(-.32, -.1 + .2 * k, .1)); braco(1, Vector3(.32, -.05 + .2 * k, .12))
func cai(u: float) -> void:                                                  # joelho cede, bate de costas e quica pouco
	var k := minf(1, u * u * 1.5); inclina = -88 * k + (5 * sin((u - .82) / .18 * PI) if u > .82 else 0.0); alto = -.09 * sin(minf(1, u * 1.5) * PI); gira(PELVE, 0); gira(BARRIGA, -8 + 10 * k); gira(PEITO, -8 + 8 * k); gira(PESCOCO, -6); gira(CABECA, -14 + 10 * k, 28 * k)
	perna(-1, .10 + .06 * k, .09 + .12 * k, 25, 6); perna(1, .02, .09, 20, 9); braco(-1, Vector3(-.40, -.05 + .10 * k, .04), Vector3(0, -1, .2)); braco(1, Vector3(.34, .22 * k - .1, .10 * (1 - k)), Vector3(0, -1, .2))

## Leva os ossos para a pose pedida. pressa alta = quase na hora; é isso que emenda um movimento no outro.
func aplica(dt: float, pressa: float) -> void:
	var k := 1 - exp(-pressa * dt)
	for o in q.size(): q[o] = q[o].slerp(fixo[o], k).normalized(); esq.set_bone_pose_rotation(o, q[o])
	var p := esq.get_bone_pose_position(PELVE); esq.set_bone_pose_position(PELVE, p.lerp(LUGAR[PELVE] + Vector3(0, alto, 0), k)); esq.rotation.x = deg_to_rad(inclina); esq.position.y = .10 * -sin(esq.rotation.x)
