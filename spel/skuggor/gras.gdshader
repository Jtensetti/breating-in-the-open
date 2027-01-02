shader_type spatial;
render_mode cull_disabled, skip_vertex_transform;
stencil_mode write, 1;   // leaves ask the outline to pass them by
#include "ljus.gdshaderinc"
// The mesh is built in huvud.gd, _grasmesh():
//   UV.y   height along the blade, 0 at the root and 1 at the top. Across a petal in the flower
//   UV.x   0 to 1 across the blade. 2 is the middle of the flower and 3 the edge of the petals
//   NORMAL the blade's sideways direction. The light uses a normal straight up instead
global uniform vec2 vind; global uniform vec3 spelare; global uniform float rorelse;
varying float petal;                // across a petal, -1 to 1 where it is widest
varying float hojd; varying float sida; varying float gront;
varying vec3 farg;

// The fields of the meadow. The same formulas are in mark.gdshader, so that the root of the blade meets the colour of the ground.
float h2(vec2 p) { p = fract(p * vec2(0.1031, 0.1030)); p += dot(p, p.yx + 33.33); return fract((p.x + p.y) * p.x); }
float brus(vec2 p) { vec2 i = floor(p), f = fract(p); f = f * f * (3.0 - 2.0 * f); return mix(mix(h2(i), h2(i + vec2(1, 0)), f.x), mix(h2(i + vec2(0, 1)), h2(i + vec2(1, 1)), f.x), f.y); }
float gronska(vec3 c) { return smoothstep(-0.05, 0.0, c.g - c.r) * smoothstep(0.14, 0.24, c.g - c.b); }
global uniform float season; // +1 in the wet half of the year, -1 in the dry
vec3 angsfarg(float f) {
	f -= 0.1 * season;
	vec3 c = mix(vec3(0.32, 0.43, 0.17), vec3(0.50, 0.56, 0.21), smoothstep(0.22, 0.50, f));
	return mix(c, vec3(0.66, 0.58, 0.27), smoothstep(0.56, 0.82, f));
}

