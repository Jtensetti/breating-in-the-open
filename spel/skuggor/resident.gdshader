shader_type spatial;
render_mode cull_disabled, specular_disabled;
// A wardrobe character. Its clips are rows of bone matrices baked by
// tools/residents/bake.gd, so a street full of people costs no skeletons.
#include "res://skuggor/ljus.gdshaderinc"
uniform sampler2D bones : filter_nearest, repeat_disable;
// Two rows of one clip and the way between them, for the clip being left
// and the clip being entered.
uniform vec3 from_rows;
uniform vec3 to_rows;
uniform float blend = 1.0;
uniform float present = 1.0;
// Turn in radians, strength and brightness of the cloth. Then skin, fur and hair.
uniform vec3 dye = vec3(0.0, 1.0, 1.0);
uniform float tone = 1.0;
varying vec3 rest;
varying flat float shine;

mat4 joint(int j, int row) {
	vec4 a = texelFetch(bones, ivec2(j * 3, row), 0);
	vec4 b = texelFetch(bones, ivec2(j * 3 + 1, row), 0);
	vec4 c = texelFetch(bones, ivec2(j * 3 + 2, row), 0);
	return transpose(mat4(a, b, c, vec4(0.0, 0.0, 0.0, 1.0)));
}
mat4 posed(ivec4 j, vec4 w, vec3 rows) {
	mat4 m = mat4(0.0);
	for (int k = 0; k < 4; k++) {
		if (w[k] < 0.01) { continue; }
		mat4 a = joint(j[k], int(rows.x));
		mat4 b = joint(j[k], int(rows.y));
		m += (a * (1.0 - rows.z) + b * rows.z) * w[k];
	}
	return m;
}

void vertex() {
	rest = VERTEX;
	// The bake marks cloth in the top half of alpha, metal below it.
	float cloth = step(0.497, COLOR.a);
	shine = (COLOR.a - 0.5 * cloth) * 2.0;
	if (cloth > 0.5) {
		vec3 c = COLOR.rgb;
		vec3 axis = vec3(0.57735);
		float grey = dot(c, vec3(0.333));
		c = c * cos(dye.x) + cross(axis, c) * sin(dye.x) + axis * dot(axis, c) * (1.0 - cos(dye.x));
		COLOR.rgb = clamp(mix(vec3(grey), c, dye.y) * dye.z, 0.0, 1.0);
	} else {
		COLOR.rgb = min(COLOR.rgb * tone, vec3(1.0));
	}
	ivec4 j = ivec4(CUSTOM0 * 255.0 + 0.5);
	vec4 w = CUSTOM1 / max(0.01, dot(CUSTOM1, vec4(1.0)));
	mat4 m = posed(j, w, to_rows);
	if (blend < 0.99) { m = posed(j, w, from_rows) * (1.0 - blend) + m * blend; }
	VERTEX = (m * vec4(VERTEX, 1.0)).xyz;
	// A long skirt settles on the floor around a bench.
	VERTEX.y = max(VERTEX.y, 0.008);
	NORMAL = normalize(mat3(m) * NORMAL);
}

void fragment() {
	// Someone coming into view gathers out of a fine weave, never a pop.
	if (present < 1.0) {
		vec2 cell = floor(mod(FRAGCOORD.xy, 4.0));
		if (fract(dot(cell, vec2(0.4375, 0.6875)) + 0.03) > present) { discard; }
	}
	vec3 f = penslat(COLOR.rgb, rest.xy * 0.62 + rest.z * 0.41, 0.30);
	// Hems, cuffs and boots gather the dust of the road.
	f *= mix(0.86, 1.0, smoothstep(0.0, 0.55, rest.y));
	vec3 world = (INV_VIEW_MATRIX * vec4(VERTEX, 1.0)).xyz;
	f = ute(f, world.xz - nollpunkt);
	ALBEDO = lin(f);
	float rim = pow(1.0 - clamp(dot(NORMAL, VIEW), 0.0, 1.0), 3.0);
	EMISSION = (himmelsken * 0.55 + shine * himmelsken * 0.8) * rim * (0.4 + ALBEDO);
	ROUGHNESS = 1.0 - 0.5 * shine;
}
void light() {
	DIFFUSE_LIGHT += malat(NORMAL, LIGHT, ATTENUATION, LIGHT_COLOR, LIGHT_IS_DIRECTIONAL, VIEW_MATRIX);
}
