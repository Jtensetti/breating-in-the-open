shader_type spatial;
#include "res://skuggor/ljus.gdshaderinc"
#include "res://skuggor/ice.gdshaderinc"
varying vec3 lay;                   // the land itself, before its relief
varying vec3 varld;
varying vec2 jord;   // the same ground, counted from a nearby mark
global uniform float rorelse;
varying vec3 molten;
uniform vec4 pour_frame = vec4(0.0);
uniform float pour_length = 0.0;
// Rock, fine soils and loose grit develop a surface film at different rates.
uniform vec4 film_axes = vec4(0.0);
uniform vec4 film_edges = vec4(0.0);
uniform sampler2D rain_mask : hint_default_white, filter_linear, repeat_disable;
uniform vec3 rain_frame = vec3(0.0);
varying vec2 pour_m;
float h2(vec2 p) { p = fract(p * vec2(0.1031, 0.1030)); p += dot(p, p.yx + 33.33); return fract((p.x + p.y) * p.x); }
float brus(vec2 p) { vec2 i = floor(p), f = fract(p); f = f * f * (3.0 - 2.0 * f); return mix(mix(h2(i), h2(i + vec2(1, 0)), f.x), mix(h2(i + vec2(0, 1)), h2(i + vec2(1, 1)), f.x), f.y); }
// The fields of the meadow. The same formulas are in gras.gdshader. Change both together.
float gronska(vec3 c) { return smoothstep(-0.05, 0.0, c.g - c.r) * smoothstep(0.14, 0.24, c.g - c.b); }
global uniform float season; // +1 in the wet half of the year, -1 in the dry
vec3 angsfarg(float f) {
	f -= 0.1 * season;
	vec3 c = mix(vec3(0.32, 0.43, 0.17), vec3(0.50, 0.56, 0.21), smoothstep(0.22, 0.50, f));
	return mix(c, vec3(0.66, 0.58, 0.27), smoothstep(0.56, 0.82, f));
}
// X runs downhill from the broken mould. Y is signed distance across
// the pour. Affine coordinates stay continuous across tile and LOD seams.
void vertex() {
	varld = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
	jord = nara_plats(MODEL_MATRIX, VERTEX);
	// Decode the angle on the vertex, so east and just south of east
	// interpolate across the wrap as vectors rather than opposing bearings.
	molten = vec3(0.0);
	if (COLOR.a > 0.0 && COLOR.a < 1.0 && varld.y < 150.0
			&& max(abs(varld.x), abs(varld.z)) > 4000.0) {
		float code = floor(COLOR.a * 255.0 + 0.5);
		float angle = (code - 1.0) * TAU / 240.0;
		molten = vec3(vec2(cos(angle), sin(angle)) * step(code, 240.0), 1.0);
		COLOR.a = 1.0;
	}
	vec2 offset_m = varld.xz - pour_frame.xy;
	pour_m = vec2(dot(offset_m, pour_frame.zw), dot(offset_m, vec2(-pour_frame.w, pour_frame.z)));
#ifdef FAR
	// The engine hazes by the position it is given. Islands overhead would sink
	// into one flat pale tone, so they are drawn in place but hazed as if nearer.
	POSITION = PROJECTION_MATRIX * (MODELVIEW_MATRIX * vec4(VERTEX, 1.0));
	if (varld.y > 150.0) {
		vec3 eye = CAMERA_POSITION_WORLD - MODEL_MATRIX[3].xyz;
		VERTEX = eye + (VERTEX - eye) * (420.0 / (420.0 + length(VERTEX - eye)));
	}
#endif
}

