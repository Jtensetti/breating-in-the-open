shader_type spatial;
render_mode cull_disabled, depth_draw_opaque, shadows_disabled;
#include "ljus.gdshaderinc"
global uniform float rorelse;
// How far the wind has pushed the surface. Wind times the clock would fling the
// whole lake sideways at every change of wind.
uniform vec2 blown;
uniform float quality = 1.0;    // 0 leaves only the sky in the mirror, see detail.gd
uniform float high_water = 0.0; // metres, from ground::high_water
uniform vec3 himmel : source_color = vec3(0.55, 0.78, 0.92);
uniform vec3 zenit : source_color = vec3(0.2, 0.47, 0.82);
uniform sampler2D bed_depth : hint_depth_texture, filter_nearest, repeat_disable;
uniform sampler2D drawn : hint_screen_texture, filter_linear, repeat_disable;
varying vec3 varld;
varying vec3 nar;   // the same surface, counted from a nearby mark
varying vec3 stream;
float h2(vec2 p) { p = fract(p * vec2(0.1031, 0.1030)); p += dot(p, p.yx + 33.33); return fract((p.x + p.y) * p.x); }
float brus(vec2 p) { vec2 i = floor(p), f = fract(p); f = f * f * (3.0 - 2.0 * f); return mix(mix(h2(i), h2(i + vec2(1, 0)), f.x), mix(h2(i + vec2(0, 1)), h2(i + vec2(1, 1)), f.x), f.y); }
void vertex() {
	varld = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
	nar.xz = nara_plats(MODEL_MATRIX, VERTEX); nar.y = varld.y;
	// Decode before interpolation so tidal water blends into a still
	// estuary instead of picking up the sea's unused colour channels.
	float flowing = step(0.09, COLOR.g) * (1.0 - step(0.96, COLOR.g));
	float river = flowing * step(0.25, COLOR.g);
	stream = vec3((COLOR.ba - vec2(0.5)) * 4.0, 1.0) * flowing;
	// Same fade as ground::lifted. Springs on the sky islands never swell.
	float swell = varld.y < -2.0 ? 1.0 : clamp(varld.y / 0.8, 0.0, 1.0);
	VERTEX.y += high_water * swell * smoothstep(0.25, 0.36, COLOR.g) * (1.0 - step(150.0, varld.y));
	float t = TIME * rorelse;
	float lift = (sin(nar.x * 0.35 + t * 1.1) + sin(nar.z * 0.27 - t * 0.9));
	VERTEX.y += lift * mix(0.05, 0.018, COLOR.g) * (1.0 - river) * rorelse;
}

// Two overlapping drifts keep fine foam moving downstream, even around
// bends where an unbounded time offset would tear neighbouring streaks apart.
float foam(vec2 p, vec2 direction) {
	return brus(p * 1.55) * 0.60 + brus((p - direction * 0.48) * 1.55) * 0.40;
}

// What stands on the far bank, found by walking the mirrored ray across the
// picture. Alpha is how sure we are. Past the edge of the picture the sky takes over.
vec4 mirrored_bank(vec3 from, vec3 ray, mat4 project, mat4 unproject) {
	float stride = 0.35 + length(from) * 0.05;
	vec3 at = from;
	for (int i = 0; i < 12; i++) {
		at += ray * stride;
		stride *= 1.5;
		vec4 clip = project * vec4(at, 1.0);
		vec2 uv = clip.xy / clip.w * 0.5 + 0.5;
		if (clip.w <= 0.0 || uv.x < 0.0 || uv.x > 1.0 || uv.y > 1.0) { break; }
		float deep = textureLod(bed_depth, uv, 0.0).r;
		vec4 there = unproject * vec4(vec3(uv, deep) * 2.0 - 1.0, 1.0);
		float behind = there.z / there.w - at.z;
		if (behind > 0.0 && behind < stride * 1.3 + 0.5) {
			float edge = smoothstep(0.0, 0.10, uv.x) * smoothstep(0.0, 0.10, 1.0 - uv.x) * smoothstep(0.0, 0.14, 1.0 - uv.y);
			return vec4(textureLod(drawn, uv, 0.0).rgb, edge);
		}
	}
	return vec4(0.0);
}

