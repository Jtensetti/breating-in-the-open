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
// On a stair: the height of a step, and how far the body is above the last one.
uniform vec2 tread;
// How far the hips drop so the lower leg can reach.
uniform float sink = 0.0;
uniform vec2 look;
// Turn in radians, strength and brightness of the cloth. Then skin, fur and hair.
uniform vec3 dye = vec3(0.0, 1.0, 1.0);
uniform vec3 tone = vec3(1.0);
// What tells two wearers of one outfit apart. `fine` is off for the far mesh,
// which keeps the colours and leaves out shapes and marks.
uniform bool fine = false;
// Extra metres of shoulder and belly, then the size of the head.
uniform vec3 frame;
// Jaw width, nose length, chin length and cheek width, all small.
uniform vec4 features;
// Lean of the back in radians, hunched above zero.
uniform float stoop = 0.0;
// Height and reach of the nose from the skull joint.
uniform vec2 nose = vec2(0.05, 0.12);
uniform vec3 skin_dye;
// Where `hair_kind` is 1 the colour `hair` in the bake becomes `hair_dye`.
uniform vec3 hair;
uniform vec3 hair_dye;
uniform float hair_kind = 0.0;
// Share of grey in hair, or around the muzzle of those with fur.
uniform float greying = 0.0;
// Metres of beard.
uniform float beard = 0.0;
// Kinds of face paint, tattoo and coat marks, zero for none. Then a scar: the side it is on.
uniform vec4 marks;
uniform vec3 ink = vec3(0.1, 0.2, 0.3);
uniform float wrinkles = 0.0;
// 0 to 1, then the weave of the cloth: 0 plain, 1 twill, 2 check, 3 waxed.
uniform float wear = 0.3;
uniform int weave = 0;
global uniform vec4 nedfall;
global uniform float rorelse;
// Wind and headway against loose cloth, sideways and ahead, at most 1 long.
uniform vec2 air;
// Rain in the cloth and snow on it.
uniform vec2 damp;
varying vec3 rest;
varying flat float shine;
// Cloth, head, skin of the body, and beard.
varying vec4 kind;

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
	float up = dot(slope, l.foot.xz);
	if (tread.x > 0.0) {
		// The foot is lifted onto a step as it crosses the edge, and stays on it.
		float steps = (tread.y + up) / tread.x;
		up = (floor(steps) + smoothstep(0.0, 0.35, fract(steps))) * tread.x - tread.y;
	}
	l.new_foot = l.foot + vec3(0.0, up, 0.0);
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
	l.sole = tread.x > 0.0 ? mat3(1.0) : swing(vec3(0.0, 1.0, 0.0), vec3(-slope.x, 1.0, -slope.y));
	return l;
}

// Nearest point of a leg at rest, seen from `p`.
vec3 limb(vec3 p, ivec3 j) {
	vec3 a = texelFetch(bones, ivec2(j.x * 3 + 1, parts_row), 0).xyz;
	vec3 b = texelFetch(bones, ivec2(j.y * 3 + 1, parts_row), 0).xyz;
	vec3 c = texelFetch(bones, ivec2(j.z * 3 + 1, parts_row), 0).xyz;
	vec3 m = a + (b - a) * clamp(dot(p - a, b - a) / dot(b - a, b - a), 0.0, 1.0);
	vec3 n = b + (c - b) * clamp(dot(p - b, c - b) / dot(c - b, c - b), 0.0, 1.0);
	return distance(p, m) < distance(p, n) ? m : n;
}
// Skirts, coat tails, cloaks and what hangs from a belt swing around the legs,
// never through them: a push toward the body is turned along it.
vec3 hanging(vec3 p, float cloth) {
	vec3 hip = texelFetch(bones, ivec2(leg_left.x * 3 + 1, parts_row), 0).xyz;
	vec3 l = limb(p, leg_left), r = limb(p, leg_right);
	vec3 off = p - (distance(p, l) < distance(p, r) ? l : r);
	float drop = smoothstep(0.02, 0.62 * hip.y, hip.y + 0.04 - p.y);
	float cape = smoothstep(0.17, 0.30, -p.z) * smoothstep(0.0, 0.5, throat.y - p.y) * 0.5;
	float free = max(drop * smoothstep(0.085, 0.20, length(off)), cape) * mix(0.35, 1.0, cloth);
	if (free < 0.01) { return vec3(0.0); }
	float beat = TIME * 5.2 + p.y * 9.0 + p.x * 5.0 + dye.x * 20.0;
	float force = length(air);
	vec2 push = air * (0.13 + 0.045 * sin(beat)) + vec2(-air.y, air.x) * 0.05 * sin(beat * 0.73 + p.z * 8.0);
	vec2 out_way = normalize(abs(p.z) > 0.17 && cape > 0.0 ? vec2(0.0, -1.0) : off.xz + vec2(0.0001));
	push -= out_way * min(0.0, dot(push, out_way));
	return vec3(push.x, 0.35 * dot(push, push) / 0.13 + 0.02 * force * free, push.y) * free * rorelse;
}

