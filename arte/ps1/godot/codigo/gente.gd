class_name Gente extends Node3D
## Pessoa de 1,78 m com 17 ossos numa malha só. O corpo vem de pessoa/modelo.py e o movimento é captura de gente de verdade (pessoa/movimento.py), 30 quadros por segundo.
enum {PELVE, BARRIGA, PEITO, PESCOCO, CABECA, BRACO_D, ANTE_D, MAO_D, BRACO_E, ANTE_E, MAO_E, COXA_D, CANELA_D, PE_D, COXA_E, CANELA_E, PE_E}
const PAI := [-1, 0, 1, 2, 3, 2, 5, 6, 2, 8, 9, 0, 11, 12, 0, 14, 15]
const EMENDA := .16                                              # segundos para passar de um movimento a outro
static var guardado := {}
var esq := Skeleton3D.new(); var corpo := MeshInstance3D.new(); var mat: ShaderMaterial; var jeito := randi() % 2
var lugar := []; var q := []; var fixo := []; var velho := []; var alto := .95; var solto := Vector2.ZERO; var p_agora := Vector3.ZERO; var p_velho := Vector3.ZERO; var nome := ""; var pede := ""; var mistura := 1.0
var punho: Basis; var cano: Vector3; var esquerda: Basis

static func abre(n: String) -> Dictionary:
	if not guardado.has(n): guardado[n] = JSON.parse_string(FileAccess.get_file_as_string("res://gente/%s.json" % n))
	return guardado[n]
var mov := "movimento"
func passada(n: String) -> float: return abre(mov)[n].passo                              # metros por ciclo (dois passos)
static func v3(a: Array, k := 0) -> Vector3: return Vector3(a[k], a[k + 1], a[k + 2])
func giros(n: String) -> Array:
	var c: Dictionary = abre(mov)[n]
	if not c.has("g"): var a: Array = c.q; var g := []; for k in range(0, a.size(), 4): g.append(Quaternion(a[k], a[k + 1], a[k + 2], a[k + 3]).normalized()); c.g = g
	return c.g
static func eixos(z: Vector3, cima: Vector3) -> Basis: z = z.normalized(); var x := cima.cross(z).normalized(); return Basis(x, z.cross(x), z)

func monta(tex: Texture2D, _magro := 1.0, com_arma := true, quem := "homem") -> void:
	var D := abre(quem if com_arma else "zumbi"); if quem != "homem" and com_arma: mov += "_" + quem
	add_child(esq); for k in 17: lugar.append(v3(D.juntas[k])); esq.add_bone(str(k)); if PAI[k] >= 0: esq.set_bone_parent(k, PAI[k])
	for k in 17: var t := Transform3D(Basis.IDENTITY, lugar[k] - (lugar[PAI[k]] if PAI[k] >= 0 else Vector3.ZERO)); esq.set_bone_rest(k, t); esq.set_bone_pose_position(k, t.origin); q.append(Quaternion.IDENTITY); fixo.append(Quaternion.IDENTITY)
	velho = q.duplicate(); if not D.has("malha"): D.malha = malha(D)
	corpo.mesh = D.malha; mat = Mundo.material(tex, "gente"); corpo.material_override = mat; corpo.extra_cull_margin = 2; esq.add_child(corpo); corpo.skin = esq.create_skin_from_rest_transforms(); corpo.skeleton = NodePath("..")
	punho = eixos(v3(D.arma[1]), v3(D.arma[2])); esquerda = eixos(v3(D.esquerda[0]), v3(D.esquerda[1])); cano = v3(D.arma[0]) + punho * Vector3(0, .052, .175)
	if com_arma: pistola(v3(D.arma[0]))
static func malha(D: Dictionary) -> ArrayMesh:
	var a := []; a.resize(Mesh.ARRAY_MAX); var n: int = D.v.size() / 3; var V := PackedVector3Array(); var N := PackedVector3Array(); var U := PackedVector2Array(); var C := PackedColorArray(); C.resize(n); C.fill(Color.WHITE)
	for k in n: V.append(v3(D.v, k * 3)); N.append(v3(D.n, k * 3)); U.append(Vector2(D.uv[k * 2], D.uv[k * 2 + 1]))
	a[Mesh.ARRAY_VERTEX] = V; a[Mesh.ARRAY_NORMAL] = N; a[Mesh.ARRAY_TEX_UV] = U; a[Mesh.ARRAY_COLOR] = C; a[Mesh.ARRAY_BONES] = PackedInt32Array(D.b); a[Mesh.ARRAY_WEIGHTS] = PackedFloat32Array(D.w); a[Mesh.ARRAY_INDEX] = PackedInt32Array(D.i)
	var m := ArrayMesh.new(); m.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, a); return m
