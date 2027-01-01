shader_type spatial;
render_mode cull_disabled, depth_draw_opaque, shadows_disabled;
#include "ljus.gdshaderinc"
global uniform vec2 vind;
global uniform float rorelse;
uniform float high_water = 0.0; // metres, from ground::high_water
uniform vec3 himmel : source_color = vec3(0.55, 0.78, 0.92);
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

void fragment() {
	float djup = COLOR.r;
	// In the flooded workings, only faint ripples reach the pump.
	float below = step(0.75, COLOR.g);
	float t = TIME * rorelse;
	vec2 p = nar.xz; vec2 v = mix(vind * 0.25, vec2(0.032, 0.017), below) * (1.0 - stream.z * step(0.25, COLOR.g));
	float e = 0.25;
	float a = brus(p * 0.5 + v * t) + brus(p * 1.3 - v.yx * t * 1.4) * 0.5;
	float ax = brus((p + vec2(e, 0)) * 0.5 + v * t) + brus((p + vec2(e, 0)) * 1.3 - v.yx * t * 1.4) * 0.5;
	float az = brus((p + vec2(0, e)) * 0.5 + v * t) + brus((p + vec2(0, e)) * 1.3 - v.yx * t * 1.4) * 0.5;
	vec3 slope = cross(dFdx(nar), dFdy(nar));
	vec2 tilt = slope.xz * sign(slope.y) / max(abs(slope.y), 0.000001);
	vec3 n = normalize(vec3((a - ax) * 0.55, 1.0, (a - az) * 0.55)
		+ vec3(tilt.x, 0.0, tilt.y) * stream.z);
	vec3 titt = normalize(CAMERA_POSITION_WORLD - varld);
	float fres = pow(1.0 - clamp(dot(n, titt), 0.0, 1.0), 3.0);
	vec3 grund = lin(vec3(0.33, 0.74, 0.72)), djupt = lin(vec3(0.06, 0.31, 0.44));
	vec3 f = mix(grund, djupt, smoothstep(0.0, 0.75, djup));
	// Long strokes of colour lie across the swell and travel with it.
	vec3 strokes = texture(penslar, p * vec2(0.055, 0.085) + v * t * 0.10).rgb - 0.5;
	f *= 1.0 + (strokes.r * 0.24 + strokes.b * 0.16) * (1.0 - below);
	float skum = (1.0 - smoothstep(0.02, 0.13, djup + (a - 0.75) * 0.06 + sin(t * 0.8 + nar.x * 0.2 + nar.z * 0.13) * 0.012)) * step(0.0001, djup);
	if (stream.z > 0.001) {
		float speed = length(stream.xy);
		vec2 forward = stream.xy / max(speed, 0.01);
		float phase = fract(t * 0.25);
		float alternate = fract(phase + 0.5);
		float streak = mix(foam(p - stream.xy * (phase - 0.5) * 4.0, forward),
			foam(p - stream.xy * (alternate - 0.5) * 4.0, forward),
			smoothstep(0.25, 0.5, abs(phase - 0.5)));
		float rapids = smoothstep(0.3, 1.55, speed + length(tilt) * 0.7);
		float detail_range = 1.0 - smoothstep(45.0, 155.0, length(CAMERA_POSITION_WORLD - varld));
		float flecks = smoothstep(0.72 - rapids * 0.10, 0.89, streak);
		skum = max(skum, flecks * (0.32 + rapids * 0.53) * stream.z * detail_range);
		f = mix(f, lin(vec3(0.21, 0.63, 0.58)), stream.z * (0.21 + 0.17 * rapids));
	}
	vec3 mineral = mix(lin(vec3(0.25,0.72,0.65)), lin(vec3(0.035,0.12,0.21)), smoothstep(0.0,0.84,djup));
	f = mix(f, mineral, below);
	// Peat stains the slow water. Air caught in a drop whitens the lip.
	float fen = 1.0 - smoothstep(0.01, 0.065, abs(COLOR.g - 0.36));
	float fall = 1.0 - smoothstep(0.01, 0.055, abs(COLOR.g - 0.60));
	float vent = 1.0 - smoothstep(0.006, 0.05, min(abs(COLOR.g - 0.68), abs(COLOR.g - 0.90)));
	f = mix(f, lin(vec3(0.33, 0.35, 0.18)), fen * (0.7 + 0.15 * a));
	skum = mix(skum, 0.7 + 0.14 * a, fall * smoothstep(0.15, 1.40, length(tilt)));
	f = mix(f, lin(vec3(0.31, 0.88, 0.73)), vent * (0.43 + 0.17 * a));
	f = mix(f, mix(lin(himmel), lin(vec3(0.11,0.24,0.28)), below), clamp(fres * 0.72 * (1.0 + strokes.r * 0.5), 0.0, 1.0));
	EMISSION = mineral * below * (0.17 + 0.04 * a) + vent * vec3(0.014, 0.07, 0.04);
	f = mix(f, vec3(0.9), skum * 0.75);
	// Solglitter
	float g = smoothstep(1.10, 1.24, a + strokes.b * 0.25) * (1.0 - smoothstep(60.0, 260.0, length(varld - CAMERA_POSITION_WORLD)));
	ALBEDO = f * mix(0.80, 1.0, below) + g * mix(0.22, 0.035, below);
	NORMAL = normalize((VIEW_MATRIX * vec4(n, 0.0)).xyz);
	// Looking down into the Inkwell opens a window onto the fry.
	// Keep the distant surface and the white lip of the ford intact.
	float opacity = clamp(0.5 + djup * 0.6 + fres * 0.4 + skum, 0.0, 0.96);
	float near_pool = below * (1.0 - smoothstep(25.0, 68.0, length(CAMERA_POSITION_WORLD - varld)));
	ALPHA = mix(opacity, min(opacity, 0.40 + 0.48 * fres + skum), near_pool);
	ROUGHNESS = 0.12; SPECULAR = 0.6;
}
