shader_type spatial;
render_mode unshaded, blend_mul, cull_disabled, depth_test_disabled, depth_draw_never, shadows_disabled, fog_disabled;
stencil_mode read, compare_not_equal, 1;
// A thin warm-dark line where something near ends in front of something further
// off. One over the depth is straight across any flat surface, so the second
// difference leaves floors and walls alone at every slant.
uniform sampler2D drawn : hint_depth_texture, filter_nearest, repeat_disable;
const float FADE = 42.0;   // metres

void vertex() { POSITION = vec4(VERTEX.xy, 0.0, 1.0); }

float closeness(vec2 uv, mat4 inverse) {
	vec2 w = vec2(inverse[2][3], inverse[3][3]);
	return w.x * (textureLod(drawn, uv, 0.0).r * 2.0 - 1.0) + w.y;
}

void fragment() {
	float c = closeness(SCREEN_UV, INV_PROJECTION_MATRIX);
	if (c * FADE < 1.0) { discard; }
	vec2 px = max(vec2(1.0), floor(VIEWPORT_SIZE.yy / 720.0 + 0.5)) / VIEWPORT_SIZE;
	float l = closeness(SCREEN_UV - vec2(px.x, 0.0), INV_PROJECTION_MATRIX);
	float r = closeness(SCREEN_UV + vec2(px.x, 0.0), INV_PROJECTION_MATRIX);
	float u = closeness(SCREEN_UV - vec2(0.0, px.y), INV_PROJECTION_MATRIX);
	float d = closeness(SCREEN_UV + vec2(0.0, px.y), INV_PROJECTION_MATRIX);
	float drop = max(2.0 * c - l - r, 2.0 * c - u - d) / c;
	float line = smoothstep(0.05, 0.16, drop) * smoothstep(1.0, 5.0, c * FADE) * (1.0 - smoothstep(0.9, 2.2, c));
	ALBEDO = mix(vec3(1.0), vec3(0.42, 0.30, 0.30), line);
}