// The glazed slopes of the Porcelain Hills: cobalt flowers and trailing stems
// under the glaze, and gold where the glaze has split.
vec3 glaze(vec3 c, vec2 p, float px, float broad, float flat_part) {
	float seen = 1.0 - smoothstep(0.06, 0.35, px);
	c *= vec3(0.77, 0.75, 0.72) + 0.18 * broad;
	// Moss finds the grit that gathers on the level ledges.
	float tuft = brus(p * 11.0) - 0.5;
	float moss = smoothstep(0.63, 0.67, brus(p * 0.31 + 40.0) + 0.16 * (brus(p * 2.7) - 0.5) + 0.14 * tuft * seen) * flat_part;
	c = mix(c, vec3(0.40, 0.47, 0.19) * (0.75 + 0.5 * brus(p * 3.9) + 0.9 * tuft * seen), moss * 0.9);
	if (seen <= 0.0) { return c; }
	const vec3 COBALT = vec3(0.08, 0.17, 0.60);
	vec2 cell = floor(p / 4.6), v = p / 4.6 - cell - 0.5 - 0.22 * (vec2(h2(cell), h2(cell + 3.0)) - 0.5);
	float a = atan(v.y, v.x) + 6.28 * h2(cell + 8.0), r = length(v);
	float petal = 0.30 * (0.62 + 0.38 * abs(cos(a * 3.0)));
	float keep = step(h2(cell + 13.0), 0.55) * (1.0 - moss);
	seen *= 1.0 - moss;
	float body = (1.0 - smoothstep(petal - 0.02, petal, r)) * keep;
	float veins = 0.5 + 0.5 * cos(a * 18.0) * smoothstep(0.05, 0.25, r);
	float lines = smoothstep(petal - 0.045, petal - 0.02, r) + (1.0 - smoothstep(0.03, 0.05, r));
	c = mix(c, mix(vec3(0.33, 0.45, 0.82), COBALT, clamp(lines + veins * 0.55, 0.0, 1.0)), body * 0.9 * seen);
	// Distance to the stem in metres, so a brush keeps its width where the line runs slack.
	vec2 at = p * 0.30 + 21.0;
	float here = brus(at);
	float stem = abs(here - 0.5) / max(length(vec2(brus(at + vec2(0.06, 0.0)), brus(at + vec2(0.0, 0.06))) - here) * 5.0, 0.04);
	float leaf = 0.03 + 0.15 * smoothstep(0.55, 0.8, brus(p * 1.3));
	c = mix(c, COBALT, (1.0 - smoothstep(leaf, leaf + 0.015 + px, stem)) * (1.0 - body) * 0.8 * seen);
	float split = joint((p + vec2(brus(p * 0.5), brus(p.yx * 0.5)) * 1.4) * 0.115 + 4.0);
	c = mix(c, c * vec3(0.55, 0.50, 0.48), (1.0 - smoothstep(0.006, 0.014 + px * 0.1, split)) * seen);
	return mix(c, vec3(0.86, 0.60, 0.22), (1.0 - smoothstep(0.002, 0.006 + px * 0.08, split)) * seen);
}
// Same boundary as foundry::slag. Soften into the metal, never out over
// the stubble. The last waves of the pour froze against the cooler edges.
float cold_pour(inout vec3 earth, vec2 p, float grain, float broad, float px, float fade) {
	float t = p.x / pour_length;
	float width = 2.28 + 0.38 * sin(t * 31.0) + 0.48 * cos(t * 16.0);
	float shore = width - abs(p.y);
	float inside = min(shore, min(p.x, pour_length - p.x));
	if (inside <= 0.0) { return 0.0; }
	float cover = smoothstep(0.0, 0.19 + px, inside) * fade;
	float side = p.y / width;
	float close_up = 1.0 - smoothstep(0.04, 0.20, px);
	// The centre cooled last. Long streaks fork around islands of scale.
	float drift = brus(vec2(p.x * 0.34, p.y * 0.57));
	float bend = side + (drift - 0.5) * 0.53 + (grain - 0.5) * 0.055;
	float scale = mix(0.5, brus(vec2(p.x * 0.79, bend * 12.0)), close_up);
	float front = p.x + 1.64 * bend * bend + 1.52 * broad + 0.37 * grain;
	float pulse = sin(front * 3.8 + sin(front * 1.65) + drift * 5.0);
	float seam = smoothstep(0.66, 0.97, pulse) * smoothstep(0.27, 0.77, scale);
	float vein = smoothstep(0.69, 0.91, scale) * smoothstep(0.28, 0.66, drift);
	float fold = max(seam, vein) * close_up;
	float lip = 1.0 - smoothstep(0.11, 0.49, shore + (grain - 0.5) * 0.37);
	float brass = lip * smoothstep(0.22, 0.67, scale + (broad - 0.5) * 0.58);
	float patina = smoothstep(0.36, 0.74, broad + 0.28 * bend + (scale - 0.5) * 0.5);
	vec3 glass = mix(vec3(0.152, 0.092, 0.117), vec3(0.105, 0.273, 0.275), patina);
	glass *= 0.7 + 0.37 * grain + 0.23 * fold + 0.18 * scale;
	// Broken brass at the lip, with narrow seams in the black glass.
	vec3 ridge = mix(vec3(0.28, 0.49, 0.43), vec3(0.97, 0.62, 0.27), smoothstep(0.32, 0.67, grain));
	earth = mix(earth, mix(glass, ridge, brass + (1.0 - brass) * fold * 0.37), cover);
	return cover * (0.18 + 0.49 * fold + 0.16 * brass + 0.16 * scale);
}
// The eight UV directions match rita::substrate. A dot product above
// cos(45 degrees) is possible only if that material belongs to this face.
float ground_detail(inout vec3 earth, vec2 bed, float fine, float broad,
                    float metres, float near_weight, float trail, float soak, float slope) {
    vec2 diag = vec2(bed.x + bed.y, bed.y - bed.x) * 0.70710678;
    vec4 axes = smoothstep(vec4(0.72), vec4(0.96), vec4(bed, -bed));
    vec4 edges = smoothstep(vec4(0.72), vec4(0.96), vec4(diag, -diag));
    float stone = axes.x;
    float sand = axes.y;
    float mud = axes.z;
    float grass = axes.w;
    float gravel = edges.x;
    float soil = edges.y;
    float peat = edges.z;
    float ore = edges.w;
    float wet = dot(film_axes, axes) + dot(film_edges, edges);
    // Loose beds drink the shower and turn dark until they have dried. The
    // marks are the soak of gravel, sand, soil and peat, see rita::soak.
    float drunk = mix(film_edges.x, film_axes.y, clamp((soak - 0.146) / 0.146, 0.0, 1.0));
    drunk = mix(drunk, film_edges.y, clamp((soak - 0.292) / 0.25, 0.0, 1.0));
    drunk = mix(drunk, film_edges.z, clamp((soak - 0.542) / 0.458, 0.0, 1.0));
    drunk *= clamp(soak / 0.146, 0.0, 1.0);
    if (max(wet, drunk) > 0.0 && rain_frame.z > 0.0) {
        vec2 uv = (varld.xz - rain_frame.xy) / rain_frame.z;
        vec2 radial = abs(uv - vec2(0.5));
        float outside = smoothstep(0.39, 0.5, max(radial.x, radial.y));
        float open = mix(textureLod(rain_mask, uv, 0.0).r, 1.0, outside);
        wet *= open;
        drunk *= open;
    }
    float gloss = wet * (0.32 + 0.35 * fine) * (1.0 - 0.55 * slope);
    float grain = near_weight * (1.0 - smoothstep(0.025, 0.14, metres));
    vec2 q = jord;
    float tint = 1.0;
    if (grain > 0.0) {
        // The fall of each stroke follows the bedding, across mesh seams.
        vec2 along = vec2(dot(q, vec2(0.80, 0.60)), dot(q, vec2(-0.60, 0.80)));
        if (sand > 0.0) {
            float ripple = sin(along.y * 11.0 + broad * 12.0 + fine * 1.5);
            tint += sand * (0.105 * ripple + 0.07 * (fine - 0.5));
        }
        if (ore + stone > 0.0) {
            float fault = abs(fract(along.y * 0.64 + varld.y * 0.47 + broad * 0.9 + fine * 0.24) - 0.5);
            float seam = 1.0 - smoothstep(0.025, 0.088, fault);
            tint -= seam * stone * 0.22;
            float vein = ore * seam * (0.5 + 0.5 * fine) * grain;
            earth = mix(earth, vec3(0.89, 0.76, 0.47), vein);
            gloss += 0.43 * vein;
        }
        if (gravel + soil > 0.0) {
            // Light facets and dark gaps beneath the loose shingle.
            float chip = brus(q * 7.8 + vec2(broad, fine));
            tint += gravel * (0.31 * smoothstep(0.41, 0.67, chip) - 0.17);
            tint += soil * (chip - 0.5) * 0.21;
        }
        if (peat + mud > 0.0) {
            float fibre = brus(along * vec2(1.7, 8.6) + broad * 3.2);
            float pool = smoothstep(0.53, 0.71, fine + 0.13 * broad);
            tint += peat * (fibre - 0.5) * 0.39 - mud * pool * 0.13;
            gloss += mud * pool * 0.32 * grain;
        }
    }
    earth *= mix(1.0, tint, grain * (1.0 - 0.57 * trail));
    earth *= 1.0 - near_weight * (wet * (0.1 + 0.06 * broad) + drunk * (0.22 + 0.14 * broad));
    return min(gloss * near_weight, 0.94);
}