void fragment() {
	// The drawn bed gives the true water column, so clarity and foam follow every
	// stone, post and hull. Far off the surveyed depth in the mesh takes over.
	vec4 under_pixel = INV_PROJECTION_MATRIX * vec4(vec3(SCREEN_UV, texture(bed_depth, SCREEN_UV).r) * 2.0 - 1.0, 1.0);
	vec3 bed = (INV_VIEW_MATRIX * vec4(under_pixel.xyz / under_pixel.w, 1.0)).xyz;
	float far = smoothstep(90.0, 220.0, length(CAMERA_POSITION_WORLD - varld));
	float column = mix(max(varld.y - bed.y, 0.0), COLOR.r * 7.0, far);
	float path = mix(length(bed - varld), COLOR.r * 14.0, far);
	float djup = min(column / 7.0, 1.0);
	// In the flooded workings, only faint ripples reach the pump.
	float below = step(0.75, COLOR.g);
	float t = TIME * rorelse;
	vec2 p = nar.xz; vec2 gone = mix(blown, vec2(0.032, 0.017) * t, below) * (1.0 - stream.z * step(0.25, COLOR.g));
	float e = 0.25;
	float a = brus(p * 0.5 + gone) + brus(p * 1.3 - gone.yx * 1.4) * 0.5;
	float ax = brus((p + vec2(e, 0)) * 0.5 + gone) + brus((p + vec2(e, 0)) * 1.3 - gone.yx * 1.4) * 0.5;
	float az = brus((p + vec2(0, e)) * 0.5 + gone) + brus((p + vec2(0, e)) * 1.3 - gone.yx * 1.4) * 0.5;
	vec3 slope = cross(dFdx(nar), dFdy(nar));
	vec2 tilt = slope.xz * sign(slope.y) / max(abs(slope.y), 0.000001);
	// Small chop for the eye at the bank. It melts into the swell further out.
	float close = 1.0 - smoothstep(8.0, 45.0, length(CAMERA_POSITION_WORLD - varld));
	vec2 chop = (texture(penslar, p * 0.31 + gone * 0.35).rb + texture(penslar, p.yx * 0.47 - gone * 0.27).br - 1.0) * close * (1.0 - below * 0.7);
	vec3 n = normalize(vec3((a - ax) * 0.55 + chop.x * 0.15, 1.0, (a - az) * 0.55 + chop.y * 0.15)
		+ vec3(tilt.x, 0.0, tilt.y) * stream.z);
	vec3 titt = normalize(CAMERA_POSITION_WORLD - varld);
	float fres = pow(1.0 - clamp(dot(n, titt), 0.0, 1.0), 3.0);
	vec3 grund = lin(vec3(0.27, 0.70, 0.66)), djupt = lin(vec3(0.05, 0.32, 0.46));
	// Standing water keeps its colour: no swell to grey it, little sky on its face.
	float still = step(0.25, COLOR.g) * (1.0 - step(0.33, COLOR.g)) * (1.0 - smoothstep(0.0, 0.15, length(stream.xy)));
	grund = mix(grund, lin(vec3(0.10, 0.66, 0.62)), still);
	vec3 f = mix(grund, djupt, 1.0 - exp(-column * mix(0.42, 0.8, still)));
	// Long strokes of colour lie across the swell and travel with it.
	vec3 strokes = texture(penslar, p * vec2(0.055, 0.085) + gone * 0.10).rgb - 0.5;
	f *= 1.0 + (strokes.r * 0.12 + strokes.b * 0.08) * (1.0 - below);
	// One broken line where the water meets land, and a second that the swell
	// washes in. Rivers and pools have no swell.
	float lace = texture(penslar, p * 0.43 + gone * 0.12).b + a * 0.35 - 0.76;
	float wash = fract(t * 0.11 + lace * 0.25 + nar.x * 0.013 + nar.z * 0.009);
	float skum = 1.0 - smoothstep(0.03, 0.15, column + lace * 0.22);
	skum = max(skum, (1.0 - smoothstep(0.0, 0.11, abs(column - (1.0 - wash) * 0.62))) * wash * (1.0 - wash) * 2.4 * (1.0 - step(0.25, COLOR.g)) * smoothstep(-0.12, 0.10, lace));
	skum *= step(0.0001, COLOR.r) * (1.0 - below);
	float streak = 0.5;
	if (stream.z > 0.001) {
		float speed = length(stream.xy);
		vec2 forward = stream.xy / max(speed, 0.01);
		float phase = fract(t * 0.25);
		float alternate = fract(phase + 0.5);
		streak = mix(foam(p - stream.xy * (phase - 0.5) * 4.0, forward),
			foam(p - stream.xy * (alternate - 0.5) * 4.0, forward),
			smoothstep(0.25, 0.5, abs(phase - 0.5)));
		float rapids = smoothstep(0.3, 1.55, speed + length(tilt) * 0.7);
		float detail_range = 1.0 - smoothstep(45.0, 155.0, length(CAMERA_POSITION_WORLD - varld));
		float flecks = smoothstep(0.72 - rapids * 0.10, 0.89, streak);
		skum = max(skum, flecks * (0.14 + rapids * 0.71) * stream.z * detail_range);
		f = mix(f, lin(vec3(0.21, 0.63, 0.58)), stream.z * (0.21 + 0.17 * rapids));
	}
	vec3 mineral = mix(lin(vec3(0.25,0.72,0.65)), lin(vec3(0.035,0.12,0.21)), smoothstep(0.0,0.84,djup));
	f = mix(f, mineral, below);
	// Peat stains the slow water. Air caught in a drop whitens the lip.
	float fen = 1.0 - smoothstep(0.01, 0.065, abs(COLOR.g - 0.36));
	float fall = 1.0 - smoothstep(0.01, 0.055, abs(COLOR.g - 0.60));
	float vent = 1.0 - smoothstep(0.006, 0.05, min(abs(COLOR.g - 0.68), abs(COLOR.g - 0.90)));
	// Water over white glaze stays as clear as a washed plate.
	float glass = 1.0 - smoothstep(0.01, 0.05, abs(COLOR.g - 0.44));
	f = mix(f, mix(lin(vec3(0.46, 0.74, 0.90)), lin(vec3(0.07, 0.34, 0.72)), 1.0 - exp(-column * 0.7)), glass);
	f = mix(f, lin(vec3(0.33, 0.35, 0.18)), fen * (0.7 + 0.15 * a));
	if (fall > 0.0) {
		// On a steep sheet the streaks hang down and run with the drop.
		vec2 side = normalize(vec2(-stream.y, stream.x) + 1e-5);
		streak = brus(vec2(dot(p, side) * 5.0, varld.y * 0.8 + t * 2.6)) * 0.6 + brus(vec2(dot(p, side) * 13.0, varld.y * 1.7 + t * 3.4)) * 0.4;
		f = mix(f, lin(vec3(0.20, 0.50, 0.86)), fall);
	}
	skum = mix(skum, 0.25 + 0.95 * smoothstep(0.34, 0.66, streak), fall * smoothstep(0.15, 1.40, length(tilt)));
	f = mix(f, lin(vec3(0.31, 0.88, 0.73)), vent * (0.43 + 0.17 * a));
	// Level water mirrors the pale horizon, tilted faces the blue above it.
	float up = clamp(reflect(-titt, n).y, 0.0, 1.0);
	vec3 mirrored = mix(lin(himmel) * 0.64, lin(zenit) * 0.9, pow(up, 0.45));
	float sure = 0.0;
	if (quality > 0.5 && fres > 0.10 && below < 0.5 && fall < 0.5 && titt.y > 0.0) {
		// Ripples pull the picture out along the line of sight.
		vec3 calm = normalize(vec3(n.x * 0.22, 1.0, n.z * 0.22));
		vec4 bank = mirrored_bank(VERTEX, mat3(VIEW_MATRIX) * reflect(-titt, calm), PROJECTION_MATRIX, INV_PROJECTION_MATRIX);
		sure = bank.a * smoothstep(0.10, 0.30, fres);
		mirrored = mix(mirrored, bank.rgb * 0.92, sure);
	}
	f = mix(f, mix(mirrored, lin(vec3(0.11,0.24,0.28)), below), clamp((0.08 + fres * 0.60 * (1.0 + strokes.r * 0.4)) * (1.0 - 0.6 * still) + 0.30 * sure, 0.0, 1.0));
	EMISSION = mineral * below * (0.17 + 0.04 * a) + vent * vec3(0.014, 0.07, 0.04);
	f = mix(f, vec3(0.9), skum * 0.75);
	// Solglitter
	float g = smoothstep(0.16, 0.34, chop.x * chop.y * 4.0) * smoothstep(0.75, 1.15, a) * (1.0 - smoothstep(60.0, 260.0, length(varld - CAMERA_POSITION_WORLD)));
	ALBEDO = f * mix(0.80, 1.0, below) + g * mix(0.12, 0.035, below);
	NORMAL = normalize((VIEW_MATRIX * vec4(n, 0.0)).xyz);
	// Looking down into the Inkwell opens a window onto the fry.
	// Keep the distant surface and the white lip of the ford intact.
	// Look down through a few metres of clear water. A slanting look meets the sky.
	float opacity = clamp(1.0 - exp(-path * mix(mix(0.26, 0.55, still), 0.20, glass)) * (1.0 - fres * 0.85) + skum + 0.06, 0.0, 0.985) * smoothstep(0.0, 0.04, column + skum);
	float near_pool = below * (1.0 - smoothstep(25.0, 68.0, length(CAMERA_POSITION_WORLD - varld)));
	ALPHA = mix(opacity, min(opacity, 0.40 + 0.48 * fres + skum), near_pool);
	ALPHA *= mix(1.0, smoothstep(0.0, 0.045, COLOR.r + (streak - 0.5) * 0.03), fall * smoothstep(0.5, 1.2, length(tilt)));
	if (titt.y < -0.02 && fall < 0.5) {
		// From below the surface is a round window of sky overhead. Further
		// out it mirrors the water under it.
		float window = smoothstep(0.50, 0.74, -titt.y + (streak - 0.5) * 0.10 + n.x * 0.5);
		float noon = dot(lin(himmel), vec3(0.3, 0.59, 0.11));
		ALBEDO = vec3(0.0);
		EMISSION = mix(vec3(0.03, 0.16, 0.19) * (0.25 + noon), mix(lin(himmel), lin(zenit), 0.4) * 0.9 + g * 0.3, window);
		ALPHA = mix(0.97, 0.55, window);
	}
	ROUGHNESS = 0.12; SPECULAR = 0.6;
}
