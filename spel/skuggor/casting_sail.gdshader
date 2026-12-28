shader_type spatial;
render_mode cull_disabled;
#include "res://skuggor/ljus.gdshaderinc"
global uniform float andning;
global uniform float rorelse;
uniform float yard_side = 1.0;

void vertex() {
	// Both skirts fill along the pressure gradient from the Gap. Alpha
	// vanishes at all four ropes. The cloth hangs slack as the tide turns.
	vec3 world = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
	vec2 current = normalize(world.xz);
	float beat = sin(1.7 * TIME + world.y * 0.6 + UV.x * 2.8);
	float pressure = clamp(andning, -1.0, 1.0);
	float billow = pressure * (1.65 + 0.22 * beat);
	vec3 offset = vec3(current.x * billow, -0.48 * (1.0 - abs(pressure)), current.y * billow);
	VERTEX += offset * COLOR.a * rorelse;
}

float edge(float d, float aa) {
	return 1.0 - smoothstep(-aa, aa, d);
}

void fragment() {
	vec3 ink = vec3(0.095, 0.21, 0.27);
	vec3 braid = vec3(0.96, 0.62, 0.21);
	vec2 pixel = max(fwidth(UV), vec2(0.0001));
	float aa = max(pixel.x, pixel.y);
	float panel = abs(fract(UV.x * 6.0 + 0.5) - 0.5);
	float thread = 0.5 + 0.5 * sin(UV.x * 470.0 + sin(UV.y * 98.0));
	vec3 canvas = COLOR.rgb * (0.92 + 0.07 * UV.y + 0.04 * thread * edge(pixel.x - 0.007, 0.003));
	canvas *= 1.0 - 0.21 * edge(panel - 0.028, pixel.x * 6.0);
	float border = min(min(UV.x, 1.0 - UV.x), min(UV.y, 1.0 - UV.y));
	canvas = mix(canvas, ink, edge(border - 0.035, aa));
	canvas = mix(canvas, braid, edge(abs(border - 0.045) - 0.006, aa));

	if (yard_side < 0.0) {
		// The second yard has been cut short. The repair crosses two seams.
		vec2 p = UV - vec2(0.56, 0.62);
		p = vec2(p.x + 0.19 * p.y, p.y - 0.09 * p.x);
		vec2 d = abs(p) - vec2(0.237, 0.155);
		float cut = max(d.x, d.y);
		float stitch = sin((p.x + p.y) * 157.0);
		canvas = mix(canvas, vec3(0.22, 0.235, 0.395), edge(cut, aa));
		canvas = mix(canvas, braid, edge(abs(cut + 0.015) - 0.007, aa) * smoothstep(-0.2, 0.25, stitch) * edge(aa - 0.011, 0.005));
	} else {
		// The same high middle punch seen on the cart, casting bed and bell.
		vec2 p = UV - vec2(0.5, 0.615);
		float index = clamp(round(p.x / 0.195), -1.0, 1.0);
		float diamond = abs(p.x - index * 0.195) + abs(p.y) * (0.60 + 0.26 * abs(index));
		canvas = mix(canvas, ink, edge(diamond - 0.092, aa));
		canvas = mix(canvas, vec3(1.0, 0.42, 0.115), edge(diamond - 0.061, aa));
	}

	ALBEDO = lin(canvas);
	ROUGHNESS = 0.93;
	SPECULAR = 0.09;
	EMISSION = ALBEDO * 0.045;
	// Follow the bent surface on both sides, even as the pressure reverses.
	vec3 face = cross(dFdx(VERTEX), dFdy(VERTEX));
	NORMAL = normalize(face + NORMAL * 0.0000001);
	if (dot(NORMAL, VIEW) < 0.0) { NORMAL = -NORMAL; }
}

void light() {
	float d = dot(NORMAL, LIGHT);
	DIFFUSE_LIGHT += (mjukt(d) + max(-d, 0.0) * 0.62) * ATTENUATION * LIGHT_COLOR / PI;
}
