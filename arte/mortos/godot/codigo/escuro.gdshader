shader_type canvas_item;
// escuro que fecha em volta do homem, em degraus e manchas de ponto inteiro: nada de degrade
uniform vec2 tela = vec2(640., 360.);
uniform vec2 foco = vec2(320., 230.);
uniform float raio = 1.;
uniform float forca = .85;
float h(vec2 p) { p = fract(p * vec2(.1031, .1130)); p += dot(p, p.yx + 33.33); return fract((p.x + p.y) * p.y); }
void fragment() {
	vec2 p = floor(UV * tela); float d = length((p - foco) / vec2(300., 190.)) / raio + (h(floor(p / vec2(6., 3.))) - .5) * .12;
	float a = d < .62 ? 0. : d < .8 ? .22 : d < 1. ? .42 : d < 1.25 ? .62 : .8;
	COLOR = vec4(.09, .078, .122, a * forca);
}