// Stretch a moving hot seam along the current. Reset its displacement in
// two overlapping passes to avoid shearing the texture around bends.
float ribbon(vec2 p, vec2 flow, float cycle) {
	vec2 q = p - flow * (cycle * 3.6);
	float core = brus(q);
	float edge = brus(q - flow * 0.54) + brus(q + flow * 0.54);
	return smoothstep(0.46, 0.75, core * 0.5 + edge * 0.25);
}

// Two beds meet in the grain of the ground instead of a two metre fade.
// Reads the corner colours a hand's breadth away, along their own slope.
vec3 ragged(vec3 c, vec3 cx, vec3 cy, vec2 px, vec2 py, vec2 step_m) {
	float area = px.x * py.y - px.y * py.x;
	if (abs(area) < 1e-9) { return c; }
	vec2 s = vec2(step_m.x * py.y - step_m.y * py.x, step_m.y * px.x - step_m.x * px.y) / area;
	return clamp(c + clamp(cx * s.x + cy * s.y, vec3(-0.22), vec3(0.22)), vec3(0.0), vec3(1.0));
}
// Shingle kicked out of the ruts, with turf creeping back between the stones.
vec3 verge(vec3 c, float wear, vec2 p, float broad) {
	float edge = 4.0 * wear * (1.0 - wear);
	if (edge < 0.02) { return c; }
	vec2 q = p * 5.2, cell = floor(q);
	float near = 9.0, lot = 0.0;
	for (int j = -1; j <= 1; j++) { for (int i = -1; i <= 1; i++) {
		vec2 at = cell + vec2(float(i), float(j));
		float r = h2(at + 17.0);
		vec2 gap = at + vec2(0.2) + 0.6 * vec2(h2(at), h2(at + 5.0)) - q;
		float far_off = length(gap * vec2(1.0, 1.25)) / (0.22 + 0.36 * r);
		if (far_off < near) { near = far_off; lot = r; }
	} }
	float stone = (1.0 - smoothstep(0.78, 1.0, near)) * step(1.0 - 0.72 * edge, h2(vec2(lot * 91.0, lot * 7.0)));
	float gap = smoothstep(0.78, 1.0, near) * (1.0 - smoothstep(1.0, 1.5, near)) * edge;
	float turf = smoothstep(0.50, 0.68, brus(p * 2.6) * 0.6 + broad * 0.4) * (1.0 - smoothstep(0.35, 0.8, wear)) * edge
		* (1.0 - smoothstep(0.50, 0.68, c.r)); // nothing green comes up through snow or bright sand
	c = mix(c, c * vec3(0.72, 0.78, 0.55), turf);
	c *= 1.0 - 0.22 * gap;
	vec3 chip = mix(c, vec3(0.60, 0.57, 0.53), 0.62) * (0.84 + 0.42 * lot);
	return mix(c, chip * (1.08 - 0.26 * near), stone);
}

