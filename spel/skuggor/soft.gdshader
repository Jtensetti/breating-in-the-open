shader_type spatial;
render_mode unshaded, cull_disabled, depth_test_disabled, depth_draw_never, shadows_disabled, fog_disabled;
// The street behind somebody you talk to goes soft. This renderer has no depth
// of field. A pixel far behind them is the mean of its neighbours that are
// also far behind, so nobody's outline bleeds into the background.
uniform sampler2D frame : hint_screen_texture, filter_linear, repeat_disable;
uniform sampler2D drawn : hint_depth_texture, filter_nearest, repeat_disable;
uniform float focus = 3.0;      // metres to the one who speaks
const int TAPS = 14;

void vertex() { POSITION = vec4(VERTEX.xy, 0.0, 1.0); }

float behind(vec2 uv, mat4 inverse) {
	vec4 p = inverse * vec4(vec3(uv, textureLod(drawn, uv, 0.0).r) * 2.0 - 1.0, 1.0);
	return smoothstep(focus + 1.2, focus * 2.0 + 9.0, -p.z / p.w);
}

void fragment() {
	float own = behind(SCREEN_UV, INV_PROJECTION_MATRIX);
	if (own < 0.02) { discard; }
	vec3 sum = textureLod(frame, SCREEN_UV, 0.0).rgb;
	float weight = 1.0;
	float turn = fract(52.9829189 * fract(dot(FRAGCOORD.xy, vec2(0.06711056, 0.00583715)))) * TAU;
	vec2 reach = vec2(VIEWPORT_SIZE.y / VIEWPORT_SIZE.x, 1.0) * 0.011 * own;
	for (int i = 0; i < TAPS; i++) {
		float a = float(i) * 2.39996 + turn;
		vec2 at = SCREEN_UV + vec2(cos(a), sin(a)) * sqrt((float(i) + 0.5) / float(TAPS)) * reach;
		float w = behind(at, INV_PROJECTION_MATRIX);
		sum += textureLod(frame, at, 0.0).rgb * w;
		weight += w;
	}
	ALBEDO = sum / weight;
}
