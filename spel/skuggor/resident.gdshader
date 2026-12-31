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
// Joints of thigh, shin and foot on each side. The row `parts_row` tells which
// of these, the neck (7) or the head (8) every other joint follows.
uniform ivec3 leg_left;
uniform ivec3 leg_right;
uniform int parts_row;
// Where neck and head turn, on the body at rest.
uniform vec3 throat;
uniform vec3 skull;
// Rise of the ground per metre to the side and ahead. Then the turn and nod of the head.
uniform vec2 slope;
// How far the hips drop so the lower leg can reach.
uniform float sink = 0.0;
uniform vec2 look;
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
// One joint between the four rows in play.
mat4 pose(int j) {
	mat4 m = joint(j, int(to_rows.x)) * (1.0 - to_rows.z) + joint(j, int(to_rows.y)) * to_rows.z;
	if (blend < 0.99) {
		mat4 old = joint(j, int(from_rows.x)) * (1.0 - from_rows.z) + joint(j, int(from_rows.y)) * from_rows.z;
		m = old * (1.0 - blend) + m * blend;
	}
	return m;
}
int part_of(int j) { return int(texelFetch(bones, ivec2(j * 3, parts_row), 0).x + 0.5); }
vec3 pivot(int j) { return (pose(j) * vec4(texelFetch(bones, ivec2(j * 3 + 1, parts_row), 0).xyz, 1.0)).xyz; }

mat3 around(vec3 axis, float a) {
	float s = sin(a), c = cos(a), k = 1.0 - c;
	return mat3(
		vec3(c + axis.x * axis.x * k, axis.x * axis.y * k + axis.z * s, axis.x * axis.z * k - axis.y * s),
		vec3(axis.x * axis.y * k - axis.z * s, c + axis.y * axis.y * k, axis.y * axis.z * k + axis.x * s),
		vec3(axis.x * axis.z * k + axis.y * s, axis.y * axis.z * k - axis.x * s, c + axis.z * axis.z * k));
}
mat3 swing(vec3 from, vec3 to) {
	vec3 a = normalize(from), b = normalize(to), n = cross(a, b);
	float s = length(n);
	return s < 0.0001 ? mat3(1.0) : around(n / s, atan(s, dot(a, b)));
}

// Turns and moves of the three parts of a leg, once its foot has found the ground.
struct Leg { vec3 hip; vec3 knee; vec3 foot; vec3 new_hip; vec3 new_knee; vec3 new_foot; mat3 thigh; mat3 shin; mat3 sole; };
Leg plant(ivec3 j) {
	Leg l;
	l.hip = pivot(j.x); l.knee = pivot(j.y); l.foot = pivot(j.z);
	l.new_hip = l.hip + vec3(0.0, sink, 0.0);
	l.new_foot = l.foot + vec3(0.0, dot(slope, l.foot.xz), 0.0);
	float upper = length(l.knee - l.hip), lower = length(l.foot - l.knee);
	vec3 way = l.new_foot - l.new_hip;
	float reach = clamp(length(way), abs(upper - lower) + 0.01, (upper + lower) * 0.999);
	way = normalize(way);
	l.new_foot = l.new_hip + way * reach;
	// The knee keeps to the side it was bent. A straight leg bends forward.
	vec3 bent = l.knee - l.hip + vec3(0.0, 0.0, 0.02);
	bent = normalize(bent - way * dot(bent, way));
	float along = (upper * upper - lower * lower + reach * reach) / (2.0 * reach);
	l.new_knee = l.new_hip + way * along + bent * sqrt(max(0.0, upper * upper - along * along));
	l.thigh = swing(l.knee - l.hip, l.new_knee - l.new_hip);
	l.shin = swing(l.foot - l.knee, l.new_foot - l.new_knee);
	l.sole = swing(vec3(0.0, 1.0, 0.0), vec3(-slope.x, 1.0, -slope.y));
	return l;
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
	bool uneven = dot(slope, slope) > 0.0004;
	bool looking = dot(look, look) > 0.0004;
	mat3 bow, face;
	if (looking) {
		// The neck takes a third of the turn and the head the rest.
		bow = around(vec3(0.0, 1.0, 0.0), look.x * 0.35) * around(vec3(1.0, 0.0, 0.0), look.y * 0.35);
		face = around(vec3(0.0, 1.0, 0.0), look.x * 0.65) * around(vec3(1.0, 0.0, 0.0), look.y * 0.65);
	}
	Leg leg;
	int side = -1;
	vec3 at = vec3(0.0), normal = vec3(0.0);
	for (int k = 0; k < 4; k++) {
		if (w[k] < 0.01) { continue; }
		int part = uneven || looking ? part_of(j[k]) : 0;
		vec3 p = VERTEX;
		vec3 n = NORMAL;
		if (looking && part > 6) {
			if (part == 8) {
				p = skull + face * (p - skull);
				n = face * n;
			}
			p = throat + bow * (p - throat);
			n = bow * n;
		}
		mat4 m = pose(j[k]);
		p = (m * vec4(p, 1.0)).xyz;
		n = mat3(m) * n;
		if (uneven && part > 0 && part < 7) {
			int now = (part - 1) / 3;
			if (now != side) {
				leg = plant(now == 0 ? leg_left : leg_right);
				side = now;
			}
			int of = (part - 1) % 3;
			mat3 turn = of == 0 ? leg.thigh : of == 1 ? leg.shin : leg.sole;
			vec3 from = of == 0 ? leg.hip : of == 1 ? leg.knee : leg.foot;
			vec3 to = of == 0 ? leg.new_hip : of == 1 ? leg.new_knee : leg.new_foot;
			p = to + turn * (p - from);
			n = turn * n;
		} else {
			p.y += uneven ? sink : 0.0;
		}
		at += p * w[k];
		normal += n * w[k];
	}
	VERTEX = at;
	// A long skirt settles on the floor around a bench and on the slope it crosses.
	VERTEX.y = max(VERTEX.y, dot(slope, at.xz) + 0.008);
	NORMAL = normalize(normal);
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