## Pistola presa na mão. z = para onde o cano olha, y = para cima, origem no meio do punho fechado. Medidas de uma pistola 9 mm.
func pistola(o: Vector3) -> void:
	var m := Malha.new(); var aco := Color("4b4e59"); var escuro := Color("26262e"); var claro := Color("7d828c"); var R := Rect2(0, 0, 1, 1)
	m.caixa(Vector3(-.013, .036, -.030), Vector3(.013, .068, .160), R, aco); m.caixa(Vector3(-.0115, .020, -.018), Vector3(.0115, .036, .140), R, escuro); m.caixa(Vector3(-.006, .046, .160), Vector3(.006, .058, .175), R, escuro)
	m.caixa(Vector3(-.003, .068, .145), Vector3(.003, .076, .153), R, claro); m.caixa(Vector3(-.008, .068, -.028), Vector3(.008, .075, -.020), R, claro); m.caixa(Vector3(-.005, -.006, .078), Vector3(.005, -.001, .040), R, escuro); m.caixa(Vector3(-.005, -.006, .074), Vector3(.005, .022, .080), R, escuro)
	var c0 := m.v.size(); m.caixa(Vector3(-.0135, -.072, -.024), Vector3(.0135, .026, .022), R, escuro)
	for k in m.v.size():
		var p := m.v[k]; m.c[k] = (claro if m.n[k].y > .5 else aco) if k < c0 and p.y > .035 else escuro
		if k >= c0: p.z -= (.026 - p.y) * .28
		m.v[k] = o + punho * p; m.n[k] = punho * m.n[k]; m.b[k * 4] = MAO_D
	var i := Image.create(1, 1, false, Image.FORMAT_RGB8); i.fill(Color.WHITE); var a := MeshInstance3D.new(); a.mesh = m.pronta(true); a.material_override = Mundo.material(ImageTexture.create_from_image(i), "gente"); a.extra_cull_margin = 2; esq.add_child(a); a.skin = corpo.skin; a.skeleton = NodePath("..")

# ---------- pose
func toca(n: String, f: float, laco := true) -> void:                       # f = de 0 a 1 no movimento
	pede = n
	var c: Dictionary = abre(mov)[n]; var g := giros(n); var t: int = c.n; var x := fposmod(f, 1) * t if laco else clampf(f, 0, 1) * (t - 1); var a := int(x) % t; var b := (a + 1) % t if laco else mini(a + 1, t - 1); var u := x - int(x)
	for k in 17: fixo[k] = (g[a * 17 + k] as Quaternion).slerp(g[b * 17 + k], u)
	alto = lerpf(c.y[a], c.y[b], u); solto = Vector2.ZERO if laco else Vector2(lerpf(c.xz[a * 2], c.xz[b * 2], u), lerpf(c.xz[a * 2 + 1], c.xz[b * 2 + 1], u))
	if mov != "movimento" and n != "cai": soma(CABECA, -13)                       # o outro homem tem o pescoço caído para a frente
func soma(o: int, x: float, y := 0.0, z := 0.0) -> void: fixo[o] = fixo[o] * Quaternion.from_euler(Vector3(deg_to_rad(x), deg_to_rad(y), deg_to_rad(z)))
func gira_de(o: int) -> Quaternion:
	var r := Quaternion.IDENTITY
	while o >= 0: r = fixo[o] * r; o = PAI[o]
	return r
func onde(o: int) -> Vector3: return Vector3(lugar[0].x, alto, lugar[0].z) if o == 0 else onde(PAI[o]) + gira_de(PAI[o]) * (lugar[o] - lugar[PAI[o]])
func poe(o: int, r: Quaternion, k: float) -> void: fixo[o] = (fixo[o] as Quaternion).slerp((gira_de(PAI[o]).inverse() * r).normalized(), k)      # r = giro no espaço do corpo
## Braço (l = -1 direito, 1 esquerdo): punho no ponto t do espaço do corpo, cotovelo para o lado de polo, mao = giro da mão.
func braco(l: int, t: Vector3, polo: Vector3, mao: Quaternion, k := 1.0) -> void:
	var o: int = BRACO_D if l < 0 else BRACO_E; var s := onde(o); var a: Vector3 = lugar[o + 1] - lugar[o]; var b: Vector3 = lugar[o + 2] - lugar[o + 1]; var A := a.length(); var B := b.length(); var d := t - s; var D := clampf(d.length(), .08, A + B - .004); d = d.normalized()
	var p := (polo - d * polo.dot(d)).normalized(); var w := acos(clampf((A * A + D * D - B * B) / (2 * A * D), -1, 1)); var e := d * cos(w) * A + p * sin(w) * A; var f := d * D - e; var n0 := a.cross(b).normalized(); var n := e.cross(f).normalized()
	var F := func(v: Vector3, m: Vector3) -> Basis: v = v.normalized(); return Basis(v, m, v.cross(m))
	poe(o, Quaternion((F.call(e, n) * F.call(a, n0).inverse()).orthonormalized()), k); poe(o + 1, Quaternion((F.call(f, n) * F.call(b, n0).inverse()).orthonormalized()), k); poe(o + 2, mao, k)

