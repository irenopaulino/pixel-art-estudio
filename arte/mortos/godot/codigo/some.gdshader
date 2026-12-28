shader_type canvas_item;
// coisa entre a camera e o homem: some em pontos inteiros, sem transparencia
uniform float fica = 1.;
void fragment() {
	ivec2 q = ivec2(FRAGCOORD.xy) % 4; int B[16] = {0, 8, 2, 10, 12, 4, 14, 6, 3, 11, 1, 9, 15, 7, 13, 5};
	if (float(B[q.y * 4 + q.x]) + .5 > fica * 16.) discard;
}
