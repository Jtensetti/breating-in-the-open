shader_type spatial;
render_mode unshaded, blend_premul_alpha, depth_draw_never, cull_disabled, shadows_disabled, fog_disabled;
// The air of a hall, built by klient/src/halls/air.rs. UV.x holds the kind times
// two plus the place across. Alpha zero adds light, alpha one covers.
global uniform sampler2D penslar : filter_linear_mipmap_anisotropic, repeat_enable;
global uniform float rorelse;
varying vec4 tone;
varying vec2 at;
void vertex() {
	tone = vec4(pow(COLOR.rgb, vec3(2.2)), COLOR.a);
	at = VERTEX.xz;
	if (abs(UV2.x) > 0.0) {
		vec3 here = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
		VERTEX += normalize(cross(NORMAL, CAMERA_POSITION_WORLD - here) + vec3(0.0001)) * UV2.x;
	}
}
void fragment() {
	float kind = floor(UV.x * 0.5);
	float u = clamp(UV.x - kind * 2.0, 0.0, 1.0), v = UV.y;
	float t = TIME * rorelse;
	// Nothing in the air may hide what stands right in front of the traveller.
	float near = smoothstep(1.5, 8.0, -VERTEX.z);
	if (kind < 0.5) {
		float dust = texture(penslar, vec2(u * 0.35 + at.x * 0.013, v * 0.45 + t * 0.006)).g;
		float a = pow(sin(u * PI), 1.7) * smoothstep(0.0, 0.10, v) * (1.0 - 0.72 * v) * (1.0 - smoothstep(0.9, 1.0, v));
		ALBEDO = tone.rgb * a * (0.55 + 0.9 * dust) * tone.a * near;
		ALPHA = 0.0;
	} else if (kind < 1.5) {
		float r = length(vec2(u, v) * 2.0 - 1.0);
		float flicker = 1.0 + 0.09 * sin(t * 6.1 + at.x) + 0.06 * sin(t * 10.7 + at.y);
		ALBEDO = tone.rgb * pow(max(1.0 - r, 0.0), 1.5) * tone.a * flicker;
		ALPHA = 0.0;
	} else if (kind < 2.5) {
		float edge = 1.0 - pow(abs(u * 2.0 - 1.0), 2.0);
		float a = texture(penslar, vec2(u * 0.42 + at.x * 0.07, v * 0.55 - t * 0.045)).g;
		float b = texture(penslar, vec2(u * 0.9 - at.y * 0.05, v * 1.1 - t * 0.085)).b;
		float body = smoothstep(0.42, 0.95, a * 0.55 + b * 0.35 + edge * 0.45) * edge;
		float cover = body * smoothstep(0.0, 0.12, v) * pow(1.0 - v, 0.8) * tone.a * near;
		ALBEDO = tone.rgb * (0.78 + 0.5 * a) * cover;
		ALPHA = cover;
	} else {
		float run = texture(penslar, vec2(u * 0.8 + at.x * 0.11, v * 0.5 - t * 0.42)).g;
		float fine = texture(penslar, vec2(u * 2.3, v * 0.9 - t * 0.66)).b;
		float cover = smoothstep(0.0, 0.14, u) * smoothstep(0.0, 0.14, 1.0 - u) * tone.a * (0.72 + 0.28 * run);
		ALBEDO = tone.rgb * (0.62 + 0.85 * run * run + 0.35 * fine) * cover;
		ALPHA = cover;
	}
}