// The body at rest with the wearer's own face and frame.
vec3 shaped(vec3 p, vec3 n, float trunk, float head, out float chin) {
	chin = 0.0;
	float hip = texelFetch(bones, ivec2(leg_left.x * 3 + 1, parts_row), 0).y;
	float t = (p.y - hip) / max(0.1, throat.y - hip);
	float round_it = exp(-pow((t - 0.28) / 0.24, 2.0)) * (1.0 - smoothstep(0.20, 0.27, abs(p.x))) * trunk;
	p.z += frame.y * round_it * (p.z > 0.0 ? 1.0 : 0.25);
	p.x *= 1.0 + 1.6 * frame.y * round_it;
	p.x += sign(p.x) * frame.x * smoothstep(0.03, 0.13, abs(p.x)) * smoothstep(0.45, 0.85, t) * trunk;
	if (head < 0.01) { return p; }
	vec3 q = p - skull;
	float front = smoothstep(0.2, 0.8, q.z / nose.y);
	float low = 1.0 - smoothstep(nose.x - 0.03, nose.x + 0.04, q.y);
	float tip = exp(-dot(vec2(q.x, q.y - nose.x), vec2(q.x, q.y - nose.x)) / 0.0005) * smoothstep(0.75, 1.0, q.z / nose.y);
	// Beards grow below the nose, in front, on skin or on what already is hair.
	chin = front * (1.0 - smoothstep(nose.x - 0.042, nose.x - 0.028, q.y)) * smoothstep(-0.09, -0.03, q.y) * (1.0 - kind.x);
	q.x *= 1.0 + features.x * low * front + features.w * exp(-pow((q.y - nose.x) / 0.03, 2.0)) * front;
	q.y -= features.z * low * front * (1.0 - smoothstep(nose.x - 0.06, nose.x, q.y));
	q.z += features.y * tip;
	q += normalize(n + vec3(0.0, -0.9, 0.3)) * beard * chin;
	return mix(p, skull + q * (1.0 + frame.z), head);
}

