shader_type canvas_item;
// coisa entre a camera e o homem: abre so um vao em volta dele, em pontos inteiros. O resto do desenho nao muda
uniform vec2 homem; uniform vec2 raio = vec2(20., 48.);
varying vec2 onde;
void vertex() { onde = (MODEL_MATRIX * vec4(VERTEX, 0., 1.)).xy; }
void fragment() {
	vec2 p = floor(onde); float d = length((p - homem) / raio); ivec2 q = ivec2(mod(p, 4.)); int B[16] = {0, 8, 2, 10, 12, 4, 14, 6, 3, 11, 1, 9, 15, 7, 13, 5};
	if (d < 1. && (float(B[q.y * 4 + q.x]) + .5) / 16. > smoothstep(.45, 1., d) * .8 + .12) discard;
}