func parado(t: float) -> void: toca("parado", t * 30 / abre(mov).parado.n); soma(PESCOCO, -6); soma(CABECA, -10)
func anda(f: float) -> void: toca("anda", f)
func corre(f: float) -> void: toca("corre", f)
## Anda mirando: as pernas vão para o lado do passo e o tronco fica no alvo.
func ronda(f: float, lado: float) -> void: toca("devagar", f); vira = lerp_angle(vira, lado, .15); fixo[PELVE] = Quaternion(Vector3.UP, vira) * fixo[PELVE];
var vira := 0.0
## Pistola nas duas mãos; ponto = alvo no espaço do mundo; k = quanto a arma já subiu
func aponta(ponto: Vector3, recuo: float, k := 1.0) -> void:
	k = smoothstep(0, 1, k); var a := esq.global_transform.affine_inverse() * ponto; var d0 := a - onde(PESCOCO); var plano := atan2(-d0.y, Vector2(d0.x, d0.z).length()); var rumo := atan2(d0.x, d0.z)
	poe(BARRIGA, Quaternion.from_euler(Vector3(.05 + plano * .15, rumo - .12, 0)), k); poe(PEITO, Quaternion.from_euler(Vector3(.09 + plano * .35 - recuo * .05, rumo - .22, 0)), k); poe(PESCOCO, Quaternion.from_euler(Vector3(.10 + plano * .5, rumo, 0)), k); poe(CABECA, Quaternion.from_euler(Vector3(.06 + plano * .8, rumo, -.05)), k)
	var piv := onde(PESCOCO) + Vector3(0, .055, 0); var d := (a - piv).normalized(); var x := Vector3.UP.cross(d).normalized(); var m := piv + d * (.50 - .05 * recuo) - x * .03 + Vector3(0, .012 * recuo, 0)
	var B := eixos(a - (m + eixos(a - m, Vector3.UP) * Vector3(0, .052, 0)), Vector3.UP); if recuo > 0: B = Basis(B.x, -recuo * .13) * B
	var mao := B * punho.inverse(); braco(-1, m - mao * (cano - punho * Vector3(0, .052, .175) - lugar[MAO_D]), Vector3(-.55, -1, -.1), Quaternion(mao.orthonormalized()), k)
	var E := eixos(B * Vector3(-.45, .12, 1), B * Vector3(.25, 1, 0)); braco(1, m + B * Vector3(.055, -.022, -.050), Vector3(.75, -1, -.1), Quaternion((E * esquerda.inverse()).orthonormalized()), k)
func boca() -> Vector3: return esq.global_transform * esq.get_bone_global_pose(MAO_D) * (cano - lugar[MAO_D])
## u de 0 a 1. qual 0: direto de esquerda; 1: coronhada de direita
func soco(u: float, qual: int) -> void: toca("soco%d" % qual, u, false); solto = Vector2.ZERO
func arrasta(f: float, _t: float, bote: float) -> void:                      # zumbi: cada um tem o seu jeito de andar
	toca("zumbi%d" % jeito, f); var k := sin(clampf(bote, 0, 1) * PI)
	if k > .01:
		soma(BARRIGA, 16 * k); soma(PEITO, 8 * k); soma(CABECA, -18 * k); var o := onde(PESCOCO)
		for l: int in [-1, 1]: braco(l, o + Vector3(.12 * l, -.04, .50), Vector3(.7 * l, -.8, 0), Quaternion.from_euler(Vector3(-.5, .75 * -l, 0)), k)
func leva(u: float) -> void: var k := sin(sqrt(u) * PI); soma(BARRIGA, -16 * k, 14 * k); soma(PEITO, -14 * k, 16 * k); soma(PESCOCO, -12 * k); soma(CABECA, -18 * k, 0, 10 * k); soma(BRACO_D, -20 * k); soma(BRACO_E, -26 * k)
func cai(u: float) -> void: toca("cai", u, false)

## Leva os ossos para a pose pedida, emendando com o movimento anterior.
func aplica(dt: float, _pressa := 0.0) -> void:
	if pede != nome: velho = q.duplicate(); p_velho = p_agora; mistura = 0.0 if nome != "" else 1.0; nome = pede
	mistura = minf(1, mistura + dt / (.07 if nome.begins_with("soco") else EMENDA)); var k := smoothstep(0, 1, mistura); var p := Vector3(lugar[0].x + solto.x, alto, lugar[0].z + solto.y); p_agora = p_velho.lerp(p, k) if mistura < 1 else p
	for o in 17: q[o] = (velho[o] as Quaternion).slerp(fixo[o], k) if mistura < 1 else fixo[o]; esq.set_bone_pose_rotation(o, q[o])
	esq.set_bone_pose_position(PELVE, p_agora)