void vertex() {
	rest = VERTEX;
	ivec4 j = ivec4(CUSTOM0 * 255.0 + 0.5);
	vec4 w = CUSTOM1 / max(0.01, dot(CUSTOM1, vec4(1.0)));
	ivec4 parts = ivec4(part_of(j.x), part_of(j.y), part_of(j.z), part_of(j.w));
	kind = vec4(0.0, dot(w, vec4(equal(parts, ivec4(8)))), 0.0, 0.0);
	// The bake marks cloth in the top half of alpha, metal below it.
	float cloth = step(0.497, COLOR.a);
	shine = (COLOR.a - 0.5 * cloth) * 2.0;
	kind.x = cloth;
	float loose = 0.0;
	if (cloth > 0.5) {
		vec3 c = COLOR.rgb;
		vec3 axis = vec3(0.57735);
		float grey = dot(c, vec3(0.333));
		c = c * cos(dye.x) + cross(axis, c) * sin(dye.x) + axis * dot(axis, c) * (1.0 - cos(dye.x));
		COLOR.rgb = clamp(mix(vec3(grey), c, dye.y) * dye.z, 0.0, 1.0);
	} else {
		// A scarf may share the colour of the hair, but it hangs from the chest.
		float locks = hair_kind * step(0.5, kind.y) * (1.0 - smoothstep(0.16, 0.30, distance(COLOR.rgb, hair)));
		locks *= step(distance(COLOR.rgb, hair), distance(COLOR.rgb, skin_dye));
		// Black eyes stay black under white hair.
		vec3 q = (VERTEX - skull - vec3(0.0, nose.x, 0.0)) / nose.y;
		locks *= 1.0 - step(0.5, q.z) * step(abs(q.x), 0.6) * step(0.05, q.y) * step(q.y, 0.45);
		vec3 rested = COLOR.rgb;
		float light = dot(COLOR.rgb, vec3(0.333)) / max(0.05, dot(hair, vec3(0.333)));
		vec3 dyed = mix(hair_dye, vec3(0.80, 0.78, 0.76), greying) * clamp(light, 0.5, 1.5);
		COLOR.rgb = mix(min(COLOR.rgb * tone, vec3(1.0)), min(dyed, vec3(1.0)), locks);
		// Locks lift at their ends, farthest from the skull. They stay put at the brow.
		loose = locks * smoothstep(0.07, 0.16, length(VERTEX - skull)) * (1.0 - smoothstep(-0.06, 0.04, VERTEX.z - skull.z));
		// Skin and fur have one colour, gloves, hats and straps others.
		kind.z = (1.0 - step(0.02, shine)) * (1.0 - locks) * (1.0 - smoothstep(0.12, hair_kind > 0.5 ? 0.20 : 0.32, distance(rested, skin_dye)));
	}
	float leaning = 0.0;
	if (fine) {
		for (int k = 0; k < 4; k++) { leaning += w[k] * texelFetch(bones, ivec2(j[k] * 3 + 2, parts_row), 0).x; }
		float chin;
		VERTEX = shaped(VERTEX, NORMAL, dot(w, vec4(equal(parts, ivec4(0)))), kind.y, chin);
		kind.w = chin;
	}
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
		int part = uneven || looking ? parts[k] : 0;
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
	if (leaning > 0.0 && abs(stoop) > 0.005) {
		vec3 hips = (pivot(leg_left.x) + pivot(leg_right.x)) * 0.5;
		mat3 bow_down = around(vec3(1.0, 0.0, 0.0), stoop * leaning);
		at = hips + bow_down * (at - hips);
		normal = bow_down * normal;
	}
	VERTEX = at + (dot(air, air) > 0.0004 && kind.y < 0.5 ? hanging(rest, cloth) : vec3(0.0));
	if (loose > 0.0) {
		float beat = TIME * 6.1 + rest.y * 21.0 + rest.x * 13.0 + dye.x * 20.0;
		VERTEX += vec3(air.x, 0.25 * length(air), air.y) * loose * (0.028 + 0.014 * sin(beat)) * rorelse;
	}
	// A long skirt settles on the floor around a bench and on the slope it crosses.
	VERTEX.y = max(VERTEX.y, dot(slope, at.xz) + 0.008);
	NORMAL = normalize(normal);
}

float speck(vec2 p) { return fract(sin(dot(p, vec2(12.9898, 78.233))) * 43758.5453); }
float blot(vec2 p) {
	vec2 i = floor(p), f = smoothstep(0.0, 1.0, fract(p));
	return mix(mix(speck(i), speck(i + vec2(1.0, 0.0)), f.x), mix(speck(i + vec2(0.0, 1.0)), speck(i + vec2(1.0, 1.0)), f.x), f.y);
}
float band(float d, float half_width) { return 1.0 - smoothstep(half_width * 0.7, half_width * 1.3, abs(d)); }

