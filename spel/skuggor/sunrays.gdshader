shader_type canvas_item;
render_mode unshaded, blend_add;
// Light scattered between leaves and roofs, drawn out from a low sun.
// Only bright sky close to the sun feeds it. White walls stay out.
uniform sampler2D frame : hint_screen_texture, filter_linear, repeat_disable;
uniform vec2 sun = vec2(0.5);
uniform vec3 colour : source_color = vec3(1.0, 0.86, 0.62);
uniform float strength = 0.0;
uniform float aspect = 1.78;
const int STEPS = 18;
void fragment() {
	vec2 to_sun = sun - SCREEN_UV;
	float jitter = fract(52.9829189 * fract(dot(FRAGCOORD.xy, vec2(0.06711056, 0.00583715))));
	float light = 0.0;
	for (int i = 0; i < STEPS; i++) {
		vec2 at = SCREEN_UV + to_sun * (float(i) + jitter) / float(STEPS) * 0.94;
		vec3 c = textureLod(frame, at, 0.0).rgb;
		float near = 1.0 - smoothstep(0.05, 0.42, length((sun - at) * vec2(aspect, 1.0)));
		light += smoothstep(0.62, 0.98, dot(c, vec3(0.30, 0.55, 0.15))) * near;
	}
	float reach = 1.0 - smoothstep(0.10, 1.15, length(to_sun * vec2(aspect, 1.0)));
	COLOR = vec4(colour * light / float(STEPS) * reach * strength, 1.0);
}