void vertex() {
	bool krona = UV.x > 1.5;
	hojd = krona ? 1.0 : UV.y; sida = UV.x; petal = UV.y * 2.0 - 1.0;
	// The client marks the tufts that only fill the near meadow with a negative alpha.
	bool nara = COLOR.a < -0.5;
	float blom = nara ? -1.0 - COLOR.a : COLOR.a;
	bool blommar = blom > 0.1;
	vec3 rot = (MODEL_MATRIX * vec4(0.0, 0.0, 0.0, 1.0)).xyz;
	vec2 jord = MODEL_MATRIX[3].xz - nollpunkt;
	float avst = length(rot - CAMERA_POSITION_WORLD);
	float slump = h2(jord * 3.7);
	float liten = brus(jord * 0.17 + 3.0);
	float f = brus(jord * 0.045 + 11.0) * 0.65 + liten * 0.35;
	float torr = smoothstep(0.40, 0.72, f);
	gront = gronska(COLOR.rgb);

	// Tufts of different height: low in some bands, bushy in others
	vec3 lokal = VERTEX;
	lokal.y *= mix(0.72, 1.45, smoothstep(0.25, 0.72, liten)) * (0.88 + 0.24 * slump);
	lokal.xz *= mix(1.55, 1.15, slump);
	float ax = 0.0;
	if (krona) {
		// Tufts without a flower fold the head to a point
		if (!blommar) { lokal = vec3(0.0); }
	} else {
		float at = sign(UV.x - 0.5);
		// A few long blades carry a feathery plume, more often where the meadow is dry
		if (!blommar && gront > 0.5 && slump > mix(0.86, 0.52, torr)) { ax = smoothstep(0.6, 0.78, hojd); }
		float bredd = ax * (0.006 + 0.010 * smoothstep(3.0, 20.0, avst)) * (1.0 - step(0.99, hojd));
		// A little wider from afar, or the thin blades flicker
		bredd += (0.005 * smoothstep(3.0, 14.0, avst) + 0.012 * smoothstep(12.0, 55.0, avst)) * (1.0 - hojd * 0.5);
		lokal += NORMAL * (at * bredd);
	}

	vec3 v = (MODEL_MATRIX * vec4(lokal, 1.0)).xyz;
	// Sinks down softly far away instead of disappearing
	v.y -= (nara ? smoothstep(34.0, 56.0, avst) : smoothstep(65.0, 110.0, avst)) * 1.25;
	float vag = sin(TIME * 1.7 - dot(jord, normalize(vind + vec2(0.001))) * 0.32) * 0.5 + 0.6 + sin(TIME * 4.3 + jord.x * 1.3 + jord.y) * 0.16;
	v.xz += vind * vag * 0.13 * hojd * hojd * rorelse;
	vec3 d = v - spelare; float n = 1.0 - smoothstep(0.2, 1.1, length(d.xz)); n *= 1.0 - smoothstep(0.5, 2.0, abs(d.y));
	v.xz += normalize(d.xz + vec2(0.001)) * n * 0.5 * hojd; v.y -= n * 0.35 * hojd;

	// The colour is computed per corner. Heather and moss keep their own tone.
	if (krona) {
		if (blom < 0.4) { farg = slump > 0.5 ? vec3(1.0, 0.76, 0.22) : vec3(0.94, 0.40, 0.24); }
		else if (blom < 0.6) { farg = vec3(1.0, 0.96, 0.87); }
		else { farg = vec3(0.70, 0.56, 0.88); }
	} else {
		float ton = fract(NORMAL.x * 5.7 + slump);
		vec3 bas = mix(COLOR.rgb, angsfarg(f + (slump - 0.5) * 0.2), gront * 0.78);
		vec3 topp = mix(bas * 1.22, vec3(0.86, 0.72, 0.34), gront * (0.25 + 0.4 * torr));
		farg = mix(bas * 0.86, topp, hojd) * (0.9 + 0.2 * ton);
		farg = mix(farg, vec3(0.82, 0.64, 0.36), ax * 0.8);
	}
	farg = ute(farg, jord);

	VERTEX = (VIEW_MATRIX * vec4(v, 1.0)).xyz;
	NORMAL = normalize((VIEW_MATRIX * vec4(0.0, 1.0, 0.0, 0.0)).xyz);
}
void fragment() {
	vec3 f = farg;
	if (sida > 1.5) {
		// Each petal is cut round from its wedge, with a vein and a pale rim.
		float out_ = sida - 2.0;
		float side = petal / max(out_, 0.05);
		if (out_ > 0.30 && out_ > 0.98 - 0.42 * side * side) { discard; }
		f *= (0.80 + 0.28 * out_) * (1.0 - 0.14 * (1.0 - smoothstep(0.0, 0.22, abs(side))));
		f = mix(vec3(0.95, 0.66, 0.16), f, smoothstep(0.20, 0.27, out_));
	} else {
		// A golden edge on one side of the blade, like a brush stroke
		f = mix(f, vec3(0.93, 0.78, 0.40), smoothstep(0.62, 0.88, sida) * hojd * gront * 0.55);
	}
	ALBEDO = lin(f); ROUGHNESS = 1.0; SPECULAR = 0.0;
}
void light() {
	// The tips let light through when you look towards the sun
	float mot = clamp(dot(-VIEW, LIGHT), 0.0, 1.0);
	DIFFUSE_LIGHT += ((0.76 + 0.7 * mot * mot * mot * hojd) * ATTENUATION) * LIGHT_COLOR / PI;
	if (LIGHT_IS_DIRECTIONAL) { DIFFUSE_LIGHT += (1.0 - ATTENUATION) * mix(markstuds, himmelsken, 0.45 + 0.5 * hojd); }
}