// Cloth remembers its loom and its years.
vec3 worn(vec3 c) {
	if (fine && weave == 1) { c *= 1.0 - 0.10 * step(0.5, fract((rest.x + rest.y) * 34.0)); }
	else if (fine && weave == 2) { c *= 1.0 - 0.09 * step(0.72, fract(rest.y * 13.0)) - 0.09 * step(0.72, fract((rest.x + rest.z) * 13.0)); }
	float old = blot(rest.xy * 9.0 + rest.z * 7.0);
	c = mix(c, vec3(dot(c, vec3(0.333))) * 1.08 + 0.03, wear * 0.55 * smoothstep(0.35, 0.8, old));
	// A darker square of newer cloth, sewn on over a hole.
	vec2 cell = floor(rest.xy * 7.0), in_cell = abs(fract(rest.xy * 7.0) - 0.5);
	float patched = step(1.0 - 0.13 * smoothstep(0.45, 1.0, wear), speck(cell + floor(wear * 97.0)));
	float edge = max(in_cell.x, in_cell.y);
	c *= 1.0 - patched * (0.16 * step(edge, 0.34) + 0.16 * step(0.30, edge) * step(edge, 0.34));
	return mix(c, vec3(0.36, 0.29, 0.22), wear * 0.55 * (1.0 - smoothstep(0.05, 0.42, rest.y + 0.12 * old)));
}
vec3 marked(vec3 c) {
	vec3 q = rest - skull;
	if (kind.y > 0.5) {
		float ahead = smoothstep(0.3, 0.6, q.z / nose.y);
		float front = ahead * kind.z;
		vec2 f = vec2(abs(q.x), q.y - nose.x);
		float paint = 0.0;
		if (marks.x == 1.0) { paint = max(band(f.y + 0.004, 0.004), band(f.y - 0.010, 0.004)) * step(0.024, f.x); }
		else if (marks.x == 2.0) { paint = band(f.x - 0.034, 0.005) * step(f.y, 0.020); }
		else if (marks.x == 3.0) { paint = band(f.x, 0.006) * step(0.045, f.y) * step(f.y, 0.085); paint = max(paint, band(length(f - vec2(0.040, 0.0)), 0.006)); }
		else if (marks.x == 4.0) { paint = band(f.y - 0.055 + f.x * 0.5, 0.005); }
		c = mix(c, ink, paint * front * 0.85);
		// Lines beside the eyes, across the brow and down from the nose.
		float line = band(f.y - 0.062, 0.0016) + band(f.y - 0.073, 0.0016) * step(f.x, 0.035) + band(f.x - 0.024 - (0.0 - f.y) * 0.55, 0.002) * step(f.y, 0.0) * step(-0.030, f.y);
		c *= 1.0 - 0.35 * wrinkles * min(line, 1.0) * front * (1.0 - kind.w);
		float across = q.x - marks.w * (0.036 + f.y * 0.35);
		float scar = abs(marks.w) * band(across, 0.0032) * step(-0.030, f.y) * step(f.y, 0.065) * front;
		c = mix(c, c * 0.55 + vec3(0.40, 0.22, 0.20), scar);
		// Fur greys from the muzzle up. A beard takes the colour of the hair.
		c = mix(c, vec3(0.80, 0.78, 0.76), (1.0 - hair_kind) * smoothstep(0.10, 0.22, dot(c, vec3(0.333))) * greying * ahead * (1.0 - smoothstep(0.0, 0.06, f.y)) * 0.8);
		c = mix(c, mix(hair_dye, vec3(0.80, 0.78, 0.76), greying) * (0.85 + 0.3 * blot(q.xy * 90.0)), hair_kind * smoothstep(0.25, 0.6, kind.w) * step(0.001, beard));
	} else if (kind.z > 0.5) {
		float line = 0.0;
		if (marks.y == 1.0) { line = band(fract(rest.y * 11.0) - 0.5, 0.11) * step(0.45, fract(rest.y * 2.2)); }
		else if (marks.y == 2.0) { line = band(fract(rest.y * 9.0 + abs(fract(rest.z * 22.0) - 0.5) * 0.8) - 0.5, 0.10); }
		else if (marks.y == 3.0) { line = band(length(fract(vec2(rest.y * 14.0, rest.z * 14.0)) - 0.5), 0.16); }
		else if (marks.y == 4.0) { line = band(fract(rest.y * 6.0 + sin(rest.z * 40.0) * 0.12) - 0.5, 0.09); }
		c = mix(c, ink, line * 0.75);
	}
	// Spots and patches of the coat.
	float coat = 0.0;
	if (marks.z == 1.0) { coat = smoothstep(0.66, 0.72, blot(rest.xy * 38.0 + rest.z * 31.0)); }
	else if (marks.z == 2.0) { coat = smoothstep(0.56, 0.62, blot(rest.xy * 11.0 + rest.z * 9.0)); }
	return c * (1.0 - 0.30 * coat * kind.z);
}

