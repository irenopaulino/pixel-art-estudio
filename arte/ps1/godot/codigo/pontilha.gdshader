shader_type canvas_item;
// O que o PS1 fazia na saida: 32 tons por cor e um pontilhado fixo de 4x4 para disfarcar a passagem.
uniform float forca = .45;
void fragment() {
	vec3 c = texture(TEXTURE, UV).rgb; ivec2 p = ivec2(UV / TEXTURE_PIXEL_SIZE) % 4;
	float m[16] = {-4., 0., -3., 1., 2., -2., 3., -1., -3., 1., -4., 0., 3., -1., 2., -2.};
	COLOR = vec4(floor(clamp(c * 31. + m[p.y * 4 + p.x] / 8. * forca + .5, 0., 31.)) / 31., 1.);
}