void fragment() {
	float d = length(varld - CAMERA_POSITION_WORLD);
	float nara = 1.0 - smoothstep(25.0, 110.0, d);
	float n = 0.5;
	if (nara > 0.0) { n = brus(jord * 1.7) * 0.6 + brus(jord * 5.3) * 0.4; }
	float stor = brus(jord * 0.11 + varld.y * 0.2);
	vec3 nv = normalize((INV_VIEW_MATRIX * vec4(NORMAL, 0.0)).xyz);
	float brant = 1.0 - smoothstep(0.62, 0.8, nv.y);
	vec3 f = COLOR.rgb;
	vec3 cx = dFdx(f), cy = dFdy(f);
	vec2 jx = dFdx(jord), jy = dFdy(jord);
	if (nara > 0.0) {
		vec2 torn = vec2(brus(jord * 2.1 + 4.0) + brus(jord * 6.7), brus(jord.yx * 2.3 + 9.0) + brus(jord.yx * 7.1)) - 1.0;
		f = ragged(f, cx, cy, jx, jy, torn * 0.85 * nara);
	}
	// Only grass-green ground is repainted. Road, sand, snow, heather and stone keep their colour.
	float gront = gronska(f) * (1.0 - brant);
	if (gront > 0.001) {
		float falt = brus(jord * 0.045 + 11.0) * 0.65 + brus(jord * 0.17 + 3.0) * 0.35;
		// Long brush strokes break the edges of the fields near the camera
		float drag = 0.5;
		if (nara > 0.0) { drag = brus(vec2(dot(jord, vec2(0.8, 0.6)) * 1.5 + stor * 4.0, dot(jord, vec2(-0.6, 0.8)) * 2.3)); }
		vec3 a = angsfarg(falt + (drag - 0.5) * 0.24 * nara);
		// Warm umber in the hollows instead of blue-green shade
		a *= mix(vec3(0.86, 0.77, 0.68), vec3(1.0), smoothstep(0.2, 0.5, stor));
		f = mix(f, a, gront * 0.78);
	}
	float close = 1.0 - smoothstep(14.0, 38.0, d);
	if (UV2.x > 0.0 && close > 0.0) { f = mix(f, verge(f, clamp(UV2.x, 0.0, 1.0), jord, stor), close * (1.0 - brant)); }
	f *= 0.93 + stor * 0.14 + (n - 0.5) * 0.17 * nara;
	// Split the exposed rock along sloping beds. Project in world space so
	// the seams hold still as an island changes detail or the wing banks.
	if (brant > 0.0) {
		float bed = varld.y * 0.69 + dot(jord, vec2(0.13, -0.07)) + stor * 1.45;
		f = mix(f, f * (0.84 + 0.24 * brus(vec2(bed * 1.9, 0.5))), brant);
		if (varld.y > 120.0 && d < 220.0) {
			float view = brant * (1.0 - smoothstep(90.0, 220.0, d));
			float fault = brus(jord * 0.57 + vec2(bed * 0.071, stor * 0.42));
			float line = fract(bed + fault * 0.48);
			float edge = 1.0 - smoothstep(0.0, 0.18, line);
			float chip = smoothstep(0.87, 0.99, line) * smoothstep(0.35, 0.7, fault);
			float seam = smoothstep(0.015, 0.25, abs(fault - 0.51));
			float strata = 0.59 + 0.34 * seam + 0.18 * step(0.51, fault) - 0.18 * edge;
			vec3 rock = f * strata + vec3(0.16, 0.11, 0.07) * chip;
			rock = mix(rock, vec3(0.17, 0.17, 0.25), 0.28 * (1.0 - seam));
			f = mix(f, rock, view);
		}
	}
	// The cool tone at this height does not apply to the grass, which would turn lime green
	float strand = smoothstep(328.0,330.0,varld.y)*(1.-smoothstep(330.,332.,varld.y)) * (1.0 - gront);
	f *= mix(vec3(1.),mix(vec3(0.68,0.80,0.96),vec3(0.99,0.97,1.),smoothstep(0.2,0.79,stor)),strand);
	// Keep derivatives outside divergent branches on the compatibility renderer.
	vec2 footprint = fwidth(pour_m);
	vec2 world_pixel = fwidth(jord);
	float shine = 0.0;
	if (nara > 0.0 && (dot(UV, UV) > 0.5 || UV2.y > 0.0)) {
		shine = ground_detail(f, UV, n, stor, max(world_pixel.x, world_pixel.y), nara, UV2.x, UV2.y, brant);
	}
	if (pour_m.x > 0.0 && pour_m.x < pour_length && abs(pour_m.y) < 3.2
			&& varld.y > 4.0 && varld.y < 10.0 && nara > 0.0 && brant < 1.0) {
		shine = cold_pour(f, pour_m, n, stor, max(footprint.x, footprint.y), nara * (1.0 - brant));
	}
	// Brush across the beds on a cliff and along the wind on level ground.
	vec2 level = vec2(dot(jord, vec2(0.94, 0.34)), dot(jord, vec2(-0.34, 0.94)));
	// A wall is painted from the side it faces, or the strokes run out along it.
	float side = smoothstep(0.35, 0.65, nv.x * nv.x / max(dot(nv.xz, nv.xz), 1e-6));
	vec2 wall_z = vec2(jord.x, varld.y * 1.3), wall_x = vec2(jord.y + 7.3, varld.y * 1.3);
	float stroke = 0.10 * (1.0 - 0.5 * smoothstep(12.0, 70.0, d));
	// Turf is short dabs laid every way, dark at the roots and light at the tips.
	// Long strokes alone smear into a blur when the camera stands low.
	float dab = texture(penslar, jord * 0.37).b + texture(penslar, jord.yx * 0.93 + 0.31).b - 1.0;
	float snow = smoothstep(0.72, 0.84, min(f.r, min(f.g, f.b)));
	// Tussocks, clods and drifts stand up in low light. Cliffs are laid in courses.
	float rough = texture(penslar, jord * 0.11 + 0.17, 1.5).g - 0.5;
	vec2 beds = vec2(0.055, 0.125);
	float course = mix(texture(penslar, wall_z * beds, 2.5).r, texture(penslar, wall_x * beds, 2.5).r, side) - 0.5;
	float raised = mix(rough * 0.55 * (1.0 - smoothstep(0.10, 0.45, max(world_pixel.x, world_pixel.y))) + dab * mix(0.045, 0.085, gront) * nara, (course * 1.1 + (n - 0.5) * 0.10) * (1.0 - smoothstep(0.03, 0.16, max(world_pixel.x, world_pixel.y))), brant);
	lay = NORMAL;
	NORMAL = bumped(NORMAL, VERTEX, raised * (1.0 - 0.45 * snow));
	f *= 1.0 + dab * mix(mix(0.18, 0.05, snow), 0.40, gront) * (1.0 - brant);
	f = mix(f, f * vec3(1.16, 1.04, 0.70), smoothstep(0.10, 0.45, dab) * 0.6 * gront);
	f = mix(penslat(f, level * 0.19, stroke), mix(penslat(f, wall_z * 0.11, 0.45), penslat(f, wall_x * 0.11, 0.45), side), brant);
	// Snow and salt keep their brushwork at noon instead of burning to paper.
	f *= 1.0 - 0.17 * smoothstep(0.62, 0.95, dot(f, vec3(0.3, 0.59, 0.11)));
	f *= mix(vec3(1.0), vec3(0.94, 1.0, 1.10), snow); // the sky lies in every crystal
	// Smooth faces. Only ice is this blue on the ground, and only glaze carries a negative soak.
	float ice = smoothstep(0.17, 0.25, COLOR.b - COLOR.r) * step(0.60, COLOR.b) * (1.0 - brant) * step(COLOR.a, 0.0);
	float glazed = clamp(-UV2.y * 1.6 - 0.3, 0.0, 1.0);
	float mirror = 0.0;
	if (ice + glazed > 0.0) {
		vec3 eye = mat3(INV_VIEW_MATRIX) * VIEW;
		float px = max(world_pixel.x, world_pixel.y);
		if (ice > 0.0) { f = mix(f, ice_look(jord, eye, px), ice); }
		if (glazed > 0.0) {
			// A steep face is painted along its height, a level one from above.
			vec2 q = brant > 0.5 ? vec2(jord.x * 0.7 + jord.y * 0.7, varld.y * 1.25) : jord;
			f = mix(f, glaze(f, q, px, stor, 1.0 - brant), glazed);
			glazed *= 0.6 * (1.0 - smoothstep(0.08, 0.24, f.g - f.b)); // moss does not shine
		}
		mirror = sheen_of(NORMAL, VIEW) * max(ice, glazed * 0.5);
		shine = max(shine, max(ice * 0.85, glazed * 0.6) * nara);
	}
	f = ute(f, jord);
	ALBEDO = lin(f);
	EMISSION = himmelsken * mirror;
	float glod = COLOR.a;
	if (molten.z > 0.0) {
		// Lower motion settings hold the molten pattern still.
		vec2 flow = molten.xy / max(molten.z, 0.001);
		float cycle = fract(TIME * 0.125 * step(0.5, rorelse));
		vec2 p = jord * 1.3;
		float line = mix(ribbon(p, flow, cycle), ribbon(p, flow, fract(cycle + 0.5)),
				abs(2.0 * cycle - 1.0));
		float seam = mix(stor, line, nara);
		ALBEDO *= 1.0 - 0.55 * glod * (1.0 - seam);
		EMISSION = glod * lin(mix(vec3(0.46, 0.07, 0.015), vec3(1.0, 0.68, 0.17), seam)) * 1.6;
	} else if (glod > 0.0) {
		float puls = 0.75 + 0.25 * sin(TIME * 0.9 + jord.x * 0.4 + brus(jord * 0.5) * 6.0);
		EMISSION = glod * lin(mix(vec3(0.35, 0.07, 0.03), vec3(1.0, 0.5, 0.1), smoothstep(0.35, 0.7, brus(jord * 0.7 + TIME * 0.12)))) * 1.5 * puls;
	}
	ROUGHNESS = 1.0 - 0.67 * shine; SPECULAR = 0.48 * shine;
#ifdef FAR
	ALBEDO = both(ALBEDO, malat(NORMAL, mat3(VIEW_MATRIX) * sunward, 1.0, sunlight * PI, true, VIEW_MATRIX)) + EMISSION;
	float overhead = smoothstep(0.06, 0.42, (varld.y - CAMERA_POSITION_WORLD.y) / max(d, 1.0)) * step(150.0, varld.y);
	ALBEDO *= mix(vec3(1.0), vec3(0.62, 0.68, 0.84), overhead);
	EMISSION = vec3(0.0);
#endif
}
#ifndef FAR
void light() {
	// A tussock on a slope that faces away from the sun stands in the shade of the slope.
	DIFFUSE_LIGHT += malat(NORMAL, LIGHT, LIGHT_IS_DIRECTIONAL ? ATTENUATION * smoothstep(0.02, 0.16, dot(lay, LIGHT)) : ATTENUATION, LIGHT_COLOR, LIGHT_IS_DIRECTIONAL, VIEW_MATRIX);
	if (ROUGHNESS < 1.0) {
		vec3 h = normalize(LIGHT + VIEW + NORMAL * 0.00001);
		float lobe = pow(clamp(dot(NORMAL, h), 0.0, 1.0), 24.0);
		float face = max(dot(NORMAL, LIGHT), 0.0);
		SPECULAR_LIGHT += vec3(1.0, 0.79, 0.53) * lobe * face * (1.0 - ROUGHNESS) * ATTENUATION * LIGHT_COLOR * 0.35;
	}
}
#endif