void fragment() {
	// Someone coming into view gathers out of a fine weave, never a pop.
	if (present < 1.0) {
		vec2 cell = floor(mod(FRAGCOORD.xy, 4.0));
		if (fract(dot(cell, vec2(0.4375, 0.6875)) + 0.03) > present) { discard; }
	}
	vec3 dressed = COLOR.rgb;
	if (kind.x > 0.5) { dressed = worn(dressed); }
	else if (fine) { dressed = marked(dressed); }
	vec3 f = penslat(dressed, rest.xy * 0.62 + rest.z * 0.41, 0.30);
	// Wind runs through a pelt in waves, lighter where it parts the hair.
	float pelt = (1.0 - hair_kind) * kind.z * length(air) * rorelse;
	f *= 1.0 + 0.16 * pelt * sin(TIME * 4.3 + rest.y * 26.0 + rest.x * 17.0 + 4.0 * blot(rest.xy * 12.0 + rest.z * 9.0));
	// Hems, cuffs and boots gather the dust of the road.
	f *= mix(0.86, 1.0, smoothstep(0.0, 0.55, rest.y));
	// Rain darkens cloth from the shoulders down and leaves skin shining.
	float up = (INV_VIEW_MATRIX * vec4(NORMAL, 0.0)).y;
	float soaked = damp.x * mix(0.35, 1.0, kind.x) * smoothstep(-0.4, 0.5, up + damp.x * 1.3 - 0.5 + 0.5 * blot(rest.xy * 14.0 + rest.z * 9.0));
	f *= 1.0 - 0.42 * soaked * kind.x - 0.12 * soaked;
	f = mix(f, nedfall.rgb, damp.y * smoothstep(0.45, 0.75, up + 0.3 * blot(rest.xz * 30.0) - 0.1) * step(0.35, rest.y));
	vec3 world = (INV_VIEW_MATRIX * vec4(VERTEX, 1.0)).xyz;
	// Cloud shade and the blue of night stay out of doors.
	if (!within(world, 0.0)) { f = ute(f, world.xz - nollpunkt); }
	ALBEDO = lin(f);
	float rim = pow(1.0 - clamp(dot(NORMAL, VIEW), 0.0, 1.0), 3.0);
	EMISSION = (himmelsken * (weave == 3 ? 0.55 + 0.9 * kind.x : 0.55) + shine * himmelsken * 0.8) * rim * (0.4 + ALBEDO) + himmelsken * soaked * 0.5 * (rim + 0.25 * smoothstep(0.6, 1.0, up)) + ALBEDO * bounce(world);
	ROUGHNESS = 1.0 - 0.5 * max(shine, soaked);
}
void light() {
	DIFFUSE_LIGHT += malat(NORMAL, LIGHT, ATTENUATION, LIGHT_COLOR, LIGHT_IS_DIRECTIONAL, VIEW_MATRIX);
}
